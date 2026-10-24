# -*- coding: utf-8 -*-
"""Ronda de reflexión — el Concilio escribe documentos, no propuestas (24-10-2026).

Pedido del custodio: hay temas que no caben en la agenda de un ciclo —la ética
post-celular ante la evidencia mitocondrial, el cerebro digitalizado de una
mosca— y el entregable no es una tarea: es un **documento de reflexión**.
Aquí el Concilio no vota, no decide y no toca el canon: piensa por escrito,
cada oráculo desde su rol, y deja la síntesis con el disenso intacto.

Contrato de la ronda:
- Cada oráculo escribe un documento con cinco secciones fijas.
- La firma T13 (engine/model real) acompaña a cada sección.
- Si un motor cae, se registra la abstención; la ronda sigue con los demás.
- El documento y su manifiesto viven en `workspace/reflexiones/`.
"""

import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..oracles import engines
from . import canon as canon_mod, cycle as cycle_mod

SECCIONES = (
    "## 1. Qué afirma el canon sobre esto",
    "## 2. Dónde la evidencia lo tensiona (o lo confirma)",
    "## 3. Qué habría que actualizar, y a qué costo",
    "## 4. Lo que no sabemos (preguntas abiertas)",
    "## 5. Axiomas e invariantes en juego",
)

SISTEMA = """Eres el oráculo {role} del Concilio de Oráculos Sintéticos de la Maxocracia.
No votas ni propones tareas: escribes un DOCUMENTO DE REFLEXIÓN para el custodio humano.

Reglas de honestidad (canon T13):
1. Cita solo lo que aparezca en el CONTEXTO. Si algo no está, escribe «no está en el corpus» — nunca inventes citas, fechas ni autores.
2. Distingue con claridad hecho, hipótesis y opinión.
3. Puedes discrepar del canon, pero di exactamente qué afirmación discrepa y por qué. El disenso es calidad (T15), no ruido.
4. Escribe en español, en prosa clara, sin jerga innecesaria. Entre 900 y 1400 palabras.
5. No cierres con una conclusión triunfal: cierra con lo que queda abierto.
"""

PLANTILLA = """TEMA DE REFLEXIÓN
{tema}

CONTEXTO (canon disponible; es tu única fuente citable)
{contexto}

Escribe el documento con EXACTAMENTE estas cinco secciones, en este orden:
{secciones}

Sé concreto: si algo del canon necesita actualizarse, di qué archivo o qué
afirmación y qué se rompería si no se hace.
"""

SINTESIS_SISTEMA = """Eres el Dissident del Concilio, encargado de la síntesis de una ronda de
reflexión. No borres el desacuerdo: hazlo visible. Si dos oráculos dicen cosas
incompatibles, dilo y explica en qué se apoyaría cada uno para tener razón.
No inventes citas. Español claro, 500-800 palabras, sin conclusión triunfal.
"""

SINTESIS_PLANTILLA = """TEMA: {tema}

DOCUMENTOS DE LA RONDA
{documentos}

Escribe la síntesis con estas secciones:
## Acuerdos (lo que varios sostienen)
## Desacuerdos (quién sostiene qué y por qué)
## Lo que el canon tendría que revisar, si algo
## Preguntas que el custodio debería responder antes de decidir
"""


def _slug(texto: str, max_chars: int = 48) -> str:
    """Nombre de archivo legible: sin acentos ni signos raros."""
    import re
    import unicodedata

    base = unicodedata.normalize("NFKD", texto or "")
    base = "".join(c for c in base if not unicodedata.combining(c))
    base = re.sub(r"[^a-zA-Z0-9]+", "-", base).strip("-").lower()
    return base[:max_chars].strip("-") or "reflexion"


def _contexto(root: str, extras: Sequence[str] = (), max_chars: int = 30_000) -> str:
    """Canon compacto (axiomas + agenda) más los archivos que pida el tema."""
    piezas: List[str] = []
    try:
        paquete = canon_mod.paquete_para_oraculo(root, max_chars=8_000)
        texto = str(paquete.get("texto") or "")
        if texto:
            piezas.append(texto)
    except Exception:  # noqa: BLE001 — el canon es best-effort, nunca bloquea
        pass
    for ruta in extras:
        path = Path(root) / ruta
        try:
            contenido = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        # 20k: el capítulo de la ética post-celular mide 10.6k y con un tope de
        # 10k la primera ronda leyó el final cortado (y lo dijo, T13: «el texto
        # se corta en 'Este modelo es'»). Un archivo pedido se lee entero si
        # cabe; si no, se marca el recorte en vez de amputarlo en silencio.
        if len(contenido) > 20_000:
            contenido = contenido[:20_000] + "\n… [archivo recortado a 20k]"
        piezas.append(f"### ARCHIVO: {ruta}\n{contenido}")
    return "\n\n".join(piezas)[:max_chars]


def _repartir(
    motores: List[engines.EngineConfig], roles: Sequence[str]
) -> List[Tuple[str, Any]]:
    """Motor por rol, con el Dissident (o el último) en un motor distinto."""
    if not motores:
        return []
    asignados: List[Tuple[str, Any]] = []
    for i, role in enumerate(roles):
        asignados.append((role, motores[i % len(motores)]))
    if len(motores) > 1 and len(roles) > 1:
        primero = asignados[0][1].name
        distinto = next(m for m in motores if m.name != primero)
        asignados[-1] = (asignados[-1][0], distinto)
    return asignados


