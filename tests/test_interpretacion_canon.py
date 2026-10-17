# -*- coding: utf-8 -*-
"""La ronda de interpretación del canon — se escuchan lecturas, no se toca el canon.

Lo que estos tests protegen (petición del custodio, 17-10-2026):

1. Cuando los oráculos leen igual, no se fabrica un desacuerdo.
2. Cuando uno lee distinto, su voz queda registrada con su argumento: la
   minoría no se borra por ser minoría.
3. Cuando el texto se lee claro y opaco a la vez, eso también es divergencia.
4. Un motor que falla no rompe la ronda ni inventa una lectura.
5. La ronda deja memoria en el workspace y jamás escribe en el canon.
"""

import json
from pathlib import Path

import pytest

from maxocontracts.concilio import interpretacion
from maxocontracts.concilio.interpretacion import detectar_divergencias, interpretar

LECTURAS = "interpretaciones.jsonl"
DESACUERDOS = "desacuerdos.jsonl"


class _Motor:
    """Motor mínimo: la ronda solo necesita nombre y modelo para firmar."""

    def __init__(self, name):
        self.name = name
        self.model = f"{name}-modelo"


def _motores():
    return [_Motor("deepseek"), _Motor("nvidia"), _Motor("openrouter")]


def _preparar(monkeypatch, respuestas, claridades=None, falla=None):
    """Sustituye motores y llamadas: la ronda se prueba sin red ni claves."""
    motores = _motores()
    monkeypatch.setattr(
        interpretacion.engines,
        "available_engines",
        lambda env=None, order=None: motores,
    )
    estado = {"i": 0}

    def call_engine(cfg, messages, **kwargs):
        i = estado["i"]
        estado["i"] += 1
        if falla is not None and i == falla:
            raise ValueError("respuesta ilegible")
        claridad = (claridades or [8, 8, 8])[i]
        return json.dumps(
            {
                "respuestas": [
                    {
                        "afirmacion": "el texto permite delegar el canon",
                        "responde": respuestas[i],
                        "confianza": 0.7,
                        "porque": "porque el texto lo dice",
                    }
                ],
                "claridad": claridad,
                "ambiguedad": f"lectura {i}",
            }
        )

    monkeypatch.setattr(interpretacion.engines, "call_engine", call_engine)

    def chain_call(*args, **kwargs):  # el relevo no se usa en estas pruebas
        raise interpretacion.engines.EngineError("sin relevo en la prueba")

    monkeypatch.setattr(interpretacion.engines, "chain_call", chain_call)


def test_tres_lecturas_iguales_no_inventan_un_desacuerdo(monkeypatch):
    _preparar(monkeypatch, [True, True, True])
    resultado = interpretar(
        "Axioma 0",
        "texto del canon",
        ["el texto permite delegar el canon"],
        roles=("Economic", "Social", "Environmental"),
    )
    assert resultado["divergencias"] == []
    assert len(resultado["lecturas"]) == 3


def test_una_lectura_opuesta_queda_registrada_con_su_voz(monkeypatch):
    _preparar(monkeypatch, [True, True, False])
    resultado = interpretar(
        "Axioma 0",
        "texto del canon",
        ["el texto permite delegar el canon"],
        roles=("Economic", "Social", "Environmental"),
    )
    assert len(resultado["divergencias"]) == 1
    divergencia = resultado["divergencias"][0]
    assert divergencia["tipo"] == "lectura_opuesta"
    assert divergencia["defendido_por"] == "Environmental"
    assert divergencia["minoria"] == ["Environmental"]
    assert divergencia["mayoria"] == ["Economic", "Social"]
    assert divergencia["argumento_minoria"] == "lectura 2"


def test_la_claridad_desigual_tambien_es_divergencia(monkeypatch):
    _preparar(monkeypatch, [True, True, True], claridades=[9, 9, 4])
    resultado = interpretar(
        "Axioma 0",
        "texto del canon",
        ["el texto permite delegar el canon"],
        roles=("Economic", "Social", "Environmental"),
    )
    tipos = [d["tipo"] for d in resultado["divergencias"]]
    assert "claridad_desigual" in tipos
    divergencia = next(
        d for d in resultado["divergencias"] if d["tipo"] == "claridad_desigual"
    )
    assert divergencia["lo_leen_opaco"] == ["Environmental"]
    assert divergencia["defendido_por"] == "Environmental"


def test_un_motor_que_falla_no_inventa_una_lectura(monkeypatch):
    _preparar(monkeypatch, [True, True, True], falla=1)
    resultado = interpretar(
        "Axioma 0",
        "texto del canon",
        ["el texto permite delegar el canon"],
        roles=("Economic", "Social", "Environmental"),
    )
    roto = resultado["lecturas"][1]
    assert roto["fallo"] is True
    assert roto["respuestas"] == []
    # El fallo no se disfraza de desacuerdo.
    assert resultado["divergencias"] == []


def test_sin_motores_la_ronda_falla_alto(monkeypatch):
    monkeypatch.setattr(
        interpretacion.engines,
        "available_engines",
        lambda env=None, order=None: [],
    )
    with pytest.raises(interpretacion.engines.EngineError):
        interpretar("Axioma 0", "texto", ["una afirmación"])


def test_la_ronda_deja_memoria_en_el_workspace_y_en_ningun_otro_sitio(tmp_path):
    lecturas = [
        {
            "role": "Economic",
            "engine": "deepseek",
            "model": "deepseek-chat",
            "respuestas": [],
            "claridad": 8,
            "ambiguedad": "",
        },
        {
            "role": "Environmental",
            "engine": "nvidia",
            "model": "nemotron",
            "respuestas": [],
            "claridad": 5,
            "ambiguedad": "el umbral no dice de quién es",
        },
    ]
    resultado = {
        "seccion": "Axioma 0",
        "lecturas": lecturas,
        "divergencias": detectar_divergencias(lecturas),
    }

    antes = sorted(p.name for p in tmp_path.iterdir())
    resumen = interpretacion.registrar_ronda(str(tmp_path), resultado)
    despues = sorted(p.name for p in tmp_path.iterdir())

    assert antes == []
    assert resumen["lecturas"] == 2
    assert resumen["desacuerdos"] >= 1
    assert LECTURAS in despues and DESACUERDOS in despues

    registrado = json.loads((tmp_path / LECTURAS).read_text(encoding="utf-8").strip())
    assert registrado["seccion"] == "Axioma 0"

    desacuerdo = json.loads(
        (tmp_path / DESACUERDOS).read_text(encoding="utf-8").strip().splitlines()[0]
    )
    for campo in ("question", "discarded_alternative", "defended_by", "reason"):
        assert desacuerdo[campo]


def test_el_canon_no_se_escribe_en_ningun_momento():
    """Guardarraíl doctrinal: la ronda lee y escucha; jamás edita la teoría."""
    fuente = Path(interpretacion.__file__).read_text(encoding="utf-8")
    for escritura in ("open(", "write_text(", "write("):
        assert escritura not in fuente.split("def registrar_ronda")[0]
