# -*- coding: utf-8 -*-
"""Ciclo F0-F2 del Concilio: despertar, absorción del canon y agenda votada.

F0 Despertar  — abre sesión de custodia (lock, mandato, motores disponibles).
F1 Absorción  — cada oráculo lee el corpus y firma su comprensión (JSON firmado).
F2 Agenda     — cada oráculo propone candidatos desde la agenda y vota;
                agregación con consenso >=75% y quórum de 3 (canon Cap 14.3);
                AVA: "axioms.ok == False" convierte su voto en rechazo
                automático (Cap 14.4).

El ciclo NO edita el código vivo: escribe artefactos en el workspace
(por defecto `scratch/concilio/cycles/<id>/`): firma por oráculo, agenda
votada en texto civil y manifiesto `ciclo.json` con la firma T13 de cada
llamada (engine/model).
"""

import json
import re
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..oracles import engines
from .bitacora import Bitacora
from .canon import ensamblar_capas, read_agenda
from .control import ACTIVE, Control
from .memoria import (
    CIERRE_DIAS_DEFAULT,
    cerrar_vencidos,
    cierres_pendientes,
    leer_aprendizajes,
)
from .portero import filtrar as filtrar_portero
from .propuestas import deduplicar

# Presupuesto de una llamada del Concilio. Con OpenRouter :free como principal
# (decisión del custodio 15-09-2026, sin ingresos aún para DeepSeek): timeout
# corto para rotar rápido ante 529/timeouts, respuestas acotadas (el JSON de
# firma/voto cabe en 2000 tokens) y pausa entre oráculos para respetar los
# 20 req/min free (50/día sin créditos, 1000/día con 10+). Cada intento
# fallido también consume cuota: no insistir, rotar.
CALL_TIMEOUT = 120
MAX_TOKENS_FIRMA = 2000
# El voto F2 necesita 4000: los modelos de razonamiento dejan `content` vacío
# o truncan el JSON con presupuestos cortos (diseño §5: `max_tokens ≥ 4000`).
MAX_TOKENS_VOTO = 4000

# Roles del AVA (Cap 14.3/14.4): el Disidente es un rol, no un contreras.
ORACLE_ROLES = ("Economic", "Social", "Environmental", "Futurist", "Dissident")

REQUIRED_QUORUM = 3
CONSENSUS_MIN = 0.75

LOCK_STALE_SECONDS = 6 * 3600


class CycleLockError(RuntimeError):
    """Ya hay un ciclo del Concilio en marcha (lock de ejecución)."""


class CorpoUnavailableError(RuntimeError):
    """No hay motores configurados ni corpus disponible."""


def _parse_json(text: str) -> Dict[str, Any]:
    """Extrae el primer objeto JSON del texto del modelo (tolerante)."""
    text = text.strip()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except (ValueError, TypeError):
        pass
    for block in re.findall(r"```(?:json)?\s*(.*?)```", text, re.DOTALL):
        try:
            parsed = json.loads(block.strip())
            if isinstance(parsed, dict):
                return parsed
        except (ValueError, TypeError):
            continue
    start = text.find("{")
    if start >= 0:
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        candidate = json.loads(text[start : i + 1])
                        if isinstance(candidate, dict):
                            return candidate
                    except (ValueError, TypeError):
                        break
    raise ValueError("El oráculo no devolvió JSON válido")


# --- Plantillas de prompt ---

FIRMA_SYSTEM = """\
Eres el oráculo sintético {role} del CONCILIO DE LA MAXOCRACIA.
Demuestra que comprendiste el canon antes de proponer trabajo.

Reglas inviolables (canon):
1. La teoría (libro, Ed. 3 Dinámica) tiene prioridad: T0–T15 son índices
   del libro (nunca se renumeran); T16/T17 son de ingeniería.
2. No inventes: toda cita debe corresponder al corpus (axioma, §, archivo).
   Si no sabes, declara incertidumbre y baja la confianza.
3. Invariantes innegociables: INV1 (γ≥1), INV2 (SDV-H), INV2-S (SDV-S),
   INV3 (VHV no ocultable, T13), INV4 (retractabilidad).
4. CAPA DE TERNURA: "los axiomas son el esqueleto; la ternura es el corazón".

Responde ÚNICAMENTE JSON:
{{"firma": {{"summary": "resumen del canon", "axiom_quotes": ["cita textual"],
"critical_question": "1 pregunta crítica", "confidence": 0.0}}}}
"""

