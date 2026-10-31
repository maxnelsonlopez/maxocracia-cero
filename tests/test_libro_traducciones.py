# -*- coding: utf-8 -*-
"""Traducciones del libro: la deuda de traducción, visible.

Guardián de la actualización de la edición china (2026-10): cada capítulo del
libro en español tiene su par traducido, y los capítulos que se agregaron
después de la traducción original (9.5 y 16.5, ambos de agosto de 2026) no se
quedan por fuera.

Un capítulo nuevo en el libro **rompe este test** hasta que se traduzca. Es a
propósito: una deuda de traducción que solo se descubre por casualidad es una
promesa rota en silencio. El mensaje de fallo dice qué capítulo falta y de qué
archivo viene.
"""

import os
import re

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LIBRO = os.path.join(_RAIZ, "docs", "book", "edicion_3_dinamica")
_CHINO = os.path.join(_LIBRO, "traducciones", "Chinese")

# `capitulo_09_5_...` → "09_5"; `capitulo_16_...` → "16".
_CAPITULO = re.compile(r"^capitulo_(?P<num>\d{2}(?:_\d)?)_")


def _numeros(directorio, sufijo):
    """Mapa número de capítulo → nombre de archivo."""
    numeros = {}
    for nombre in os.listdir(directorio):
        if not nombre.startswith("capitulo_") or not nombre.endswith(sufijo):
            continue
        encontrado = _CAPITULO.match(nombre)
        if encontrado:
            numeros[encontrado.group("num")] = nombre
    return numeros


def test_cada_capitulo_tiene_su_version_china():
    """Cobertura: los 21 capítulos españoles y sus ramas tienen par chino."""
    es = _numeros(_LIBRO, ".md")
    zh = _numeros(_CHINO, "_zh.md")
    # El resumen de apertura (capitulo_00_*) es material de edición, no capítulo.
    es.pop("00", None)
    faltan = sorted(set(es) - set(zh))
    assert not faltan, "capítulos sin traducción china: " + ", ".join(
        f"{n} ({es[n]})" for n in faltan
    )


def test_los_capitulos_nuevos_de_la_edicion_3_2_estan_en_chino():
    """9.5 (SDV-S) y 16.5 (MicroMaxocracia canónica) son de agosto de 2026."""
    zh = _numeros(_CHINO, "_zh.md")
    for numero in ("09_5", "16_5"):
        nombre = zh.get(numero)
        assert nombre, f"falta el capítulo {numero} en chino"
        with open(os.path.join(_CHINO, nombre), encoding="utf-8") as fh:
            contenido = fh.read()
        assert contenido.lstrip().startswith("# 第"), f"{nombre}: sin título de capítulo"
        assert "DeepSeek" in contenido, (
            f"{nombre}: la traducción debe llevar su firma (regla del director, "
            "2026-10: los agentes redactan y firman; la comunidad traduce y el "
            "director verifica)"
        )


def test_el_indice_chino_apunta_a_cada_capitulo():
    """El índice es la puerta: una traducción que no está enlazada no existe."""
    with open(os.path.join(_CHINO, "README.md"), encoding="utf-8") as fh:
        indice = fh.read()
    for nombre in _numeros(_CHINO, "_zh.md").values():
        assert f"({nombre})" in indice, f"el índice chino no enlaza {nombre}"
