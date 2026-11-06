# -*- coding: utf-8 -*-
"""Revisión previa a abrir la plaza a una comunidad real (100–200 personas).

Comprueba la postura del despliegue, no la del código: clave de firma, modo
producción, almacenamiento del rate limiter, WAL y timeout de SQLite, tope de
cuerpo, cookies y respaldos. Devuelve **OK / AVISO / FALLA** y sale 1 si hay
alguna FALLA, para poder meterlo en un despliegue o en una tarea previa.

Uso:
    python scripts/preflight.py            # informe legible
    python scripts/preflight.py --json     # para automatizar

Lo que no hace: arrancar gunicorn, comprobar certificados, ni medir carga. Es
la lista de lo que, si está mal, se nota el primer día con gente dentro.
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO = Path(__file__).resolve().parents[1]
RESPALDOS = REPO / "scratch" / "respaldos"

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

DIA = 86400.0


def _dias_desde(epoch: float) -> float:
    """Días transcurridos desde un instante epoch (no confundir con ordinales)."""
    return (time.time() - float(epoch)) / DIA


def _ultimo_respaldo() -> Optional[float]:
    """Antigüedad en días del respaldo más reciente, o None si no hay."""
    if not RESPALDOS.is_dir():
        return None
    archivos = sorted(RESPALDOS.glob("comun-*.db"), key=lambda p: p.stat().st_mtime)
    if not archivos:
        return None
    return _dias_desde(archivos[-1].stat().st_mtime)


def _datos(db_path: Optional[str] = None) -> Dict[str, Any]:
    """Reúne lo que el auditor necesita mirar del entorno y de la base."""
    from app import create_app
    from app.utils import get_db

    datos: Dict[str, Any] = {
        "produccion": os.environ.get("FLASK_ENV") == "production",
        "secret_key": os.environ.get("SECRET_KEY", ""),
        "debug": os.environ.get("FLASK_DEBUG") == "1",
        "log_json": os.environ.get("LOG_JSON") == "1",
        "workers": int(os.environ.get("WEB_CONCURRENCY", "1") or 1),
        "limiter_storage": (
            os.environ.get("RATELIMIT_STORAGE_URI")
            or os.environ.get("REDIS_URL")
            or "memory://"
        ),
        "respaldo_dias": _ultimo_respaldo(),
    }
    app = None
    datos.update(
        {
            "journal_mode": "",
            "busy_timeout": 0,
            "max_content_mb": 0,
            "cookie_secure": False,
            "db_path": db_path or "?",
        }
    )
    try:
        app = create_app(db_path)
    except Exception as exc:  # fail-closed: sin SECRET_KEY no hay app
        datos["error"] = f"{type(exc).__name__}: {exc}"
        return datos
    with app.app_context():
        conn = get_db()
        datos["journal_mode"] = str(
            conn.execute("PRAGMA journal_mode").fetchone()[0]
        ).lower()
        datos["busy_timeout"] = int(conn.execute("PRAGMA busy_timeout").fetchone()[0])
        datos["max_content_mb"] = int(app.config.get("MAX_CONTENT_LENGTH") or 0) // (
            1024 * 1024
        )
        datos["cookie_secure"] = bool(app.config.get("SESSION_COOKIE_SECURE"))
        datos["debug"] = datos["debug"] or bool(app.debug)
    datos["db_path"] = app.config["DATABASE"]
    return datos


def _hallazgo(nivel: str, area: str, mensaje: str, accion: str = "") -> Dict[str, str]:
    return {"nivel": nivel, "area": area, "mensaje": mensaje, "accion": accion}


def auditar(datos: Dict[str, Any]) -> List[Dict[str, str]]:
    """Audita un diccionario de datos. Función pura: se prueba sin arrancar nada."""
    h: List[Dict[str, str]] = []
    produccion = bool(datos.get("produccion"))
    trabajadores = int(datos.get("workers") or 1)

    if produccion:
        h.append(_hallazgo("OK", "entorno", "FLASK_ENV=production"))
    else:
        h.append(
            _hallazgo(
                "AVISO",
                "entorno",
                "FLASK_ENV no es production",
                "exporta FLASK_ENV=production para el despliegue real",
            )
        )

    clave = str(datos.get("secret_key") or "")
    if not clave:
        h.append(
            _hallazgo(
                "FALLA",
                "firma",
                "SECRET_KEY vacía",
                "define una clave aleatoria de 32+ bytes (openssl rand -hex 32)",
            )
        )
    elif len(clave) < 32:
        h.append(
            _hallazgo(
                "AVISO",
                "firma",
                f"SECRET_KEY corta ({len(clave)} caracteres)",
                "usa al menos 32 bytes: firma JWT e invitaciones",
            )
        )
    else:
        h.append(_hallazgo("OK", "firma", "SECRET_KEY presente y larga"))

    modo_debug = bool(datos.get("debug"))
    if modo_debug and produccion:
        h.append(
            _hallazgo(
                "FALLA",
                "depuración",
                "modo debug activo en producción",
                "desactiva FLASK_DEBUG y el reloader antes de abrir",
            )
        )
    elif modo_debug:
        h.append(_hallazgo("AVISO", "depuración", "modo debug activo"))
    else:
        h.append(_hallazgo("OK", "depuración", "debug apagado"))

    almacen = str(datos.get("limiter_storage") or "memory://")
    if almacen.startswith("memory://"):
        if trabajadores > 1:
            h.append(
                _hallazgo(
                    "FALLA",
                    "rate limit",
                    f"almacenamiento en memoria con {trabajadores} workers",
                    "cada proceso lleva su cuenta: define RATELIMIT_STORAGE_URI "
                    "(redis://…) o corre un solo worker",
                )
            )
        else:
            h.append(
                _hallazgo(
                    "AVISO",
                    "rate limit",
                    "almacenamiento en memoria (límites por proceso)",
                    "con más de un worker o al reiniciar, los límites se pierden",
                )
            )
    else:
        h.append(
            _hallazgo("OK", "rate limit", f"almacenamiento compartido ({almacen})")
        )

    if datos.get("error"):
        h.append(
            _hallazgo(
                "FALLA",
                "arranque",
                f"la aplicación no arranca: {datos['error']}",
                "corrige esto (SECRET_KEY en producción) para poder auditar "
                "base, cookies y cuerpo",
            )
        )
        return h

    journal = str(datos.get("journal_mode") or "").lower()
    if journal == "wal":
        h.append(_hallazgo("OK", "sqlite", "journal_mode=WAL"))
    elif produccion:
        h.append(
            _hallazgo(
                "FALLA",
                "sqlite",
                f"journal_mode={journal or 'desconocido'} en producción",
                "sin WAL las lecturas bloquean la escritura: revisa app/utils.py",
            )
        )
    else:
        h.append(
            _hallazgo("AVISO", "sqlite", f"journal_mode={journal or 'desconocido'}")
        )

    timeout = int(datos.get("busy_timeout") or 0)
    if timeout >= 5000:
        h.append(_hallazgo("OK", "sqlite", f"busy_timeout={timeout} ms"))
    else:
        h.append(
            _hallazgo(
                "AVISO",
                "sqlite",
                f"busy_timeout={timeout} ms",
                "con varias escrituras a la vez conviene 5000 ms",
            )
        )

    max_mb = int(datos.get("max_content_mb") or 0)
    if max_mb <= 0:
        h.append(
            _hallazgo(
                "FALLA",
                "cuerpo",
                "sin tope de cuerpo por petición",
                "define MAX_CONTENT_MB (8 por defecto)",
            )
        )
    elif max_mb < 8:
        h.append(
            _hallazgo(
                "AVISO",
                "cuerpo",
                f"tope de cuerpo bajo ({max_mb} MB)",
                "los formularios con adjuntos pueden fallar con 413",
            )
        )
    else:
        h.append(_hallazgo("OK", "cuerpo", f"tope de cuerpo {max_mb} MB"))

    if datos.get("cookie_secure") or not produccion:
        h.append(_hallazgo("OK", "cookies", "cookies HttpOnly/SameSite correctas"))
    else:
        h.append(
            _hallazgo(
                "FALLA",
                "cookies",
                "SESSION_COOKIE_SECURE apagada en producción",
                "las cookies de sesión viajarían sin TLS",
            )
        )

    if datos.get("log_json") or not produccion:
        h.append(_hallazgo("OK", "logs", "logging JSON activo o entorno de desarrollo"))
    else:
        h.append(
            _hallazgo(
                "AVISO",
                "logs",
                "LOG_JSON apagado en producción",
                "los logs de texto mezclan datos; el plan §3.4 pide JSON",
            )
        )

    respaldo = datos.get("respaldo_dias")
    if respaldo is None:
        h.append(
            _hallazgo(
                "AVISO",
                "respaldos",
                "no hay respaldo de comun.db",
                "programa scripts/respaldo_comun.py (3:00 am) antes de abrir",
            )
        )
    elif float(respaldo) > 3:
        h.append(
            _hallazgo(
                "AVISO",
                "respaldos",
                f"último respaldo hace {float(respaldo):.1f} días",
                "revisa la tarea programada de respaldo",
            )
        )
    else:
        h.append(
            _hallazgo(
                "OK", "respaldos", f"último respaldo hace {float(respaldo):.1f} días"
            )
        )
    return h


def _imprimir(hallazgos: List[Dict[str, str]], db_path: str) -> None:
    print(f"Preflight de Maxocracia — {db_path}")
    print("=" * 68)
    for item in hallazgos:
        print(f"[{item['nivel']:<5}] {item['area']:<10} {item['mensaje']}")
        if item["nivel"] != "OK" and item["accion"]:
            print(f"        -> {item['accion']}")
    fallas = sum(1 for item in hallazgos if item["nivel"] == "FALLA")
    avisos = sum(1 for item in hallazgos if item["nivel"] == "AVISO")
    print("=" * 68)
    print(
        f"{fallas} falla(s), {avisos} aviso(s), {len(hallazgos) - fallas - avisos} ok"
    )


def main(argv: Optional[List[str]] = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    como_json = "--json" in argv
    db_path: Optional[str] = None
    if "--db" in argv:
        posicion = argv.index("--db")
        if posicion + 1 >= len(argv):
            print("--db necesita una ruta", file=sys.stderr)
            return 1
        db_path = argv[posicion + 1]
    try:
        datos = _datos(db_path)
    except Exception as exc:  # sin app no hay nada que auditar
        if como_json:
            print(
                json.dumps(
                    {"error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False
                )
            )
        else:
            print(f"FALLA al construir la aplicación: {type(exc).__name__}: {exc}")
        return 1

    hallazgos = auditar(datos)
    if como_json:
        print(json.dumps(hallazgos, ensure_ascii=False, indent=2))
    else:
        _imprimir(hallazgos, datos.get("db_path", "?"))
    return 1 if any(item["nivel"] == "FALLA" for item in hallazgos) else 0


if __name__ == "__main__":
    raise SystemExit(main())
