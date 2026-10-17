# -*- coding: utf-8 -*-
"""Guardianes de la integración continua — la puerta de coherencia no se cae sola.

Lección del 17-10-2026: el Concilio pidió cinco veces (con 95% de acuerdo) que
la revisión de coherencia entre teoría y código fuera una puerta obligatoria de
la integración continua. Nunca se ejecutó, porque nadie cerraba el bucle de
decisiones. Estos tests impiden que la puerta se borre en silencio en el futuro.
"""

import sys
from pathlib import Path

from scripts import verificar_coherencia as coherencia

REPO = Path(__file__).resolve().parents[1]
FLUJO = REPO / ".github" / "workflows" / "ci.yml"


def test_la_integracion_continua_corre_la_coherencia_teoria_codigo():
    """Si alguien quita el paso, la teoría puede romperse sin que nadie avise."""
    texto = FLUJO.read_text(encoding="utf-8")
    assert (
        "verificar_coherencia.py" in texto
    ), "la integración continua dejó de verificar la coherencia entre teoría y código"


def test_la_puerta_de_coherencia_corre_antes_de_la_suite_completa():
    """Falla rápido y barato: la coherencia primero, la suite después."""
    lineas = FLUJO.read_text(encoding="utf-8").splitlines()
    posicion_coherencia = next(
        i for i, linea in enumerate(lineas) if "verificar_coherencia.py" in linea
    )
    posicion_suite = next(
        i for i, linea in enumerate(lineas) if "--cov-report=term" in linea
    )
    assert posicion_coherencia < posicion_suite


def test_el_interprete_prefiere_el_entorno_virtual_cuando_existe(tmp_path):
    """En Windows seguimos usando el entorno virtual del repositorio."""
    falso_repo = tmp_path / "repo"
    (falso_repo / ".venv" / "Scripts").mkdir(parents=True)
    falso_python = falso_repo / ".venv" / "Scripts" / "python.exe"
    falso_python.write_text("", encoding="utf-8")

    assert coherencia.interprete(falso_repo) == str(falso_python)


def test_el_interprete_cae_al_python_actual_sin_entorno_virtual(tmp_path):
    """En la integración continua (GNU/Linux) no hay .venv/Scripts y el comando
    debe seguir funcionando: el fallo era del intérprete, no de la coherencia."""
    repo_sin_entorno = tmp_path / "repo-linux"
    repo_sin_entorno.mkdir()

    assert coherencia.interprete(repo_sin_entorno) == sys.executable


def test_las_tres_comprobaciones_usan_el_interprete_resuelto(tmp_path, monkeypatch):
    """Ninguna comprobación puede quedarse con una ruta fija de Windows."""
    monkeypatch.setattr(coherencia, "interprete", lambda repo=None: "/usr/bin/python3")
    for _, comando in coherencia.checks_incluir(con_suite=False):
        assert comando[0] == "/usr/bin/python3"
