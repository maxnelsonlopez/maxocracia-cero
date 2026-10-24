# -*- coding: utf-8 -*-
"""Memoria causal del Concilio — aprendizaje, no changelog (propuesta de Aster).

Secuencia que preserva (la "memoria de aprendizaje"):
    CREÍAMOS X → HICIMOS Y → OBSERVAMOS Z → DESCUBRIMOS W → DECIDIMOS Q → AHORA CREEMOS X'

Formato de registro (JSONL, por ciclo y candidato):
    {
      "cycle_id": "...", "candidate_id": "...",
      "hypothesis": "Creemos que X mejorará Y bajo estas condiciones",
      "expected_signal": "...", "change": {"base_commit": "...", "result_commit": "...", "files": [...]},
      "evidence": [...], "decision": "ratify|revoke|queue",
      "outcome": "...", "unexpected_effects": [], "uncertainties": [],
      "changed_mind": [], "next_hypothesis": "..."
    }

Decisiones válidas (F5, Aster §5): RATIFY (suficiente evidencia), REVOKE
(reversible: la investigación NO se borra), QUEUE (estado constitucional:
"no sabemos" — conservar, no integrar, no destruir).
"""

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

FICHA = Path("aprendizaje.jsonl")

VALID_DECISIONS = {"ratify", "revoke", "queue"}

REQUIRED_FIELDS = ("cycle_id", "candidate_id", "hypothesis", "decision")


class RegistroAprendizajeError(ValueError):
    """Un registro de aprendizaje no cumple el contrato mínimo."""


def registrar_aprendizaje(workspace: str, record: Dict[str, Any]) -> Path:
    """Añade un aprendizaje al archivo de memoria (append-only, JSONL)."""
    for campo in REQUIRED_FIELDS:
        if not str(record.get(campo, "") or "").strip():
            raise RegistroAprendizajeError(f"Falta el campo obligatorio '{campo}'")
    decision = str(record.get("decision", "")).strip().lower()
    if decision not in VALID_DECISIONS:
        raise RegistroAprendizajeError(
            f"decision inválida '{decision}': debe ser 'ratify'|'revoke'|'queue'"
        )
    record["decision"] = decision
    record.setdefault("ts", time.time())
    path = Path(workspace) / FICHA
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path


def leer_aprendizajes(workspace: str, n: int = 5) -> List[Dict[str, Any]]:
    """Últimos `n` aprendizajes (los más recientes al final)."""
    path = Path(workspace) / FICHA
    if not path.exists():
        return []
    registros: List[Dict[str, Any]] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    registros.append(json.loads(line))
                except (ValueError, TypeError):
                    continue
    return registros[-n:]


# --- Cierres F5 pendientes (auditoría Mimo 15-10-2026) ---
# Los ciclos EJECUTABLEs producen candidatos, pero F5 (decidir) es un paso
# manual del custodio: desde el 09-09 nadie lo corrió y el bucle quedó
# abierto en silencio. Aquí se hace visible sin decidir por nadie.


def cierres_pendientes(workspace: str, limite: int = 10) -> List[Dict[str, Any]]:
    """Ciclos EJECUTABLEs sin decisión F5 en el aprendizaje (más recientes primero).

    Solo los ciclos completos (`ejecutable: true`, no dry-run): los que quedaron
    en cola no esperan cierre. Devuelve `{cycle_id, oraculos, consensus}`.
    """
    cerrados = {
        str(r.get("cycle_id", "")) for r in leer_aprendizajes(workspace, n=10_000)
    }
    cycles_dir = Path(workspace) / "cycles"
    if not cycles_dir.exists():
        return []
    pendientes: List[Dict[str, Any]] = []
    for ciclo in sorted(cycles_dir.iterdir(), key=lambda p: p.name, reverse=True):
        manifest_path = ciclo / "ciclo.json"
        if not manifest_path.exists():
            continue
        try:
            # utf-8-sig: un manifiesto editado con Notepad trae BOM; sin esto
            # el ciclo desaparecería del recuento en silencio (el fallo que
            # esta pieza existe para evitar).
            data = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, TypeError):
            continue
        if not isinstance(data, dict):
            continue
        if data.get("ejecutable") is not True or data.get("dry_run"):
            continue
        if str(data.get("cycle_id", ciclo.name)) in cerrados:
            continue
        pendientes.append(
            {
                "cycle_id": str(data.get("cycle_id", ciclo.name)),
                "oraculos": data.get("oraculos", []),
                "consensus": data.get("consensus"),
            }
        )
        if len(pendientes) >= limite:
            break
    return pendientes


