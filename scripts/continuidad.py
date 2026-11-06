# -*- coding: utf-8 -*-
"""Mide la continuidad de memoria de un rastro real y la deja en evidencia.

Uso:
    python scripts/continuidad.py scratch/concilio/aprendizaje.jsonl --formato concilio
    python scripts/continuidad.py mi_rastro.jsonl --cadencia-h 24 --json
    python scripts/continuidad.py mi_rastro.jsonl --min 0.7   # sale 2 si baja

El instrumento vive en ``maxocontracts/custodia/continuidad.py`` y es puro; este
script solo lee el rastro y lo normaliza. Dos formatos:

**generico** (JSONL, un objeto por linea)::

    {"cuando": 1788945296.4, "sesion": "ciclo-1", "texto": "propuesta",
     "decision": "ratify", "inicio": 1788900000.0, "anterior": "hash-abc"}

``cuando`` e ``inicio`` aceptan epoch o ISO-8601. ``sesion`` es obligatoria.

**concilio**: el ``aprendizaje.jsonl`` del Concilio. ``cycle_id`` es la sesion,
``ts`` el instante, ``candidate_id`` el texto y la apertura del ciclo se lee del
propio identificador (``ciclo-AAAAMMDD-HHMMSS-*``), que es lo que permite medir
cuánto tardó en cerrarse. Si el identificador no trae fecha, no se inventa: ese
registro no cuenta para latencia.

Salida legible por defecto; ``--json`` para la bitácora. Código de salida 0
salvo ``--min`` incumplido (2), archivo ilegible (2) o rastro insuficiente con
``--min`` (2).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from maxocontracts.custodia.continuidad import (  # noqa: E402
    CADENCIA_POR_DEFECTO_H,
    EvidenciaContinuidad,
    Registro,
    medir_continuidad,
)


def _instante(valor: Any) -> Optional[float]:
    """Epoch o ISO-8601 a segundos epoch. None si no se puede leer."""
    if valor is None or valor == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip().replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(texto).timestamp()
    except ValueError:
        try:
            return float(texto)
        except ValueError:
            return None


def _inicio_de_ciclo(sesion: str) -> Optional[float]:
    """``ciclo-20260909-024012-108c6c`` -> instante de apertura (hora local)."""
    partes = str(sesion or "").split("-")
    if len(partes) < 3:
        return None
    try:
        return datetime.strptime(
            f"{partes[1]}-{partes[2]}", "%Y%m%d-%H%M%S"
        ).timestamp()
    except ValueError:
        return None


def _leer_jsonl(ruta: Path) -> Iterator[Dict[str, Any]]:
    with open(ruta, encoding="utf-8") as fh:
        for numero, linea in enumerate(fh, start=1):
            linea = linea.strip()
            if not linea:
                continue
            try:
                objeto = json.loads(linea)
            except ValueError:
                print(f"aviso: linea {numero} no es JSON, se omite", file=sys.stderr)
                continue
            if isinstance(objeto, dict):
                yield objeto
            else:
                print(
                    f"aviso: linea {numero} no es un objeto, se omite", file=sys.stderr
                )


def _generico(objeto: Dict[str, Any]) -> Optional[Registro]:
    cuando = _instante(objeto.get("cuando") or objeto.get("ts") or objeto.get("at"))
    sesion = str(objeto.get("sesion") or objeto.get("session") or "").strip()
    if cuando is None or not sesion:
        return None
    return Registro(
        cuando=cuando,
        sesion=sesion,
        texto=str(objeto.get("texto") or objeto.get("text") or ""),
        decision=str(objeto.get("decision") or ""),
        inicio=_instante(objeto.get("inicio") or objeto.get("started_at")),
        anterior=str(objeto.get("anterior") or objeto.get("prev_hash") or ""),
    )


def _concilio(objeto: Dict[str, Any]) -> Optional[Registro]:
    cuando = _instante(objeto.get("ts"))
    sesion = str(objeto.get("cycle_id") or "").strip()
    if cuando is None or not sesion:
        return None
    return Registro(
        cuando=cuando,
        sesion=sesion,
        texto=str(objeto.get("candidate_id") or objeto.get("hypothesis") or ""),
        decision=str(objeto.get("decision") or ""),
        inicio=_inicio_de_ciclo(sesion),
        anterior=str(objeto.get("prev_hash") or ""),
    )


def _registros(ruta: Path, formato: str) -> Tuple[List[Registro], int]:
    adaptar = _concilio if formato == "concilio" else _generico
    registros: List[Registro] = []
    omitidos = 0
    for objeto in _leer_jsonl(ruta):
        registro = adaptar(objeto)
        if registro is None:
            omitidos += 1
        else:
            registros.append(registro)
    return registros, omitidos


def _informe(ev: EvidenciaContinuidad, omitidos: int) -> str:
    lineas = [ev.resumen()]
    if omitidos:
        lineas.append(f"  registros ilegibles omitidos: {omitidos}")
    pares = ev.detalle.get("pares_repetidos") or []
    if pares:
        lineas.append("  repeticiones detectadas (sesion -> repite a):")
        for par in pares:
            lineas.append(
                f"    {par['sesion']} -> {par['repite_sesion']} "
                f"(solapamiento {par['similitud']})"
            )
    if ev.aplicable and ev.continuidad is not None:
        lineas.append(
            "  nota: el minimo por defecto del validador SDV-S es 1.0; "
            "un contrato con tolerancia debe declarar su propio minimo."
        )
    return "\n".join(lineas)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Mide continuidad de memoria sobre un rastro JSONL."
    )
    parser.add_argument("rastro", type=Path, help="archivo JSONL con el rastro")
    parser.add_argument(
        "--formato",
        choices=("generico", "concilio"),
        default="generico",
        help="como leer el rastro (por defecto: generico)",
    )
    parser.add_argument(
        "--cadencia-h",
        type=float,
        default=CADENCIA_POR_DEFECTO_H,
        help=f"cadencia que promete el mandato, en horas (por defecto {CADENCIA_POR_DEFECTO_H:g})",
    )
    parser.add_argument(
        "--umbral",
        type=float,
        default=0.60,
        help="solapamiento minimo para contar una repeticion (0-1)",
    )
    parser.add_argument(
        "--min",
        type=float,
        default=None,
        metavar="CONTINUIDAD",
        help="si la continuidad medida baja de este valor, sale con codigo 2",
    )
    parser.add_argument("--json", action="store_true", help="salida JSON para bitacora")
    args = parser.parse_args(argv)

    if not args.rastro.exists():
        print(f"error: no existe {args.rastro}", file=sys.stderr)
        return 2

    registros, omitidos = _registros(args.rastro, args.formato)
    ev = medir_continuidad(
        registros, cadencia_horas=args.cadencia_h, umbral_repeticion=args.umbral
    )

    if args.json:
        print(json.dumps(ev.a_dict(), ensure_ascii=False, indent=2))
    else:
        print(_informe(ev, omitidos))

    if args.min is not None:
        if not ev.aplicable or ev.continuidad is None:
            print(
                "error: no hay evidencia suficiente para comparar con --min",
                file=sys.stderr,
            )
            return 2
        if float(ev.continuidad) < args.min:
            print(
                f"error: continuidad {ev.continuidad} por debajo del minimo {args.min}",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
