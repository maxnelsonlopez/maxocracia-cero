# -*- coding: utf-8 -*-
"""Traducciones del libro: la deuda de traducción, visible.

Guardián de la actualización de octubre de 2026: cada capítulo del libro en
español tiene su par traducido —al chino y al inglés—, y los capítulos que se
agregaron después de cada traducción (9.5 y 16.5, ambos de agosto de 2026) no
se quedan por fuera.

Un capítulo nuevo en el libro **rompe este test** hasta que se traduzca. Es a
propósito: una deuda de traducción que solo se descubre por casualidad es una
promesa rota en silencio. El mensaje de fallo dice qué capítulo falta y de qué
archivo viene.
"""

import os
import re

import pytest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LIBRO = os.path.join(_RAIZ, "docs", "book", "edicion_3_dinamica")
_TRADUCCIONES = os.path.join(_LIBRO, "traducciones")

# `capitulo_09_5_...` → "09_5"; `capitulo_16_...` → "16".
_CAPITULO_ES = re.compile(r"^capitulo_(?P<num>\d{2}(?:_\d)?)_")
_CAPITULO_EN = re.compile(r"^chapter_(?P<num>\d{2}(?:_\d)?)_")

# idioma → (carpeta, patrón de nombre, prefijo de título esperado)
_TRADUCCIONES_CONOCIDAS = {
    "zh": (os.path.join(_TRADUCCIONES, "Chinese"), _CAPITULO_ES, "# 第"),
    "en": (os.path.join(_TRADUCCIONES, "English"), _CAPITULO_EN, "# Chapter"),
}


def _numeros(directorio, patron):
    """Mapa número de capítulo → nombre de archivo."""
    numeros = {}
    for nombre in os.listdir(directorio):
        if nombre.endswith(".md"):
            encontrado = patron.match(nombre)
            if encontrado:
                numeros[encontrado.group("num")] = nombre
    return numeros


def _numeros_es():
    return _numeros(_LIBRO, _CAPITULO_ES)


@pytest.mark.parametrize("idioma", sorted(_TRADUCCIONES_CONOCIDAS))
def test_cada_capitulo_tiene_su_par_traducido(idioma):
    """Cobertura: los capítulos españoles y sus ramas tienen par en cada lengua."""
    carpeta, patron, _ = _TRADUCCIONES_CONOCIDAS[idioma]
    es = _numeros_es()
    # El resumen de apertura (capitulo_00_*) es material de edición, no capítulo.
    es.pop("00", None)
    traducidos = _numeros(carpeta, patron)
    faltan = sorted(set(es) - set(traducidos))
    assert not faltan, f"capítulos sin traducción al {idioma}: " + ", ".join(
        f"{n} ({es[n]})" for n in faltan
    )


@pytest.mark.parametrize("idioma", sorted(_TRADUCCIONES_CONOCIDAS))
def test_los_capitulos_nuevos_de_la_edicion_3_2_estan_traducidos(idioma):
    """9.5 (SDV-S) y 16.5 (MicroMaxocracia canónica) son de agosto de 2026.

    Y llevan firma: la regla del proyecto es que el agente que redacta o traduce
    firma su obra, para que el registro de atribuciones sea verificable.
    """
    carpeta, patron, titulo = _TRADUCCIONES_CONOCIDAS[idioma]
    traducidos = _numeros(carpeta, patron)
    for numero in ("09_5", "16_5"):
        nombre = traducidos.get(numero)
        assert nombre, f"falta el capítulo {numero} en {idioma}"
        with open(os.path.join(carpeta, nombre), encoding="utf-8") as fh:
            contenido = fh.read()
        assert contenido.lstrip().startswith(titulo), f"{nombre}: sin título de capítulo"
        assert "DeepSeek" in contenido, (
            f"{nombre}: la traducción debe llevar su firma (los agentes redactan y "
            "firman; la comunidad traduce y el director verifica)"
        )


@pytest.mark.parametrize("idioma", sorted(_TRADUCCIONES_CONOCIDAS))
def test_el_indice_de_cada_traduccion_apunta_a_cada_capitulo(idioma):
    """El índice es la puerta: una traducción que no está enlazada no existe."""
    carpeta, patron, _ = _TRADUCCIONES_CONOCIDAS[idioma]
    with open(os.path.join(carpeta, "README.md"), encoding="utf-8") as fh:
        indice = fh.read()
    for nombre in _numeros(carpeta, patron).values():
        assert f"({nombre})" in indice, f"el índice {idioma} no enlaza {nombre}"