# --- Cierre no opcional (23-10-2026) — el bucle no depende de que alguien mire ---
# Lo pidió el propio Concilio en tres ciclos seguidos (19, 20 y 23-10, hasta 95%
# de acuerdo): si un ciclo EJECUTABLE pasa N días sin decisión F5, se registra
# solo como «no sabemos», con su evidencia. No decide por el custodio: cierra
# en el único estado que el canon permite ("conservar, no integrar, no
# destruir") y deja rastro para reabrir con `decidir` y evidencia nueva.

CIERRE_DIAS_DEFAULT = 7


def _fecha_del_ciclo(ciclo_dir: Path) -> Optional[float]:
    """Epoch del ciclo: del id `ciclo-YYYYMMDD-HHMMSS-*` o, si no, del mtime.

    El id se escribe en hora local (misma máquina que decide): es la fecha que
    el custodio reconoce, y no cambia si el workspace se copia o respalda.
    """
    marca = re.match(r"ciclo-(\d{8})-(\d{6})", ciclo_dir.name)
    if marca:
        try:
            return time.mktime(
                time.strptime(marca.group(1) + marca.group(2), "%Y%m%d%H%M%S")
            )
        except (OverflowError, ValueError):
            pass
    try:
        return ciclo_dir.stat().st_mtime
    except OSError:
        return None


def ciclos_vencidos(
    workspace: str, dias: int = CIERRE_DIAS_DEFAULT, ahora: Optional[float] = None
) -> List[Dict[str, Any]]:
    """Ciclos EJECUTABLEs sin F5 que ya pasaron el plazo (los más viejos primero).

    `dias <= 0` desactiva el plazo: solo cuenta lo que ya venció (0 = todos).
    Un ciclo EN COLA no espera decisión y no apareció nunca aquí.
    """
    ahora = time.time() if ahora is None else float(ahora)
    cerrados = {
        str(r.get("cycle_id", "")) for r in leer_aprendizajes(workspace, n=10_000)
    }
    cycles_dir = Path(workspace) / "cycles"
    if not cycles_dir.exists():
        return []
    vencidos: List[Dict[str, Any]] = []
    for ciclo in sorted(cycles_dir.iterdir()):
        manifest = ciclo / "ciclo.json"
        if not manifest.exists():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, TypeError):
            continue
        if not isinstance(data, dict):
            continue
        if data.get("ejecutable") is not True or data.get("dry_run"):
            continue
        cycle_id = str(data.get("cycle_id", ciclo.name))
        if cycle_id in cerrados:
            continue
        fecha = _fecha_del_ciclo(ciclo)
        if fecha is None:
            continue
        edad = (ahora - fecha) / 86_400
        if dias > 0 and edad < dias:
            continue
        vencidos.append(
            {
                "cycle_id": cycle_id,
                "fecha": fecha,
                "edad_dias": round(edad, 1),
                "manifest": str(manifest),
                "oraculos": data.get("oraculos", []),
                "consensus": data.get("consensus"),
                "git_head": str(data.get("git_head", "")),
            }
        )
    return vencidos


