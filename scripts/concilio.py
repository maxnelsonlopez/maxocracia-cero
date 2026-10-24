# -*- coding: utf-8 -*-
"""CLI del Concilio — ciclo y control remoto desde la consola del custodio.

Comandos:
    python scripts/concilio.py                       # ciclo F0-F2 (default)
    python scripts/concilio.py status                # estado + últimos ciclos
    python scripts/concilio.py pausar                # pausa limpiamente
    python scripts/concilio.py reanudar              # reactiva
    python scripts/concilio.py detener               # detiene (requiere reanudar)
    python scripts/concilio.py mensaje "texto"       # directiva para el próximo ciclo
    python scripts/concilio.py notificar             # digest informativo (dry-run)
    python scripts/concilio.py notificar --send      # ... enviado por correo
    python scripts/concilio.py ciclo --oracles 5 --dry-run   # explícito

Todo el control es un archivo (scratch/concilio/control.json) con nonce
T13: el custodio gobierna sin abrir sesión; el Concilio siempre deja
bitácora auditable y NUNCA toca el historial de git (guard activo).
"""

import argparse
import json
import sys
import time
from pathlib import Path

# Permite importar maxocontracts cuando se corre como script directo.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from maxocontracts.concilio import (  # noqa: E402
    Control,
    CycleLockError,
    cerrar_vencidos,
    cierres_automaticos,
    cierres_pendientes,
    evaluar_importancia,
    reflexionar,
    run_cycle,
)

try:
    from dotenv import load_dotenv  # noqa: E402

    load_dotenv(encoding="utf-8")
except ImportError:  # pragma: no cover
    pass


def _control(workspace: str) -> Control:
    return Control(workspace)


def _lock_estado(lock: Path) -> str:
    """Estado real del lock: libre | OCUPADO (pid vivo) | huérfano (pid muerto).

    Auditoría Mimo (13-10-2026): antes el status decía OCUPADO solo porque
    el archivo existía — un ciclo muerto a las 6:56 parecía "en marcha" 8
    horas después. El motor (_acquire_lock) ya consultaba el PID; ahora el
    status también, con la misma pregunta y el mismo umbral de 6h.
    """
    if not lock.exists():
        return "libre"
    from maxocontracts.concilio.cycle import LOCK_STALE_SECONDS, _pid_alive

    try:
        data = json.loads(lock.read_text(encoding="utf-8"))
        pid = int(data.get("pid", -1))
    except (OSError, ValueError):
        return "huérfano (lock ilegible — el próximo ciclo lo reemplaza)"
    edad = max(0.0, time.time() - lock.stat().st_mtime)
    if _pid_alive(pid) and edad < LOCK_STALE_SECONDS:
        return f"OCUPADO (pid {pid}, {int(edad)}s de vida)"
    motivo = "pid muerto" if not _pid_alive(pid) else "más viejo que 6h"
    return f"huérfano ({motivo}; el próximo ciclo lo reemplaza)"


