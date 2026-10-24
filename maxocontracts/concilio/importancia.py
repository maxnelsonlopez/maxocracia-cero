# -*- coding: utf-8 -*-
"""¿Esto merece interrumpir al custodio? — la regla del correo (23-10-2026).

El Concilio puede trabajar solo; una persona no debe recibir un correo cada vez
que un oráculo opina. Pero hay cosas que **ninguna máquina puede decidir**: una
propuesta que toca la ley del sistema, un veto axiomático, un quórum que se cae
tres ciclos seguidos, un ciclo que espera decisión. Esta función las nombra con
reglas deterministas y auditables: devuelve **motivos**, no una puntuación.

Ventana de decisión (coherente con `memoria.cerrar_vencidos`): se avisa a los
`LIMITE_DIAS_DECISION` días y el cierre automático actúa a los
`CIERRE_DIAS_DEFAULT` (7). Entre ambos, el custodio tiene la última palabra; si
no la toma, el sistema no miente: registra «no sabemos».
"""

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .memoria import CIERRE_DIAS_DEFAULT, ciclos_vencidos

LIMITE_DIAS_DECISION = 3
VENTANA_CICLOS = 3
FALLOS_QUORUM = 2
DIAS_SIN_CORRER = 7

# Una propuesta que toca la ley del sistema no se ejecuta por votación de
# máquinas (límite doctrinal, `concilio_que_lee_el_mundo.md` §4).
PALABRAS_DE_LEY = (
    "axioma",
    "invariante",
    "constituc",
    "estatuto",
    "ava",
    "cambiar el canon",
    "modificar el canon",
    "cambiar el concilio",
    "instrucciones del concilio",
)


def _ciclos(workspace: str) -> List[Dict[str, Any]]:
    """Ciclos del workspace con su manifiesto, del más viejo al más nuevo."""
    cycles_dir = Path(workspace) / "cycles"
    if not cycles_dir.exists():
        return []
    salida: List[Dict[str, Any]] = []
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
        try:
            fecha = ciclo.stat().st_mtime
        except OSError:
            fecha = None
        salida.append({"dir": ciclo, "data": data, "fecha": fecha})
    return salida


def _elegidas(ciclo_dir: Path) -> List[str]:
    """Los títulos elegidos de un ciclo, si la agenda los tiene."""
    agenda = ciclo_dir / "agenda_votada.md"
    try:
        texto = agenda.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    inicio = texto.find("## Elegidas")
    if inicio == -1:
        return []
    seccion = texto[inicio:]
    return re.findall(r"^\d+\.\s+(.+?)\s+—\s", seccion, re.M)


def evaluar(
    workspace: str,
    ahora: Optional[float] = None,
    dias_espera: int = LIMITE_DIAS_DECISION,
) -> Dict[str, Any]:
    """Devuelve `{importante, motivos, ...}` — la regla del correo, sin IA."""
    ahora = time.time() if ahora is None else float(ahora)
    motivos: List[str] = []
    ciclos = _ciclos(workspace)
    ultimo = ciclos[-1] if ciclos else None

    # 1. Ciclos que esperan una decisión que solo el custodio puede tomar.
    vencidos = ciclos_vencidos(workspace, dias=dias_espera, ahora=ahora)
    if vencidos:
        ids = ", ".join(v["cycle_id"] for v in vencidos[:3])
        extra = "" if len(vencidos) <= 3 else f" y {len(vencidos) - 3} más"
        motivos.append(
            f"{len(vencidos)} ciclo(s) esperan tu decisión hace más de "
            f"{dias_espera} días ({ids}{extra})"
        )

    # 2. El Concilio se quedó sin quórum: los motores no están dando.
    recientes = ciclos[-VENTANA_CICLOS:]
    fallos = [c for c in recientes if c["data"].get("quorum_ok") is False]
    if len(fallos) >= FALLOS_QUORUM:
        motivos.append(
            f"{len(fallos)} de los últimos {len(recientes)} ciclos no alcanzaron "
            "quórum: revisa los motores antes de que el Concilio se apague solo"
        )

    # 3. Veto axiomático: una lectura del canon dijo que algo no se puede hacer.
    if ultimo is not None:
        agenda = ultimo["dir"] / "agenda_votada.md"
        try:
            texto = agenda.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            texto = ""
        if "RECHAZO AXIOMÁTICO" in texto:
            motivos.append(
                "el último ciclo tiene un rechazo axiomático (AVA): una propuesta "
                "chocó con el canon y la máquina no debe decidir sola"
            )
        # 4. Propuesta que toca la ley del sistema.
        de_ley = [
            t
            for t in _elegidas(ultimo["dir"])
            if any(p in t.lower() for p in PALABRAS_DE_LEY)
        ]
        if de_ley:
            motivos.append(
                "una propuesta elegida toca la ley del sistema y pide tu criterio: "
                f"«{de_ley[0][:90]}»"
            )

    # 5. Silencio: que el Concilio no corra también es noticia.
    if ultimo is not None and ultimo["fecha"]:
        dias = (ahora - ultimo["fecha"]) / 86_400
        if dias > DIAS_SIN_CORRER:
            motivos.append(
                f"el Concilio lleva {dias:.0f} días sin correr: el silencio no "
                "es salud, es una interrupción"
            )

    return {
        "importante": bool(motivos),
        "motivos": motivos,
        "vencidos": vencidos,
        "ultimo_ciclo": ultimo["data"].get("cycle_id") if ultimo else None,
        "dias_espera_aviso": dias_espera,
        "dias_cierre_automatico": CIERRE_DIAS_DEFAULT,
    }
