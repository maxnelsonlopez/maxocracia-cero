# -*- coding: utf-8 -*-
"""Guardián del mandato de autonomía de aplicación (21-11-2026).

El mandato cambia quién decide: lo de aplicación dentro del canon se ejecuta sin
voto previo; los axiomas, lo irreversible y lo que toca personas siguen siendo del
custodio. Este test fija que el documento exista, que se subordine al Axioma 0 y
que los límites humanos no se caigan en una edición futura.

Referencia: `docs/architecture/mandato_autonomia_aplicacion.md`.
"""

from __future__ import annotations

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MANDATO = RAIZ / "docs" / "architecture" / "mandato_autonomia_aplicacion.md"
HANDOFF = RAIZ / "docs" / "SESION_NEXT_PROMPT.md"


def _texto() -> str:
    return MANDATO.read_text(encoding="utf-8")


def _plano() -> str:
    """Minúsculas y espacios colapsados: el texto envuelve líneas, no cambia."""
    return " ".join(_texto().lower().split())


def test_el_mandato_existe_y_esta_firmado():
    """Un mandato sin firma no autoriza nada."""
    texto = _texto()
    assert "Max Nelson López Restrepo" in texto
    assert "21-11-2026" in texto
    assert "vigente" in texto.lower()


def test_el_mandato_se_subordina_al_axioma_0_y_al_canon():
    """La autonomía no está por encima de la Directiva Mayor."""
    texto = _plano()
    assert "axioma 0" in texto
    assert "directiva mayor" in texto
    assert "el canon no se delega" in texto
    assert "a0" in texto


def test_los_seis_limites_humanos_siguen_escritos():
    """Axiomas, irreversibles, personas, dinero, publicación y meta-reglas."""
    texto = _plano()
    for limite in (
        "axiomas, canon, ava, umbrales e invariantes",
        "irreversible",
        "privacidad, esi, modo escudo",
        "dinero real",
        "publicación externa",
        "instrucciones, pesos y quórum",
    ):
        assert limite in texto, f"el mandato perdió el límite: {limite}"


def test_el_control_es_evidencia_y_reversion_no_intencion():
    """La condición de validez: rama, pruebas, T13 y git revert."""
    texto = _plano()
    assert "rama" in texto
    assert "pruebas verdes" in texto
    assert "t13" in texto
    assert "git revert" in texto
    assert "la intención buena no" in texto


def test_la_meta_regla_no_la_cambia_una_maquina():
    """Regla 6: la constitución del Concilio no se auto-concede."""
    assert "no la cambia una máquina" in _plano()


def test_el_handoff_apunta_al_mandato():
    """El estado de la sesión no puede olvidar el documento que lo autoriza."""
    handoff = HANDOFF.read_text(encoding="utf-8")
    assert "mandato_autonomia_aplicacion.md" in handoff