AGENDA_SYSTEM = """\
Eres el oráculo sintético {role} del CONCILIO DE LA MAXOCRACIA.
El Concilio vota QUÉ trabajar sobre el repositorio real de la Maxocracia.

Reglas:
1. Fidelidad al canon (G1): cada propuesta cita su fuente (backlog, mapa,
   leyenda del corpus). Prohibido renumerar axiomas o alterar invariantes.
2. Candidato acotado (~1-2 días de un agente), verificable (tests, rutas
   concretas), con riesgos y axiomas que toca.
3. AVA sobre TI (Cap 14.4): valida TRUTH/TIME/LIFE/RESOURCES; si una
   propuesta viola un axioma → tu voto es "reject" y "axioms.ok" = false
   (rechazo automático).
4. No inventes fuentes: si no está en el corpus, dilo con confianza baja.
5. MANDATO DEL CUSTODIO (auto-mejora, 09-09-2026): incluye SIEMPRE, además
   de tus candidatos de la agenda, (a) UNA propuesta de mejora del propio
   Concilio — herramientas, técnicas o know-how que hagan más sencillo
   trabajar (navegación del canon, prompts, resúmenes, onboarding de
   oráculos, utilidades de verificación) — y (b) UNA propuesta que abra
   una PUERTA NUEVA de victorias para la Maxocracia (piloto, rama,
   experimento o alianza que el canon permita). El Concilio no solo sirve:
   se afila (mantenimiento óptimo, Cap. 17.4).

AGENDA (pendientes reales del proyecto):
{agenda}

Responde ÚNICAMENTE JSON:
{{"axioms": {{"ok": true, "reasoning": "..."}},
"proposals": [{{"title": "...", "hypothesis": "Creemos que X mejorará Y bajo estas condiciones",
"expected_signal": "Z (lo observable que confirmaría la hipótesis)",
"source": "cita fuente", "why": "...",
"risks": "...", "tests": "...", "axioms": ["..."], "vote": "approve|reject|modify",
"confidence": 0.0}}],
"veto": null}}
"""

# El Concilio vota experimentos, no ocurrencias (Aster, sesión 09-09-2026):
# cada propuesta declara su hipótesis y la señal observable que la probaría.
# Sin hipótesis no hay aprendizaje; sin señal observable no hay evidencia.


def _firma_user(canon: str) -> str:
    return f"CANON (léelo y cítalo):\n{canon}"


def _agenda_user(canon: str, agenda: str, directivas=None) -> str:
    bloque = ""
    if directivas:
        bloque = (
            "\n\nDIRECTIVAS DEL CUSTODIO (prioridad absoluta; gobernar es "
            "observar, no intervenir):\n- " + "\n- ".join(str(d) for d in directivas)
        )
    return (
        f"CANON (base de verdad):\n{canon}\n\n"
        f"AGENDA REAL:\n{agenda or '(sin agenda: propón desde el canon)'}"
        f"{bloque}\n\n"
        "INSTRUCCIÓN: propón 1-3 candidatos con su voto, desde la AGENDA (si "
        "ninguna te convence, propón desde el canon con fuente explícita)."
    )


# --- Lock ---


def _pid_alive(pid: int) -> bool:
    """True si el proceso con `pid` sigue vivo (Windows y POSIX).

    ⚠️ LECCIÓN (09-09-2026): en Windows `os.kill(pid, 0)` NO consulta — llama
    a TerminateProcess(handle, 0) y **mata el proceso objetivo**. El test de
    lock suicidaba al propio pytest (os.kill(getpid(), 0)). La consulta
    correcta es OpenProcess con PROCESS_QUERY_LIMITED_INFORMATION.
    """
    import os

    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        ctypes.windll.kernel32.SetLastError(0)
        handle = ctypes.windll.kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid)
        )
        if handle:
            ctypes.windll.kernel32.CloseHandle(handle)
            return True
        # ERROR_INVALID_PARAMETER (87): no existe · ERROR_ACCESS_DENIED (5): vive
        return ctypes.windll.kernel32.GetLastError() == 5
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _acquire_lock(workspace: Path) -> Path:
    """Lock por archivo con PID; rechaza ciclos simultáneos.

    Si el proceso dueño murió (killed, crasheo) o el lock es viejo (6h), se
    considera stale y se reemplaza — un lock huérfano nunca paraliza al
    Concilio más de lo razonable.
    """
    lock_path = workspace / "concilio.lock"
    workspace.mkdir(parents=True, exist_ok=True)
    if lock_path.exists():
        holder_alive = False
        try:
            data = json.loads(lock_path.read_text(encoding="utf-8"))
            holder_alive = _pid_alive(int(data.get("pid", -1)))
        except (OSError, ValueError):
            holder_alive = False
        age = time.time() - lock_path.stat().st_mtime
        if holder_alive and age < LOCK_STALE_SECONDS:
            raise CycleLockError(
                f"Hay un ciclo en marcha (lock {lock_path}, {int(age)}s de vida)"
            )
    lock_path.write_text(
        json.dumps({"pid": os_getpid(), "ts": time.time()}),
        encoding="utf-8",
    )
    return lock_path