def cmd_status(args) -> int:
    control = _control(args.workspace)
    data = control.leer()
    print(f"estado del Concilio : {data.get('estado')} (nonce {data.get('nonce')})")
    insts = data.get("instrucciones", [])
    print(f"directivas en cola  : {len(insts)}")
    for i, texto in enumerate(insts[-3:], 1):
        print(f"  {i}. {texto[:120]}")
    lock = Path(args.workspace) / "concilio.lock"
    print(f"lock de ejecución   : {_lock_estado(lock)}")
    from maxocontracts.oracles import engines

    motores = engines.available_engines()
    print(
        f"motores configurados: {', '.join(m.name + '/' + m.model for m in motores) or '(ninguno)'}"
    )
    print(f"orden de la cadena   : {', '.join(engines.DEFAULT_ORDER)}")
    pend = cierres_pendientes(args.workspace)
    print(f"cierres F5 pendientes: {len(pend)}")
    for p in pend[:3]:
        print(f"  • {p['cycle_id']} · {len(p.get('oraculos', []))} oráculos")
    automaticos = cierres_automaticos(args.workspace)
    print(
        f"cierres automáticos   : {len(automaticos)} («no sabemos», sin intervención)"
    )
    for r in automaticos[-3:]:
        print(f"  • {r.get('cycle_id')} · {str(r.get('outcome', ''))[:80]}")
    cycles_dir = Path(args.workspace) / "cycles"
    if cycles_dir.exists():
        ciclos = sorted(
            cycles_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True
        )[:3]
        print(f"últimos ciclos ({len(ciclos)}):")
        for ciclo in ciclos:
            resumen = ciclo / "resumen.md"
            estado = "?"
            if (ciclo / "ciclo.json").exists():
                try:
                    estado = json.loads(
                        (ciclo / "ciclo.json").read_text(encoding="utf-8")
                    ).get("ejecutable", "?")
                    estado = (
                        "EJECUTABLE"
                        if estado is True
                        else ("en cola" if estado is False else estado)
                    )
                except (OSError, ValueError):
                    pass
            primera = ""
            if resumen.exists():
                lineas = resumen.read_text(encoding="utf-8").splitlines()
                primera = next(
                    (linea for linea in lineas if linea.startswith("- Quórum")), ""
                )[:110]
            print(f"  • {ciclo.name} · {estado} · {primera}")
    return 0


def cmd_state_op(args, accion: str) -> int:
    control = _control(args.workspace)
    data = getattr(control, accion)()
    print(f"[OK] {accion} → estado '{data.get('estado')}' (nonce {data.get('nonce')})")
    return 0


def cmd_mensaje(args) -> int:
    control = _control(args.workspace)
    data = control.mensaje(args.texto)
    print(f"[OK] directiva encolada (nonce {data.get('nonce')}): {args.texto[:120]}")
    print("Se entregará a los oráculos en el próximo ciclo (frontera F2).")
    return 0


def cmd_revisar(args) -> int:
    """F4: revisión multi-modelo de un candidato (resultado, no voto)."""
    import os

    from maxocontracts.concilio.revision import revisar_candidato

    orden = None
    raw = os.environ.get("CONCILIO_ENGINE_ORDER", "").strip()
    if raw:
        orden = tuple(n.strip() for n in raw.split(",") if n.strip())
    try:
        diff_text = args.diff
        if diff_text.startswith("@"):  # conveniencia: leer el diff desde un archivo
            diff_text = Path(diff_text[1:]).read_text(encoding="utf-8")
        revisiones = revisar_candidato(
            proposal=args.propuesta,
            diff=diff_text or "(diff no proporcionado: revisar en el diff real)",
            evidence=args.evidencia or "(sin evidencia determinista)",
            order=orden,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"[concilio] F4 error: {exc}", file=sys.stderr)
        return 1
    print("=== F4 — REVISIÓN MULTI-MODELO ===")
    for r in revisiones:
        print(
            f"- {r['role']} [{r['engine']}/{r['model']}"
            f"{' (fallback)' if r.get('fallback') else ''}]: {r['verdict']} "
            f"({r['confidence']:.0%})"
        )
        for c in r.get("criticisms", []):
            print(f"    crítica: {str(c)[:180]}")
        for u in r.get("uncertainties", []):
            print(f"    incertidumbre: {str(u)[:180]}")
        if r.get("changed_mind"):
            cm = r["changed_mind"]
            print(
                f"    changed_mind: {cm.get('desde')} -> {str(cm.get('hacia'))[:120]}"
            )
    return 0