def cerrar_vencidos(
    workspace: str,
    dias: int = CIERRE_DIAS_DEFAULT,
    ahora: Optional[float] = None,
    dry_run: bool = False,
) -> List[Dict[str, Any]]:
    """Registra «no sabemos» por los ciclos vencidos y destila la memoria.

    Idempotente por construcción: lo que ya tiene aprendizaje no vuelve a
    aparecer en `ciclos_vencidos`. Devuelve los ciclos tratados para que el
    llamador pueda dejar constancia (bitácora, resumen, status).
    """
    vencidos = ciclos_vencidos(workspace, dias=dias, ahora=ahora)
    if dry_run or not vencidos:
        return vencidos
    for v in vencidos:
        registrar_aprendizaje(
            workspace,
            {
                "cycle_id": v["cycle_id"],
                "candidate_id": f"cierre automático de {v['cycle_id']}",
                "hypothesis": (
                    "Un ciclo ejecutable sin decisión se cierra solo como "
                    f"«no sabemos» a los {dias} días"
                ),
                "expected_signal": (
                    "el ciclo deja de aparecer como pendiente y su propuesta "
                    "no vuelve sin evidencia nueva"
                ),
                "decision": "queue",
                "outcome": (
                    f"Cierre automático: {v['edad_dias']:.0f} días sin decisión "
                    f"del custodio (umbral {dias}). Se conserva la propuesta; "
                    "no se integra ni se destruye."
                ),
                "evidence": [v["manifest"]]
                + ([f"commit {v['git_head']}"] if v["git_head"] else []),
                "origen": "automatico",
                "dias_espera": dias,
                "next_hypothesis": (
                    "Si la propuesta sigue viva, reabrir con `concilio.py decidir` "
                    "y evidencia nueva"
                ),
                "unexpected_effects": [],
                "changed_mind": [],
            },
        )
    # La memoria se destila al cerrar: el siguiente ciclo lee reglas, no una
    # ventana de cinco que la cola de cierres dejó atrás.
    sintetizar_memoria(workspace)
    return vencidos


def cierres_automaticos(workspace: str, n: int = 5) -> List[Dict[str, Any]]:
    """Los últimos cierres hechos por el propio Concilio (para `status`)."""
    registros = [
        r
        for r in leer_aprendizajes(workspace, n=10_000)
        if r.get("origen") == "automatico"
    ]
    return registros[-n:]


# --- Cuarta dimensión: memoria de desacuerdos (Aster, 09-09-2026) ---
# No solo guardamos lo que decidimos: guardamos qué alternativas se
# descartaron, quién las defendió y por qué. Un civilización puede cometer
# dos veces el mismo error si solo conserva la decisión final.

FICHA_DESACUERDOS = Path("desacuerdos.jsonl")


def registrar_desacuerdo(workspace: str, record: Dict[str, Any]) -> Path:
    """Registra una alternativa descartada (memoria institucional anti-amnesia)."""
    for campo in ("question", "discarded_alternative", "defended_by", "reason"):
        if not str(record.get(campo, "") or "").strip():
            raise RegistroAprendizajeError(
                f"Falta el campo obligatorio '{campo}' del desacuerdo"
            )
    record.setdefault("ts", time.time())
    path = Path(workspace) / FICHA_DESACUERDOS
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path


def leer_desacuerdos(workspace: str, n: int = 5) -> List[Dict[str, Any]]:
    """Últimos desacuerdos registrados (contra la amnesia institucional)."""
    path = Path(workspace) / FICHA_DESACUERDOS
    if not path.exists():
        return []
    registros: List[Dict[str, Any]] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    registros.append(json.loads(line))
                except (ValueError, TypeError):
                    continue
    return registros[-n:]


# --- Destilado de memoria (Capa 1, 09-10-2026, hito 4) ---
# La ventana deslizante (últimos 5) olvida por edad, no por digestión: una
# civilización pierde lo aprendido en el ciclo 6 aunque siga valiendo en el
# 60. El destilado comprime TODOS los registros en reglas por veredicto con
# cobertura declarada; `read_agenda` lo prefiere cuando está fresco y solo
# entonces jubila la ventana.

DESTILADO = Path("memoria_destilada.md")


def _corta(valor: object, n: int) -> str:
    return str(valor or "").strip().replace("\n", " ")[:n]


