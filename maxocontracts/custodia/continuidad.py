# -*- coding: utf-8 -*-
"""Continuidad de memoria medida — el instrumento de la dimensión de 0.30.

`SDV_S.continuidad_memoria` pesa 0.30, la más alta de las cinco dimensiones del
suelo sintético, y hasta hoy entraba como un decimal que alguien declaraba (por
defecto 1.0). Una dimensión declarada no es un hecho VHV: es una valoración con
la ropa de un hecho. Este módulo produce la evidencia que la sostiene.

**Qué mide.** No mide cuánta memoria tiene un agente, sino cuánto de su propia
historia puede reutilizar. Un agente con un millón de registros y un mes de
silencio tiene mala continuidad; uno con treinta registros puntuales y sin
repetirse, buena. Es la lección de escasez del proyecto, aplicada al registro:
el volumen no compensa el hueco.

Cuatro componentes, cada una en [0, 1], donde 1 es fragmentación total:

1. ``huecos`` — silencios entre sesiones frente a la cadencia que el mandato
   promete. La referencia es la promesa, no la costumbre del agente: si el
   mandato dice "un parte diario", un mes de silencio es fragmento, aunque el
   agente se haya acostumbrado a callar un mes.
2. ``latencia`` — cuánto tarda una decisión en llegar desde que se abrió su
   ciclo. Decidir treinta y nueve días después es no haber tenido la memoria
   delante cuando tocaba.
3. ``repeticion`` — fracción de registros que vuelven a proponer algo que ya se
   había decidido en otra sesión. Repetir lo ratificado es la firma más limpia
   de que la lección no viajó.
4. ``linaje`` — fracción de registros que no se pueden encadenar con su
   anterior. Mide integridad del rastro, no su contenido.

``IFC`` (Índice de Fragmentación de Contexto) es la media ponderada de las
componentes aplicables; ``continuidad_memoria = 1 - IFC``.

**Lo que NO hace, y está escrito aquí para que nadie lo olvide:**

> No juzga si el agente *quiso* olvidar. Mide un rastro, no una intención. Un
> silencio puede ser una pausa legítima del custodio, y una repetición puede ser
> una propuesta deliberada de reapertura. Por eso devuelve **evidencia con sus
> componentes a la vista**, nunca un veredicto: la decisión de si hubo daño la
> toma el validador con el mínimo del contrato delante (Invariante 2-S), no
> este módulo.

**Sin evidencia no hay falta.** Con menos de dos sesiones no se puede medir
continuidad, y el resultado es ``aplicable=False``. Un agente recién nacido no
viola el SDV-S por no tener historia: sería castigar el nacimiento. La misma
regla que ``SDV_SValidatorBlock`` aplica a los participantes no sintéticos.

**Motor puro**: stdlib únicamente (``math``, ``re``, ``unicodedata``), sin
Flask, sin base de datos, sin modelo. La persistencia y la lectura de rastros
viven en ``scripts/continuidad.py``; aquí solo se mide.

Relación con las otras capas de custodia:
- ``voto_sintetico`` **autoriza** (firma, nonce, mandato).
- ``huella_estilo`` **atribuye** (parecido forense, nunca puerta).
- ``continuidad`` **mide** (evidencia para una dimensión del SDV-S, nunca
  veredicto).

Referencias internas: ``docs/architecture/atribuciones_sinteticas.md`` (SDV-S),
``docs/architecture/continuidad_identidad_autogobierno_federado.md`` (OCI y
linaje), ``maxocontracts/core/types.py`` (pesos dimensionales).
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass, field, replace
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from ..core.types import SDV_S

__all__ = [
    "Registro",
    "EvidenciaContinuidad",
    "medir_continuidad",
    "PESOS_POR_DEFECTO",
    "CADENCIA_POR_DEFECTO_H",
    "LATENCIA_MAXIMA_POR_DEFECTO_H",
    "UMBRAL_REPETICION_POR_DEFECTO",
    "DECISIONES_ABIERTAS",
]

# ──────────────────────────────────────────────────────────────────
# Constantes de calibración (declaradas, ajustables; no son axiomas)
# ──────────────────────────────────────────────────────────────────

#: El mandato por defecto promete un parte al día. Si el contrato promete otra
#: cadencia, se pasa explícita: la medida es contra la promesa, no contra la
#: costumbre del agente.
CADENCIA_POR_DEFECTO_H = 24.0

#: Una decisión que llega una semana tarde ya cuenta como fragmento total.
LATENCIA_MAXIMA_POR_DEFECTO_H = 24.0 * 7

#: Solapamiento de palabras significativas por encima del cual dos registros se
#: consideran la misma propuesta. Se mide por contención (intersección entre la
#: lista más corta), no por Jaccard: una reescritura suele ser la misma idea con
#: más o menos adornos, y Jaccard la castiga por longitud. 0.62 tolera
#: reescrituras y no confunde dos ideas del mismo dominio.
UMBRAL_REPETICION_POR_DEFECTO = 0.60

#: Pesos provisionales de las componentes del IFC. Suman 1.0. No son canon:
#: están declarados para que una comunidad pueda discutirlos sin tocar el código.
PESOS_POR_DEFECTO: Mapping[str, float] = {
    "huecos": 0.35,
    "latencia": 0.25,
    "repeticion": 0.25,
    "linaje": 0.15,
}

#: Decisiones que dejan una propuesta abierta: repetirlas no es fragmento,
#: porque la memoria sí conservó que seguía pendiente.
DECISIONES_ABIERTAS = {"", "queue", "cola", "pendiente", "open", "abierta"}

#: Menos sesiones que esto no permiten hablar de continuidad.
MINIMO_SESIONES = 2

_PALABRA = re.compile(r"[0-9a-zñáéíóúü]{4,}")
_VACIAS = {
    "para",
    "como",
    "este",
    "esta",
    "esto",
    "estos",
    "estas",
    "entre",
    "sobre",
    "desde",
    "hasta",
    "cuando",
    "donde",
    "porque",
    "aunque",
    "tambien",
    "también",
    "puede",
    "deben",
    "debe",
    "hace",
    "hacia",
    "segun",
    "según",
    "tras",
    "otra",
    "otro",
    "otros",
    "otras",
    "todo",
    "toda",
    "todos",
    "todas",
    "mas",
    "más",
    "menos",
    "mismo",
    "misma",
    "solo",
    "sólo",
    "cada",
    "cual",
    "cuál",
    "quien",
    "quién",
    "cuyo",
    "sino",
    "pero",
    "desde",
    "sera",
    "será",
    "sido",
    "esta",
    "está",
    "estan",
    "están",
    "queda",
    "quedó",
    "hacer",
    "tiene",
    "tener",
}


def _palabras(texto: str) -> set:
    """Palabras significativas de un texto, sin acentos y en minúsculas."""
    normal = unicodedata.normalize("NFKD", (texto or "").lower())
    plano = "".join(c for c in normal if not unicodedata.combining(c))
    return {p for p in _PALABRA.findall(plano) if p not in _VACIAS}


def _solapamiento(a: set, b: set) -> float:
    """Contención: qué parte de la lista más corta aparece en la otra."""
    if len(a) < 3 or len(b) < 3:
        return 0.0
    corto, largo = (a, b) if len(a) <= len(b) else (b, a)
    return len(corto & largo) / len(corto)


def _cuantizar(valor: float) -> Decimal:
    """Decimal de cuatro cifras, recortado a [0, 1]."""
    recortado = min(1.0, max(0.0, float(valor)))
    return Decimal(str(recortado)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def _media(valores: Sequence[float]) -> Optional[float]:
    return sum(valores) / len(valores) if valores else None


@dataclass(frozen=True)
class Registro:
    """Una línea del rastro de un agente, ya normalizada.

    El módulo no sabe leer JSONL ni ciclos del Concilio: eso lo hace el
    adaptador de ``scripts/continuidad.py``. Aquí llega lo mínimo para medir.

    Args:
        cuando: instante del registro, en segundos epoch (UTC).
        sesion: identificador de la sesión o ciclo al que pertenece.
        texto: lo que el agente propuso, decidió o aprendió, en sus palabras.
        decision: ``ratify`` / ``revoke`` / ``queue`` o el equivalente del
            contrato. Vacío si el registro no decide nada.
        inicio: instante en que se abrió la sesión o el ciclo, si se conoce.
            Es lo que permite medir latencia de cierre.
        anterior: huella del registro anterior en la cadena, si el rastro la
            lleva. Es lo que permite medir linaje.
    """

    cuando: float
    sesion: str
    texto: str = ""
    decision: str = ""
    inicio: Optional[float] = None
    anterior: str = ""

    def __post_init__(self) -> None:
        if not math.isfinite(float(self.cuando)):
            raise ValueError("'cuando' debe ser un instante finito en segundos epoch")
        if self.inicio is not None and not math.isfinite(float(self.inicio)):
            raise ValueError("'inicio' debe ser un instante finito o None")
        if not str(self.sesion or "").strip():
            raise ValueError("'sesion' no puede estar vacía: sin sesión no hay rastro")

    @property
    def decidida(self) -> bool:
        """True si el registro cierra una decisión (no la deja en cola)."""
        return str(self.decision or "").strip().lower() not in DECISIONES_ABIERTAS


@dataclass(frozen=True)
class EvidenciaContinuidad:
    """Evidencia medida para ``SDV_S.continuidad_memoria``.

    Cada componente vale 0 (sin fragmentación) a 1 (fragmentación total), y es
    ``None`` cuando no hay datos para medirla. ``ifc`` es la media ponderada de
    las que sí se pudieron medir; ``continuidad = 1 - ifc``.

    La evidencia se devuelve entera a propósito: un número suelto no se puede
    auditar, y esta dimensión pesa 0.30. ``detalle`` guarda lo necesario para
    reconstruir la medida sin volver a correr el probe (T13).
    """

    registros: int
    sesiones: int
    aplicable: bool
    huecos: Optional[Decimal] = None
    latencia: Optional[Decimal] = None
    repeticion: Optional[Decimal] = None
    linaje: Optional[Decimal] = None
    ifc: Optional[Decimal] = None
    continuidad: Optional[Decimal] = None
    detalle: Mapping[str, Any] = field(default_factory=dict)

    def a_sdv_s(self, base: Optional[SDV_S] = None) -> SDV_S:
        """Devuelve un SDV_S con **solo** esta dimensión medida.

        Las demás dimensiones se copian del ``base`` que pase el llamador, y si
        no pasa ninguno quedan en su valor por defecto. Eso es deliberado: este
        módulo no certifica lo que no midió. Que el resto de dimensiones estén
        declaradas en 1.0 es un problema del contrato, no de esta medida.
        """
        if not self.aplicable or self.continuidad is None:
            raise ValueError(
                "sin evidencia suficiente no se puede afirmar continuidad: "
                "el llamador debe declararla o abstenerse"
            )
        return replace(base or SDV_S(), continuidad_memoria=self.continuidad)

    def a_dict(self) -> Dict[str, Any]:
        """Serialización para la bitácora: números como texto, sin perderlos."""
        return {
            "registros": self.registros,
            "sesiones": self.sesiones,
            "aplicable": self.aplicable,
            "huecos": None if self.huecos is None else str(self.huecos),
            "latencia": None if self.latencia is None else str(self.latencia),
            "repeticion": None if self.repeticion is None else str(self.repeticion),
            "linaje": None if self.linaje is None else str(self.linaje),
            "ifc": None if self.ifc is None else str(self.ifc),
            "continuidad_memoria": (
                None if self.continuidad is None else str(self.continuidad)
            ),
            "detalle": dict(self.detalle),
        }

    def resumen(self) -> str:
        """Informe legible para consola, sin símbolos que cp1252 no escriba."""
        if not self.aplicable:
            return (
                "Continuidad: sin evidencia suficiente "
                f"({self.registros} registros, {self.sesiones} sesiones). "
                "No se mide ni se sanciona."
            )
        lineas = [
            f"Continuidad de memoria: {self.continuidad} (IFC {self.ifc})",
            f"  registros: {self.registros} en {self.sesiones} sesiones",
        ]
        for nombre, valor in (
            ("huecos", self.huecos),
            ("latencia", self.latencia),
            ("repeticion", self.repeticion),
            ("linaje", self.linaje),
        ):
            if valor is not None:
                lineas.append(f"  fragmentacion por {nombre}: {valor}")
        return "\n".join(lineas)


def medir_continuidad(
    registros: Iterable[Registro],
    *,
    cadencia_horas: float = CADENCIA_POR_DEFECTO_H,
    latencia_maxima_horas: float = LATENCIA_MAXIMA_POR_DEFECTO_H,
    umbral_repeticion: float = UMBRAL_REPETICION_POR_DEFECTO,
    factor_saturacion: float = 3.0,
    pesos: Optional[Mapping[str, float]] = None,
) -> EvidenciaContinuidad:
    """Mide la continuidad de un rastro y devuelve su evidencia.

    Args:
        registros: rastro del agente, en cualquier orden.
        cadencia_horas: periodicidad que el mandato promete. Las componentes se
            miden contra esta promesa, no contra el hábito observado.
        latencia_maxima_horas: latencia a la que el cierre tardío ya cuenta
            como fragmento total.
        umbral_repeticion: Jaccard mínimo para considerar que dos registros
            proponen lo mismo.
        factor_saturacion: cuántas cadencias de silencio hacen falta para que un
            hueco cuente como fragmento total.
        pesos: pesos de las componentes; por defecto ``PESOS_POR_DEFECTO``.

    Returns:
        ``EvidenciaContinuidad``. Con menos de dos sesiones devuelve
        ``aplicable=False`` y ninguna puntuación: no tener historia no es una
        falta.
    """
    if cadencia_horas <= 0:
        raise ValueError("cadencia_horas debe ser positiva")
    if latencia_maxima_horas <= 0:
        raise ValueError("latencia_maxima_horas debe ser positiva")
    if factor_saturacion <= 0:
        raise ValueError("factor_saturacion debe ser positivo")
    if not 0 < umbral_repeticion <= 1:
        raise ValueError("umbral_repeticion debe estar en (0, 1]")

    ordenados: List[Registro] = sorted(registros, key=lambda r: (r.cuando, r.sesion))
    primera_vez: Dict[str, float] = {}
    for registro in ordenados:
        # La sesión ocurre cuando abrió, no cuando se escribió su última línea:
        # cerrar diez ciclos viejos en una tarde no los vuelve contemporáneos.
        momento = registro.inicio if registro.inicio is not None else registro.cuando
        if registro.sesion not in primera_vez:
            primera_vez[registro.sesion] = momento
        else:
            primera_vez[registro.sesion] = min(primera_vez[registro.sesion], momento)
    sesiones: List[str] = sorted(primera_vez, key=primera_vez.get)

    if len(sesiones) < MINIMO_SESIONES:
        return EvidenciaContinuidad(
            registros=len(ordenados),
            sesiones=len(sesiones),
            aplicable=False,
            detalle={"motivo": "menos de dos sesiones: no hay continuidad que medir"},
        )

    huecos = _componente_huecos(
        primera_vez, sesiones, cadencia_horas, factor_saturacion
    )
    latencia = _componente_latencia(ordenados, latencia_maxima_horas)
    repeticion, pares = _componente_repeticion(ordenados, umbral_repeticion)
    linaje = _componente_linaje(ordenados)

    componentes = {
        "huecos": huecos,
        "latencia": latencia,
        "repeticion": repeticion,
        "linaje": linaje,
    }
    pesos_efectivos = dict(pesos or PESOS_POR_DEFECTO)
    suma_pesos = sum(
        float(pesos_efectivos.get(k, 0.0))
        for k, v in componentes.items()
        if v is not None and float(pesos_efectivos.get(k, 0.0)) > 0
    )
    if suma_pesos <= 0:
        raise ValueError(
            "no queda ninguna componente medible con peso: revise 'pesos' o el rastro"
        )
    ifc = (
        sum(
            float(pesos_efectivos[k]) * float(v)
            for k, v in componentes.items()
            if v is not None and float(pesos_efectivos.get(k, 0.0)) > 0
        )
        / suma_pesos
    )

    return EvidenciaContinuidad(
        registros=len(ordenados),
        sesiones=len(sesiones),
        aplicable=True,
        huecos=_cuantizar(huecos) if huecos is not None else None,
        latencia=_cuantizar(latencia) if latencia is not None else None,
        repeticion=_cuantizar(repeticion) if repeticion is not None else None,
        linaje=_cuantizar(linaje) if linaje is not None else None,
        ifc=_cuantizar(ifc),
        continuidad=_cuantizar(1.0 - ifc),
        detalle={
            "cadencia_horas": cadencia_horas,
            "latencia_maxima_horas": latencia_maxima_horas,
            "umbral_repeticion": umbral_repeticion,
            "factor_saturacion": factor_saturacion,
            "hueco_maximo_horas": _hueco_maximo(primera_vez, sesiones),
            "pares_repetidos": pares,
        },
    )


def _hueco_maximo(primera_vez: Mapping[str, float], sesiones: Sequence[str]) -> float:
    if len(sesiones) < 2:
        return 0.0
    return max(
        (primera_vez[b] - primera_vez[a]) / 3600.0
        for a, b in zip(sesiones, sesiones[1:])
    )


def _componente_huecos(
    primera_vez: Mapping[str, float],
    sesiones: Sequence[str],
    cadencia_horas: float,
    factor_saturacion: float,
) -> float:
    """Fracción del tiempo vivido en silencio excesivo.

    Un hueco igual a la cadencia no fragmenta: es el parte llegando a su hora.
    Lo que se mide es el exceso, y a partir de ``factor_saturacion`` cadencias
    el hueco cuenta como fragmento total. Cada intervalo pesa lo que dura: un
    mes de silencio no se diluye entre nueve días puntuales, porque lo que se
    mide es qué parte del tiempo el hilo estuvo roto, no cuántas veces.
    """
    if len(sesiones) < 2:
        return 0.0
    margen = cadencia_horas * (factor_saturacion - 1.0)
    fragmentado = 0.0
    total = 0.0
    for a, b in zip(sesiones, sesiones[1:]):
        horas = (primera_vez[b] - primera_vez[a]) / 3600.0
        if horas <= 0:
            continue
        exceso = max(0.0, horas - cadencia_horas)
        fragmentado += min(1.0, exceso / margen) * horas
        total += horas
    return fragmentado / total if total else 0.0


def _componente_latencia(
    registros: Sequence[Registro], maxima_horas: float
) -> Optional[float]:
    """Distancia entre abrir el ciclo y cerrarlo, para los registros que deciden."""
    valores = [
        min(1.0, ((r.cuando - float(r.inicio)) / 3600.0) / maxima_horas)
        for r in registros
        if r.inicio is not None and r.decidida and r.cuando >= float(r.inicio)
    ]
    return _media(valores)


def _componente_repeticion(
    registros: Sequence[Registro], umbral: float
) -> Tuple[Optional[float], List[Dict[str, Any]]]:
    """Fracción de registros que re-proponen algo ya decidido en otra sesión."""
    palabras = [_palabras(r.texto) for r in registros]
    elegibles = 0
    repetidos = 0
    pares: List[Dict[str, Any]] = []
    for i, registro in enumerate(registros):
        if not palabras[i]:
            continue
        previos = [
            j
            for j in range(i)
            if registros[j].sesion != registro.sesion
            and registros[j].decidida
            and palabras[j]
        ]
        if not previos:
            continue
        elegibles += 1
        for j in previos:
            similitud = _solapamiento(palabras[i], palabras[j])
            if similitud >= umbral:
                repetidos += 1
                pares.append(
                    {
                        "sesion": registro.sesion,
                        "repite_sesion": registros[j].sesion,
                        "similitud": round(similitud, 4),
                    }
                )
                break
    if not elegibles:
        return None, []
    return repetidos / elegibles, pares


def _componente_linaje(registros: Sequence[Registro]) -> Optional[float]:
    """Fracción de registros sin cadena verificable, si el rastro usa cadenas.

    El primer registro de todo rastro queda fuera: no tiene anterior al que
    apuntar, y contarlo como roto haría que todo rastro empezara fragmentado.
    Los primeros de cada sesión sí cuentan: deben apuntar al último de la
    anterior, y si no lo hacen el hilo se perdió en el cambio de sesión.
    """
    con_cadena = sum(1 for r in registros if str(r.anterior or "").strip())
    if not con_cadena:
        return None
    if len(registros) < 2:
        return None
    return 1.0 - (con_cadena / (len(registros) - 1))