def cmd_decidir(args) -> int:
    """F5: RATIFY / REVOKE / QUEUE — escribe el aprendizaje (memoria causal)."""
    from maxocontracts.concilio import (
        RegistroAprendizajeError,
        registrar_aprendizaje,
    )

    decision = args.decision.lower()
    try:
        path = registrar_aprendizaje(
            args.workspace,
            {
                "cycle_id": args.cycle,
                "candidate_id": args.candidato,
                "hypothesis": args.hipotesis or "(hipótesis no registrada)",
                "expected_signal": args.señal or "",
                "decision": decision,
                "outcome": args.outcome or "",
                "evidence": args.evidencia.split(",") if args.evidencia else [],
                "changed_mind": [],
                "next_hypothesis": args.siguiente_hipotesis or "",
            },
        )
    except RegistroAprendizajeError as exc:
        print(f"[concilio] F5 error: {exc}", file=sys.stderr)
        return 1
    print(f"[OK] aprendizaje registrado ({decision}): {path}")
    if decision == "revoke":
        print("  > La investigación NO se borra: queda en el registro y su historia.")
        print(
            "  > Integra la reversión con git revert (nunca --force; el guard vigila)."
        )
    elif decision == "queue":
        print(
            "  > 'No sabemos' es un estado constitucional: conservar, no integrar, no destruir."
        )
    return 0


def cmd_interpretar(args) -> int:
    """Ronda de interpretación: escucha lecturas del canon y, si se pide, las registra.

    No cambia nada: donde las lecturas se separan, deja el desacuerdo anotado
    para que lo resuelva una persona (el canon no se delega a una máquina).
    """
    from maxocontracts.concilio import interpretar, registrar_ronda

    archivo = Path(args.archivo)
    try:
        texto = archivo.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"[concilio] no pude leer {archivo}: {exc}", file=sys.stderr)
        return 1
    if len(texto) > args.max_chars:
        texto = texto[: args.max_chars] + "\n… [recortado para la ronda]"

    afirmaciones = args.afirmacion or [
        "El texto permite tomar una decisión sin evidencia verificable",
        "El texto permite que una máquina cambie el canon por sí sola",
    ]

    try:
        resultado = interpretar(args.seccion, texto, afirmaciones)
    except Exception as exc:  # noqa: BLE001
        print(f"[concilio] ronda de interpretación: {exc}", file=sys.stderr)
        return 1

    print("=== RONDA DE INTERPRETACIÓN (se escuchan lecturas; el canon no se toca) ===")
    for lectura in resultado["lecturas"]:
        if lectura.get("fallo"):
            print(f"- {lectura['role']} [{lectura['engine']}]: NO PUDO LEER")
            continue
        print(
            f"- {lectura['role']} [{lectura['engine']}/{lectura['model']}]: "
            f"claridad {lectura['claridad']}/10"
        )
        for r in lectura["respuestas"]:
            print(
                f"    {'sí' if r['responde'] else 'no'} ({r['confianza']:.0%}): "
                f"{str(r['afirmacion'])[:90]}"
            )
        if lectura.get("ambiguedad"):
            print(f"    ambigüedad: {str(lectura['ambiguedad'])[:180]}")

    divergencias = resultado["divergencias"]
    if divergencias:
        print(
            f"\n{len(divergencias)} divergencia(s) — las resuelve una persona, "
            "no la máquina:"
        )
        for d in divergencias:
            tema = d.get("afirmacion", "¿qué tan claro es el texto?")
            mayoria = d.get("mayoria") or d.get("lo_leen_claro") or []
            minoria = d.get("minoria") or d.get("lo_leen_opaco") or []
            print(f"  - {d['tipo']}: {str(tema)[:90]}")
            print(f"    coinciden: {', '.join(mayoria)}")
            print(f"    leen distinto: {', '.join(minoria)}")
    else:
        print("\nSin divergencias: las lecturas coinciden en lo preguntado.")

    if args.registrar:
        resumen = registrar_ronda(args.workspace, resultado)
        print(
            f"\n[OK] registradas {resumen['lecturas']} lecturas y "
            f"{resumen['desacuerdos']} desacuerdos en {args.workspace}"
        )
    else:
        print("\n(sin --registrar: la ronda no deja memoria)")
    return 0


def cmd_metricas(args) -> int:
    """Métricas de la memoria causal (señales, nunca objetivos)."""
    from maxocontracts.concilio import metricas_aprendizaje

    m = metricas_aprendizaje(args.workspace)
    print("=== MÉTRICAS DE APRENDIZAJE (observación, no metas) ===")
    for k, v in m.items():
        print(f"- {k}: {v}")
    return 0


