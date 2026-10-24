# -*- coding: utf-8 -*-
"""Tests de la memoria causal y la verificación determinista (Aster, v0.2).

La conversión de autonomía en aprendizaje verificable: hipótesis →
evidencia → decisión (ratify|revoke|queue) → memoria que alimenta el
siguiente F2.
"""

from types import SimpleNamespace

import pytest

from maxocontracts.concilio import (
    VALID_DECISIONS,
    RegistroAprendizajeError,
    canon as canon_mod,
    cierres_pendientes,
    evidencia_determinista,
    leer_aprendizajes,
    leer_desacuerdos,
    metricas_aprendizaje,
    registrar_aprendizaje,
    registrar_desacuerdo,
    verificacion as verif_mod,
)
from maxocontracts.concilio.memoria import (
    FICHA,
    FICHA_DESACUERDOS,
    leer_memoria_destilada,
    sintetizar_memoria,
)


def _registro(workspace, decision="ratify", outcome="mejoró el flujo"):
    return registrar_aprendizaje(
        workspace,
        {
            "cycle_id": "ciclo-test",
            "candidate_id": "cand-1",
            "hypothesis": "Creemos que A mejorará B bajo condiciones C",
            "expected_signal": "suite verde y menos llamadas",
            "decision": decision,
            "outcome": outcome,
            "next_hypothesis": "probar A+B",
            "changed_mind": ["Economic cambió de opinión con la evidencia"],
        },
    )


def test_memoria_roundtrip_y_orden(tmp_path):
    ws = str(tmp_path)
    _registro(ws, outcome="primero")
    _registro(ws, decision="queue", outcome="segundo")
    registros = leer_aprendizajes(ws, n=2)
    assert len(registros) == 2
    assert registros[-1]["decision"] == "queue"
    assert registros[0]["hypothesis"].startswith("Creemos")
    # n limita
    assert len(leer_aprendizajes(ws, n=1)) == 1
    assert (tmp_path / FICHA).exists()


def test_memoria_rechaza_decision_invalida(tmp_path):
    with pytest.raises(RegistroAprendizajeError, match="decision inválida"):
        _registro(str(tmp_path), decision="quizás")


def test_memoria_rechaza_registro_incompleto(tmp_path):
    with pytest.raises(RegistroAprendizajeError, match="campo obligatorio"):
        registrar_aprendizaje(str(tmp_path), {"cycle_id": "x"})


def test_agenda_incluye_aprendizajes_previos(tmp_path):
    """El siguiente F2 ve la memoria: el bucle causal queda cerrado."""
    repo = tmp_path / "repo"
    (repo / "docs").mkdir(parents=True)
    (repo / "docs" / "SESION_NEXT_PROMPT.md").write_text(
        "## 4. Pendientes priorizados\n\n0. Tarea A\n", encoding="utf-8"
    )
    ws = tmp_path / "ws"
    ws.mkdir()
    _registro(str(ws), outcome="A no produjo mejora medible")
    agenda = canon_mod.read_agenda(str(repo), workspace=str(ws))
    assert "Memoria del Concilio" in agenda
    assert "A no produjo mejora medible" in agenda


def test_corpus_incluye_indice_si_existe(tmp_path):
    """La hipótesis que el Concilio escribió: el índice entra a F1."""
    repo = tmp_path / "repo"
    (repo / "docs" / "architecture").mkdir(parents=True)
    (repo / "docs" / "architecture" / "mapa_coherencia_ola4.md").write_text(
        "# Mapa\nINV1 gamma >= 1\n", encoding="utf-8"
    )
    ws = tmp_path / "ws"
    ws.mkdir()
    sin_indice = canon_mod.read_canon(str(repo), workspace=str(ws))
    assert "INDICE NAVEGABLE" not in sin_indice

    (ws / "canon_index.md").write_text(
        "# Índice navegable del canon\n## Teoría\n- idea.md · 100 caracteres\n",
        encoding="utf-8",
    )
    con_indice = canon_mod.read_canon(str(repo), workspace=str(ws))
    assert "INDICE NAVEGABLE" in con_indice
    assert "Índice navegable del canon" in con_indice


def test_memoria_de_desacuerdos_anti_amnesia(tmp_path):
    """Aster §4ª dimensión: la objeción histórica se conserva y se recupera."""
    ws = str(tmp_path)
    registrar_desacuerdo(
        ws,
        {
            "cycle_id": "ciclo-1",
            "question": "¿Optimizar A o B?",
            "discarded_alternative": "Optimizar A",
            "defended_by": "Aster",
            "reason": "A no produjo mejora medible",
            "evidence": "suite 968/968 sin cambio de rendimiento",
        },
    )
    with pytest.raises(RegistroAprendizajeError):
        registrar_desacuerdo(ws, {"question": "incompleto"})
    objs = leer_desacuerdos(ws)
    assert len(objs) == 1
    assert objs[0]["discarded_alternative"] == "Optimizar A"
    assert (tmp_path / FICHA_DESACUERDOS).exists()

    # la agenda del siguiente ciclo la ve ("esto ya se intentó")
    repo = tmp_path / "repo2"
    (repo / "docs").mkdir(parents=True)
    (repo / "docs" / "SESION_NEXT_PROMPT.md").write_text(
        "## 4. Pendientes priorizados\n\n0. Tarea A\n", encoding="utf-8"
    )
    agenda = canon_mod.read_agenda(str(repo), workspace=ws)
    assert "Objeciones históricas" in agenda
    assert "no re-proponer" in agenda.lower()