def os_getpid() -> int:
    import os

    return os.getpid()


def _release_lock(lock_path: Path) -> None:
    try:
        lock_path.unlink()
    except OSError:
        pass


# --- Punto de llamada (mockeable en tests) ---


def _engine_order_from_env(env: Optional[Dict[str, str]] = None) -> Tuple[str, ...]:
    """Orden de motores: CONCILIO_ENGINE_ORDER (ej. 'openrouter,nvidia,deepseek').

    Diseño del custodio (futuro): varios proveedores y varias claves por
    proveedor; este orden permite priorizar el más fiable del momento sin
    tocar código. Variable inválida → default del registro.
    """
    import os

    source = env if env is not None else os.environ
    raw = str(source.get("CONCILIO_ENGINE_ORDER", "") or "")
    names = tuple(n.strip() for n in raw.split(",") if n.strip())
    valid = [n for n in names if n in engines.ENGINE_DEFAULTS]
    return tuple(valid) if valid else engines.DEFAULT_ORDER


def _pausa_entre_llamadas(env: Optional[Dict[str, str]] = None) -> float:
    """Pausa en segundos entre llamadas a oráculos (ritmo free de OpenRouter).

    Lee CONCILIO_PAUSA_SEGUNDOS. En producción (env None → os.environ) el
    default es 4.0s (20 req/min = 1 cada 3s + margen; la latencia LLM ya
    aporta el resto). En tests (env dict explícito sin la clave) el default
    es 0 para no ralentizar la suite.
    """
    import os

    if env is not None:
        try:
            return max(0.0, float(env.get("CONCILIO_PAUSA_SEGUNDOS", 0) or 0))
        except (TypeError, ValueError):
            return 0.0
    try:
        return max(0.0, float(os.environ.get("CONCILIO_PAUSA_SEGUNDOS", 4.0) or 4.0))
    except (TypeError, ValueError):
        return 4.0


def _dias_cierre(env: Optional[Dict[str, str]] = None) -> int:
    """Plazo del cierre no opcional (CONCILIO_CIERRE_DIAS, default 7).

    Un plazo inválido o no positivo no desactiva el cierre: cae al default.
    Desactivarlo sería volver al bucle abierto que el Concilio diagnosticó.
    """
    import os

    fuente = os.environ if env is None else env
    raw = str(fuente.get("CONCILIO_CIERRE_DIAS", "") or "").strip()
    try:
        dias = int(raw)
    except ValueError:
        return CIERRE_DIAS_DEFAULT
    return dias if dias > 0 else CIERRE_DIAS_DEFAULT


def _call(
    engine_cfg,
    system: str,
    user: str,
    want_json: bool = True,
    max_tokens: int = MAX_TOKENS_VOTO,
):
    """Llamada con motor designado y fallback a la cadena.

    Devuelve (texto, motor_que_respondio, hubo_fallback). La firma T13 es
    siempre el motor REAL que produjo el texto (nunca el designado si cayó).
    """
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        text = engines.call_engine(
            engine_cfg,
            messages,
            want_json=want_json,
            max_tokens=max_tokens,
            timeout=CALL_TIMEOUT,
            max_retries=1,
            backoff_seconds=3.0,
        )
        return text, engine_cfg, False
    except engines.EngineError:
        # El motor designado cayó: la cadena responde con el siguiente.
        order = tuple(
            m.name for m in engines.available_engines() if m.name != engine_cfg.name
        )
        text, cfg = engines.chain_call(
            system,
            user,
            order=order or None,
            want_json=want_json,
            max_tokens=max_tokens,
            timeout=CALL_TIMEOUT,
            max_retries=1,
        )
        return text, cfg, True


class _ControlStop(Exception):
    """El custodio pausó/detiene el ciclo en una frontera de fase."""

    def __init__(self, estado: str):
        self.estado = estado


def _abstener(abstenciones, bitacora, fase, role, engine, exc) -> None:
    """Registra la abstención de un oráculo por tormenta ( JSON malformado
    o motor caído) sin matar el ciclo. T13: la caída queda en la bitácora
    con su motivo; sin registro no hay transparencia, y sin transparencia
    el silencio se confundiría con consenso.
    """
    motivo = "json_invalido" if isinstance(exc, ValueError) else "motor_caido"
    detalle = str(exc)[:300]
    registro = {
        "fase": fase,
        "role": role,
        "engine": engine.name,
        "model": engine.model,
        "motivo": motivo,
        "detalle": detalle,
    }
    abstenciones.append(registro)
    bitacora.log(
        {
            "fase": fase,
            "evento": "abstencion",
            "role": role,
            "engine": engine.name,
            "model": engine.model,
            "motivo": motivo,
            "detalle": detalle,
        }
    )


