# -*- coding: utf-8 -*-
"""Tests del portero del Concilio (sin red: memoria y títulos, nada más).

El portero es el paso 4 del plan `concilio_que_lee_el_mundo.md`: clasificar
antes de votar para que una idea ya ratificada, revocada o abierta no vuelva a
ocupar un puesto de decisión. Estos tests fijan las cuatro rutas y el contrato
de `filtrar`: conserva con anotación, descarta aparte, nunca muta la entrada.
"""

import pytest

from maxocontracts.concilio.portero import RUTAS, clasificar, filtrar


def _ficha(
    decision,
    candidate_id,
    cycle_id="ciclo-20261020-120000-aaaaaa",
    hypothesis="",
    next_hypothesis="",
):
    return {
        "cycle_id": cycle_id,
        "candidate_id": candidate_id,
        "hypothesis": hypothesis or candidate_id,
        "decision": decision,
        "outcome": "evidencia",
        "next_hypothesis": next_hypothesis,
    }


# --- Las cuatro rutas -------------------------------------------------


def test_una_ratificada_no_vuelve():
    memoria = [_ficha("ratify", "Portero del Concilio: clasificador de propuestas")]
    d = clasificar(
        "Portero del Concilio: clasificador automático de propuestas", memoria
    )
    assert d["ruta"] == "nada"
    assert "ya ratificada" in d["motivo"]
    assert d["referencia"] == "ciclo-20261020-120000-aaaaaa"
    assert d["confianza"] >= 0.9


def test_una_revocada_no_reintenta():
    memoria = [_ficha("revoke", "Cierre opcional por inactividad")]
    d = clasificar("Cierre opcional por inactividad", memoria)
    assert d["ruta"] == "nada"
    assert "revocada" in d["motivo"]
    assert d["confianza"] >= 0.95


def test_una_abierta_se_conserva_como_pregunta():
    memoria = [
        _ficha(
            "queue",
            "Conectividad del SDV-E: umbral ausente",
            next_hypothesis="Si aparece fuente verificada, reabrir",
        )
    ]
    d = clasificar("Conectividad del SDV-E: umbral ausente", memoria)
    assert d["ruta"] == "investigar"
    assert "abierta" in d["motivo"]
    assert d["referencia"] == "ciclo-20261020-120000-aaaaaa"


def test_ruta_y_prueba_es_cambiar():
    d = clasificar("Cablear el borrador en app/contracts_bp.py con tests", [])
    assert d["ruta"] == "cambiar"
    assert "ruta" in d["motivo"]


def test_un_commit_es_cambiar():
    d = clasificar("Revisar lo que dejó el commit 8a0c01f en el CI", [])
    assert d["ruta"] == "cambiar"


def test_tocar_las_reglas_es_instrucciones():
    d = clasificar("Cambiar el quórum del Concilio a 2 oráculos", [])
    assert d["ruta"] == "instrucciones"
    assert "custodio" in d["motivo"]


def test_sin_memoria_ante_la_duda_investigar():
    d = clasificar("Repensar el sentido de la plaza hablable", [])
    assert d["ruta"] == "investigar"
    assert d["confianza"] < 0.6


def test_un_titulo_vacio_no_es_nada():
    d = clasificar("   ", [])
    assert d["ruta"] == "nada"
    assert d["confianza"] == 0.0


def test_las_rutas_son_las_del_plan():
    assert RUTAS == ("investigar", "cambiar", "instrucciones", "nada")


# --- Contrato de filtrar ---------------------------------------------


def _candidatos():
    return [
        {
            "title": "Portero del Concilio: clasificador de propuestas",
            "vote": "approve",
        },
        {
            "title": "Cablear continuidad en app/contracts_bp.py con tests",
            "vote": "approve",
        },
        {"title": "Cambiar las instrucciones del Concilio", "vote": "modify"},
    ]


def test_filtrar_conserva_descarta_y_no_muta_la_entrada():
    original = _candidatos()
    memoria = [_ficha("ratify", "Portero del Concilio: clasificador de propuestas")]
    conservadas, descartadas = filtrar(original, memoria)

    assert len(conservadas) == 2
    assert len(descartadas) == 1
    assert descartadas[0]["title"] == "Portero del Concilio: clasificador de propuestas"
    assert len(original) == 3  # no se muta ni se borra nada
    assert "portero" not in original[0]


def test_filtrar_anota_la_ruta_en_las_conservadas():
    conservadas, _ = filtrar(_candidatos(), [])
    rutas = {c["title"]: c["portero"]["ruta"] for c in conservadas}
    assert rutas["Cablear continuidad en app/contracts_bp.py con tests"] == "cambiar"
    # Las instrucciones se conservan: la decisión es humana, no se descartan.
    assert rutas["Cambiar las instrucciones del Concilio"] == "instrucciones"


def test_filtrar_sin_memoria_conserva_todo():
    conservadas, descartadas = filtrar(_candidatos(), [])
    assert len(conservadas) == 3
    assert descartadas == []


def test_filtrar_sin_candidatos_no_falla():
    assert filtrar([], []) == ([], [])
