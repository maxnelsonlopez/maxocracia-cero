# -*- coding: utf-8 -*-
"""Guardián del cuaderno de la Escuela en el bolsillo.

Comprueba que el material imprimible conserve aquello que lo hace usable sin maestro:
la estructura de seis pasos en cada lección, las respuestas al final y la ausencia de
marcadores pendientes.
"""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CUADERNO = RAIZ / "escuela_bolsillo" / "cuaderno_00.md"

PASOS = [
    "1. Comprende",
    "2. Mira cómo se hace",
    "3. Practica",
    "4. Comprueba",
    "5. Úsalo en tu vida",
    "6. Sigue explorando",
]


def _texto():
    return CUADERNO.read_text(encoding="utf-8")


def _lecciones():
    """Devuelve [(titulo, cuerpo)] de cada '## ' del cuaderno."""
    partes = re.split(r"(?m)^## ", _texto())[1:]
    lecciones = []
    for parte in partes:
        titulo, _, cuerpo = parte.partition("\n")
        lecciones.append((titulo.strip(), cuerpo))
    return lecciones


def test_el_cuaderno_existe():
    assert CUADERNO.exists(), "falta escuela_bolsillo/cuaderno_00.md"


def test_hay_lecciones_y_materia_de_cierre():
    titulos = [t for t, _ in _lecciones()]
    assert len(titulos) == 8, titulos
    assert titulos[-1] == "Respuestas y mapas"


def test_cada_leccion_tiene_los_seis_pasos_en_orden():
    for titulo, cuerpo in _lecciones()[:-1]:
        posiciones = []
        for paso in PASOS:
            marca = f"##### {paso}"
            assert marca in cuerpo, f"{titulo}: falta «{paso}»"
            posiciones.append(cuerpo.index(marca))
        assert posiciones == sorted(posiciones), f"{titulo}: los pasos están desordenados"


def test_cada_leccion_tiene_respuestas():
    respuestas = _lecciones()[-1][1]
    for n in range(1, 8):
        assert f"**Lección {n}.**" in respuestas, f"falta la respuesta de la lección {n}"


def test_cada_leccion_termina_con_pregunta_abierta():
    for titulo, cuerpo in _lecciones()[:-1]:
        ultimo = cuerpo.split("##### 6. Sigue explorando", 1)[1]
        ultimo = ultimo.split("<!-- pagebreak -->")[0]
        assert "?" in ultimo, f"{titulo}: el paso 6 no deja una pregunta abierta"


def test_sin_marcadores_pendientes():
    texto = _texto()
    for marca in ("TODO", "TBD", "XXX", "FIXME"):
        assert marca not in texto, f"quedó «{marca}» en el cuaderno"


def test_la_pagina_de_seguridad_existe_y_deriva():
    texto = _texto()
    assert "Cuando algo no está bien" in texto
    assert "No es tu culpa" in texto
    assert "123" in texto and "141" in texto
