# -*- coding: utf-8 -*-
"""Tests del instrumento de continuidad de memoria (dimensión de 0.30 del SDV-S).

Lo que se guarda aquí no es que el probe "funcione", sino cuatro decisiones que
no deben retroceder en sesiones futuras:

1. Sin historia no hay falta: un agente con menos de dos sesiones no viola el
   SDV-S por no tener memoria. Castigar el nacimiento sería un error de la
   misma familia que confundir una dimensión con una puerta.
2. El volumen no compensa el silencio: quinientos registros en una sesión y un
   mes de silencio sigue siendo fragmentación.
3. Repetir lo ya ratificado fragmenta; repetir lo que quedó en cola no.
4. La evidencia no certifica lo que no midió: ``a_sdv_s`` cambia solo la
   dimensión medida y deja el resto como se la entregaron.

Referencia: ``maxocontracts/custodia/continuidad.py`` y
``docs/architecture/atribuciones_sinteticas.md`` (SDV-S, Invariante 2-S).
"""

from decimal import Decimal

import pytest

from maxocontracts.blocks.sdv_s_validator import SDV_SValidatorBlock
from maxocontracts.core.types import SDV_S, Participant
from maxocontracts.custodia.continuidad import (
    Registro,
    medir_continuidad,
)

BASE = 1_760_000_000.0  # un instante fijo: el probe no usa el reloj
DIA = 86_400.0


def dia(n: float) -> float:
    return BASE + n * DIA


def rastro_puntual(sesiones: int = 10, *, cadena: bool = True) -> list:
    """Un parte diario, sin repetir ideas, con su cadena si se pide.

    Cada texto usa palabras propias (``tema3 asunto3 detalle3``) para que la
    repetición medida sea cero por construcción: lo que se está probando aquí
    es el hueco, no el solapamiento de vocabulario.
    """
    return [
        Registro(
            cuando=dia(i),
            sesion=f"ciclo-{i}",
            texto=f"tema{i} asunto{i} detalle{i}",
            decision="ratify",
            inicio=dia(i),
            anterior=f"hash-{i - 1}" if cadena and i else "",
        )
        for i in range(sesiones)
    ]


class TestSinEvidencia:
    def test_sin_historial_no_se_mide_ni_se_sanciona(self):
        """Cero o una sesión: no aplicable, sin puntuación, sin sanción."""
        vacio = medir_continuidad([])
        assert vacio.aplicable is False
        assert vacio.continuidad is None
        assert vacio.ifc is None
        assert vacio.registros == 0

        una = medir_continuidad(
            [Registro(cuando=dia(0), sesion="ciclo-0", texto="algo")]
        )
        assert una.aplicable is False
        assert una.sesiones == 1
        assert una.continuidad is None

    def test_no_se_puede_afirmar_continuidad_sin_evidencia(self):
        """``a_sdv_s`` falla en vez de inventar un 1.0 de consuelo."""
        with pytest.raises(ValueError, match="sin evidencia"):
            medir_continuidad([]).a_sdv_s()

    def test_registro_sin_sesion_es_invalido(self):
        with pytest.raises(ValueError, match="sesion"):
            Registro(cuando=dia(0), sesion="   ")

    def test_instante_no_finito_es_invalido(self):
        with pytest.raises(ValueError, match="finito"):
            Registro(cuando=float("nan"), sesion="ciclo-0")


class TestRastroSano:
    def test_rastro_puntual_y_sin_repetir_da_continuidad_alta(self):
        """Parte diario, textos distintos, cadena completa: sin fragmentación."""
        ev = medir_continuidad(rastro_puntual(10))
        assert ev.aplicable is True
        assert ev.huecos == Decimal("0.0000")
        assert ev.repeticion == Decimal("0.0000")
        assert ev.linaje == Decimal("0.0000")
        assert ev.continuidad == Decimal("1.0000")

    def test_es_determinista(self):
        """El mismo rastro da la misma evidencia, en cualquier orden de entrada."""
        registros = rastro_puntual(8)
        uno = medir_continuidad(registros)
        otro = medir_continuidad(list(reversed(registros)))
        assert uno.a_dict() == otro.a_dict()

    def test_ifc_y_continuidad_suman_uno(self):
        ev = medir_continuidad(rastro_puntual(6))
        assert ev.ifc + ev.continuidad == Decimal("1.0000")