def test_metricas_aprendizaje_son_observacion_no_meta(tmp_path):
    ws = str(tmp_path)
    _registro(ws, decision="ratify", outcome="mejoró el flujo")
    _registro(ws, decision="revoke", outcome="no funcionó")
    _registro(ws, decision="queue")
    m = metricas_aprendizaje(ws)
    assert m["total"] == 3
    assert m["por_decision"]["ratify"] == 1
    assert m["reversal_rate"] == pytest.approx(0.333, abs=0.001)
    assert (
        m["valid_learnings_per_cycle_provisional"] == 1
    )  # ratify + hipótesis + outcome
    assert "latencia epistemológica" in m["advertencia"]
    # señales, no objetivos: la métrica lo dice explícitamente
    assert "no objetivos" in m["advertencia"]


# --- Verificación determinista (F4) ---


def _fake_run(captured):
    def run(cmd, cwd="", timeout=0):
        captured.append((cmd, cwd))
        if cmd[0] == "git":
            out = "3 files changed, 42 insertions(+), 7 deletions(-)\n"
            return SimpleNamespace(stdout=out, returncode=0)
        out = "968 passed in 100.0s\n"
        return SimpleNamespace(stdout=out, stderr="", returncode=0)

    return run


def test_evidencia_determinista_pytest_y_diff(monkeypatch, tmp_path):
    captured = []
    monkeypatch.setattr(verif_mod, "_run", _fake_run(captured))
    ev = evidencia_determinista(str(tmp_path), base_commit="abc1234")
    assert ev["tests"] == {
        "ran": True,
        "status": "pass",
        "total": 968,
        "failed": 0,
        "duration_s": pytest.approx(0.0, abs=2),
    }
    assert ev["diff"] == {"files_changed": 3, "insertions": 42, "deletions": 7}
    # la suite se ejecuta con el python del venv del repo
    assert captured[0][0][-1] == "-q"


def test_evidencia_determinista_suite_roja(monkeypatch, tmp_path):
    def run(cmd, cwd="", timeout=0):
        if cmd[0] == "git":
            return SimpleNamespace(stdout="", returncode=0)
        return SimpleNamespace(stdout="1 failed, 5 passed", stderr="", returncode=1)

    monkeypatch.setattr(verif_mod, "_run", run)
    ev = evidencia_determinista(str(tmp_path))
    assert ev["tests"]["status"] == "fail"
    assert ev["tests"]["failed"] == 1


def test_evidencia_determinista_sobrevive_a_errores(monkeypatch, tmp_path):
    def boom(cmd, cwd="", timeout=0):
        raise OSError("venv roto")

    monkeypatch.setattr(verif_mod, "_run", boom)
    ev = evidencia_determinista(str(tmp_path))
    assert ev["tests"]["ran"] is False
    assert ev["tests"]["status"] == "fail"


def test_validador_de_decisiones_tiene_tres_estados():
    assert VALID_DECISIONS == {"ratify", "revoke", "queue"}


def _handoff_minimo(repo):
    (repo / "docs").mkdir(parents=True, exist_ok=True)
    (repo / "docs" / "SESION_NEXT_PROMPT.md").write_text(
        "## 4. Pendientes priorizados\n\n0. Tarea A\n", encoding="utf-8"
    )


def test_destilado_cubre_toda_la_memoria_y_es_determinista(tmp_path):
    """El destilado digiere TODO (no los últimos 5) y es reproducible."""
    from maxocontracts.concilio.memoria import (
        leer_memoria_destilada,
        sintetizar_memoria,
    )

    ws = str(tmp_path)
    for i in range(7):
        _registro(ws, outcome=f"hallazgo número {i}")
    _registro(ws, decision="revoke", outcome="A empeoró el flujo")
    _registro(ws, decision="queue", outcome="sin evidencia aún")
    registrar_desacuerdo(
        ws,
        {
            "question": "¿Optimizar A o B?",
            "discarded_alternative": "Optimizar A",
            "defended_by": "Aster",
            "reason": "A no produjo mejora",
        },
    )
    ruta = sintetizar_memoria(ws)
    assert ruta.exists()
    destilado = leer_memoria_destilada(ws)
    assert "cobertura: 9 aprendizajes · 1 desacuerdos" in destilado
    assert "hallazgo número 0" in destilado  # lo viejo no se cae por edad
    assert "hallazgo número 6" in destilado
    assert "Revocadas" in destilado and "Abiertas" in destilado
    assert "Optimizar A" in destilado
    assert len(destilado) <= 3_000
    # determinista: dos síntesis, mismo texto
    sintetizar_memoria(ws)
    assert leer_memoria_destilada(ws) == destilado


