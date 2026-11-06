# -*- coding: utf-8 -*-
"""Guardianes del preflight: lo que no puede estar mal el día de abrir.

El auditor es una función pura sobre un diccionario, así que se prueba sin
arrancar servidores. Los dos casos que importan: una configuración sana no
puede dar FALLA, y cada error de despliegue conocido tiene que dar la suya.
"""

from __future__ import annotations

import pytest

from scripts import preflight


def sanos(**cambios):
    datos = {
        "produccion": True,
        "secret_key": "x" * 40,
        "debug": False,
        "log_json": True,
        "workers": 4,
        "limiter_storage": "redis://localhost:6379/0",
        "journal_mode": "wal",
        "busy_timeout": 5000,
        "max_content_mb": 8,
        "cookie_secure": True,
        "respaldo_dias": 1.0,
    }
    datos.update(cambios)
    return datos


def fallas(hallazgos):
    return [h for h in hallazgos if h["nivel"] == "FALLA"]


def test_una_configuracion_sana_no_da_fallas():
    assert fallas(preflight.auditar(sanos())) == []


@pytest.mark.parametrize(
    "cambio",
    [
        {"secret_key": ""},
        {"debug": True},
        {"workers": 4, "limiter_storage": "memory://"},
        {"journal_mode": "delete"},
        {"max_content_mb": 0},
        {"cookie_secure": False},
    ],
)
def test_cada_error_de_despliegue_da_su_falla(cambio):
    assert fallas(preflight.auditar(sanos(**cambio))), cambio


@pytest.mark.parametrize(
    "cambio",
    [
        {"secret_key": "corta"},
        {"produccion": False},
        {"busy_timeout": 0},
        {"respaldo_dias": None},
        {"respaldo_dias": 9.0},
        {"log_json": False},
        {"workers": 1, "limiter_storage": "memory://"},
    ],
)
def test_lo_que_no_es_fatal_avisa(cambio):
    hallazgos = preflight.auditar(sanos(**cambio))
    assert fallas(hallazgos) == []
    assert any(h["nivel"] == "AVISO" for h in hallazgos), cambio


def test_cada_hallazgo_trae_area_y_mensaje():
    for hallazgo in preflight.auditar(sanos()):
        assert hallazgo["area"]
        assert hallazgo["mensaje"]


def test_el_cli_sale_uno_si_hay_falla(monkeypatch, capsys):
    monkeypatch.setattr(preflight, "_datos", lambda db_path=None: sanos(secret_key=""))
    assert preflight.main(["--json"]) == 1
    assert "FALLA" in capsys.readouterr().out


def test_el_cli_sale_cero_si_todo_esta_bien(monkeypatch, capsys):
    monkeypatch.setattr(preflight, "_datos", lambda db_path=None: sanos())
    assert preflight.main([]) == 0
    assert "0 falla(s)" in capsys.readouterr().out


def test_sqlite_aplica_wal_y_timeout_en_cada_conexion(app):
    """La concurrencia no se confía a la suerte: se aplica en get_db."""
    with app.app_context():
        from app.utils import get_db

        conn = get_db()
        modo = conn.execute("PRAGMA journal_mode").fetchone()[0]
        timeout = conn.execute("PRAGMA busy_timeout").fetchone()[0]
    assert str(modo).lower() == "wal"
    assert timeout >= 5000
