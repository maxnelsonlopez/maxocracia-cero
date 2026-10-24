# -*- coding: utf-8 -*-
"""El cierre no opcional: un ciclo ejecutable vencido se registra solo.

Lo pidió el Concilio en tres ciclos seguidos (19, 20 y 23-10, hasta 95%):
si un ciclo EJECUTABLE pasa N días sin decisión F5, se cierra como «no
sabemos» con su evidencia. Estos guardianes protegen lo que el bucle abierto
de 39 días enseñó: saber que el cierre está pendiente no es cerrarlo.
"""

import json
import time
from datetime import datetime
from pathlib import Path

from maxocontracts.concilio.cycle import _dias_cierre
from maxocontracts.concilio.memoria import (
    CIERRE_DIAS_DEFAULT,
    cerrar_vencidos,
    ciclos_vencidos,
    cierres_automaticos,
    cierres_pendientes,
    leer_aprendizajes,
    leer_memoria_destilada,
    registrar_aprendizaje,
)

AHORA = time.mktime(datetime(2026, 10, 23, 12, 0, 0).timetuple())


def _escribir_ciclo(
    workspace,
    cycle_id,
    *,
    ejecutable=True,
    dry_run=False,
    oraculos=5,
    quorum_ok=True,
    consensus=1.0,
):
    directorio = Path(workspace) / "cycles" / cycle_id
    directorio.mkdir(parents=True, exist_ok=True)
    (directorio / "ciclo.json").write_text(
        json.dumps(
            {
                "cycle_id": cycle_id,
                "ejecutable": ejecutable,
                "dry_run": dry_run,
                "oraculos": [f"O{i}" for i in range(oraculos)],
                "quorum_ok": quorum_ok,
                "consensus": consensus,
                "git_head": "97db7f1",
            }
        ),
        encoding="utf-8",
    )
    return directorio


def test_un_ciclo_vencido_se_cierra_como_no_sabemos(tmp_path):
    ws = str(tmp_path)
    _escribir_ciclo(ws, "ciclo-20261013-120000-aaaaaa")  # 10 días
    vencidos = cerrar_vencidos(ws, dias=7, ahora=AHORA)
    assert [v["cycle_id"] for v in vencidos] == ["ciclo-20261013-120000-aaaaaa"]

    registros = leer_aprendizajes(ws, n=10)
    assert len(registros) == 1
    r = registros[0]
    assert r["decision"] == "queue"
    assert r["origen"] == "automatico"
    assert r["cycle_id"] == "ciclo-20261013-120000-aaaaaa"
    assert "no sabemos" in r["outcome"] or "Cierre automático" in r["outcome"]
    assert any("ciclo.json" in e for e in r["evidence"])
    assert cierres_pendientes(ws) == []


def test_un_ciclo_reciente_no_se_toca(tmp_path):
    ws = str(tmp_path)
    _escribir_ciclo(ws, "ciclo-20261021-120000-bbbbbb")  # 2 días
    assert cerrar_vencidos(ws, dias=7, ahora=AHORA) == []
    assert leer_aprendizajes(ws, n=10) == []


def test_el_cierre_es_idempotente(tmp_path):
    ws = str(tmp_path)
    _escribir_ciclo(ws, "ciclo-20261013-120000-aaaaaa")
    assert len(cerrar_vencidos(ws, dias=7, ahora=AHORA)) == 1
    assert cerrar_vencidos(ws, dias=7, ahora=AHORA) == []
    assert len(leer_aprendizajes(ws, n=10)) == 1


def test_no_cierra_lo_que_ya_tiene_decision(tmp_path):
    ws = str(tmp_path)
    ciclo = "ciclo-20261013-120000-aaaaaa"
    _escribir_ciclo(ws, ciclo)
    registrar_aprendizaje(
        ws,
        {
            "cycle_id": ciclo,
            "candidate_id": "algo",
            "hypothesis": "una decisión humana llegó tarde",
            "decision": "ratify",
        },
    )
    assert cerrar_vencidos(ws, dias=7, ahora=AHORA) == []