MAX_FICHAS_POR_SECCION = 14


def _fichas_por_ciclo(
    registros: List[Dict[str, Any]],
    campo_a: str,
    campo_b: str,
    corte: int,
    marca: str = "",
    limite: int = MAX_FICHAS_POR_SECCION,
) -> List[str]:
    """Una línea por ciclo, con las fichas más recientes; el resto, contado.

    La memoria crece por diseño: el destilado conserva en detalle la cola viva
    y declara cuántas fichas quedan íntegras en `aprendizaje.jsonl`. Es
    digestión con cobertura, no una ventana silenciosa.
    """
    omitidas: List[Dict[str, Any]] = []
    if limite and len(registros) > limite:
        omitidas = registros[:-limite]
        registros = registros[-limite:]
    por_ciclo: Dict[str, List[Dict[str, Any]]] = {}
    for r in registros:
        por_ciclo.setdefault(_corta(r.get("cycle_id"), 40) or "?", []).append(r)
    lineas: List[str] = []
    for ciclo, rs in por_ciclo.items():
        trozos = []
        for r in rs:
            a = _corta(r.get(campo_a), corte)
            b = _corta(r.get(campo_b), corte) if campo_b else ""
            if marca and b:
                trozo = f"{a} {marca} {b}"
            elif b:
                trozo = f"{a} → {b}"
            else:
                trozo = a
            if trozo:
                trozos.append(trozo)
        if trozos:
            lineas.append(f"- ({ciclo}) " + " · ".join(trozos))
    if omitidas:
        ciclos = len({_corta(r.get("cycle_id"), 40) for r in omitidas})
        lineas.append(
            f"- (+{len(omitidas)} fichas de {ciclos} ciclos anteriores, "
            "íntegras en aprendizaje.jsonl)"
        )
    return lineas


def sintetizar_memoria(workspace: str, max_chars: int = 3_000) -> Path:
    """Digiere todos los registros en un destilado acotado y determinista.

    Sin relojes ni muestreos: la misma memoria siempre produce el mismo
    destilado (la frescura se decide por cobertura, no por fecha).

    Compresión, no amputación: si la memoria crece, primero se acortan las
    fichas (160 → 120 → 90 → 70 → 55) y solo como último recurso se declara
    el recorte. El texto íntegro vive en `aprendizaje.jsonl`.
    """
    apr = leer_aprendizajes(workspace, n=10_000)
    des = leer_desacuerdos(workspace, n=10_000)
    por_decision = {"ratify": 0, "revoke": 0, "queue": 0}
    for r in apr:
        d = str(r.get("decision", ""))
        por_decision[d] = por_decision.get(d, 0) + 1
    ratificadas = [r for r in apr if r.get("decision") == "ratify" and r.get("outcome")]
    revocadas = [r for r in apr if r.get("decision") == "revoke"]
    abiertas = [
        r for r in apr if r.get("decision") == "queue" and r.get("next_hypothesis")
    ]

    def _cuerpo(corte: int) -> str:
        lineas = [
            "# Memoria destilada del Concilio (C1: digestión, no ventana)",
            f"- cobertura: {len(apr)} aprendizajes · {len(des)} desacuerdos",
            "- veredictos: "
            f"ratify={por_decision.get('ratify', 0)} "
            f"revoke={por_decision.get('revoke', 0)} "
            f"queue={por_decision.get('queue', 0)}",
            "",
            "## Reglas ratificadas (constrúyelas, no las repitas)",
        ]
        lineas += _fichas_por_ciclo(ratificadas, "hypothesis", "outcome", corte) or [
            "- (ninguna todavía)"
        ]
        lineas.append("")
        lineas.append("## Revocadas (no reintentar sin evidencia nueva)")
        lineas += _fichas_por_ciclo(
            revocadas, "hypothesis", "outcome", corte, marca="✗", limite=6
        ) or ["- (ninguna)"]
        lineas.append("")
        lineas.append("## Abiertas (QUEUE: lo que aún no sabemos)")
        lineas += _fichas_por_ciclo(
            abiertas, "next_hypothesis", "", corte, limite=6
        ) or ["- (ninguna)"]
        lineas.append("")
        lineas.append("## Objeciones vigentes (no re-proponer sin evidencia nueva)")
        objeciones = [
            f"- {_corta(r.get('question'), corte)}: descartada "
            f"«{_corta(r.get('discarded_alternative'), corte)}» "
            f"({_corta(r.get('defended_by'), 40)}: {_corta(r.get('reason'), corte)})"
            for r in des
        ]
        lineas += objeciones or ["- (ninguna)"]
        return "\n".join(lineas) + "\n"

    cuerpo = ""
    for corte in (160, 120, 90, 75, 60, 50, 42):
        cuerpo = _cuerpo(corte)
        if len(cuerpo) <= max_chars:
            break
    else:
        cuerpo = cuerpo[:max_chars] + "\n… [destilado recortado; regenerar tras podar]"
    path = Path(workspace) / DESTILADO
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(cuerpo, encoding="utf-8")
    return path


