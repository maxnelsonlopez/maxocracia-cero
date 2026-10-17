# -*- coding: utf-8 -*-
"""Test 16: el sincronizador de la Biblioteca (M15) — .md → tabla materials.

La inserción canónica: un archivo con mini front-matter, idempotente por
material_key (repitir no duplica), y honesto (los huérfanos se reportan,
nunca se botan en silencio).
"""

import os

import pytest

from app.db import get_db
from sync_materials import (
    clave_heredada,
    limpiar_materiales_heredados,
    parse_material_file,
    sync_enlaces,
    sync_materials,
)


def _write(dir_path, name, text):
    path = os.path.join(dir_path, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


# --------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------

def test_parse_valid_material():
    text = "titulo: Guía de conteo\ntema: conteo\norden: 2\n\n# Qué aprenderás\nContar es..."
    parsed = parse_material_file(text)
    assert parsed is not None
    assert parsed["titulo"] == "Guía de conteo"
    assert parsed["tema"] == "conteo"
    assert parsed["orden"] == 2
    assert parsed["autor"] == "siembra"
    assert parsed["contenido"].startswith("# Qué aprenderás")


def test_parse_rejects_missing_fields():
    assert parse_material_file("tema: conteo\n\nsin título") is None
    assert parse_material_file("titulo: X\ntema: conteo\n\n") is None
    assert parse_material_file("titulo: X\n\ncuerpo") is None


def test_parse_defaults_orden():
    parsed = parse_material_file("titulo: X\ntema: conteo\n\ncuerpo")
    assert parsed["orden"] == 1


# --------------------------------------------------------------------------
# Sincronizador
# --------------------------------------------------------------------------

def test_sync_inserts_and_is_idempotent(app, tmp_path):
    """Primera corrida siembra; la segunda no duplica (idempotencia)."""
    materials_dir = tmp_path / "materials"
    materials_dir.mkdir()
    _write(
        str(materials_dir),
        "conteo.md",
        "titulo: Conteo, la llave\ntema: conteo\norden: 1\n\n**Qué es**\nContar es mapear.\n",
    )
    db_path = app.config["DATABASE"]

    first = sync_materials(db_path=db_path, materials_dir=str(materials_dir))
    assert first["added"] == 1
    assert first["updated"] == 0
    assert first["warnings"] == []

    second = sync_materials(db_path=db_path, materials_dir=str(materials_dir))
    assert second["added"] == 0
    assert second["updated"] == 0


def test_sync_updates_when_content_changes(app, tmp_path):
    """El tejido muta: cambiar el contenido actualiza, no duplica."""
    materials_dir = tmp_path / "materials"
    materials_dir.mkdir()
    _write(str(materials_dir), "conteo.md", "titulo: Conteo\ntema: conteo\norden: 1\n\nversión 1\n")
    sync_materials(db_path=app.config["DATABASE"], materials_dir=str(materials_dir))
    _write(str(materials_dir), "conteo.md", "titulo: Conteo\ntema: conteo\norden: 1\n\nversión 2\n")
    result = sync_materials(db_path=app.config["DATABASE"], materials_dir=str(materials_dir))
    assert result["updated"] == 1
    assert result["added"] == 0


def test_sync_reports_orphan_topic(app, tmp_path):
    """Un tema que no existe en la base se reporta, no se siembra a ciegas."""
    materials_dir = tmp_path / "materials"
    materials_dir.mkdir()
    _write(
        str(materials_dir),
        "fantasma.md",
        "titulo: Fantasía\ntema: no_existe_ni_aquí\norden: 1\n\ncontenido\n",
    )
    result = sync_materials(db_path=app.config["DATABASE"], materials_dir=str(materials_dir))
    assert result["added"] == 0
    assert any("no_existe_ni_aquí" in w for w in result["warnings"])


def test_sync_reports_malformed_file(app, tmp_path):
    """Un `.md` mal formado se reporta y sigue con los demás."""
    materials_dir = tmp_path / "materials"
    materials_dir.mkdir()
    _write(str(materials_dir), "roto.md", "esto no es front-matter\n\ncontenido\n")
    result = sync_materials(db_path=app.config["DATABASE"], materials_dir=str(materials_dir))
    assert result["added"] == 0
    assert any("roto.md" in w for w in result["warnings"])


# --------------------------------------------------------------------------
# Claves heredadas (17-10-2026): cada guía aparecía dos veces en el lector
# --------------------------------------------------------------------------

def test_clave_heredada_solo_reconoce_el_formato_viejo():
    assert clave_heredada("conteo#g1") == ("conteo", 1)
    assert clave_heredada("ecosistemas#g12") == ("ecosistemas", 12)
    assert clave_heredada("conteo#esg1") is None  # formato con idioma
    assert clave_heredada("conteo#w1") is None  # los enlaces son otro canal
    assert clave_heredada("") is None


def _sembrar_par(app, clave_vieja, clave_nueva, contenido):
    """Deja en la base una guía vieja y su equivalente con idioma."""
    with app.app_context():
        db = get_db()
        tema = "conteo"
        topic = db.execute("SELECT id FROM topics WHERE slug = ?", (tema,)).fetchone()
        for clave in (clave_vieja, clave_nueva):
            db.execute(
                "INSERT INTO materials (topic_id, material_key, titulo, tipo, fuente, "
                "url, contenido, autor, orden, idioma, created_at) "
                "VALUES (?, ?, 'Contar', 'guia', 'oev', NULL, ?, 'siembra', 1, 'es', "
                "'2026-10-17T00:00:00+00:00')",
                (topic["id"], clave, contenido),
            )
        db.commit()
        return topic["id"]


def test_limpiar_retira_la_guia_vieja_duplicada(app):
    """La clave sin idioma se retira cuando su equivalente dice lo mismo."""
    _sembrar_par(app, "conteo#g1", "conteo#esg1", "mismo cuerpo")
    resultado = limpiar_materiales_heredados(db_path=app.config["DATABASE"])
    assert resultado["borradas"] == 1
    with app.app_context():
        claves = {
            fila["material_key"]
            for fila in get_db().execute("SELECT material_key FROM materials")
        }
    assert "conteo#esg1" in claves
    assert "conteo#g1" not in claves


def test_limpiar_no_borra_si_el_contenido_difiere(app):
    """Si alguien editó una de las dos, la decisión no es del script."""
    _sembrar_par(app, "conteo#g1", "conteo#esg1", "cuerpo viejo")
    with app.app_context():
        db = get_db()
        db.execute(
            "UPDATE materials SET contenido = 'cuerpo nuevo' WHERE material_key = ?",
            ("conteo#esg1",),
        )
        db.commit()
    resultado = limpiar_materiales_heredados(db_path=app.config["DATABASE"])
    assert resultado["borradas"] == 0
    assert any("otro contenido" in aviso for aviso in resultado["avisos"])


# --------------------------------------------------------------------------
# Enlaces verificados (17-10-2026): la biblioteca completa no cabe en una guía
# --------------------------------------------------------------------------

def _escribir_enlaces(tmp_path, enlaces):
    import json

    path = tmp_path / "enlaces.json"
    path.write_text(json.dumps({"enlaces": enlaces}, ensure_ascii=False), encoding="utf-8")
    return str(path)


def test_sync_enlaces_siembra_solo_lo_verificado(app, tmp_path):
    """Regla M15: sin fecha de verificación no se siembra nada."""
    path = _escribir_enlaces(
        tmp_path,
        [
            {
                "tema": "conteo",
                "titulo": "Buen enlace",
                "url": "https://ejemplo.test/bueno",
                "verificado": "2026-10-17",
                "orden": 60,
            },
            {
                "tema": "conteo",
                "titulo": "Sin revisar",
                "url": "https://ejemplo.test/sin-revisar",
                "orden": 61,
            },
        ],
    )
    resultado = sync_enlaces(db_path=app.config["DATABASE"], enlaces_path=path)
    assert resultado["sembrados"] == 1
    assert any("sin fecha de verificación" in aviso for aviso in resultado["warnings"])
    with app.app_context():
        claves = {
            fila["material_key"]
            for fila in get_db().execute(
                "SELECT material_key FROM materials WHERE tipo = 'enlace'"
            )
        }
    assert "conteo#w60" in claves
    assert "conteo#w61" not in claves


def test_sync_enlaces_es_idempotente(app, tmp_path):
    """Correr dos veces deja un enlace, no dos."""
    path = _escribir_enlaces(
        tmp_path,
        [
            {
                "tema": "conteo",
                "titulo": "Buen enlace",
                "url": "https://ejemplo.test/bueno",
                "verificado": "2026-10-17",
                "orden": 60,
            }
        ],
    )
    sync_enlaces(db_path=app.config["DATABASE"], enlaces_path=path)
    sync_enlaces(db_path=app.config["DATABASE"], enlaces_path=path)
    with app.app_context():
        total = get_db().execute(
            "SELECT COUNT(*) FROM materials WHERE material_key = 'conteo#w60'"
        ).fetchone()[0]
    assert total == 1


def test_sync_enlaces_ignora_un_archivo_ilegible(app, tmp_path):
    path = tmp_path / "enlaces.json"
    path.write_text("esto no es json", encoding="utf-8")
    resultado = sync_enlaces(db_path=app.config["DATABASE"], enlaces_path=str(path))
    assert resultado["sembrados"] == 0
    assert any("ilegible" in aviso for aviso in resultado["warnings"])