def test_no_cierra_ciclos_en_cola_ni_dry_run(tmp_path):
    ws = str(tmp_path)
    _escribir_ciclo(ws, "ciclo-20261013-120000-cccccc", ejecutable=False)
    _escribir_ciclo(ws, "ciclo-20261013-120000-dddddd", dry_run=True)
    assert ciclos_vencidos(ws, dias=7, ahora=AHORA) == []


def test_dry_run_no_escribe_nada(tmp_path):
    ws = str(tmp_path)
    _escribir_ciclo(ws, "ciclo-20261013-120000-aaaaaa")
    vencidos = cerrar_vencidos(ws, dias=7, ahora=AHORA, dry_run=True)
    assert len(vencidos) == 1
    assert leer_aprendizajes(ws, n=10) == []


def test_la_fecha_sale_del_id_no_del_mtime(tmp_path):
    """Un workspace restaurado conserva la edad real: el id manda sobre el mtime."""
    ws = str(tmp_path)
    directorio = _escribir_ciclo(ws, "ciclo-20200101-101010-viejo1")
    # mtime de hoy: si la función mirara el mtime, el ciclo parecería reciente.
    ahora_mtime = time.time()
    import os

    os.utime(directorio, (ahora_mtime, ahora_mtime))
    vencidos = ciclos_vencidos(ws, dias=7, ahora=AHORA)
    assert [v["cycle_id"] for v in vencidos] == ["ciclo-20200101-101010-viejo1"]


def test_el_cierre_destila_la_memoria(tmp_path):
    """Cerrar deja la memoria fresca: el ciclo siguiente lee reglas, no ventana."""
    ws = str(tmp_path)
    _escribir_ciclo(ws, "ciclo-20261013-120000-aaaaaa")
    cerrar_vencidos(ws, dias=7, ahora=AHORA)
    destilado = leer_memoria_destilada(ws)
    assert destilado.startswith("# Memoria destilada del Concilio")
    assert "cobertura: 1 aprendizajes" in destilado


def test_status_puede_nombrar_los_cierres_automaticos(tmp_path):
    ws = str(tmp_path)
    _escribir_ciclo(ws, "ciclo-20261013-120000-aaaaaa")
    cerrar_vencidos(ws, dias=7, ahora=AHORA)
    automaticos = cierres_automaticos(ws)
    assert len(automaticos) == 1
    assert automaticos[0]["origen"] == "automatico"


def test_el_plazo_se_configura_y_nunca_se_desactiva():
    """CONCILIO_CIERRE_DIAS ajusta el plazo; 0 o basura caen al default."""
    assert _dias_cierre({"CONCILIO_CIERRE_DIAS": "3"}) == 3
    assert _dias_cierre({"CONCILIO_CIERRE_DIAS": "no-es-numero"}) == CIERRE_DIAS_DEFAULT
    assert _dias_cierre({"CONCILIO_CIERRE_DIAS": "0"}) == CIERRE_DIAS_DEFAULT
    assert _dias_cierre({}) == CIERRE_DIAS_DEFAULT


def test_un_manifiesto_guardado_con_bom_no_se_ignora(tmp_path):
    """Notepad guarda con BOM: el ciclo no debe desaparecer en silencio.

    Un JSON con BOM hace fallar `json.loads` con ValueError; el bucle lo
    saltaba en silencio y el ciclo vencido nunca se cerraba ni se reportaba.
    """
    ws = str(tmp_path)
    directorio = Path(ws) / "cycles" / "ciclo-20261013-120000-aaaaaa"
    directorio.mkdir(parents=True)
    (directorio / "ciclo.json").write_text(
        json.dumps(
            {
                "cycle_id": "ciclo-20261013-120000-aaaaaa",
                "ejecutable": True,
                "dry_run": False,
                "oraculos": ["Economic"],
            }
        ),
        encoding="utf-8-sig",
    )
    assert len(ciclos_vencidos(ws, dias=7, ahora=AHORA)) == 1
    assert len(cerrar_vencidos(ws, dias=7, ahora=AHORA)) == 1