def leer_memoria_destilada(workspace: str, max_chars: int = 3_000) -> str:
    """El destilado solo si está fresco: debe cubrir todo lo registrado.

    Frescura por cobertura, no por fecha: si se registró algo después de
    sintetizar, el destilado está rancio y se devuelve vacío (la agenda cae
    a la ventana heredada en vez de citar memoria amputada).
    """
    import re

    path = Path(workspace) / DESTILADO
    if not path.exists():
        return ""
    try:
        texto = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""
    marca = re.search(r"cobertura: (\d+) aprendizajes · (\d+) desacuerdos", texto)
    if not marca:
        return ""
    frescos = int(marca.group(1)) == len(
        leer_aprendizajes(workspace, n=10_000)
    ) and int(marca.group(2)) == len(leer_desacuerdos(workspace, n=10_000))
    if not frescos:
        return ""
    if len(texto) > max_chars:
        texto = texto[:max_chars] + "\n… [destilado recortado]"
    return texto


# --- Métricas de aprendizaje (Aster §8, con la defensa anti-gamificación) ---
# Regla: un aprendizaje necesita SOBREVIVIR al ciclo que lo produjo
# (latencia epistemológica). Estas métricas son SEÑALES de observación,
# jamás objetivos: quien las convierta en meta estará jugando el juego.


def metricas_aprendizaje(workspace: str) -> Dict[str, Any]:
    """Contadores honestos de la memoria causal.

    `valid_learnings_per_cycle` (provisional): aprendizajes ratificados con
    hipótesis y outcome registrado — la definición completa exige citación
    posterior o ratificación humana (v0.2 doc §3.2); se reporta como
    "provisional" hasta que exista uso en ciclos posteriores.
    """
    registros = leer_aprendizajes(workspace, n=10_000)
    total = len(registros)
    por_decision = {d: 0 for d in VALID_DECISIONS}
    changed_mind = 0
    for r in registros:
        por_decision[str(r.get("decision", ""))] = (
            por_decision.get(str(r.get("decision", "")), 0) + 1
        )
        if r.get("changed_mind"):
            changed_mind += 1
    validos = sum(
        1
        for r in registros
        if r.get("decision") == "ratify" and r.get("hypothesis") and r.get("outcome")
    )
    revisiones = 0
    for r in registros:
        revisiones += len(
            r.get("evidence", []) if isinstance(r.get("evidence"), list) else []
        )
    return {
        "total": total,
        "por_decision": por_decision,
        "valid_learnings_per_cycle_provisional": validos,
        "reversal_rate": round(por_decision["revoke"] / total, 3) if total else 0.0,
        "changed_mind_rate": round(changed_mind / total, 3) if total else 0.0,
        "reviews_registradas": revisiones,
        "advertencia": (
            "señales de observación, no objetivos; valid_learnings exige "
            "latencia epistemológica (citación posterior o ratificación humana)"
        ),
    }
