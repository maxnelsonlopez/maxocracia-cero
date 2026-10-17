# -*- coding: utf-8 -*-
"""Ronda de interpretación del canon — las lecturas se escuchan, el canon no se toca.

Petición del custodio (17-10-2026): que el Concilio también discuta los valores
y axiomas, comprobando la interpretación y el alineamiento. El proyecto tiene
una regla dura que esta ronda respeta al pie de la letra: *el canon no se
delega a una máquina*.

Por eso la ronda no decide nada. Pide a cada oráculo su lectura de una sección
sobre afirmaciones acotadas (sí / no, con confianza) más una nota de claridad,
y donde las lecturas se separan **registra el desacuerdo** para que lo resuelva
una persona. La divergencia no es un error: es información que el consenso
fácil esconde.

Decisiones de diseño:

- Se pregunta con respuestas cerradas, no con ensayos libres: así la
  divergencia se detecta de forma determinista y auditable, sin que un juez
  automático decida quién "leyó mejor".
- Cada lectura lleva su firma de motor y modelo (T13), como todo en el Concilio.
- El texto del canon se lee, jamás se escribe. La ronda solo deja memoria:
  `interpretaciones.jsonl` (todas las lecturas) y `desacuerdos.jsonl` (las
  minorías con su argumento).
"""

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from ..oracles import engines
from .cycle import _parse_json
from .memoria import registrar_desacuerdo

LECTURAS = "interpretaciones.jsonl"

ROLES = ("Economic", "Social", "Environmental", "Futurist", "Dissident")

INTERPRETE_SYSTEM = """\
Eres el oráculo sintético {role} del CONCILIO DE LA MAXOCRACIA, en una ronda de
INTERPRETACIÓN del canon. No estás proponiendo cambios ni votando: estás
diciendo cómo lees un texto y dónde te parece ambiguo.

Tu lectura queda registrada tal cual. No hay respuesta correcta ni incorrecta:
hay lecturas, y las que se separan las resuelve una persona.

SECCIÓN: {seccion}

TEXTO (léelo completo antes de responder):
{texto}

AFIRMACIONES A VALORAR:
{afirmaciones}

Reglas: 1) responde cada afirmación con lo que el texto PERMITE, no con lo que
te gustaría; 2) si el texto no alcanza para responder, di que no y explica la
ambigüedad; 3) la claridad es para un lector nuevo, no para un experto.

Responde ÚNICAMENTE JSON:
{{"respuestas": [{{"afirmacion": "...", "responde": true,
"confianza": 0.0, "porque": "..."}}],
"claridad": 1,
"ambiguedad": "la parte del texto que más se presta a dos lecturas y por qué"}}
"""


def _prompt(role: str, seccion: str, texto: str, afirmaciones: Sequence[str]):
    lista = "\n".join(f"- {a}" for a in afirmaciones)
    system = INTERPRETE_SYSTEM.format(
        role=role, seccion=seccion, texto=texto, afirmaciones=lista
    )
    user = (
        "INSTRUCCIÓN: da tu lectura. Si dos lecturas son posibles, dilo en "
        "'ambiguedad' en vez de elegir en silencio."
    )
    return system, user


def _llamar(motor, system: str, user: str) -> Tuple[str, Any, bool]:
    """Motor designado con relevo en la cadena (misma casa que F1/F2/F4)."""
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        texto = engines.call_engine(
            motor,
            messages,
            want_json=True,
            max_tokens=1600,
            timeout=120,
            max_retries=1,
            backoff_seconds=3.0,
        )
        return texto, motor, False
    except engines.EngineError:
        orden = tuple(
            m.name for m in engines.available_engines() if m.name != motor.name
        )
        texto, cfg = engines.chain_call(
            system,
            user,
            order=orden or None,
            want_json=True,
            max_tokens=1600,
            timeout=120,
            max_retries=1,
        )
        return texto, cfg, True


def _normalizar(role: str, texto: str) -> Tuple[List[Dict[str, Any]], Any, str]:
    """Respuestas del oráculo en forma comparable (True/False, nunca texto)."""
    crudo = (texto or {}).get("respuestas") or []
    respuestas = []
    for item in crudo:
        if not isinstance(item, dict):
            continue
        afirmacion = str(item.get("afirmacion", "")).strip()
        if not afirmacion:
            continue
        responde = item.get("responde")
        if isinstance(responde, str):
            responde = responde.strip().lower() in ("true", "si", "sí", "yes", "1")
        respuestas.append(
            {
                "afirmacion": afirmacion,
                "responde": bool(responde),
                "confianza": _confianza(item.get("confianza")),
                "porque": str(item.get("porque", ""))[:400],
            }
        )
    claridad = texto.get("claridad")
    try:
        claridad = max(1, min(10, int(claridad)))
    except (TypeError, ValueError):
        claridad = None
    return respuestas, claridad, str(texto.get("ambiguedad", ""))[:600]


def _confianza(valor) -> float:
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return 0.5
    return max(0.0, min(1.0, numero))


