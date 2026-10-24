# -*- coding: utf-8 -*-
"""Digest del Concilio → correo (scripts/concilio.py notificar).

Auditoría Mimo (15-10-2026): Max habilitó el correo de la Maxocracia como
canal informativo. Regla del 23-10-2026: el correo deja de ser solo
informativo — abre con «REQUIERE TU DECISIÓN» cuando hay algo que una máquina
no debe decidir sola (decisión vencida, quórum caído, veto axiomático,
propuesta que toca la ley, silencio). Sigue con dry-run por defecto: nada sale
por correo sin --send explícito.
"""

import json
from types import SimpleNamespace

import scripts.concilio as cli


def _sembrar(ws, *, ejecutable=True):
    ws.mkdir(parents=True, exist_ok=True)
    ciclo = ws / "cycles" / "ciclo-20261015-120000-bbbbbb"
    ciclo.mkdir(parents=True)
    (ciclo / "ciclo.json").write_text(
        json.dumps(
            {
                "cycle_id": "ciclo-20261015-120000-bbbbbb",
                "ejecutable": ejecutable,
                "oraculos": ["Economic", "Social"],
                "consensus": 1.0,
            }
        ),
        encoding="utf-8",
    )
    return ciclo


def _mailer_falso(envios):
    def send_email(para, asunto, cuerpo):
        envios.append({"para": para, "asunto": asunto, "cuerpo": cuerpo})
        return True

    return SimpleNamespace(send_email=send_email)


def test_construir_digest_refleja_estado_y_pendientes(tmp_path):
    ws = tmp_path
    _sembrar(ws)  # ciclo del 15-10: al 23-10 ya pasó el plazo de aviso (3 días)
    cli.Control(ws).mensaje("directiva de prueba")
    asunto, cuerpo = cli.construir_digest(str(ws))
    assert "directivas en cola: 1" in cuerpo
    assert "Cierres F5 pendientes: 1" in cuerpo
    assert "ciclo-20261015-120000-bbbbbb" in cuerpo
    assert "EJECUTABLE" in cuerpo
    assert "REQUIERE TU DECISIÓN" in cuerpo  # pide decisión: el ciclo venció
    assert "concilio.py decidir" in cuerpo
    assert "REQUIERE" in asunto
    assert "digest" in asunto and "activa" in asunto


def test_el_digest_sin_nada_urgente_sigue_siendo_informativo(tmp_path):
    ws = tmp_path
    _sembrar(ws, ejecutable=False)  # en cola: no espera decisión
    asunto, cuerpo = cli.construir_digest(str(ws))
    assert "no requiere acción" in cuerpo
    assert "REQUIERE" not in asunto


def test_notificar_dry_run_no_toca_el_correo(tmp_path, capsys, monkeypatch):
    ws = tmp_path
    _sembrar(ws)

    def _no_cargar():
        raise AssertionError("el dry-run no debe cargar el mailer")

    monkeypatch.setattr(cli, "_cargar_mailer", _no_cargar)
    rc = cli.main(["--workspace", str(ws), "notificar", "--dry-run"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Cierres F5 pendientes: 1" in out
    assert "[dry-run]" in out
    log = (ws / "notificaciones.log").read_text(encoding="utf-8")
    assert '"estado": "dry_run"' in log


def test_notificar_envia_por_defecto(tmp_path, monkeypatch):
    """El correo está activo por defecto: sin flags, el digest sale."""
    ws = tmp_path
    _sembrar(ws)
    envios = []
    monkeypatch.setattr(cli, "_cargar_mailer", lambda: _mailer_falso(envios))
    monkeypatch.setenv("CONCILIO_NOTIFY_TO", "max@prueba.test")
    monkeypatch.delenv("CONCILIO_NOTIFICAR", raising=False)
    rc = cli.main(["--workspace", str(ws), "notificar"])
    assert rc == 0
    assert envios, "el digest debe salir sin pedir --send"


def test_el_modo_nunca_apaga_el_correo(tmp_path, monkeypatch):
    ws = tmp_path
    _sembrar(ws)
    monkeypatch.setenv("CONCILIO_NOTIFICAR", "nunca")

    def _no_cargar():
        raise AssertionError("modo nunca no debe cargar el mailer")

    monkeypatch.setattr(cli, "_cargar_mailer", _no_cargar)
    assert cli.main(["--workspace", str(ws), "notificar"]) == 0


def test_notificar_send_envia_al_destino(tmp_path, capsys, monkeypatch):
    ws = tmp_path
    _sembrar(ws)
    envios = []
    monkeypatch.setattr(cli, "_cargar_mailer", lambda: _mailer_falso(envios))
    rc = cli.main(
        ["--workspace", str(ws), "notificar", "--send", "--para", "max@prueba.test"]
    )
    assert rc == 0
    assert envios and envios[0]["para"] == "max@prueba.test"
    assert "1 cierres F5" in envios[0]["asunto"]  # el conteo va en el asunto
    assert "Cierres F5 pendientes: 1" in envios[0]["cuerpo"]
    log = (ws / "notificaciones.log").read_text(encoding="utf-8")
    assert '"estado": "sent"' in log


def test_notificar_send_sin_destino_no_envia(tmp_path, capsys, monkeypatch):
    ws = tmp_path
    _sembrar(ws)
    # Sin ninguna de las tres: ni destino explícito, ni remitente configurado.
    monkeypatch.delenv("CONCILIO_NOTIFY_TO", raising=False)
    monkeypatch.delenv("MAIL_DEFAULT_SENDER", raising=False)
    monkeypatch.delenv("MAIL_USERNAME", raising=False)

    def _no_cargar():
        raise AssertionError("sin destinatario no se debe cargar el mailer")

    monkeypatch.setattr(cli, "_cargar_mailer", _no_cargar)
    rc = cli.main(["--workspace", str(ws), "notificar", "--send"])
    assert rc == 2
    log = (ws / "notificaciones.log").read_text(encoding="utf-8")
    assert '"estado": "skipped"' in log


def test_notificar_usa_variable_de_entorno_como_destino(tmp_path, monkeypatch):
    ws = tmp_path
    _sembrar(ws)
    envios = []
    monkeypatch.setenv("CONCILIO_NOTIFY_TO", "custodio@maxocracia.test")
    monkeypatch.setattr(cli, "_cargar_mailer", lambda: _mailer_falso(envios))
    rc = cli.main(["--workspace", str(ws), "notificar", "--send"])
    assert rc == 0
    assert envios[0]["para"] == "custodio@maxocracia.test"


def test_sin_destino_el_custodio_se_escribe_a_si_mismo(tmp_path, monkeypatch):
    """Avisar no debe depender de recordar una variable más: cae al remitente."""
    ws = tmp_path
    _sembrar(ws)
    monkeypatch.delenv("CONCILIO_NOTIFY_TO", raising=False)
    monkeypatch.delenv("MAIL_DEFAULT_SENDER", raising=False)
    monkeypatch.setenv("MAIL_USERNAME", "max@maxocracia.test")
    envios = []
    monkeypatch.setattr(cli, "_cargar_mailer", lambda: _mailer_falso(envios))
    rc = cli.main(["--workspace", str(ws), "notificar", "--send"])
    assert rc == 0
    assert envios[0]["para"] == "max@maxocracia.test"
