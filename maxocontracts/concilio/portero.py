# -*- coding: utf-8 -*-
"""Portero del Concilio — clasifica antes de que el custodio decida.

Plan: `docs/architecture/concilio_que_lee_el_mundo.md` §3 y §5 (paso 4).
La memoria causal ya sabe qué se ratificó, qué se revocó y qué quedó abierto;
el portero usa esa memoria para que una idea no vuelva a ocupar un puesto de
decisión. No decide ni borra: clasifica y deja ruta, motivo y referencia.

Cuatro rutas (las del plan):

- ``investigar``: falta comprensión o evidencia; el Concilio puede deliberar.
- ``cambiar``: trae ruta, prueba o commit; se puede ejecutar.
- ``instrucciones``: toca las reglas del propio Concilio; decide el custodio
  (mandato de autonomía, regla 2.6). Se conserva, marcada.
- ``nada``: ya ratificada o revocada; no vuelve sin evidencia nueva.

Determinista y sin red: compara **forma** (``propuestas.son_iguales``) contra
``candidate_id`` e ``hypothesis``. La comprensión semántica —modelos— es un
paso posterior; esto es el primer filtro, barato y auditable.
"""

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .propuestas import normalizar, son_iguales

RUTAS = ("investigar", "cambiar", "instrucciones", "nada")

# Un título que coincide con una ficha ratificada/revocada es la misma idea.
UMBRAL_DUPLICADO = 0.85

# Verbos de cambio sobre las reglas del sistema: la frontera del mandato.
_RE_CAMBIO = re.compile(
    r"\b(cambiar|modificar|reformar|reescribir|subir|bajar|ajustar|quitar|poner|fijar)\b"
)
_RE_OBJETO_LEY = re.compile(
    r"\b(canon|axiomas?|ava|umbral(?:es)?|quorum|pesos?|reglas?|"
    r"instruccion(?:es)?|constitucion|gobernanza)\b"
)

# Evidencia concreta: ruta de archivo, commit o prueba. Sin esto no se ejecuta.
_RE_EVIDENCIA = re.compile(
    r"([\w.-]+/)+[\w.-]+\.(py|md|tsx?|jsx?|json|ya?ml)|\b[0-9a-f]{7,40}\b|\bpytest\b"
)

# Verbos de investigación: piden comprender antes de tocar.
_RE_INVESTIGAR = re.compile(
    r"\b(investigar|explorar|medir|entender|analizar|comparar|estudiar|evaluar|"
    r"diagnosticar|mapear|revisar)\b"
)


def _plano(texto: str) -> str:
    """Minúsculas sin acentos, para que los patrones no dependan de la tilde."""
    t = unicodedata.normalize("NFKD", str(texto or ""))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.lower()


def _decision(
    ruta: str,
    motivo: str,
    confianza: float,
    referencia: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "ruta": ruta,
        "motivo": motivo,
        "confianza": round(float(confianza), 2),
        "referencia": referencia,
    }


def _titulo_del_registro(registro: Dict[str, Any]) -> str:
    """El título de una ficha; los cierres automáticos no son propuestas."""
    candidato = str(registro.get("candidate_id", "") or "").strip()
    if candidato.lower().startswith("cierre autom"):
        return ""
    return candidato


def _coincide(titulo: str, registro: Dict[str, Any]) -> bool:
    """¿La propuesta es la misma idea que la ficha de memoria?

    Contra ``candidate_id`` (un título) se permite la comparación de forma;
    contra ``hypothesis`` (una frase larga) solo la igualdad normalizada, porque
    la contención de tokens daría falsos positivos con frases genéricas.
    """
    referencia = _titulo_del_registro(registro)
    if referencia and son_iguales(titulo, referencia, UMBRAL_DUPLICADO):
        return True
    hipotesis = str(registro.get("hypothesis", "") or "")
    if not hipotesis:
        return False
    a, b = normalizar(titulo), normalizar(hipotesis)
    if a and a == b:
        return True
    return bool(a and b) and SequenceMatcher(None, a, b).ratio() >= 0.95


def _toca_instrucciones(plano: str) -> bool:
    """¿La propuesta cambia las reglas con las que el Concilio decide?"""
    return bool(_RE_CAMBIO.search(plano) and _RE_OBJETO_LEY.search(plano))


def clasificar(
    titulo: str, memoria: Optional[Iterable[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """Clasifica una propuesta contra la memoria causal (más reciente primero)."""
    titulo = str(titulo or "").strip()
    plano = _plano(titulo)
    if not plano:
        return _decision("nada", "título vacío: no hay nada que clasificar", 0.0)

    fichas = list(memoria or [])

    for registro in reversed(fichas):
        decision = str(registro.get("decision", ""))
        if decision == "revoke" and _coincide(titulo, registro):
            return _decision(
                "nada",
                f"revocada en {registro.get('cycle_id', '?')}: "
                "no reintentar sin evidencia nueva",
                0.97,
                registro.get("cycle_id"),
            )
        if decision == "ratify" and _coincide(titulo, registro):
            return _decision(
                "nada",
                f"ya ratificada en {registro.get('cycle_id', '?')}: "
                "construirla, no re-proponerla",
                0.95,
                registro.get("cycle_id"),
            )

    if _toca_instrucciones(plano):
        return _decision(
            "instrucciones",
            "toca las reglas del Concilio: decide el custodio (mandato, regla 2.6)",
            0.8,
        )

    for registro in reversed(fichas):
        if str(registro.get("decision", "")) == "queue" and _coincide(titulo, registro):
            return _decision(
                "investigar",
                f"abierta en {registro.get('cycle_id', '?')}: "
                "conservar como pregunta, no re-decidir",
                0.8,
                registro.get("cycle_id"),
            )

    if _RE_EVIDENCIA.search(plano):
        return _decision(
            "cambiar", "trae ruta, prueba o commit: se puede ejecutar", 0.7
        )

    if _RE_INVESTIGAR.search(plano):
        return _decision("investigar", "pide comprender antes de ejecutar", 0.7)

    return _decision(
        "investigar",
        "sin evidencia de duplicado: ante la duda, investigar",
        0.55,
    )


def filtrar(
    candidatos: Iterable[Dict[str, Any]],
    memoria: Optional[Iterable[Dict[str, Any]]] = None,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Separa conservadas y descartadas; no muta la lista de entrada.

    Las conservadas llevan su clasificación en ``item["portero"]`` (también las
    de ruta ``instrucciones``, que se conservan porque la decisión es humana).
    Las descartadas se devuelven aparte para que el acta las nombre (T15: el
    disenso se archiva, no se borra).
    """
    conservadas: List[Dict[str, Any]] = []
    descartadas: List[Dict[str, Any]] = []
    fichas = list(memoria or [])
    for candidato in candidatos or []:
        decision = clasificar(str(candidato.get("title", "")), fichas)
        item = dict(candidato)
        item["portero"] = decision
        if decision["ruta"] == "nada":
            descartadas.append(item)
        else:
            conservadas.append(item)
    return conservadas, descartadas
