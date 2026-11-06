# -*- coding: utf-8 -*-
"""Guardián del handoff: techo, anclas y bitácora coherente.

El handoff es **estado**, no historia. Si crece, se destila a
`docs/historial/jornadas/`; no se sube el techo (regla de la casa). Este test
hace visible el crecimiento antes de que vuelva a apretar, y comprueba que cada
jornada citada en la bitácora existe de verdad.

Referencia: `docs/SESION_NEXT_PROMPT.md`, `docs/historial/jornadas/`.
"""

from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HANDOFF = RAIZ / "docs" / "SESION_NEXT_PROMPT.md"
JORNADAS = HANDOFF.parent / "historial" / "jornadas"

# Techos con holgura: hoy son 119 líneas y ~7.6 KB. Si se tocan, se destila.
TECHO_LINEAS = 140
TECHO_CARACTERES = 9_000

# Los frentes vivos que el handoff debe nombrar para que nadie los pierda.
ANCLAS = ("sdv-e", "escuela", "concilio", "continuidad", "contratos")

ENLACE_JORNADA = re.compile(r"\]\((historial/jornadas/\d{4}-\d{2}-\d{2}\.md)\)")


def _texto() -> str:
    return HANDOFF.read_text(encoding="utf-8")


def test_el_handoff_no_crece_sin_destilar():
    """Un handoff que engorda es un handoff que nadie lee entero."""
    texto = _texto()
    assert len(texto.splitlines()) <= TECHO_LINEAS, (
        f"el handoff tiene {len(texto.splitlines())} líneas: destila a jornadas "
        f"antes de subir el techo de {TECHO_LINEAS}"
    )
    assert len(texto) <= TECHO_CARACTERES, (
        f"el handoff tiene {len(texto)} caracteres: destila a jornadas "
        f"antes de subir el techo de {TECHO_CARACTERES}"
    )


def test_el_handoff_nombra_los_frentes_vivos():
    """SDV-E, Escuela, Concilio, continuidad y contratos no se caen del estado."""
    minusculas = _texto().lower()
    for ancla in ANCLAS:
        assert ancla in minusculas, f"el handoff ya no nombra '{ancla}'"


def test_cada_jornada_citada_existe():
    """La bitácora no promete archivos que no están."""
    enlaces = ENLACE_JORNADA.findall(_texto())
    assert enlaces, "la bitácora de jornadas está vacía"
    for enlace in enlaces:
        assert (HANDOFF.parent / enlace).is_file(), f"jornada citada y ausente: {enlace}"


def test_la_jornada_de_hoy_cuenta_lo_que_paso():
    """La última jornada del índice tiene contenido, no solo el enlace."""
    ultima = ENLACE_JORNADA.findall(_texto())[-1]
    archivo = HANDOFF.parent / ultima
    assert archivo.is_file()
    assert len(archivo.read_text(encoding="utf-8").splitlines()) >= 20
