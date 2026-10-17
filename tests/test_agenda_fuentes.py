# -*- coding: utf-8 -*-
"""Las fuentes de la agenda del Concilio — cada una con su fecha.

Lo que estos tests protegen (17-10-2026): durante 39 días el Concilio propuso
cosas que ya estaban hechas porque su agenda era un documento escrito a mano y
su memoria estaba congelada. Leía una *descripción* del repositorio, no el
repositorio. La regla nueva: **ninguna fuente es obligatoria, y cada una dice su
edad** — así el Concilio puede trabajar con dos de tres y sabe cuánto fiarse.

Cada test usa su propio workspace vacío: leer la memoria real del repositorio
haría que la prueba dependiera de la máquina.
"""

import os
import subprocess
import time

from maxocontracts.concilio import canon as canon_mod


def _repo(tmp_path, con_git=False, asunto="feat(prueba): el ojo ve lo que se hizo"):
    repo = tmp_path / "repo"
    (repo / "docs").mkdir(parents=True)
    (repo / "docs" / "SESION_NEXT_PROMPT.md").write_text(
        "## 4. Pendientes priorizados\n\n0. Tarea que importa\n\n## 5. Historia\n",
        encoding="utf-8",
    )
    if con_git:
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True, timeout=30)
        subprocess.run(
            [
                "git",
                "-c",
                "user.email=prueba@maxocracia.test",
                "-c",
                "user.name=Prueba",
                "commit",
                "--allow-empty",
                "-q",
                "-m",
                asunto,
            ],
            cwd=repo,
            check=True,
            timeout=30,
        )
    return repo


def _workspace(tmp_path):
    ws = tmp_path / "ws"
    ws.mkdir(exist_ok=True)
    return ws


def _agenda(repo, ws):
    return canon_mod.read_agenda(str(repo), workspace=str(ws))


def test_la_agenda_incluye_lo_que_se_hizo_de_verdad(tmp_path):
    """Los ojos: el Concilio ve el último commit sin que nadie se lo cuente."""
    repo = _repo(tmp_path, con_git=True, asunto="feat(prueba): existe el índice")
    agenda = _agenda(repo, _workspace(tmp_path))
    assert "El repositorio tal como está" in agenda
    assert "feat(prueba): existe el índice" in agenda


def test_sin_git_la_agenda_no_revienta_ni_inventa(tmp_path):
    """La fuente del repositorio puede faltar: la agenda sigue con las otras."""
    repo = _repo(tmp_path, con_git=False)
    agenda = _agenda(repo, _workspace(tmp_path))
    assert "El repositorio tal como está" not in agenda
    assert "Tarea que importa" in agenda  # el documento de continuidad sí está


def test_la_agenda_marca_cuando_el_documento_esta_rancio(tmp_path):
    """Pasada una semana, el criterio escrito a mano avisa de que envejeció."""
    repo = _repo(tmp_path)
    camino = repo / "docs" / "SESION_NEXT_PROMPT.md"
    veinte_dias = time.time() - 20 * 86400
    os.utime(camino, (veinte_dias, veinte_dias))

    agenda = _agenda(repo, _workspace(tmp_path))
    assert "PUEDE ESTAR RANCIO" in agenda
    assert "de hace 20 días" in agenda


def test_la_agenda_funciona_sin_documento_de_continuidad(tmp_path):
    """Ninguna fuente es obligatoria: ésta es la que más envejece."""
    repo = tmp_path / "repo"
    (repo / "docs").mkdir(parents=True)
    agenda = _agenda(repo, _workspace(tmp_path))
    assert isinstance(agenda, str)  # no revienta; puede venir vacía


def test_el_estado_del_repositorio_devuelve_vacio_sin_git(tmp_path):
    """Una función que nunca falla: devuelve texto o cadena vacía, nada más."""
    assert canon_mod.estado_del_repositorio(str(tmp_path / "no-existe")) == ""


def test_la_edad_de_un_archivo_inexistente_se_dice_sin_reventar(tmp_path):
    assert "desconocida" in canon_mod._edad_de_un_archivo(tmp_path / "nada.md")


def test_la_agenda_no_duplica_la_memoria_cuando_hay_destilado(tmp_path):
    """El destilado jubila la ventana: se lee uno u otro, nunca los dos."""
    repo = _repo(tmp_path)
    ws = _workspace(tmp_path)
    # El destilado declara su cobertura; con cero registros, 0 · 0 está fresco.
    (ws / "memoria_destilada.md").write_text(
        "# Memoria destilada\n- cobertura: 0 aprendizajes · 0 desacuerdos\n"
        "- lo aprendido: basta con esto\n",
        encoding="utf-8",
    )
    agenda = _agenda(repo, ws)
    assert "Memoria destilada" in agenda
    assert "APRENDIZAJE 1" not in agenda


def test_la_agenda_sigue_trayendo_los_pendientes_escritos(tmp_path):
    """Compatibilidad: el comportamiento anterior se conserva."""
    repo = _repo(tmp_path)
    agenda = _agenda(repo, _workspace(tmp_path))
    assert "Tarea que importa" in agenda
    assert "Pendientes escritos a mano" in agenda


def test_el_documento_de_continuidad_solo_aporta_su_seccion_de_pendientes(tmp_path):
    repo = _repo(tmp_path)
    agenda = _agenda(repo, _workspace(tmp_path))
    assert "Historia" not in agenda  # no arrastra la historia entera


def test_un_commit_con_acentos_se_lee_bien(tmp_path):
    """La consola de Windows no puede convertir el UTF-8 de git en basura."""
    repo = _repo(tmp_path, con_git=True, asunto="fix(serie): la señal de humedad")
    agenda = _agenda(repo, _workspace(tmp_path))
    assert "la señal de humedad" in agenda
