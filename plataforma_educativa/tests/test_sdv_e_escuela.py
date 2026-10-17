# -*- coding: utf-8 -*-
"""El Suelo de Dignidad Vital del Reino Natural en la escuela — sin jerga.

La biblioteca del SDV-E son 26 documentos y ~38.000 líneas: no cabe en una guía,
pero hasta el 17 de octubre de 2026 **la escuela no la nombraba ni una vez**.
Veintiocho meses de teoría sobre el mínimo de la naturaleza eran invisibles para
quien entra a aprender.

Estos guardianes protegen tres cosas:

1. Las guías nuevas existen y se pueden leer (formato de la Biblioteca).
2. La jerga propia vive solo al final del puente, como en la categoría Ética:
   primero se entiende, después se nombra.
3. La honestidad: la biblioteca es una **propuesta**, no una ley, y las guías lo
   dicen.
"""

import re
from pathlib import Path

MATERIALES = Path(__file__).resolve().parents[1] / "materials"

GUIAS = (
    "ecosistemas_rio.md",
    "ecosistemas_humedales.md",
    "ecosistemas_suelo.md",
    "ecosistemas_guardian.md",
    "cambio_climatico_fuego.md",
)

# Jerga propia que no debe aparecer en el cuerpo de una guía de naturaleza.
JERGA = ("VHV", "TVI", "INV2-E", "INV1", "INV2", "Maxo", "T13", "SDV-H", "anti-δ")


def _cuerpo(nombre):
    texto = (MATERIALES / nombre).read_text(encoding="utf-8")
    # Quita el mini front-matter (líneas "clave: valor" antes de la primera vacía).
    lineas = texto.splitlines()
    for i, linea in enumerate(lineas):
        if not linea.strip():
            return "\n".join(lineas[i + 1 :])
    return texto


def test_las_guias_del_reino_natural_existen_y_se_leen():
    """Un archivo con front-matter válido por cada guía nueva."""
    for nombre in GUIAS:
        texto = (MATERIALES / nombre).read_text(encoding="utf-8")
        assert "titulo:" in texto and "tema:" in texto
        assert len(texto) > 800, f"{nombre} es demasiado corta para enseñar algo"


def test_el_tema_es_de_la_rama_de_naturaleza():
    """No se cuela una guía de ecosistemas en otra rama por error."""
    for nombre in GUIAS:
        cabecera = (MATERIALES / nombre).read_text(encoding="utf-8").split("\n\n")[0]
        assert re.search(
            r"^tema: (ecosistemas|cambio_climatico)$", cabecera, re.M
        ), nombre


def test_la_jerga_propia_no_aparece_en_el_cuerpo():
    """Primero se entiende con palabras de calle; la jerga no educa, etiqueta."""
    for nombre in GUIAS:
        cuerpo = _cuerpo(nombre)
        for termino in JERGA:
            assert termino not in cuerpo, f"{nombre}: aparece la jerga '{termino}'"


def test_el_puente_nombra_el_estandar_solo_al_final():
    """Una sola guía lo nombra, y lo hace en sus últimas líneas.

    Es el mismo patrón de la categoría Ética: el concepto complejo llega cuando
    ya se entendió la idea, no antes de entenderla.
    """
    con_nombre = [n for n in GUIAS if "SDV-E" in _cuerpo(n)]
    assert len(con_nombre) == 1, f"el estándar se nombra en {con_nombre}"

    lineas = [linea for linea in _cuerpo(con_nombre[0]).splitlines() if linea.strip()]
    assert any(
        "SDV-E" in linea for linea in lineas[-6:]
    ), "el nombre del estándar debe quedar al final del puente"
    assert not any(
        "SDV-E" in linea for linea in lineas[:-6]
    ), "el nombre aparece antes de tiempo: primero se entiende, después se nombra"


def test_las_guias_dicen_la_verdad_sobre_el_estado_del_estandar():
    """La biblioteca es una propuesta; una guía que la venda como ley miente."""
    puente = _cuerpo("ecosistemas_guardian.md").lower()
    assert "propuesta" in puente
    assert "no una ley" in puente


def test_los_enlaces_declarados_tienen_fecha_de_verificacion():
    """Regla M15: sin verificación real no se siembra un enlace."""
    import json

    datos = json.loads((MATERIALES / "enlaces.json").read_text(encoding="utf-8"))
    assert datos["enlaces"], "la lista de enlaces no puede quedar vacía"
    for enlace in datos["enlaces"]:
        assert enlace["url"].startswith("https://")
        assert re.match(r"^\d{4}-\d{2}-\d{2}$", enlace["verificado"]), enlace["titulo"]
