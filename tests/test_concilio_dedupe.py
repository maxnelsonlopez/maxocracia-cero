# -*- coding: utf-8 -*-
"""Dedupe de propuestas: una idea, un puesto en la agenda.

Regresión del 20-10 y del 23-10-2026: el dedupe por título exacto dejó pasar
dos veces la misma propuesta ("Expander la Plaza Hablable" con y sin artículo;
"Cierre no opcional de ciclos ejecutables" y "…del ciclo"). Dos de tres puestos
de F5 eran la misma idea.
"""

from maxocontracts.concilio.propuestas import deduplicar, normalizar, son_iguales


def _p(titulo, confianza=0.9, rol="Economic"):
    return {"title": titulo, "confidence": confianza, "role": rol}


def test_el_duplicado_de_la_plaza_hablable_se_una():
    a = _p("Expandir 'Plaza Hablable' (InfoTip) a vhv, micromax y contracts", 0.95)
    b = _p("Expandir la Plaza Hablable (InfoTip) a vhv, micromax y contracts", 0.95)
    assert son_iguales(a["title"], b["title"])
    assert len(deduplicar([a, b])) == 1


def test_el_duplicado_del_cierre_se_una():
    a = _p("Cierre no opcional de ciclos ejecutables (agenda 2b)", 0.95)
    b = _p("Cierre no opcional del ciclo (agenda 2b)", 0.95)
    assert son_iguales(a["title"], b["title"])
    assert len(deduplicar([a, b])) == 1


def test_la_forma_larga_y_la_corta_tambien_se_unan():
    a = _p(
        "El cierre no es opcional: un ciclo ejecutable sin decisión se registra solo como 'no sabemos' a los N días"
    )
    b = _p(
        "Cierre no opcional de ciclos ejecutables (mandato 8a — mejora del Concilio)"
    )
    assert len(deduplicar([a, b])) == 1


def test_dos_ideas_distintas_no_se_mezclan():
    portero = _p("El portero del Concilio: clasificar cada propuesta antes de votarla")
    itinerarios = _p("Puerta nueva: los Itinerarios de la Ciudad")
    infotip = _p("InfoTip en la sección VHV de la plaza hablable")
    plaza = _p("Expandir la Plaza Hablable (InfoTip) a vhv, micromax y contracts")
    assert len(deduplicar([portero, itinerarios, infotip, plaza])) == 4


def test_conserva_la_de_mayor_confianza_y_el_orden():
    mejor = _p("Cierre no opcional de ciclos ejecutables (agenda 2b)", 0.95)
    peor = _p("Cierre no opcional del ciclo (agenda 2b)", 0.80)
    otra = _p("Puerta nueva: los Itinerarios de la Ciudad", 0.78)
    unicas = deduplicar([mejor, peor, otra])
    assert [u["title"] for u in unicas] == [mejor["title"], otra["title"]]


def test_no_borra_las_propuestas_del_ranking():
    """Dedupe elige, no amputa: la lista original queda intacta (T15)."""
    ranking = [
        _p("Cierre no opcional de ciclos ejecutables"),
        _p("Cierre no opcional del ciclo"),
    ]
    deduplicar(ranking)
    assert len(ranking) == 2


def test_normalizar_quita_los_codigos_de_agenda():
    assert normalizar("Cierre no opcional (agenda 2b)") == normalizar(
        "Cierre no opcional"
    )
    assert normalizar("Índice temático") == "indice tematic"


def test_titulos_vacios_no_se_confunden_entre_si():
    assert son_iguales("", "")
    assert not son_iguales("", "El portero del Concilio")
