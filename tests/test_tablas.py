# -*- coding: utf-8 -*-
"""Guardián del anexo de tablas.

Las tablas se generan con `escuela_bolsillo/generar_tablas.py`; estas pruebas
comprueban que los números siguen siendo correctos y que ninguna tabla se quedó
sin cabecera.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "escuela_bolsillo"))

import generar_tablas as gt  # noqa: E402


def _capitulos():
    """Los catorce capítulos (sin la portada ni la introducción)."""
    partes = gt.TEXTO.split("\n## ")
    return [c for c in partes[1:] if c.strip()]


def _filas(texto):
    """Filas de la primera tabla del texto, como listas de celdas."""
    filas = []
    for linea in texto.splitlines():
        if linea.startswith("|"):
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            if all(set(c) <= {"-"} for c in celdas):
                continue
            filas.append(celdas)
    return filas


def test_catorce_tablas():
    assert len(_capitulos()) == 14


def test_cada_tabla_tiene_cabecera():
    for cap in _capitulos():
        assert re.search(r"\|\s*-{3,}", cap), f"«{cap.splitlines()[0]}» sin cabecera"


def test_redondeo():
    assert gt.num(1 / 3, 3) == "0,333"
    assert gt.num(2 / 3, 3) == "0,667"
    assert gt.num(20 / 3, 0) == "7"
    assert gt.num(12 / 8, 0) == "2"
    assert gt.num(1 / 100, 3) == "0,010"


def test_tabla_multiplicar():
    cap = next(c for c in _capitulos() if c.startswith("Multiplicar"))
    filas = {f[0]: f for f in _filas(cap)}
    assert filas["7"][8] == "56"
    assert filas["9"][10] == "90"
    assert filas["10"][10] == "100"


def test_tabla_dividir():
    cap = next(c for c in _capitulos() if c.startswith("Dividir"))
    filas = {f[0]: f for f in _filas(cap)}
    # fila del divisor 3: 3, 6, 9, 12... el 12 está en la columna 4
    assert filas["3"][4] == "12"
    assert filas["7"][8] == "56"


def test_tabla_sumar_y_restar():
    suma = next(c for c in _capitulos() if c.startswith("Sumar"))
    filas = {f[0]: f for f in _filas(suma)}
    assert filas["7"][6] == "12"      # +7 y la columna 5
    resta = next(c for c in _capitulos() if c.startswith("Restar"))
    filas = {f[0]: f for f in _filas(resta)}
    assert filas["9"][5] == "5"       # 9 − 4
    assert filas["3"][5] == "—"       # 3 − 4 no cabe en los naturales


def test_fracciones():
    cap = next(c for c in _capitulos() if c.startswith("Fracciones"))
    assert "| 1/3 | un tercio | 0,333 | 33,3 % |" in cap
    # la segunda tabla: 1/3 de 20 = 7 (redondeado)
    segunda = cap.split("en una cantidad:", 1)[1]
    filas = {f[0]: f for f in _filas(segunda)}
    assert filas["1/3"][2] == "7"
    assert filas["3/4"][2] == "15"


def test_decimales():
    cap = next(c for c in _capitulos() if c.startswith("Divisiones con decimales"))
    assert "0,333" in cap and "33,333" in cap and "0,010" in cap


def test_enteros():
    cap = next(c for c in _capitulos() if c.startswith("Números enteros"))
    assert "(−4) + (−6)" in cap and "−10" in cap
    assert "mismo signo" in cap


def test_verdad_tiene_y_doce_columnas():
    cap = next(c for c in _capitulos() if c.startswith("Tablas de verdad"))
    assert "A y B" in cap and "A o B" in cap
    assert "Si A, entonces B" in cap


def test_el_markdown_esta_sincronizado():
    """Si alguien edita tablas_00.md a mano, el generador lo pisa: avisar."""
    generado = (RAIZ / "escuela_bolsillo" / "tablas_00.md").read_text(encoding="utf-8")
    assert generado == gt.TEXTO, "tablas_00.md no coincide con generar_tablas.py"
