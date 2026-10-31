# -*- coding: utf-8 -*-
"""La regla del correo: avisar solo cuando hay algo que decidir.

El custodio quiere entrar y ver commits, no un correo por cada opinión de un
oráculo. Pero hay cinco cosas que una máquina no debe decidir sola y que este
módulo nombra: decisión vencida, quórum caído, veto axiomático, propuesta que
toca la ley y silencio del Concilio.
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path

import scripts.concilio as cli
from maxocontracts.concilio.importancia import evaluar

AHORA = time.mktime(datetime(2026, 10, 23, 12, 0, 0).timetuple())


def _ciclo(ws, cycle_id, *, ejecutable=False, quorum_ok=True, agenda="", edad_dias=0):
    directorio = Path(ws) / "cycles" / cycle_id
    directorio.mkdir(parents=True, exist_ok=True)
    (directorio / "ciclo.json").write_text(
        json.dumps(
            {
                "cycle_id": cycle_id,
                "ejecutable": ejecutable,
                "dry_run": False,
                "oraculos": ["Economic", "Social"],
                "quorum_ok": quorum_ok,
                "consensus": 1.0 if ejecutable else 0.4,
                "git_head": "97db7f1",
            }
        ),
        encoding="utf-8",
    )
    if agenda:
        (directorio / "agenda_votada.md").write_text(agenda, encoding="utf-8")
    if edad_dias:
        # La edad se mide contra AHORA, no contra el reloj real: si el fixture
        # usara time.time(), el test caducaría solo al alejarse la fecha de la
        # sesión (el 31-10 un ciclo de 13 días quedaba ANTERIOR a AHORA=23-10 y
        # el aviso de silencio no saltaba). El fixture debe expresar "este ciclo
        # tiene 13 días a la fecha de la evaluación", no "13 días desde hoy".
        cuando = AHORA - edad_dias * 86_400
        os.utime(directorio, (cuando, cuando))
    return directorio


def test_sin_ciclos_no_hay_nada_que_avisar(tmp_path):
    aviso = evaluar(str(tmp_path), ahora=AHORA)
    assert aviso["importante"] is False
    assert aviso["motivos"] == []


def test_un_ciclo_vencido_pide_decision(tmp_path):
    ws = str(tmp_path)
    _ciclo(ws, "ciclo-20261018-120000-aaaaaa", ejecutable=True)  # 5 días
    aviso = evaluar(ws, ahora=AHORA)
    assert aviso["importante"] is True
    assert "esperan tu decisión" in aviso["motivos"][0]
    assert aviso["dias_cierre_automatico"] > aviso["dias_espera_aviso"]


def test_un_ciclo_reciente_no_despierta_a_nadie(tmp_path):
    ws = str(tmp_path)
    _ciclo(ws, "ciclo-20261022-120000-bbbbbb", ejecutable=True)  # 1 día
    assert evaluar(ws, ahora=AHORA)["importante"] is False


def test_dos_ciclos_sin_quorum_avisan(tmp_path):
    ws = str(tmp_path)
    _ciclo(ws, "ciclo-20261021-120000-111111", quorum_ok=False)
    _ciclo(ws, "ciclo-20261022-120000-222222", quorum_ok=False)
    _ciclo(ws, "ciclo-20261023-120000-333333", quorum_ok=True)
    aviso = evaluar(ws, ahora=AHORA)
    assert aviso["importante"] is True
    assert any("quórum" in m for m in aviso["motivos"])


def test_el_veto_axiomatico_avisa_aunque_todo_este_en_cola(tmp_path):
    ws = str(tmp_path)
    _ciclo(
        ws,
        "ciclo-20261023-120000-444444",
        agenda="### Dissident\n- **Algo** — voto: approve\n  - AVA: RECHAZO AXIOMÁTICO\n",
    )
    aviso = evaluar(ws, ahora=AHORA)
    assert any("rechazo axiomático" in m.lower() for m in aviso["motivos"])


def test_una_propuesta_que_toca_la_ley_avisa(tmp_path):
    ws = str(tmp_path)
    _ciclo(
        ws,
        "ciclo-20261023-120000-555555",
        ejecutable=True,
        agenda=(
            "## Elegidas (orden de prioridad)\n"
            "1. Cambiar el axioma 0 para permitir daño reversible — approve (90%)\n"
        ),
    )
    aviso = evaluar(ws, ahora=AHORA)
    assert any("ley del sistema" in m for m in aviso["motivos"])


def test_el_silencio_tambien_es_noticia(tmp_path):
    ws = str(tmp_path)
    _ciclo(ws, "ciclo-20261010-120000-666666", edad_dias=13)
    aviso = evaluar(ws, ahora=AHORA)
    assert any("sin correr" in m for m in aviso["motivos"])


def test_el_digest_abre_con_lo_que_requiere_decision(tmp_path):
    ws = str(tmp_path)
    _ciclo(ws, "ciclo-20261018-120000-aaaaaa", ejecutable=True)
    asunto, cuerpo = cli.construir_digest(ws)
    assert "REQUIERE" in asunto
    assert cuerpo.splitlines()[2].startswith("REQUIERE TU DECISIÓN")
    assert "concilio.py decidir" in cuerpo


def test_notificar_si_importante_no_envia_cuando_no_hay_nada(tmp_path):
    ws = str(tmp_path)
    _ciclo(ws, "ciclo-20261022-120000-bbbbbb")  # reciente, en cola, sin agenda
    codigo = cli.main(["--workspace", ws, "notificar", "--si-importante", "--send"])
    assert codigo == 0
    log = (Path(ws) / "notificaciones.log").read_text(encoding="utf-8")
    assert "skipped_no_importante" in log