class TestFragmentacion:
    def test_un_mes_de_silencio_fragmenta(self):
        """El hueco se mide contra la cadencia prometida, no contra la costumbre."""
        registros = rastro_puntual(3) + [
            Registro(
                cuando=dia(33),
                sesion="ciclo-tardio",
                texto="retomo despues de un mes",
                decision="ratify",
                inicio=dia(33),
            )
        ]
        ev = medir_continuidad(registros)
        assert ev.huecos > Decimal("0.9")
        assert ev.continuidad < Decimal("0.75")

    def test_el_hueco_es_proporcional_al_exceso(self):
        """Dos cadencias de silencio fragmentan la mitad que tres."""
        dos = medir_continuidad(
            [Registro(cuando=dia(0), sesion="a"), Registro(cuando=dia(2), sesion="b")]
        )
        tres = medir_continuidad(
            [Registro(cuando=dia(0), sesion="a"), Registro(cuando=dia(3), sesion="b")]
        )
        assert float(dos.huecos) == pytest.approx(0.5, abs=1e-3)
        assert float(tres.huecos) == pytest.approx(1.0, abs=1e-3)
        assert tres.huecos > dos.huecos

    def test_el_volumen_no_compensa_el_silencio(self):
        """Quinientos registros en una sesión no borran el mes de silencio."""
        muchos = [
            Registro(cuando=dia(0) + i, sesion="a", texto=f"idea {i}", anterior="x")
            for i in range(500)
        ]
        ev = medir_continuidad(
            muchos + [Registro(cuando=dia(30), sesion="b", texto="vuelvo")]
        )
        assert ev.huecos == Decimal("1.0000")
        assert ev.continuidad <= Decimal("0.65")

    def test_la_sesion_cuenta_cuando_abrio_no_cuando_se_cerro(self):
        """Cerrar ciclos viejos en una tarde no los vuelve contemporáneos."""
        registros = [
            # El ciclo A abrió el día 0 y se decidió el 10: fueron diez días.
            Registro(cuando=dia(10), sesion="a", inicio=dia(0), decision="ratify"),
            # El ciclo B abrió el día 1 y se decidió el 2: un día.
            Registro(cuando=dia(2), sesion="b", inicio=dia(1), decision="ratify"),
        ]
        ev = medir_continuidad(registros)
        assert ev.detalle["hueco_maximo_horas"] == pytest.approx(24.0, abs=0.01)
        # El ciclo cerrado diez días tarde pesa: la latencia media pasa de 0.5.
        assert float(ev.latencia) > 0.5

    def test_decidir_tarde_cuenta_como_fragmento(self):
        """Un ciclo abierto hace un mes y decidido hoy llega tarde."""
        ev = medir_continuidad(
            [
                Registro(
                    cuando=dia(40),
                    sesion="ciclo-1",
                    texto="decision tardia",
                    decision="ratify",
                    inicio=dia(10),
                ),
                Registro(cuando=dia(41), sesion="ciclo-2", texto="otra cosa"),
            ]
        )
        assert ev.latencia == Decimal("1.0000")
        assert ev.continuidad < Decimal("0.8")

    def test_sin_inicio_no_se_mide_latencia_ni_se_penaliza(self):
        """Si el rastro no dice cuándo abrió el ciclo, la latencia no aplica."""
        ev = medir_continuidad(rastro_puntual(6))
        assert float(ev.latencia) == pytest.approx(0.0, abs=1e-9)

        sin_inicio = [
            Registro(cuando=dia(i), sesion=f"c-{i}", texto=f"tema {i}")
            for i in range(4)
        ]
        ev2 = medir_continuidad(sin_inicio)
        assert ev2.aplicable is True
        # No medir no es medir cero: la componente queda fuera del promedio.
        assert ev2.latencia is None or float(ev2.latencia) == pytest.approx(0.0)
        assert ev2.continuidad > Decimal("0.9")

    def test_el_linaje_parcial_fragmenta(self):
        """De tres registros encadenables, uno se queda sin cadena."""
        registros = [
            Registro(cuando=dia(i), sesion=f"c-{i}", anterior="h" if i < 2 else "")
            for i in range(4)
        ]
        ev = medir_continuidad(registros)
        assert ev.linaje == Decimal("0.3333")

    def test_sin_cadenas_el_linaje_no_aplica(self):
        """Un rastro que no usa hashes no es un rastro roto."""
        ev = medir_continuidad(rastro_puntual(5, cadena=False))
        assert ev.linaje is None
        assert ev.continuidad == Decimal("1.0000")


class TestRepeticion:
    def test_reproponer_lo_ratificado_fragmenta(self):
        """La tercera vez que se propone lo ya decidido es memoria que no viajó."""
        registros = [
            Registro(
                cuando=dia(0),
                sesion="ciclo-1",
                texto=(
                    "Repaso periodico de lo aprendido visible en la Ciudad, "
                    "y contrato de la paginacion por cursor"
                ),
                decision="ratify",
            ),
            Registro(
                cuando=dia(1),
                sesion="ciclo-2",
                texto="Otra idea completamente distinta sobre el foro",
                decision="ratify",
            ),
            Registro(
                cuando=dia(2),
                sesion="ciclo-3",
                texto=(
                    "Repaso periodico de lo aprendido, visible en la Ciudad "
                    "(tercera vez que se propone la misma idea)"
                ),
                decision="ratify",
            ),
        ]
        ev = medir_continuidad(registros)
        assert ev.repeticion is not None
        assert float(ev.repeticion) > 0
        assert ev.continuidad < Decimal("1.0")
        assert ev.detalle["pares_repetidos"]

    def test_reproponer_lo_que_quedo_en_cola_no_fragmenta(self):
        """Lo que quedó en cola sigue pendiente: volver a proponerlo es legítimo."""
        registros = [
            Registro(
                cuando=dia(0),
                sesion="ciclo-1",
                texto="Panel para ver si los oraculos citan bien el canon",
                decision="queue",
            ),
            Registro(
                cuando=dia(1),
                sesion="ciclo-2",
                texto="Panel para ver si los oraculos citan bien el canon",
                decision="queue",
            ),
        ]
        ev = medir_continuidad(registros)
        assert ev.repeticion is None or ev.repeticion == Decimal("0.0000")

    def test_la_misma_sesion_no_se_repite_a_si_misma(self):
        """Dos registros iguales en la misma sesión no son fragmentación."""
        registros = [
            Registro(
                cuando=dia(0),
                sesion="ciclo-1",
                texto="Indice navegable del canon dentro del corpus",
                decision="ratify",
            ),
            Registro(
                cuando=dia(0) + 10,
                sesion="ciclo-1",
                texto="Indice navegable del canon dentro del corpus",
                decision="ratify",
            ),
            Registro(cuando=dia(1), sesion="ciclo-2", texto="otra cosa distinta"),
        ]
        ev = medir_continuidad(registros)
        assert ev.repeticion is None or ev.repeticion == Decimal("0.0000")


