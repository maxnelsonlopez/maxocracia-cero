# -*- coding: utf-8 -*-
"""Guardián de salud y seguridad del cuaderno 0.

El cuaderno enseña a cuidarse y a pedir ayuda. Estas pruebas vigilan lo que no
puede quedar al azar: que las afirmaciones de salud estén registradas con su
fuente, que no se dé ninguna dosis, que la página de seguridad no pida al niño
enfrentarse solo y que la advertencia de «no validado por especialistas» siga
visible.

El registro vive en `escuela_bolsillo/salud_afirmaciones.py` y su lectura humana
en `escuela_bolsillo/revision_00_salud_seguridad.md`; los tres tienen que decir
lo mismo.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "escuela_bolsillo"))

import salud_afirmaciones as sa  # noqa: E402

CUADERNO = RAIZ / "escuela_bolsillo" / "cuaderno_00.md"
REVISION = RAIZ / "escuela_bolsillo" / "revision_00_salud_seguridad.md"

ESTADOS = {"verificado", "principio", "orientativo", "aviso"}

# Dosis y medicamentos: el cuaderno no receta nada (regla R3).
PROHIBIDO_MEDICINA = re.compile(
    r"\bmg\b|\bml\b|\bdosis\b|pastilla|jarabe|antibiótic|acetaminofén|ibuprofeno|"
    r"suero oral|inyecci[óo]n",
    re.IGNORECASE,
)

# Enfrentarse solo: la página de seguridad manda alejarse y contar (regla R1).
PROHIBIDO_ENFRENTAR = re.compile(
    r"enfrent|defiénd|defiend|peléa|pelea|golpéa|golpea|atác\b|ataca\b",
    re.IGNORECASE,
)


def _texto(ruta):
    return ruta.read_text(encoding="utf-8")


def _pagina_seguridad():
    """El trozo del cuaderno entre «Cuando algo no está bien» y «Para quien acompaña»."""
    texto = _texto(CUADERNO)
    return texto.split("##### Cuando algo no está bien", 1)[1].split(
        "##### Para quien acompaña", 1
    )[0]


def _pagina_acompanantes():
    return _texto(CUADERNO).split("##### Para quien acompaña", 1)[1]


def test_el_registro_tiene_afirmaciones_sin_repetir():
    textos = [a["texto"] for a in sa.AFIRMACIONES]
    assert len(textos) >= 10, "el registro de salud se ha quedado corto"
    assert len(textos) == len(set(textos)), "hay afirmaciones repetidas en el registro"


def test_cada_afirmacion_esta_en_el_cuaderno():
    cuaderno = _texto(CUADERNO)
    for a in sa.AFIRMACIONES:
        assert a["texto"] in cuaderno, f"el registro cita algo que el cuaderno no dice: {a['texto']}"


def test_cada_afirmacion_esta_en_la_revision():
    revision = _texto(REVISION)
    for a in sa.AFIRMACIONES:
        assert a["texto"] in revision, f"falta en la revisión: {a['texto']}"


def test_los_estados_son_los_previstos_y_todos_tienen_fuente():
    for a in sa.AFIRMACIONES:
        assert a["estado"] in ESTADOS, f"estado desconocido en «{a['texto']}»: {a['estado']}"
        assert a["fuente"].strip(), f"«{a['texto']}» no cita fuente"


def test_lo_verificado_cita_una_fuente_en_linea():
    revision = _texto(REVISION)
    verificadas = [a for a in sa.AFIRMACIONES if a["estado"] == "verificado"]
    assert verificadas, "ninguna afirmación queda verificada: revisar el registro"
    for a in verificadas:
        urls = re.findall(r"https?://[^\s)>\]]+", a["fuente"])
        assert urls, f"«{a['texto']}» está verificada pero no cita una URL"
        for url in urls:
            assert url in revision, f"la revisión no cita la fuente de «{a['texto']}»: {url}"


def test_la_orientacion_de_salud_se_presenta_como_orientacion():
    cuaderno = _texto(CUADERNO)
    assert "no lo que diría un médico" in cuaderno
    assert "Como orientación" in cuaderno


def test_la_advertencia_de_no_validado_sigue_visible():
    acompanantes = _pagina_acompanantes()
    assert ":::ojo Contenidos de salud y seguridad: no validados" in acompanantes
    assert "no han sido validados por especialistas" in acompanantes
    assert "141" in acompanantes and "123" in acompanantes


def test_los_numeros_de_ayuda_estan_etiquetados_y_son_gratuitos():
    seguridad = _pagina_seguridad()
    assert "123" in seguridad and "emergencias" in seguridad
    assert "141" in seguridad and "protección de niños" in seguridad
    assert "gratuit" in seguridad


def test_la_pagina_de_seguridad_tiene_los_cuatro_pasos():
    seguridad = _pagina_seguridad()
    assert "Si puedes y es seguro, di **no** con voz firme" in seguridad
    assert "Aléjate y busca un lugar seguro" in seguridad
    assert "Cuéntaselo a una persona adulta que te escuche" in seguridad
    assert "cuéntaselo a otra" in seguridad


def test_la_pagina_de_seguridad_no_pide_enfrentarse():
    seguridad = _pagina_seguridad()
    encontrado = PROHIBIDO_ENFRENTAR.search(seguridad)
    assert not encontrado, f"la página pide enfrentarse: «{encontrado.group(0) if encontrado else ''}»"


def test_el_dano_dentro_de_la_familia_tiene_salida():
    seguridad = _pagina_seguridad()
    assert "de tu familia" in seguridad
    assert "alguien de fuera" in seguridad


def test_el_secreto_que_pesa_se_cuenta():
    seguridad = _pagina_seguridad()
    assert "secreto" in seguridad
    assert "se cuenta" in seguridad or "no es tuyo para cargarlo" in seguridad
    for promesa in ("guarda el secreto", "no se lo cuentes", "no le digas a nadie"):
        assert promesa not in seguridad, f"el cuaderno promete silencio: «{promesa}»"


def test_no_hay_dosis_ni_medicamentos():
    cuaderno = _texto(CUADERNO)
    encontrado = PROHIBIDO_MEDICINA.search(cuaderno)
    assert not encontrado, f"el cuaderno receta: «{encontrado.group(0) if encontrado else ''}»"


def test_la_revision_declara_lo_que_falta():
    revision = _texto(REVISION)
    assert "sin validar" in revision
    for tema in ("Agua", "Primeros auxilios", "Accesibilidad"):
        assert tema in revision, f"la revisión no declara pendiente: {tema}"
    assert "pendiente la validación por especialistas" in revision
