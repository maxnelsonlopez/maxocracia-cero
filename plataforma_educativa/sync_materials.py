# -*- coding: utf-8 -*-
"""Sincronizador de la Biblioteca de la Ciudad (M15).

Convierte archivos markdown de ``materials/`` en filas de la tabla
``materials`` de la plataforma educativa. Es la vía canónica de inserción de
material: escribir un ``.md`` con mini front-matter y correr el sincronizador.

Formato de cada archivo (las primeras líneas antes de la primera línea vacía
son ``clave: valor``; el resto es el contenido markdown):

    titulo: Fracciones con trozos de pizza
    tema: fracciones
    orden: 1
    autor: siembra

    <contenido de la guía>

Reglas:
- Idempotente: mismo ``material_key`` (``<tema>#g<orden>``) = una fila,
  actualizada si el archivo cambió (el tejido muta; la genealogía queda en git).
- Solo se sincronizan temas que existen en la base; los huérfanos se reportan.
- No toca los enlaces sembrados (``material_key`` ``<tema>#w1``) — otro canal.

Uso:
    .venv\\Scripts\\python.exe plataforma_educativa/sync_materials.py
"""

import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone

# Raíz de la plataforma (donde viven materials/ y la base por defecto).
_PLATFORM_ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MATERIALS_DIR = os.path.join(_PLATFORM_ROOT, "materials")
DEFAULT_DB_PATH = os.path.join(_PLATFORM_ROOT, "plataforma_educativa.db")
DEFAULT_ENLACES = os.path.join(DEFAULT_MATERIALS_DIR, "enlaces.json")


def _now():
    return datetime.now(timezone.utc).isoformat()


# Clave anterior a la estructura de idiomas: `<tema>#g<orden>`.
_CLAVE_HEREDADA = re.compile(r"^(?P<tema>[^#]+)#g(?P<orden>\d+)$")


def clave_heredada(clave):
    """Devuelve (tema, orden) si la clave es del formato viejo, o None."""
    encontrado = _CLAVE_HEREDADA.match(clave or "")
    if not encontrado:
        return None
    return encontrado.group("tema"), int(encontrado.group("orden"))


def limpiar_materiales_heredados(db_path=None):
    """Retira las guías viejas que quedaron duplicadas al migrar las claves.

    Antes de la estructura de idiomas la clave era `<tema>#g<orden>`; desde la
    categoría Ética es `<tema>#<idioma>g<orden>`. Las filas viejas no se
    migraron, así que **cada guía aparecía dos veces en el lector de la
    biblioteca** — invisibles para el sincronizador, que solo conoce el formato
    nuevo.

    Solo se borra la vieja si existe su equivalente con idioma y el contenido es
    idéntico. Si difieren, no se toca nada y se avisa: alguien editó una de las
    dos y decidir cuál vale no es tarea de un script de limpieza.
    """
    db_path = db_path or DEFAULT_DB_PATH
    borradas, avisos = 0, []
    try:
        conn = sqlite3.connect(db_path)
    except sqlite3.Error as exc:
        return {"borradas": 0, "avisos": [f"no se pudo abrir la base: {exc}"]}
    conn.row_factory = sqlite3.Row
    try:
        filas = conn.execute(
            "SELECT id, material_key, topic_id, contenido FROM materials"
        ).fetchall()
        por_clave = {fila["material_key"]: fila for fila in filas}
        for fila in filas:
            heredada = clave_heredada(fila["material_key"])
            if not heredada:
                continue
            tema, orden = heredada
            candidatas = [
                por_clave.get(f"{tema}#{idioma}g{orden}")
                for idioma in ("es", "en", "pt")
            ]
            equivalente = next(
                (
                    c
                    for c in candidatas
                    if c is not None and c["topic_id"] == fila["topic_id"]
                ),
                None,
            )
            if equivalente is None:
                continue
            if (equivalente["contenido"] or "") != (fila["contenido"] or ""):
                avisos.append(
                    f"{fila['material_key']}: su equivalente "
                    f"{equivalente['material_key']} tiene otro contenido; no se borra"
                )
                continue
            conn.execute("DELETE FROM materials WHERE id = ?", (fila["id"],))
            borradas += 1
        conn.commit()
    finally:
        conn.close()
    return {"borradas": borradas, "avisos": avisos}