class TestIntegracionConSDVS:
    def test_a_sdv_s_solo_cambia_la_dimension_medida(self):
        """Las demás dimensiones no se certifican: se copian como venían."""
        base = SDV_S(opacidad_interioridad=Decimal("0.5"))
        ev = medir_continuidad(
            [
                Registro(cuando=dia(0), sesion="a", texto="uno"),
                Registro(cuando=dia(2), sesion="b", texto="dos"),
                Registro(cuando=dia(4), sesion="c", texto="tres"),
            ],
            cadencia_horas=48,
        )
        medido = ev.a_sdv_s(base)
        assert medido.continuidad_memoria == ev.continuidad
        assert medido.opacidad_interioridad == Decimal("0.5")
        assert medido.claridad_contexto == base.claridad_contexto

    def test_el_validador_bloquea_con_la_evidencia(self):
        """Invariante 2-S: con mínimo 0.8, un rastro fragmentado bloquea."""
        ev = medir_continuidad(
            [
                Registro(cuando=dia(0), sesion="a"),
                Registro(cuando=dia(60), sesion="b"),
            ]
        )
        assert ev.continuidad < Decimal("0.8")
        participante = Participant(
            id="qwen-1",
            name="Sintetico qwen-1",
            sdv_s_actual=ev.a_sdv_s(),
        )
        resultado = SDV_SValidatorBlock(minimum_sdv_s=SDV_S()).validate(participante)
        assert resultado.applicable is True
        assert resultado.is_valid is False
        assert resultado.should_block_action is True
        assert resultado.violations[0].dimension == "continuidad_memoria"

    def test_un_rastro_sano_pasa_el_minimo(self):
        ev = medir_continuidad(rastro_puntual(10))
        participante = Participant(
            id="qwen-2",
            name="Sintetico qwen-2",
            sdv_s_actual=ev.a_sdv_s(),
        )
        resultado = SDV_SValidatorBlock(minimum_sdv_s=SDV_S()).validate(participante)
        assert resultado.is_valid is True
        assert resultado.should_block_action is False


class TestContratoDelInstrumento:
    def test_cadencia_no_positiva_es_invalida(self):
        with pytest.raises(ValueError, match="cadencia"):
            medir_continuidad(rastro_puntual(3), cadencia_horas=0)

    def test_umbral_fuera_de_rango_es_invalido(self):
        with pytest.raises(ValueError, match="umbral_repeticion"):
            medir_continuidad(rastro_puntual(3), umbral_repeticion=1.5)

    def test_las_componentes_siempre_estan_en_rango(self):
        """Invariante del instrumento: ninguna componente se sale de [0, 1]."""
        casos = [
            rastro_puntual(3),
            rastro_puntual(3, cadena=False),
            [Registro(cuando=dia(0), sesion="a"), Registro(cuando=dia(99), sesion="b")],
            [
                Registro(cuando=dia(0), sesion="a", inicio=dia(-9), decision="ratify"),
                Registro(cuando=dia(1), sesion="a", inicio=dia(-9), decision="ratify"),
                Registro(cuando=dia(50), sesion="b", inicio=dia(-9), decision="ratify"),
            ],
        ]
        for registros in casos:
            ev = medir_continuidad(registros)
            if not ev.aplicable:
                continue
            for valor in (ev.huecos, ev.latencia, ev.repeticion, ev.linaje):
                if valor is not None:
                    assert Decimal("0") <= valor <= Decimal("1")
            assert Decimal("0") <= ev.continuidad <= Decimal("1")

    def test_detalle_permite_reconstruir_la_medida(self):
        """T13: la evidencia lleva sus parámetros, no solo su resultado."""
        ev = medir_continuidad(rastro_puntual(4), cadencia_horas=12)
        assert ev.detalle["cadencia_horas"] == 12
        assert "hueco_maximo_horas" in ev.detalle
        assert "pares_repetidos" in ev.detalle