def test_el_destilado_comprime_en_vez_de_recortarse(tmp_path):
    """Con memoria grande el destilado comprime y declara lo que resume.

    El 23-10-2026, con 24 fichas, el destilado pasó de 3.000 y terminó con
    «[destilado recortado]»: el perfil esencial marcaba C1 degradada y el
    Concilio leía memoria amputada. La regla ahora es comprimir por tramos
    (fichas más cortas, cola viva en detalle) y contar lo que queda fuera.
    """
    ws = str(tmp_path)
    for i in range(24):
        registrar_aprendizaje(
            ws,
            {
                "cycle_id": f"ciclo-202610{i % 9 + 10}-120000-{i:06d}",
                "candidate_id": f"cand-{i}",
                "hypothesis": f"hipótesis {i} " + "x" * 90,
                "decision": "ratify",
                "outcome": f"resultado {i} " + "y" * 90,
            },
        )
    sintetizar_memoria(ws)
    destilado = leer_memoria_destilada(ws)
    assert destilado
    assert len(destilado) <= 3_000
    assert "recortado" not in destilado
    assert "íntegras en aprendizaje.jsonl" in destilado


def test_agenda_prefiere_el_destilado_fresco(tmp_path):
    """Con destilado fresco, la ventana queda jubilada."""
    from maxocontracts.concilio.memoria import sintetizar_memoria

    repo = tmp_path / "repo"
    _handoff_minimo(repo)
    ws = tmp_path / "ws"
    ws.mkdir()
    _registro(str(ws), outcome="A no produjo mejora medible")
    sintetizar_memoria(str(ws))
    agenda = canon_mod.read_agenda(str(repo), workspace=str(ws))
    assert "Memoria destilada del Concilio" in agenda
    assert "A no produjo mejora medible" in agenda
    assert "APRENDIZAJE 1" not in agenda  # la ventana queda jubilada


def test_destilado_rancio_devuelve_la_ventana(tmp_path):
    """Si se registró algo tras sintetizar, el destilado no se cita."""
    from maxocontracts.concilio.memoria import (
        leer_memoria_destilada,
        sintetizar_memoria,
    )

    repo = tmp_path / "repo"
    _handoff_minimo(repo)
    ws = tmp_path / "ws"
    ws.mkdir()
    _registro(str(ws), outcome="viejo pero vigente")
    sintetizar_memoria(str(ws))
    _registro(str(ws), outcome="recién llegado")
    assert leer_memoria_destilada(str(ws)) == ""
    agenda = canon_mod.read_agenda(str(repo), workspace=str(ws))
    assert "Memoria del Concilio" in agenda  # ventana heredada
    assert "recién llegado" in agenda


# --- Cierres F5 pendientes (auditoría Mimo 15-10-2026) ---
# El bucle quedó abierto desde el 09-09: ciclos EJECUTABLEs sin `decidir`.


def _sembrar_ciclo(ws, cycle_id, ejecutable=True, dry_run=False):
    import json as _json

    ciclo = ws / "cycles" / cycle_id
    ciclo.mkdir(parents=True)
    (ciclo / "ciclo.json").write_text(
        _json.dumps(
            {
                "cycle_id": cycle_id,
                "ejecutable": ejecutable,
                "dry_run": dry_run,
                "oraculos": ["Economic", "Social"],
                "consensus": 1.0,
            }
        ),
        encoding="utf-8",
    )


def test_cierres_pendientes_lista_ejecutables_sin_decidir(tmp_path):
    ws = tmp_path
    _sembrar_ciclo(ws, "ciclo-20261001-000000-aaaaaa")
    _sembrar_ciclo(ws, "ciclo-20261002-000000-bbbbbb", ejecutable=False)
    _sembrar_ciclo(ws, "ciclo-20261003-000000-cccccc", dry_run=True)
    pend = cierres_pendientes(str(ws))
    assert [p["cycle_id"] for p in pend] == ["ciclo-20261001-000000-aaaaaa"]
    assert pend[0]["oraculos"] == ["Economic", "Social"]


def test_cierres_pendientes_desaparece_con_decision_f5(tmp_path):
    ws = tmp_path
    _sembrar_ciclo(ws, "ciclo-20261001-000000-aaaaaa")
    assert len(cierres_pendientes(str(ws))) == 1
    registrar_aprendizaje(
        str(ws),
        {
            "cycle_id": "ciclo-20261001-000000-aaaaaa",
            "candidate_id": "cand-1",
            "hypothesis": "A mejora B",
            "decision": "ratify",
            "outcome": "verificado",
        },
    )
    assert cierres_pendientes(str(ws)) == []


def test_cierres_pendientes_mas_recientes_primero_y_con_tope(tmp_path):
    ws = tmp_path
    for i in range(1, 4):
        _sembrar_ciclo(ws, f"ciclo-2026100{i}-000000-xxxxxx")
    pend = cierres_pendientes(str(ws), limite=2)
    assert len(pend) == 2
    assert pend[0]["cycle_id"] == "ciclo-20261003-000000-xxxxxx"