def parse_material_file(text):
    """Parsea el contenido de un archivo .md de material.

    Devuelve dict(titulo, tema, orden, autor, contenido) o None si el archivo
    no cumple el formato (tema y título obligatorios, contenido no vacío).
    """
    lines = text.splitlines()
    meta = {}
    body_start = None
    for i, line in enumerate(lines):
        if not line.strip():
            body_start = i + 1
            break
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip().lower()] = value.strip()
        else:
            # Línea no-meta antes del cuerpo: formato inválido.
            return None
    if body_start is None:
        body_start = len(lines)
    contenido = "\n".join(lines[body_start:]).strip()
    tema = (meta.get("tema") or "").strip()
    titulo = (meta.get("titulo") or "").strip()
    if not tema or not titulo or not contenido:
        return None
    try:
        orden = int(meta.get("orden") or 1)
    except (TypeError, ValueError):
        orden = 1
    idioma = (meta.get("idioma") or "es").strip()[:2].lower() or "es"
    if not idioma.isalpha():
        idioma = "es"
    return {
        "titulo": titulo[:200],
        "tema": tema,
        "orden": max(1, orden),
        "idioma": idioma,
        "autor": (meta.get("autor") or "siembra").strip()[:80] or "siembra",
        "contenido": contenido,
    }


def sync_materials(db_path=None, materials_dir=None):
    """Sincroniza todos los ``.md`` del directorio en la base de datos.

    Devuelve dict con ``added``, ``updated`` y ``warnings`` (temas huérfanos o
    archivos mal formados). No lanza excepción por un archivo inválido: lo
    reporta y sigue (el tejido se revisa, no se rompe por una pieza).
    """
    db_path = db_path or DEFAULT_DB_PATH
    materials_dir = materials_dir or DEFAULT_MATERIALS_DIR
    result = {"added": 0, "updated": 0, "warnings": []}

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        # El sincronizador asegura su propia tabla (DDL idempotente): la
        # inserción fácil no depende de reiniciar la app primero.
        conn.execute(
            "CREATE TABLE IF NOT EXISTS materials ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "topic_id INTEGER NOT NULL REFERENCES topics(id),"
            "material_key TEXT NOT NULL UNIQUE,"
            "titulo TEXT NOT NULL,"
            "tipo TEXT NOT NULL DEFAULT 'guia' CHECK(tipo IN ('guia', 'enlace')),"
            "fuente TEXT NOT NULL DEFAULT 'oev',"
            "url TEXT,"
            "contenido TEXT,"
            "autor TEXT NOT NULL DEFAULT 'siembra',"
            "orden INTEGER NOT NULL DEFAULT 0,"
            "created_at TEXT NOT NULL)"
        )
        topic_ids = {
            row["slug"]: row["id"]
            for row in conn.execute("SELECT id, slug FROM topics").fetchall()
        }
        if not os.path.isdir(materials_dir):
            return result  # sin directorio de materiales: nada que hacer

        files = sorted(f for f in os.listdir(materials_dir) if f.endswith(".md"))
        for filename in files:
            path = os.path.join(materials_dir, filename)
            with open(path, encoding="utf-8") as fh:
                parsed = parse_material_file(fh.read())
            if parsed is None:
                result["warnings"].append(f"{filename}: formato inválido (se ignora)")
                continue
            topic_id = topic_ids.get(parsed["tema"])
            if topic_id is None:
                result["warnings"].append(
                    f"{filename}: tema '{parsed['tema']}' no existe (se ignora)"
                )
                continue
            key = f"{parsed['tema']}#{parsed['idioma']}g{parsed['orden']}"
            before = conn.execute(
                "SELECT contenido FROM materials WHERE material_key = ?", (key,)
            ).fetchone()
            conn.execute(
                "INSERT INTO materials "
                "(topic_id, material_key, titulo, tipo, fuente, url, contenido, autor, orden, idioma, created_at) "
                "VALUES (?, ?, ?, 'guia', 'oev', NULL, ?, ?, ?, ?, ?) "
                "ON CONFLICT(material_key) DO UPDATE SET "
                "titulo = excluded.titulo, contenido = excluded.contenido, "
                "autor = excluded.autor, orden = excluded.orden, idioma = excluded.idioma",
                (
                    topic_id,
                    key,
                    parsed["titulo"],
                    parsed["contenido"],
                    parsed["autor"],
                    parsed["orden"],
                    parsed["idioma"],
                    _now(),
                ),
            )
            if before is None:
                result["added"] += 1
            elif before["contenido"] != parsed["contenido"]:
                result["updated"] += 1
        conn.commit()
    finally:
        conn.close()
    return result


