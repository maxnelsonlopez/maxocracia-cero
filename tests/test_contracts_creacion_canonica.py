# -*- coding: utf-8 -*-
"""La creación de contratos acepta lo que el usuario y el oráculo ya saben.

Cuatro decisiones que no deben retroceder:

1. El identificador del contrato lo pone el servidor cuando el cliente no lo
   trae. Antes era obligatorio y el builder visual lo inventaba con
   `Date.now()`: dos contratos en el mismo milisegundo colisionaban.
2. El borrador del oráculo se puede crear **tal cual** (`assigned_participant`,
   `vhv` con `h`), sin que el frontend haga de traductor.
3. La entrada acepta `r` igual que `h`, porque la salida de
   `GET /contracts/<id>` devuelve `r`: sin esto, tomar un contrato y volver a
   crearlo perdía R en silencio.
4. Un término ilegible **no se descarta en silencio**: vuelve como error con su
   posición. Un contrato al que le falta una obligación sin avisar es peor que
   uno rechazado.
"""

from __future__ import annotations

BORRADOR_ORACULO = {
    "civil_description": "Prestamo de dos horas de trabajo por un objeto",
    "terms": [
        {
            "civil_text": "Max ofrece dos horas de trabajo",
            "vhv": {"t": 2.0, "v": 0.0, "h": 0.0},
            "assigned_participant": "synthetic-qwen-1",
            "penalty_gamma": 0.1,
        }
    ],
}


def _crear(client, payload):
    return client.post("/contracts/", json=payload)


def test_sin_contract_id_lo_genera_el_servidor(auth_client):
    res = _crear(auth_client, {"civil_description": "Prestamo de dos horas"})
    assert res.status_code == 201, res.get_json()
    contract_id = res.get_json()["contract_id"]
    assert contract_id.startswith("maxo-ctr-")
    assert len(contract_id) > len("maxo-ctr-")

    detalle = auth_client.get(f"/contracts/{contract_id}")
    assert detalle.status_code == 200
    assert detalle.get_json()["contract_id"] == contract_id


def test_el_borrador_del_oraculo_se_crea_tal_cual(auth_client):
    res = _crear(auth_client, BORRADOR_ORACULO)
    assert res.status_code == 201, res.get_json()
    contract_id = res.get_json()["contract_id"]

    contrato = auth_client.get(f"/contracts/{contract_id}").get_json()
    assert contrato["terms_count"] == 1
    termino = contrato["terms"][0]
    # El id del término también lo pone el servidor cuando falta.
    assert termino["term_id"] == "t1"
    assert termino["civil_text"] == "Max ofrece dos horas de trabajo"
    assert termino["assigned_participant"] == "synthetic-qwen-1"
    assert termino["penalty_gamma"] == 0.1


def test_acepta_r_como_alias_de_h_en_la_entrada(auth_client):
    payload = {
        "civil_description": "Prestamo con recursos finitos",
        "terms": [
            {
                "civil_text": "Consume tres unidades de recurso",
                "vhv": {"t": 1.0, "v": 0.0, "r": 3.0},
            }
        ],
    }
    res = _crear(auth_client, payload)
    assert res.status_code == 201, res.get_json()
    contrato = auth_client.get(f"/contracts/{res.get_json()['contract_id']}").get_json()
    assert contrato["terms"][0]["vhv"]["r"] == 3.0


def test_un_termino_sin_texto_no_se_descarta(auth_client):
    payload = {
        "civil_description": "Prestamo con un termino incompleto",
        "terms": [{"vhv": {"t": 1.0}}],
    }
    res = _crear(auth_client, payload)
    assert res.status_code == 400
    assert "civil_text" in res.get_json()["error"]


def test_un_termino_con_vhv_ilegible_no_se_descarta(auth_client):
    payload = {
        "civil_description": "Prestamo con un termino ilegible",
        "terms": [{"civil_text": "Algo", "vhv": {"t": "no-es-un-numero"}}],
    }
    res = _crear(auth_client, payload)
    assert res.status_code == 400
    error = res.get_json()["error"]
    assert "t1" in error
    assert "vhv" in error


def test_el_error_dice_en_que_termino_fue(auth_client):
    payload = {
        "civil_description": "Prestamo con dos terminos",
        "terms": [
            {"civil_text": "Primero, valido", "vhv": {"t": 1.0}},
            {"civil_text": "Segundo, mal", "vhv": {"t": 1.0, "v": "x"}},
        ],
    }
    res = _crear(auth_client, payload)
    assert res.status_code == 400
    assert "t2" in res.get_json()["error"]


def test_penalty_fuera_de_rango_es_error_claro(auth_client):
    payload = {
        "civil_description": "Prestamo con penalizacion invalida",
        "terms": [
            {
                "civil_text": "Algo con penalizacion",
                "vhv": {"t": 1.0},
                "penalty_gamma": 9,
            }
        ],
    }
    res = _crear(auth_client, payload)
    assert res.status_code == 400
    assert "penalty_gamma" in res.get_json()["error"]