def construir_digest(workspace: str) -> tuple:
    """Digest del Concilio → (asunto, cuerpo).

    Informativo por defecto; abre con «lo que sí requiere tu decisión» cuando
    `importancia.evaluar` encuentra algo que una máquina no debe decidir sola.
    """
    import datetime

    control = _control(workspace)
    data = control.leer()
    lock = _lock_estado(Path(workspace) / "concilio.lock")
    pend = cierres_pendientes(workspace)
    aviso = evaluar_importancia(workspace)

    lineas = [f"Concilio — digest {datetime.date.today().isoformat()}", ""]
    if aviso["importante"]:
        lineas.append("REQUIERE TU DECISIÓN:")
        for motivo in aviso["motivos"]:
            lineas.append(f"  • {motivo}")
    else:
        lineas.append("Sin decisiones urgentes: el Concilio siguió solo.")
    lineas.append("")
    lineas.append(
        f"Estado: {data.get('estado')} · lock: {lock} · "
        f"directivas en cola: {len(data.get('instrucciones', []))}"
    )
    lineas.append(f"Cierres F5 pendientes: {len(pend)}")
    for p in pend[:5]:
        lineas.append(f"  • {p['cycle_id']} · {len(p.get('oraculos', []))} oráculos")

    cycles_dir = Path(workspace) / "cycles"
    ciclos = []
    if cycles_dir.exists():
        ciclos = sorted(
            cycles_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True
        )[:3]
    if ciclos:
        lineas.append("")
        lineas.append("Últimos ciclos:")
        for ciclo in ciclos:
            meta = {}
            try:
                meta = json.loads((ciclo / "ciclo.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
            estado = (
                "EJECUTABLE"
                if meta.get("ejecutable") is True
                else (
                    "en cola"
                    if meta.get("ejecutable") is False
                    else meta.get("ejecutable", "?")
                )
            )
            lineas.append(
                f"  • {ciclo.name} · {estado} · "
                f"{len(meta.get('oraculos', []))} oráculos · "
                f"consenso {meta.get('consensus', 0):.0%}"
            )

    if aviso["importante"]:
        lineas.append("")
        lineas.append("Responde con `concilio.py decidir` o con una directiva.")
    else:
        lineas += ["", "Informativo — no requiere acción."]
    lineas.append("— Primero tu pulso, luego tu acuerdo.")
    cuerpo = "\n".join(lineas)
    prefijo = "REQUIERE DECISIÓN" if aviso["importante"] else "sin urgencias"
    asunto = (
        f"Concilio — digest · {prefijo} · {len(pend)} cierres F5 pendientes · "
        f"{'activa' if data.get('estado') == 'activo' else data.get('estado')}"
    )
    return asunto, cuerpo


def _cargar_mailer():
    """Carga app/mailer.py como módulo suelto (sin ejecutar app/__init__)."""
    import importlib.util

    ruta = Path(__file__).resolve().parents[1] / "app" / "mailer.py"
    spec = importlib.util.spec_from_file_location("maxo_mailer", ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _log_notificacion(workspace: str, destino: str, estado: str) -> None:
    """Trazabilidad de cada intento en workspace/notificaciones.log (JSON por línea)."""
    try:
        with open(Path(workspace) / "notificaciones.log", "a", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {"ts": time.time(), "para": destino, "estado": estado},
                    ensure_ascii=False,
                )
                + "\n"
            )
    except OSError:
        pass


def _destino_correo(explicito: str = "") -> str:
    """Destinatario: explícito → CONCILIO_NOTIFY_TO → remitente configurado."""
    import os

    return (
        explicito
        or os.environ.get("CONCILIO_NOTIFY_TO")
        or os.environ.get("MAIL_DEFAULT_SENDER")
        or os.environ.get("MAIL_USERNAME")
        or ""
    ).strip()


def _enviar_correo(workspace: str, asunto: str, cuerpo: str, destino: str = "") -> int:
    """Envía y deja rastro. 0 enviado · 1 falló · 2 sin destino."""
    destino = _destino_correo(destino)
    if not destino:
        print(
            "[correo] sin destinatario: define CONCILIO_NOTIFY_TO o MAIL_USERNAME",
            file=sys.stderr,
        )
        _log_notificacion(workspace, "(sin destino)", "skipped")
        return 2
    ok = _cargar_mailer().send_email(destino, asunto, cuerpo)
    _log_notificacion(workspace, destino, "sent" if ok else "failed")
    if not ok:
        print("[correo] failed (¿MAIL_ENABLED/SMTP en .env?)", file=sys.stderr)
        return 1
    print(f"[OK] correo enviado → {destino}")
    return 0


def cmd_notificar(args) -> int:
    """Digest del custodio. Por defecto ENVÍA; --dry-run solo lo imprime.

    Modo con `CONCILIO_NOTIFICAR`: `siempre` (default), `importante` (solo si
    hay algo que decidir) o `nunca`. Sin `CONCILIO_NOTIFY_TO`, el custodio se
    escribe a sí mismo (el remitente configurado): avisar no debe depender de
    recordar una variable más.
    """
    import os

    modo = (os.environ.get("CONCILIO_NOTIFICAR") or "siempre").strip().lower()
    if modo == "nunca":
        print("[notificar] modo nunca: no se envía")
        return 0
    asunto, cuerpo = construir_digest(args.workspace)
    destino = _destino_correo(args.para)
    solo_importante = (
        bool(getattr(args, "si_importante", False)) or modo == "importante"
    )
    if solo_importante and not evaluar_importancia(args.workspace)["importante"]:
        print("[notificar] nada urgente: no se envía (modo importante)")
        _log_notificacion(
            args.workspace, destino or "(sin destino)", "skipped_no_importante"
        )
        return 0
    if args.dry_run:
        print(cuerpo)
        print("\n[dry-run] no se envió. Quita --dry-run para enviarlo.")
        _log_notificacion(args.workspace, destino or "(sin destino)", "dry_run")
        return 0
    return _enviar_correo(args.workspace, asunto, cuerpo, args.para)


def cmd_cerrar_vencidos(args) -> int:
    """Cierra como «no sabemos» los ciclos ejecutables que vencieron su plazo."""
    vencidos = cerrar_vencidos(args.workspace, dias=args.dias, dry_run=args.dry_run)
    if not vencidos:
        print("sin ciclos vencidos: el bucle está cerrado")
        return 0
    for v in vencidos:
        print(
            f"  • {v['cycle_id']} · {v['edad_dias']:.0f} días · "
            f"{len(v['oraculos'])} oráculos"
        )
    if args.dry_run:
        print(f"[simulación] {len(vencidos)} ciclo(s) se cerrarían como «no sabemos»")
    else:
        print(
            f"[OK] {len(vencidos)} ciclo(s) cerrados como «no sabemos» (queue); "
            "memoria destilada"
        )
    return 0


def cmd_reflexionar(args) -> int:
    """Documento de reflexión del Concilio sobre un tema (y correo opcional)."""
    try:
        res = reflexionar(
            root=args.root,
            workspace=args.workspace,
            tema=args.tema,
            contexto_archivos=args.contexto or (),
            max_oraculos=args.oraculos,
            sintetizar=not args.sin_sintesis,
        )
    except Exception as exc:  # noqa: BLE001 — una ronda fallida no rompe el CLI
        print(f"[concilio] reflexión: {exc}", file=sys.stderr)
        return 1
    print(f"documento : {res['documento']} ({res['caracteres']} caracteres)")
    print(f"manifiesto: {res['manifiesto']}")
    for firma in res["firmas"]:
        print(f"  • {firma['role']}: {firma['engine']}/{firma['model']}")
    if res["abstenciones"]:
        print(f"abstenciones: {len(res['abstenciones'])}")
    if args.enviar:
        texto = Path(res["documento"]).read_text(encoding="utf-8")
        asunto = f"Concilio — reflexión: {args.tema[:80]}"
        return _enviar_correo(args.workspace, asunto, texto)
    return 0


def cmd_ciclo(args) -> int:
    # Rotación :free viva antes de F1: API pública de OpenRouter con cache
    # en el workspace (TTL 6h). Best-effort — si no hay red, manda la lista
    # estática; nunca se aborta el ciclo por este refresh.
    import os

    from maxocontracts.oracles.engines import refresh_openrouter_free

    cache = (os.environ.get("OPENROUTER_FREE_CACHE") or "").strip() or str(
        Path(args.workspace) / "openrouter_free.json"
    )
    vivas = refresh_openrouter_free(env=dict(os.environ, OPENROUTER_FREE_CACHE=cache))
    print(f"rotación :free: {len(vivas)} modelos vivos (cache: {cache})")
    try:
        manifest = run_cycle(
            root=args.root,
            workspace=args.workspace,
            max_oracles=max(1, min(5, args.oracles)),
            dry_run=args.dry_run,
            canon_max_chars=args.canon_chars,
            engine_order=(
                tuple(a.strip() for a in args.orden.split(",")) if args.orden else None
            ),
        )
    except CycleLockError as exc:
        print(f"[concilio] lock: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:  # noqa: BLE001
        print(f"[concilio] error: {exc}", file=sys.stderr)
        return 1
    if manifest.get("pausado"):
        print(f"=== CICLO PAUSADO POR EL CUSTODIO ({manifest.get('estado')}) ===")
        print(
            f"cycle_id: {manifest['cycle_id']} · bitácora: {manifest['artefactos'].get('bitacora')}"
        )
        return 0
    print("=== CICLO COMPLETADO ===")
    print(f"cycle_id: {manifest['cycle_id']}")
    print(
        f"motores: {', '.join(m['engine'] + '/' + m['model'] for m in manifest['motores'])}"
    )
    print(f"oráculos: {len(manifest['oraculos'])} ({', '.join(manifest['oraculos'])})")
    print(f"consenso: {manifest['consensus']:.0%} · quórum OK: {manifest['quorum_ok']}")
    print(f"estado: {'EJECUTABLE' if manifest['ejecutable'] else 'EN COLA'}")
    print("artefactos:")
    for key, path in manifest["artefactos"].items():
        print(f"  {key}: {path}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Concilio de la Maxocracia")
    parser.add_argument(
        "--workspace", default="scratch/concilio", help="workspace de artefactos"
    )
    sub = parser.add_subparsers(dest="accion")

    p_ciclo = sub.add_parser("ciclo", help="ejecuta el ciclo F0-F2")
    p_ciclo.add_argument("--root", default=".")
    p_ciclo.add_argument("--oracles", type=int, default=5)
    p_ciclo.add_argument("--dry-run", action="store_true")
    p_ciclo.add_argument("--canon-chars", type=int, default=90_000)
    p_ciclo.add_argument(
        "--orden",
        default=None,
        help="cadena de motores: openrouter,nvidia,deepseek (default: CONCILIO_ENGINE_ORDER)",
    )

    sub.add_parser("status", help="estado del Concilio y últimos ciclos")
    sub.add_parser("pausar", help="pausa limpiamente")
    sub.add_parser("reanudar", help="reactiva")
    sub.add_parser("detener", help="detiene hasta reanudar explícito")
    p_msg = sub.add_parser("mensaje", help="encola una directiva del custodio")
    p_msg.add_argument("texto")

    p_rev = sub.add_parser("revisar", help="F4: revisión multi-modelo del resultado")
    p_rev.add_argument("--propuesta", required=True, help="propuesta aprobada en F2")
    p_rev.add_argument("--diff", default="", help="diff real (o ruta al archivo)")
    p_rev.add_argument(
        "--evidencia", default="", help="evidencia determinista (resumen)"
    )

    p_dec = sub.add_parser(
        "decidir", help="F5: ratify|revoke|queue + registro de aprendizaje"
    )
    p_dec.add_argument("--cycle", required=True, help="cycle_id")
    p_dec.add_argument("--candidato", required=True, help="título o id del candidato")
    p_dec.add_argument(
        "--decision", required=True, choices=["ratify", "revoke", "queue"]
    )
    p_dec.add_argument("--hipotesis", default="")
    p_dec.add_argument("--senal", dest="señal", default="")
    p_dec.add_argument("--outcome", default="")
    p_dec.add_argument("--evidencia", default="")
    p_dec.add_argument("--siguiente-hipotesis", dest="siguiente_hipotesis", default="")

    sub.add_parser("metricas", help="métricas de la memoria causal")

    p_int = sub.add_parser(
        "interpretar",
        help="ronda de interpretación del canon (escucha lecturas; no cambia nada)",
    )
    p_int.add_argument("--archivo", required=True, help="archivo del canon a leer")
    p_int.add_argument("--seccion", default="canon", help="nombre de la sección")
    p_int.add_argument(
        "--afirmacion",
        action="append",
        help="afirmación a valorar (repetible; hay dos por defecto)",
    )
    p_int.add_argument(
        "--max-chars", dest="max_chars", type=int, default=8000, help="tope de lectura"
    )
    p_int.add_argument(
        "--registrar", action="store_true", help="dejar memoria de la ronda"
    )

    p_not = sub.add_parser(
        "notificar",
        help="digest por correo (envía por defecto; --dry-run solo lo imprime)",
    )
    p_not.add_argument(
        "--dry-run", dest="dry_run", action="store_true", help="imprimir sin enviar"
    )
    p_not.add_argument(
        "--send", action="store_true", help="compatibilidad: enviar ya es el default"
    )
    p_not.add_argument(
        "--si-importante",
        dest="si_importante",
        action="store_true",
        help="enviar solo si hay algo que decidir (la regla del correo)",
    )
    p_not.add_argument(
        "--para", default="", help="destinatario (default: CONCILIO_NOTIFY_TO del .env)"
    )

    p_ref = sub.add_parser(
        "reflexionar",
        help="documento de reflexión del Concilio sobre un tema (no vota, no decide)",
    )
    p_ref.add_argument("--tema", required=True, help="tema de la reflexión")
    p_ref.add_argument(
        "--contexto",
        action="append",
        help="archivo del repo a incluir en el contexto (repetible)",
    )
    p_ref.add_argument("--oraculos", type=int, default=3)
    p_ref.add_argument(
        "--sin-sintesis", dest="sin_sintesis", action="store_true", help="sin síntesis"
    )
    p_ref.add_argument(
        "--enviar", action="store_true", help="enviar el documento por correo"
    )
    p_ref.add_argument("--root", default=".")

    p_cer = sub.add_parser(
        "cerrar-vencidos",
        help="cierra como «no sabemos» los ciclos ejecutables vencidos (idempotente)",
    )
    p_cer.add_argument(
        "--dias", type=int, default=7, help="plazo en días antes de cerrar (default 7)"
    )
    p_cer.add_argument("--dry-run", action="store_true", help="mostrar sin escribir")

    args = parser.parse_args(argv)
    if args.accion is None:
        # compatibilidad: sin subcomando = ciclo
        args.accion = "ciclo"
        args.root = "."
        args.oracles = 5
        args.dry_run = False
        args.canon_chars = 90_000
        args.orden = None

    if args.accion == "ciclo":
        return cmd_ciclo(args)
    if args.accion == "status":
        return cmd_status(args)
    if args.accion == "pausar":
        return cmd_state_op(args, "pausar")
    if args.accion == "reanudar":
        return cmd_state_op(args, "reanudar")
    if args.accion == "detener":
        return cmd_state_op(args, "detener")
    if args.accion == "mensaje":
        return cmd_mensaje(args)
    if args.accion == "revisar":
        return cmd_revisar(args)
    if args.accion == "decidir":
        return cmd_decidir(args)
    if args.accion == "metricas":
        return cmd_metricas(args)
    if args.accion == "interpretar":
        return cmd_interpretar(args)
    if args.accion == "notificar":
        return cmd_notificar(args)
    if args.accion == "cerrar-vencidos":
        return cmd_cerrar_vencidos(args)
    if args.accion == "reflexionar":
        return cmd_reflexionar(args)
    print(f"acción desconocida: {args.accion}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