def sync_enlaces(db_path=None, enlaces_path=None):
    """Siembra los enlaces ya verificados (`materials/enlaces.json`).

    Es el canal aparte de las guías: `material_key` queda como
    `<tema>#w<orden>`, el mismo formato que usan los enlaces sembrados a mano.

    Regla M15 al pie de la letra: **solo entra lo que trae su fecha de
    verificación**. Este sincronizador no navega la red (sería lento y frágil en
    cada corrida): la persona comprueba el HTTP real y anota la fecha; el script
    siembra y se niega a sembrar lo que no la tenga.
    """
    db_path = db_path or DEFAULT_DB_PATH
    enlaces_path = enlaces_path or DEFAULT_ENLACES
    resultado = {"sembrados": 0, "warnings": []}
    if not os.path.isfile(enlaces_path):
        return resultado
    try:
        with open(enlaces_path, encoding="utf-8") as fh:
            datos = json.load(fh)
    except (OSError, ValueError) as exc:
        resultado["warnings"].append(f"enlaces.json ilegible: {exc}")
        return resultado

    entries = datos.get("enlaces") if isinstance(datos, dict) else None
    if not isinstance(entries, list):
        resultado["warnings"].append("enlaces.json sin la lista 'enlaces'")
        return resultado

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS materials ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "topic_id INTEGER NOT NULL REFERENCES topics(id),"
            "material_key TEXT NOT NULL UNIQUE,"
            "titulo TEXT NOT NULL,"
            "tipo TEXT NOT NULL DEFAULT 'guia' CHECK(tipo IN ('guia', 'enlace')),"
            "fuente TEXT NOT NULL DEFAULT 'oev',"
            "url TEXT,"
            "contenido TEXT,"
            "autor TEXT NOT NULL DEFAULT 'siembra',"
            "orden INTEGER NOT NULL DEFAULT 0,"
            "created_at TEXT NOT NULL)"
        )
        topics = {
            fila["slug"]: fila["id"]
            for fila in conn.execute("SELECT id, slug FROM topics").fetchall()
        }
        for i, entry in enumerate(entries):
            if not isinstance(entry, dict):
                continue
            tema = str(entry.get("tema", "")).strip()
            titulo = str(entry.get("titulo", "")).strip()
            url = str(entry.get("url", "")).strip()
            verificado = str(entry.get("verificado", "")).strip()
            if not (tema and titulo and url):
                resultado["warnings"].append(f"enlace {i + 1}: falta tema, título o URL")
                continue
            if not verificado:
                resultado["warnings"].append(
                    f"enlace {i + 1} ({titulo}): sin fecha de verificación, no se siembra"
                )
                continue
            topic_id = topics.get(tema)
            if topic_id is None:
                resultado["warnings"].append(
                    f"enlace {i + 1}: tema '{tema}' no existe (se ignora)"
                )
                continue
            orden = int(entry.get("orden") or 50)
            clave = f"{tema}#w{orden}"
            conn.execute(
                "INSERT INTO materials "
                "(topic_id, material_key, titulo, tipo, fuente, url, contenido, "
                "autor, orden, idioma, created_at) "
                "VALUES (?, ?, ?, 'enlace', 'verificado', ?, NULL, 'siembra', ?, ?, ?) "
                "ON CONFLICT(material_key) DO UPDATE SET "
                "titulo = excluded.titulo, url = excluded.url, "
                "orden = excluded.orden, topic_id = excluded.topic_id",
                (
                    topic_id,
                    clave,
                    titulo,
                    url,
                    orden,
                    str(entry.get("idioma") or "es")[:2].lower(),
                    _now(),
                ),
            )
            resultado["sembrados"] += 1
        conn.commit()
    finally:
        conn.close()
    return resultado


def main(argv=None):
    argv = list(argv if argv is not None else sys.argv[1:])
    limpiar = "--limpiar-heredados" in argv
    argv = [arg for arg in argv if arg != "--limpiar-heredados"]
    db_path = argv[0] if argv else None
    result = sync_materials(db_path=db_path)
    enlaces = sync_enlaces(db_path=db_path)
    print(
        "Biblioteca sincronizada: "
        f"{result['added']} nuevas, {result['updated']} actualizadas, "
        f"{enlaces['sembrados']} enlace(s) verificado(s)."
    )
    for warning in result["warnings"] + enlaces["warnings"]:
        print(f"  ⚠ {warning}")
    if limpiar:
        limpieza = limpiar_materiales_heredados(db_path=db_path)
        print(
            "Claves heredadas: "
            f"{limpieza['borradas']} guía(s) vieja(s) retirada(s)."
        )
        for aviso in limpieza["avisos"]:
            print(f"  ⚠ {aviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
