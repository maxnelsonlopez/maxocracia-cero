# -*- coding: utf-8 -*-
"""Dedupe de propuestas — una idea, un puesto en la agenda (23-10-2026).

El 20-10-2026 la agenda eligió dos veces "Expander la Plaza Hablable (InfoTip)":
los títulos diferían en una palabra y el dedupe por título exacto no los vio.
El 23-10 pasó lo mismo con "Cierre no opcional de ciclos ejecutables" vs
"Cierre no opcional del ciclo": **dos de tres puestos** ocupados por la misma
idea. El costo no es cosmético: F5 decide sobre tres candidatos, y dos iguales
son un candidato.

Esto compara **forma**, no significado: normaliza (acentos, paréntesis de
agenda, artículos, plurales) y une dos títulos si uno contiene los tokens del
otro o si se parecen ≥ `umbral`. La comprensión semántica es el portero
(paso 4 del plan `concilio_que_lee_el_mundo.md`), no esta función.
"""

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any, Dict, List

# Palabras que no distinguen una propuesta de otra. "no" se conserva a
# propósito: "cierre no opcional" y "cierre opcional" son cosas distintas.
STOPWORDS = frozenset(
    {
        "el",
        "la",
        "los",
        "las",
        "un",
        "una",
        "unos",
        "unas",
        "de",
        "del",
        "al",
        "a",
        "y",
        "o",
        "u",
        "que",
        "para",
        "por",
        "con",
        "en",
        "se",
        "su",
        "sus",
        "lo",
        "le",
        "les",
        "como",
        "mas",
        "sin",
        "es",
        "son",
        "ser",
        "hacia",
        "desde",
        "sobre",
    }
)


def _raiz(token: str) -> str:
    """Raíz tosca de 7 letras: ejecutables/ejecutable→ejecutab, ciclos→ciclo.

    No es un stemmer: es lo mínimo para que el plural y el singular de la misma
    palabra cuenten como la misma. La ambigüedad del español (-es de vocal o de
    consonante) se resuelve truncando, no adivinando la terminación.
    """
    return token[:7].rstrip("s")


def normalizar(titulo: str) -> str:
    """Forma canónica de un título: sin acentos, códigos, artículos ni plurales."""
    texto = unicodedata.normalize("NFKD", str(titulo or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.lower()
    # Los códigos de agenda ("(agenda 2b)", "(mandato custodio 8a)") son
    # procedencia, no identidad de la idea.
    texto = re.sub(r"\([^)]*\)", " ", texto)
    texto = re.sub(r"[^a-z0-9ñü]+", " ", texto)
    tokens = []
    for token in texto.split():
        if token in STOPWORDS or len(token) < 2:
            continue
        tokens.append(_raiz(token))
    return " ".join(tokens)


def son_iguales(a: str, b: str, umbral: float = 0.85) -> bool:
    """¿Dos títulos son la misma propuesta? (forma, no significado)."""
    ca, cb = normalizar(a), normalizar(b)
    if not ca or not cb:
        return ca == cb
    if ca == cb:
        return True
    ta, tb = set(ca.split()), set(cb.split())
    # Contención: "cierre no opcional ciclo" dentro de "… ciclo ejecutable".
    if len(ta) >= 3 and len(tb) >= 3 and (ta <= tb or tb <= ta):
        return True
    return SequenceMatcher(None, ca, cb).ratio() >= umbral


def deduplicar(
    ranking: List[Dict[str, Any]], umbral: float = 0.85
) -> List[Dict[str, Any]]:
    """Conserva el primero de cada idea; el ranking ya viene ordenado.

    No borra propuestas: las que pierden el puesto por ser la misma idea siguen
    completas en `agenda_votada.md` (T15: el disenso se archiva, no se borra).
    """
    unicas: List[Dict[str, Any]] = []
    for item in ranking:
        titulo = str(item.get("title", ""))
        if any(son_iguales(titulo, prev.get("title", ""), umbral) for prev in unicas):
            continue
        unicas.append(item)
    return unicas