def interpretar(
    seccion: str,
    texto: str,
    afirmaciones: Sequence[str],
    env: Optional[Dict[str, str]] = None,
    order: Optional[Tuple[str, ...]] = None,
    roles: Iterable[str] = ROLES,
) -> Dict[str, Any]:
    """Pide a cada oráculo su lectura y detecta dónde se separan.

    No escribe en el canon ni resuelve nada: devuelve las lecturas y las
    divergencias para que el custodio decida qué hacer con ellas.
    """
    motores = engines.available_engines(env=env, order=order)
    if not motores:
        raise engines.EngineError("Ningún motor configurado para interpretar")

    lecturas: List[Dict[str, Any]] = []
    for i, role in enumerate(roles):
        motor = motores[i % len(motores)]
        system, user = _prompt(role, seccion, texto, afirmaciones)
        try:
            raw, cfg, fallback = _llamar(motor, system, user)
            parsed = _parse_json(raw)
            respuestas, claridad, ambiguedad = _normalizar(role, parsed)
        except (ValueError, engines.EngineError):
            lecturas.append(
                {
                    "role": role,
                    "engine": motor.name,
                    "model": motor.model,
                    "fallo": True,
                    "respuestas": [],
                    "claridad": None,
                    "ambiguedad": "el oráculo no pudo ser consultado",
                }
            )
            continue
        lecturas.append(
            {
                "role": role,
                "engine": cfg.name,
                "model": cfg.model,
                "fallback": fallback,
                "respuestas": respuestas,
                "claridad": claridad,
                "ambiguedad": ambiguedad,
            }
        )

    return {
        "seccion": seccion,
        "afirmaciones": list(afirmaciones),
        "lecturas": lecturas,
        "divergencias": detectar_divergencias(lecturas),
    }


def detectar_divergencias(lecturas: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Dónde las lecturas se separan, sin juzgar cuál es la buena.

    Dos señales, ambas deterministas:

    1. **lectura opuesta**: unos dicen que el texto permite algo y otros que no.
    2. **claridad desigual**: la diferencia entre quien lo encuentra claro y
       quien lo encuentra opaco es de 3 puntos o más (en escala 2-10).
    """
    validas = [lectura for lectura in lecturas if not lectura.get("fallo")]
    divergencias: List[Dict[str, Any]] = []

    afirmaciones = []
    for lectura in validas:
        for r in lectura["respuestas"]:
            if r["afirmacion"] not in afirmaciones:
                afirmaciones.append(r["afirmacion"])

    for afirmacion in afirmaciones:
        defensores_si, defensores_no = [], []
        for lectura in validas:
            for r in lectura["respuestas"]:
                if r["afirmacion"] != afirmacion:
                    continue
                (defensores_si if r["responde"] else defensores_no).append(lectura)
        if not defensores_si or not defensores_no:
            continue
        mayoria, minoria = (
            (defensores_si, defensores_no)
            if len(defensores_si) >= len(defensores_no)
            else (defensores_no, defensores_si)
        )
        voz = minoria[0]
        divergencias.append(
            {
                "tipo": "lectura_opuesta",
                "afirmacion": afirmacion,
                "mayoria": [lectura["role"] for lectura in mayoria],
                "minoria": [lectura["role"] for lectura in minoria],
                "argumento_minoria": voz.get("ambiguedad", ""),
                "defendido_por": voz["role"],
                "leida_por": f"{voz['engine']}/{voz['model']}",
            }
        )

    claridades = [
        lectura["claridad"]
        for lectura in validas
        if lectura.get("claridad") is not None
    ]
    if claridades and (max(claridades) - min(claridades)) >= 3:
        claras = [
            lectura for lectura in validas if lectura.get("claridad") == max(claridades)
        ]
        opacas = [
            lectura for lectura in validas if lectura.get("claridad") == min(claridades)
        ]
        divergencias.append(
            {
                "tipo": "claridad_desigual",
                "maxima": max(claridades),
                "minima": min(claridades),
                "lo_leen_claro": [lectura["role"] for lectura in claras],
                "lo_leen_opaco": [lectura["role"] for lectura in opacas],
                "argumento_minoria": opacas[0].get("ambiguedad", ""),
                "defendido_por": opacas[0]["role"],
                "leida_por": f"{opacas[0]['engine']}/{opacas[0]['model']}",
            }
        )

    return divergencias


def registrar_ronda(workspace: str, resultado: Dict[str, Any]) -> Dict[str, int]:
    """Deja memoria de la ronda: todas las lecturas y las minorías con su voz.

    Devuelve cuántas lecturas y cuántos desacuerdos se escribieron. No toca el
    canon: solo los dos archivos de memoria del Concilio.
    """
    import json
    import time
    from pathlib import Path

    destino = Path(workspace)
    destino.mkdir(parents=True, exist_ok=True)
    registro = dict(resultado)
    registro.setdefault("ts", time.time())
    with open(destino / LECTURAS, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(registro, ensure_ascii=False) + "\n")

    desacuerdos = 0
    for divergencia in resultado.get("divergencias", []):
        seccion = resultado.get("seccion", "?")
        if divergencia.get("tipo") == "lectura_opuesta":
            pregunta = f"[interpretación de {seccion}] " + divergencia.get(
                "afirmacion", "?"
            )
            alternativa = (
                "La lectura de "
                + ", ".join(divergencia.get("minoria", []))
                + " frente a la mayoría ("
                + ", ".join(divergencia.get("mayoria", []))
                + ")"
            )
        else:
            pregunta = f"[interpretación de {seccion}] ¿qué tan claro es el texto?"
            alternativa = (
                "La lectura opaca de "
                + ", ".join(divergencia.get("lo_leen_opaco", []))
                + " frente a la clara de "
                + ", ".join(divergencia.get("lo_leen_claro", []))
            )
        registrar_desacuerdo(
            workspace,
            {
                "question": pregunta,
                "discarded_alternative": alternativa,
                "defended_by": divergencia.get("defendido_por", "?"),
                "reason": divergencia.get("argumento_minoria", "")
                or "sin argumento registrado",
            },
        )
        desacuerdos += 1

    return {"lecturas": len(resultado.get("lecturas", [])), "desacuerdos": desacuerdos}