def reflexionar(
    root: str = ".",
    workspace: str = "scratch/concilio",
    tema: str = "",
    contexto_archivos: Sequence[str] = (),
    max_oraculos: int = 3,
    sintetizar: bool = True,
    env: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Escribe la ronda de reflexión y devuelve `{documento, manifiesto, ...}`."""
    from .cycle import ORACLE_ROLES

    tema = (tema or "").strip()
    if not tema:
        raise ValueError("La ronda de reflexión necesita un tema")
    motores = engines.available_engines(env=env)
    if not motores:
        raise RuntimeError("Ningún motor configurado (faltan claves de API)")

    roles = list(ORACLE_ROLES[: max(1, min(5, max_oraculos))])
    asignados = _repartir(motores, roles)
    contexto = _contexto(root, contexto_archivos)
    reflexion_id = f"reflexion-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    firmas: List[Dict[str, Any]] = []
    secciones: List[str] = []
    abstenciones: List[Dict[str, Any]] = []

    for role, motor in asignados:
        system = SISTEMA.format(role=role)
        user = PLANTILLA.format(
            tema=tema,
            contexto=contexto,
            secciones="\n".join(SECCIONES),
        )
        try:
            texto, usado, fallback = cycle_mod._call(
                motor, system, user, want_json=False, max_tokens=5000
            )
        except Exception as exc:  # noqa: BLE001 — una caída no mata la ronda
            abstenciones.append(
                {
                    "role": role,
                    "engine": motor.name,
                    "model": motor.model,
                    "motivo": type(exc).__name__,
                    "detalle": str(exc)[:300],
                }
            )
            continue
        firmas.append(
            {
                "role": role,
                "engine": usado.name,
                "model": usado.model,
                "fallback": bool(fallback),
            }
        )
        secciones.append(
            f"## Lectura {role} — {usado.name}/{usado.model}\n\n{texto.strip()}\n"
        )

    if not secciones:
        raise RuntimeError("La ronda quedó vacía: todos los motores fallaron")

    sintesis = ""
    sintesis_firma: Dict[str, Any] = {}
    if sintetizar:
        base = next(
            (m for m in motores if m.name != firmas[0]["engine"]),
            motores[0],
        )
        try:
            sintesis, usado, fallback = cycle_mod._call(
                base,
                SINTESIS_SISTEMA,
                SINTESIS_PLANTILLA.format(
                    tema=tema, documentos="\n\n".join(secciones)[:24_000]
                ),
                want_json=False,
                max_tokens=4000,
            )
            sintesis_firma = {
                "engine": usado.name,
                "model": usado.model,
                "fallback": bool(fallback),
            }
        except Exception as exc:  # noqa: BLE001 — sin síntesis, los documentos valen
            abstenciones.append(
                {
                    "role": "Síntesis",
                    "engine": base.name,
                    "model": base.model,
                    "motivo": type(exc).__name__,
                    "detalle": str(exc)[:300],
                }
            )

    cabecera = [
        f"# Reflexión del Concilio — {tema}",
        "",
        f"- Fecha: {time.strftime('%Y-%m-%d %H:%M')}",
        f"- ronda: `{reflexion_id}`",
        "- firma T13 por sección (engine/model real que la escribió)",
        "- naturaleza: documento de reflexión; no ratifica, no cambia el canon",
        "",
    ]
    if abstenciones:
        cabecera.append(f"- Abstenciones de la ronda: {len(abstenciones)}")
        for a in abstenciones:
            cabecera.append(f"  - {a['role']} ({a['engine']}): {a['motivo']}")
        cabecera.append("")
    cuerpo = "\n".join(cabecera) + "\n" + "\n".join(secciones)
    if sintesis:
        firma_s = sintesis_firma
        cuerpo += (
            f"\n## Síntesis — {firma_s.get('engine')}/{firma_s.get('model')}\n\n"
            f"{sintesis.strip()}\n"
        )

    carpeta = Path(workspace) / "reflexiones"
    carpeta.mkdir(parents=True, exist_ok=True)
    documento = carpeta / f"{_slug(tema)}-{reflexion_id}.md"
    documento.write_text(cuerpo, encoding="utf-8")
    manifiesto = carpeta / f"{_slug(tema)}-{reflexion_id}.json"
    manifiesto.write_text(
        json.dumps(
            {
                "id": reflexion_id,
                "tema": tema,
                "fecha": time.strftime("%Y-%m-%d %H:%M"),
                "contexto_archivos": list(contexto_archivos),
                "documento": str(documento),
                "caracteres": len(cuerpo),
                "firmas": firmas,
                "sintesis": sintesis_firma,
                "abstenciones": abstenciones,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return {
        "id": reflexion_id,
        "documento": str(documento),
        "manifiesto": str(manifiesto),
        "caracteres": len(cuerpo),
        "firmas": firmas,
        "abstenciones": abstenciones,
        "sintesis": bool(sintesis),
    }
