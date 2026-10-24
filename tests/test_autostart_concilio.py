# -*- coding: utf-8 -*-
"""El arranque del Concilio avisa por correo solo si hay que decidir.

Regla del 23-10-2026: el ciclo corre al iniciar sesión y, al terminar bien,
dispara `notificar --send --si-importante`. Si no hay nada urgente no envía
nada; si el ciclo falló, tampoco molesta. El aviso no puede depender de que el
custodio se acuerde de mirar.
"""

import scripts.autostart_concilio as auto


class _Resultado:
    def __init__(self, returncode=0):
        self.returncode = returncode


def _preparar(tmp_path, monkeypatch, returncode=0):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    ws = repo / "scratch" / "concilio"
    ws.mkdir(parents=True)
    monkeypatch.setattr(auto, "REPO", repo)
    monkeypatch.setattr(auto, "WORKSPACE", ws)
    monkeypatch.setattr(auto, "CONTROL", ws / "control.json")
    monkeypatch.setattr(auto, "LOCK", ws / "concilio.lock")
    monkeypatch.setattr(auto, "PY", "python")
    monkeypatch.setattr(auto, "_last_cycle_age_hours", lambda: 99.0)
    llamadas = []

    def _run(cmd, **kwargs):
        llamadas.append([str(parte) for parte in cmd])
        return _Resultado(returncode)

    monkeypatch.setattr(auto.subprocess, "run", _run)
    return ws, llamadas


def test_tras_un_ciclo_ok_el_digest_sale(tmp_path, monkeypatch):
    ws, llamadas = _preparar(tmp_path, monkeypatch)
    assert auto.main() == 0
    assert any("ciclo" in cmd for cmd in llamadas)
    avisos = [cmd for cmd in llamadas if "notificar" in cmd]
    assert avisos, "el arranque debe disparar el aviso"
    assert "--dry-run" not in avisos[0], "el digest sale de verdad, no en simulación"


def test_un_ciclo_fallido_no_avisa(tmp_path, monkeypatch):
    ws, llamadas = _preparar(tmp_path, monkeypatch, returncode=1)
    assert auto.main() == 1
    assert not any("notificar" in cmd for cmd in llamadas)
