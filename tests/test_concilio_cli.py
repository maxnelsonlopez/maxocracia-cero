# -*- coding: utf-8 -*-
"""Tests del status del CLI del Concilio (scripts/concilio.py).

Guardián de la auditoría Mimo (13-10-2026): `status` decía OCUPADO solo
porque el archivo del lock existía — un ciclo muerto a las 6:56 parecía
"en marcha" 8 horas después. Ahora consulta el PID como hace el motor.
"""

import json
import os
import time
from pathlib import Path

import pytest

import scripts.concilio as cli


def _escribir_lock(ws: Path, pid: int, ts=None):
    ws.mkdir(parents=True, exist_ok=True)
    lock = ws / "concilio.lock"
    lock.write_text(
        json.dumps({"pid": pid, "ts": ts or time.time()}), encoding="utf-8"
    )
    return lock


def test_lock_libre(tmp_path):
    assert cli._lock_estado(tmp_path / "no-existe.lock") == "libre"


def test_lock_ocupado_con_pid_vivo(tmp_path):
    """El lock del propio proceso (vivo y fresco) se reporta OCUPADO."""
    lock = _escribir_lock(tmp_path, os.getpid())
    estado = cli._lock_estado(lock)
    assert estado.startswith("OCUPADO")
    assert str(os.getpid()) in estado


def test_lock_huerfano_pid_muerto(tmp_path):
    """Un lock con PID muerto es huérfano, no OCUPADO (lección 13-10)."""
    lock = _escribir_lock(tmp_path, 999_999_999)
    estado = cli._lock_estado(lock)
    assert "huérfano" in estado
    assert "pid muerto" in estado


def test_lock_huerfano_viejo(tmp_path):
    """Un lock con PID vivo pero más viejo que 6h también es huérfano."""
    lock = _escribir_lock(tmp_path, os.getpid())
    viejo = time.time() - (7 * 3600)
    os.utime(lock, (viejo, viejo))
    assert "huérfano" in cli._lock_estado(lock)


def test_lock_ilegible_es_huerfano(tmp_path):
    ws = tmp_path
    ws.mkdir(parents=True, exist_ok=True)
    lock = ws / "concilio.lock"
    lock.write_text("esto no es json", encoding="utf-8")
    assert "huérfano" in cli._lock_estado(lock)