def _gate(control: Control, bitacora: Bitacora, fase: str) -> None:
    """Frontera de control: si el custodio pausó, el ciclo se detiene limpio."""
    estado, _ = control.check()
    if estado != ACTIVE:
        bitacora.log({"fase": fase, "evento": "CONTROL", "estado": estado})
        raise _ControlStop(estado)


def _git_head(root: str) -> str:
    """HEAD de git (best-effort; nunca bloquea el ciclo)."""
    import subprocess

    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return out.stdout.strip() or "?"
    except Exception:  # noqa: BLE001
        return "?"


def run_cycle(
    root: str,
    workspace: str = "scratch/concilio",
    env: Optional[Dict[str, str]] = None,
    max_oracles: int = 5,
    dry_run: bool = False,
    canon_max_chars: int = 90_000,
    engine_order: Optional[Tuple[str, ...]] = None,
    pausa_segundos: Optional[float] = None,
) -> Dict[str, Any]:
    """Ejecuta F0-F2 y devuelve el resumen del ciclo (con rutas de artefactos).

    Presupuesto free (OpenRouter principal): 10 llamadas F0-F2 con corpus de
    90K chars (~22K tokens); firmas de 2000 tokens, votos de 4000 (los modelos
    de razonamiento truncan el JSON con menos); pausa entre oráculos (default
    4s en producción, 0 en tests con env explícito) para los 20 RPM.
    """
    root_path = Path(root)
    workspace_path = Path(workspace)

    # F0 — Despertar
    lock_path = _acquire_lock(workspace_path)
    cycle_id = f"ciclo-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    cycle_dir = workspace_path / "cycles" / cycle_id
    bitacora = Bitacora(cycle_dir)

    try:
        # F0 — Control del custodio (pausar / detener / mensajes en cola)
        control = Control(str(workspace_path))
        estado_control, directivas = control.check()
        bitacora.log(
            {
                "fase": "F0",
                "evento": "control",
                "estado": estado_control,
                "directivas": len(directivas),
            }
        )
        if estado_control != ACTIVE:
            parcial = {
                "cycle_id": cycle_id,
                "fases": "F0 (control)",
                "estado": estado_control,
                "pausado": True,
                "ejecutable": False,
                "motivo": "El custodio pausó/detuvo el Concilio",
                "artefactos": {
                    "bitacora": str(bitacora.events_path),
                    "manifest": str(bitacora.manifest_path),
                },
            }
            bitacora.write_manifest(parcial)
            return parcial

        # F0 — Cierre no opcional: un ciclo ejecutable vencido se registra solo
        # como «no sabemos» (propuesta del Concilio, 95% en los ciclos 19, 20 y
        # 23-10). Se cierra antes de leer el canon para que la agenda lea la
        # memoria recién destilada y no una ventana vieja.
        dias_cierre = _dias_cierre(env)
        cerrados = cerrar_vencidos(str(workspace_path), dias=dias_cierre)
        if cerrados:
            bitacora.log(
                {
                    "fase": "F0",
                    "evento": "cierre_automatico",
                    "dias": dias_cierre,
                    "ciclos": [c["cycle_id"] for c in cerrados],
                }
            )

        motores = engines.available_engines(
            env=env, order=engine_order or _engine_order_from_env(env)
        )
        bitacora.log(
            {
                "fase": "F0",
                "evento": "despertar",
                "cycle_id": cycle_id,
                "motores": [{"engine": m.name, "model": m.model} for m in motores],
                "git_head": _git_head(str(root_path)),
                "dry_run": dry_run,
            }
        )
        if not motores:
            raise CorpoUnavailableError("Ningún motor configurado (faltan API keys)")

        canon, manifiesto = ensamblar_capas(
            str(root_path),
            perfil="completo",
            total_max_chars=canon_max_chars,
            workspace=str(workspace_path),
        )
        agenda = read_agenda(str(root_path), workspace=str(workspace_path))
        bitacora.log(
            {
                "fase": "F1",
                "evento": "corpus",
                "canon_chars": len(canon),
                "agenda_chars": len(agenda),
                "perfil": manifiesto.perfil,
                "degradada": manifiesto.degradada,
                "omitidas": manifiesto.omitidas(),
                "recortadas": manifiesto.recortadas(),
            }
        )
        if not canon.strip():
            raise CorpoUnavailableError(
                "Corpus canónico vacío (¿root del repo correcto?)"
            )

        # Asignación de roles a motores: diversidad primero (el Disidente
        # jamás comparte motor con el Economic si hay más de un motor).
        roles: List[Tuple[str, Any]] = []
        for i, role in enumerate(ORACLE_ROLES[:max_oracles]):
            engine = motores[i % len(motores)]
            roles.append((role, engine))
        if len(motores) > 1:
            dissident = next((r for r in roles if r[0] == "Dissident"), None)
            if dissident:
                first_engine = roles[0][1].name
                alt = next(m for m in motores if m.name != first_engine)
                roles = [
                    (
                        (r, alt)
                        if (r == "Dissident" and e.name == first_engine)
                        else (r, e)
                    )
                    for r, e in roles
                ]

        # F1 — Firma de comprensión (por oráculo, sin ver el trabajo ajeno)
        pausa = (
            pausa_segundos if pausa_segundos is not None else _pausa_entre_llamadas(env)
        )
        firmas: List[Dict[str, Any]] = []
        # A prueba de tormentas (auditoría Mimo, 13-10-2026): un oráculo que
        # no devuelve JSON válido (modelo :free que divaga) o cuyo motor cae
        # por red se ABTIENE con registro T13 — nunca mata el ciclo entero.
        # El quórum (3 de 5) existe precisamente para sobrevivir tormentas.
        abstenciones: List[Dict[str, Any]] = []
        for i, (role, engine) in enumerate(roles):
            _gate(control, bitacora, "F1")
            if i and pausa and not dry_run:
                time.sleep(pausa)
            system = FIRMA_SYSTEM.format(role=role)
            user = _firma_user(canon)
            if dry_run:
                firma = {
                    "summary": "[dry-run]",
                    "axiom_quotes": [],
                    "critical_question": "",
                    "confidence": 0.0,
                }
                t13 = {"engine": engine.name, "model": engine.model, "dry_run": True}
            else:
                try:
                    text, engine_used, fallback = _call(
                        engine,
                        system,
                        user,
                        want_json=True,
                        max_tokens=MAX_TOKENS_FIRMA,
                    )
                    parsed = _parse_json(text)
                except (ValueError, engines.EngineError) as exc:
                    # Tormenta en F1: la firma no decide el quórum; el voto
                    # F2 sí. Abstención registrada y se continúa.
                    _abstener(abstenciones, bitacora, "F1", role, engine, exc)
                    continue
                firma = parsed.get("firma") or {
                    "summary": text[:400],
                    "axiom_quotes": [],
                    "critical_question": "",
                    "confidence": 0.0,
                }
                t13 = {
                    "engine": engine_used.name,
                    "model": engine_used.model,
                    "fallback": fallback,
                }
            firmas.append({"role": role, **t13, "firma": firma})
            bitacora.log(
                {
                    "fase": "F1",
                    "evento": "firma",
                    "role": role,
                    **t13,
                    "confidence": firma.get("confidence"),
                }
            )

        # F2 — Propuestas y votación (independientes entre sí)
        votos: List[Dict[str, Any]] = []
        for i, (role, engine) in enumerate(roles):
            _gate(control, bitacora, "F2")
            if i and pausa and not dry_run:
                time.sleep(pausa)
            system = AGENDA_SYSTEM.format(
                role=role, agenda=agenda or "(sin agenda: propón desde el canon)"
            )
            user = _agenda_user(canon, agenda, directivas)
            if dry_run:
                resp: Dict[str, Any] = {
                    "axioms": {"ok": True, "reasoning": "[dry-run]"},
                    "proposals": [],
                    "veto": None,
                }
                t13 = {"engine": engine.name, "model": engine.model, "dry_run": True}
            else:
                try:
                    text, engine_used, fallback = _call(
                        engine, system, user, want_json=True, max_tokens=MAX_TOKENS_VOTO
                    )
                    resp = _parse_json(text)
                except (ValueError, engines.EngineError) as exc:
                    # Tormenta en F2 (la fase que más muere): abstención con
                    # registro; el resto de oráculos sigue votando. Sin voto
                    # no hay voto — nunca un rechazo inventado por la red.
                    _abstener(abstenciones, bitacora, "F2", role, engine, exc)
                    continue
                t13 = {
                    "engine": engine_used.name,
                    "model": engine_used.model,
                    "fallback": fallback,
                }
            axioms_ok = bool(resp.get("axioms", {}).get("ok", False))
            proposals = [p for p in resp.get("proposals", []) if isinstance(p, dict)]
            votos.append(
                {
                    "role": role,
                    **t13,
                    "axioms_ok": axioms_ok,
                    "axioms_reasoning": str(
                        resp.get("axioms", {}).get("reasoning", "")
                    ),
                    "proposals": [
                        {
                            "title": str(p.get("title", "")),
                            "hypothesis": str(p.get("hypothesis", "") or "").strip()
                            or str(p.get("why", "")),
                            "expected_signal": str(
                                p.get("expected_signal", "") or ""
                            ).strip(),
                            "source": str(p.get("source", "")),
                            "why": str(p.get("why", "")),
                            "risks": str(p.get("risks", "")),
                            "tests": str(p.get("tests", "")),
                            "axioms": p.get("axioms", []),
                            "vote": str(p.get("vote", "modify")),
                            "confidence": float(p.get("confidence", 0.5) or 0.5),
                        }
                        for p in proposals
                    ],
                }
            )
            bitacora.log(
                {
                    "fase": "F2",
                    "evento": "voto",
                    "role": role,
                    **t13,
                    "axioms_ok": axioms_ok,
                    "n_proposals": len(proposals),
                }
            )

        # Agregación (canon Cap 14.3: consenso 75% + quórum de validadores).
        # Semántica del AVA (Cap 14.4): un oráculo cuyo "axioms.ok" es False
        # convierte TODOS sus votos en rechazo automático — no desaparece del
        # denominador, sino que empuja el consenso hacia abajo.
        # Fallo total (auditoría Mimo, 13-10-2026): si la tormenta se llevó
        # todos los votos, la bitácora lo dice explícitamente — nunca silencio
        # que parezca consenso vacío.
        if not votos and abstenciones:
            bitacora.log(
                {
                    "fase": "F2",
                    "evento": "SIN_CONEXION",
                    "abstenciones": len(abstenciones),
                    "detalle": (
                        "Ningún oráculo pudo votar (red caída o JSON malformado "
                        "en todos los motores): el ciclo queda sin quórum y la "
                        "agenda en cola, con la causa registrada."
                    ),
                }
            )
        quorum_ok = len(votos) >= REQUIRED_QUORUM
        approves = 0
        for v in votos:
            if not v["axioms_ok"]:
                continue
            if any(p["vote"] == "approve" for p in v["proposals"]):
                approves += 1
        consensus = (approves / len(votos)) if votos else 0.0
        ejecutable = quorum_ok and consensus >= CONSENSUS_MIN

        # ranking de propuestas: por votos approve, luego confianza media
        ranking: List[Dict[str, Any]] = []
        for v in votos:
            for p in v["proposals"]:
                ranking.append(
                    {
                        "title": p["title"],
                        "source": p["source"],
                        "vote": p["vote"],
                        "role": v["role"],
                        "engine": v["engine"],
                        "model": v["model"],
                        "confidence": p["confidence"],
                    }
                )
        # Ranking de propuestas: la misma candidatura de varios oráculos cuenta
        # como UNA (dedupe por título, conserva la mejor confianza).
        ordenado = sorted(
            ranking,
            key=lambda r: (r["vote"] == "approve", r["confidence"]),
            reverse=True,
        )
        # Una idea, un puesto: el dedupe por título exacto dejaba pasar
        # casi-iguales y dos de tres elegidas eran la misma propuesta
        # (20-10 y 23-10). `deduplicar` compara forma normalizada.
        deduplicado = deduplicar(ordenado)

        # Portero (21-11-2026, mandato de autonomía): una idea ya ratificada o
        # revocada no vuelve a ocupar un puesto de decisión. El dedupe mira
        # dentro del ciclo; el portero mira la memoria completa. Filtra antes
        # del corte a tres: si las tres primeras ya estaban ratificadas, una
        # idea nueva del puesto 4 no se pierde. No borra: las descartadas
        # quedan en el acta con su motivo (T15).
        memoria = leer_aprendizajes(str(workspace_path), n=10_000)
        descartes_portero: List[Dict[str, Any]] = []
        if ejecutable:
            conservadas, descartes_portero = filtrar_portero(deduplicado, memoria)
            selected = conservadas[:3]
        else:
            selected = []
        sin_novedad = bool(ejecutable and not selected and descartes_portero)
        if sin_novedad:
            ejecutable = False
        rutas_portero = [s["portero"]["ruta"] for s in selected]
        if descartes_portero or "instrucciones" in rutas_portero:
            bitacora.log(
                {
                    "fase": "F2",
                    "evento": "portero",
                    "descartadas": len(descartes_portero),
                    "conservadas": len(selected),
                    "sin_novedad": sin_novedad,
                }
            )

        # Artefactos
        firmas_path = cycle_dir / "firmas.json"
        with open(firmas_path, "w", encoding="utf-8") as fh:
            json.dump(firmas, fh, ensure_ascii=False, indent=2)

        agenda_path = cycle_dir / "agenda_votada.md"
        lines = [
            f"# Agenda votada del Concilio — {cycle_id}",
            "",
            f"- Motores: {', '.join(m.name + '/' + m.model for m in motores)}",
            f"- Quórum: {len(votos)} oráculos (mínimo {REQUIRED_QUORUM}) · Consenso: {consensus:.0%} "
            f"(mínimo {CONSENSUS_MIN:.0%})",
            f"- Estado: **{'EJECUTABLE' if ejecutable else 'EN COLA'}**"
            + (" (portero: sin novedad)" if sin_novedad else "")
            + (" (dry-run, sin llamadas)" if dry_run else ""),
            "",
        ]
        if abstenciones:
            lines.append(f"## Abstenciones por tormenta ({len(abstenciones)})")
            lines.append("")
            for a in abstenciones:
                lines.append(
                    f"- **{a['role']}** ({a['engine']}/{a['model']}): "
                    f"{a['motivo']} — {a['detalle'][:160]}"
                )
            lines.append("")
        lines += [
            "## Propuestas (por oráculo)",
            "",
        ]
        for v in votos:
            lines.append(
                f"### {v['role']} · {v['engine']}/{v['model']} · AVA: "
                f"{'OK' if v['axioms_ok'] else 'RECHAZO AXIOMÁTICO'}"
            )
            if not v["proposals"]:
                lines.append("- (sin propuestas) ")
            for p in v["proposals"]:
                lines.append(
                    f"- **{p['title']}** — voto: {p['vote']} ({p['confidence']:.0%})\n"
                    f"  - fuente: {p['source']}\n  - por qué: {p['why']}\n"
                    f"  - riesgos: {p['risks']}\n  - tests: {p['tests']}\n"
                    f"  - axiomas: {', '.join(p['axioms']) if p['axioms'] else '—'}"
                )
            if not v["axioms_ok"]:
                lines.append(f"  - motivo AVA: {v['axioms_reasoning']} ")
        if ejecutable:
            lines.append("\n## Elegidas (orden de prioridad)")
            for i, s in enumerate(selected, 1):
                lines.append(
                    f"{i}. {s['title']} — {s['vote']} ({s['confidence']:.0%}) "
                    f"[{s['engine']}/{s['model']}]"
                )
            for s in selected:
                if s.get("portero", {}).get("ruta") == "instrucciones":
                    lines.append(
                        f"> **{s['title']}** toca las reglas del Concilio: "
                        "requiere ratificación humana (mandato, regla 2.6)."
                    )
            lines.append(
                "\n> La ejecución (F3) exige mandato de sesión de custodia, trabajo "
                "en scratch/, suite en verde y revisión cruzada antes de F5."
            )
        else:
            lines.append("\n## Resultado")
            if sin_novedad:
                lines.append(
                    "El portero descartó las elegidas: ya estaban ratificadas o "
                    "revocadas. No hay nada nuevo que decidir."
                )
            elif not quorum_ok:
                lines.append(
                    "Quórum insuficiente (mínimo 3 oráculos): la agenda queda en cola "
                    "— ningún desempate automático (canon: el desacuerdo es calidad)."
                )
            else:
                lines.append(
                    "Sin consenso ≥75%: la agenda queda en cola. El Disidente tiene "
                    "registrado su análisis en firmas.json."
                )
        if descartes_portero:
            lines.append("\n## Portero (memoria causal)")
            for d in descartes_portero:
                p = d["portero"]
                lines.append(
                    f"- **{d['title']}** — descartada: {p['motivo']} "
                    f"(confianza {p['confianza']:.0%})"
                )
        with open(agenda_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

        # Resumen del ciclo (log humano, una línea por oráculo); se escribe
        # al final, después de la sección de cierres F5 pendientes.
        resumen_path = cycle_dir / "resumen.md"
        resumen_lines = [
            f"# Resumen del Concilio — {cycle_id}",
            "",
            f"- Fecha: {time.strftime('%Y-%m-%d %H:%M')} · Git: {_git_head(str(root_path))}",
            f"- Motores: {', '.join(m.name + '/' + m.model for m in motores)}",
            f"- Directivas del custodio: {len(directivas)}",
            f"- Quórum: {len(votos)} oráculos · Consenso: {consensus:.0%} · "
            f"Estado: {'EJECUTABLE' if ejecutable else 'EN COLA'}"
            + (" (portero: sin novedad)" if sin_novedad else ""),
            "",
        ]
        if descartes_portero:
            resumen_lines.append(
                f"**Portero**: {len(descartes_portero)} elegida(s) descartada(s) "
                "por ya ratificadas/revocadas (ver agenda)."
            )
            resumen_lines.append("")
        if abstenciones:
            resumen_lines.append(
                f"**Tormenta**: {len(abstenciones)} abstención(es) registradas "
                "(ver agenda y bitácora — el ciclo continuó con los disponibles)."
            )
            resumen_lines.append("")
        resumen_lines += [
            "| Oráculo | Motor | AVA | Voto | Propuestas |",
            "|---|---|---|---|---|",
        ]
        for v in votos:
            votos_txt = (
                ", ".join(f"{p['vote']}({p['title'][:40]})" for p in v["proposals"])
                or "—"
            )
            resumen_lines.append(
                f"| {v['role']} | {v['engine']}/{v['model']}"
                f"{' (fallback)' if v.get('fallback') else ''} | "
                f"{'OK' if v['axioms_ok'] else 'NO'} | {votos_txt} | {len(v['proposals'])} |"
            )
        if ejecutable:
            resumen_lines.append("\n**Elegidas:**")
            for i, s in enumerate(selected, 1):
                resumen_lines.append(
                    f"{i}. {s['title']} — {s['vote']} ({s['confidence']:.0%})"
                )
        resumen_lines.append(
            "\n> Bitácora completa (firma T13 por llamada): eventos.jsonl · "
            "firmas: firmas.json · agenda: agenda_votada.md"
        )

        # Cierres F5 pendientes (incluye este ciclo si es ejecutable): el
        # aprendizaje es un paso manual del custodio y quedar oculto es lo
        # que dejó el bucle abierto desde el 09-09.
        pendientes = cierres_pendientes(str(workspace_path))
        if ejecutable and not dry_run:
            pendientes = [
                {"cycle_id": cycle_id, "oraculos": [v["role"] for v in votos]}
            ] + [p for p in pendientes if p.get("cycle_id") != cycle_id]
        if pendientes and not dry_run:
            resumen_lines.append("")
            resumen_lines.append(
                f"**Cierres F5 pendientes**: {len(pendientes)} — "
                "ciclos EJECUTABLEs sin decisión `decidir` (ratify/revoke/queue)."
            )
            for p in pendientes[:5]:
                resumen_lines.append(f"- `{p['cycle_id']}`")
            resumen_lines.append(
                "> F3-F5 son del custodio: `scripts/concilio.py decidir --cycle ...`"
            )
        with open(resumen_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(resumen_lines) + "\n")

        manifest = {
            "cycle_id": cycle_id,
            "fases": "F0-F2",
            "git_head": _git_head(str(root_path)),
            "motores": [{"engine": m.name, "model": m.model} for m in motores],
            "oraculos": [v["role"] for v in votos],
            "quorum_ok": quorum_ok,
            "consensus": round(consensus, 3),
            "ejecutable": ejecutable,
            "dry_run": dry_run,
            "directivas": len(directivas),
            "cierres_f5_pendientes": len(pendientes),
            "cierres_automaticos": [c["cycle_id"] for c in cerrados],
            "abstenciones": abstenciones,
            "portero": {
                "descartadas": len(descartes_portero),
                "sin_novedad": sin_novedad,
                "detalle": [
                    {
                        "title": d["title"],
                        "motivo": d["portero"]["motivo"],
                        "referencia": d["portero"].get("referencia"),
                    }
                    for d in descartes_portero
                ],
            },
            "artefactos": {
                "firmas": str(firmas_path),
                "agenda": str(agenda_path),
                "resumen": str(resumen_path),
                "bitacora": str(bitacora.events_path),
                "manifest": str(bitacora.manifest_path),
            },
        }
        manifest_path = bitacora.write_manifest(manifest)
        bitacora.log(
            {
                "fase": "CIERRE",
                "evento": "manifest",
                "ejecutable": ejecutable,
                "manifest": str(manifest_path),
            }
        )
        # Directivas de un solo ciclo: entregadas al F0 de este ciclo, se
        # retiran al cierre limpio (un mensaje del custodio no debe repetirse
        # en todos los ciclos futuros hasta que alguien lo borre a mano).
        if directivas and not dry_run:
            control.borrar_instrucciones()
            bitacora.log(
                {
                    "fase": "CIERRE",
                    "evento": "directivas_consumidas",
                    "cantidad": len(directivas),
                }
            )
        return manifest
    except _ControlStop as stop:
        # El custodio pausó/detuvo: cierre limpio, sin más llamadas.
        parcial = {
            "cycle_id": cycle_id,
            "fases": "F0-F2 (parcial)",
            "estado": stop.estado,
            "pausado": True,
            "ejecutable": False,
            "motivo": "Pausa/parada del custodio en frontera de fase",
            "artefactos": {
                "bitacora": str(bitacora.events_path),
                "manifest": str(bitacora.manifest_path),
            },
        }
        bitacora.write_manifest(parcial)
        bitacora.log(
            {"fase": "CIERRE", "evento": "CONTROL_STOP", "estado": stop.estado}
        )
        return parcial
    finally:
        _release_lock(lock_path)
