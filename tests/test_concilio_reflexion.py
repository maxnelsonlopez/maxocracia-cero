# -*- coding: utf-8 -*-
"""Ronda de reflexión: el Concilio escribe documentos, no propuestas.

Pedido del custodio (24-10-2026): dos temas que no caben en la agenda de un
ciclo y un entregable distinto —pensamiento por escrito, no votos—. Estos
guardianes fijan el contrato: documento con secciones y firma T13, el disenso
se conserva, y un motor caído no se lleva la ronda entera.
"""

import json
from pathlib import Path

import pytest

from maxocontracts.concilio import reflexion as reflex_mod
from maxocontracts.oracles.engines import EngineConfig


def _motor(nombre: str) -> EngineConfig:
    return EngineConfig(
        name=nombre,
        api_key="test",
        base_url="http://localhost",
        model=f"modelo-{nombre}",
    )


@pytest.fixture
def motores(monkeypatch):
    monkeypatch.setattr(
        reflex_mod.engines, "available_engines", lambda env=None, order=None: []
    )

    def _instalar(cantidad=2):
        disponibles = [_motor(f"motor{i}") for i in range(cantidad)]
        monkeypatch.setattr(
            reflex_mod.engines,
            "available_engines",
            lambda env=None, order=None: disponibles,
        )
        return disponibles

    return _instalar


@pytest.fixture
def llamadas(monkeypatch):
    registro = []
    estado = {"fallar_en": None, "contador": 0}

    def _call(cfg, system, user, want_json=True, max_tokens=2000, **kwargs):
        estado["contador"] += 1
        if estado["fallar_en"] == estado["contador"]:
            raise RuntimeError("motor caído a propósito")
        if "síntesis" in system.lower():
            registro.append("síntesis")
            return "## Acuerdos\n- hay acuerdo parcial\n", cfg, False
        registro.append("documento")
        return "## 1. Qué afirma el canon\nTexto de prueba sobre el tema.\n", cfg, False

    monkeypatch.setattr(reflex_mod.cycle_mod, "_call", _call)
    return {"registro": registro, "estado": estado}


def test_la_ronda_escribe_documento_con_secciones_y_firmas(tmp_path, motores, llamadas):
    motores(2)
    res = reflex_mod.reflexionar(
        root=str(Path(__file__).resolve().parents[1]),
        workspace=str(tmp_path),
        tema="La ética post-celular y las mitocondrias",
        max_oraculos=2,
    )
    documento = Path(res["documento"])
    assert documento.exists()
    texto = documento.read_text(encoding="utf-8")
    assert (
        "# Reflexión del Concilio — La ética post-celular y las mitocondrias" in texto
    )
    assert "## Lectura Economic — motor0/modelo-motor0" in texto
    assert "## Lectura Social — motor1/modelo-motor1" in texto
    assert "## Síntesis" in texto
    assert "firma T13 por sección" in texto
    assert res["caracteres"] > 0
    manifiesto = json.loads(Path(res["manifiesto"]).read_text(encoding="utf-8"))
    assert manifiesto["tema"].startswith("La ética post-celular")
    assert len(manifiesto["firmas"]) == 2


def test_un_motor_caido_no_se_lleva_la_ronda(tmp_path, motores, llamadas):
    motores(2)
    llamadas["estado"]["fallar_en"] = 2  # el segundo documento falla
    res = reflex_mod.reflexionar(
        root=str(Path(__file__).resolve().parents[1]),
        workspace=str(tmp_path),
        tema="El cerebro digitalizado de la mosca",
        max_oraculos=2,
    )
    assert Path(res["documento"]).exists()
    assert len(res["abstenciones"]) >= 1
    assert len(res["firmas"]) == 1


def test_sin_tema_no_hay_ronda(tmp_path, motores):
    motores(1)
    with pytest.raises(ValueError):
        reflex_mod.reflexionar(workspace=str(tmp_path), tema="   ")


def test_sin_motores_no_hay_ronda(tmp_path, motores):
    motores(0)
    with pytest.raises(RuntimeError):
        reflex_mod.reflexionar(workspace=str(tmp_path), tema="un tema cualquiera")


def test_la_sintesis_es_opcional(tmp_path, motores, llamadas):
    motores(1)
    res = reflex_mod.reflexionar(
        root=str(Path(__file__).resolve().parents[1]),
        workspace=str(tmp_path),
        tema="Tema sin síntesis",
        max_oraculos=1,
        sintetizar=False,
    )
    texto = Path(res["documento"]).read_text(encoding="utf-8")
    assert "## Síntesis" not in texto
    assert res["sintesis"] is False
