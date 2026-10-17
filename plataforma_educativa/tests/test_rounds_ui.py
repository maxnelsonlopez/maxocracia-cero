# -*- coding: utf-8 -*-
"""Guardianes de la pantalla de repaso — el servidor ya sabía, la persona no.

El mecanismo de repaso existía desde el 9 de septiembre con seis pruebas, pero
mostrarlo en la Ciudad fue la propuesta más votada y la menos ejecutada de todo
el periodo: volvió a aparecer en ocho de los diez ciclos del Concilio porque
nadie cerraba el bucle de decisiones. Estos guardianes impiden que la pantalla
se desconecte en silencio otra vez.
"""

from pathlib import Path

PLATAFORMA = Path(__file__).resolve().parents[1]
INDICE = PLATAFORMA / "templates" / "index.html"
APP_JS = PLATAFORMA / "static" / "app.js"
ESTILOS = PLATAFORMA / "static" / "style.css"


def test_la_ciudad_ofrece_repasar_lo_aprendido():
    """La puerta existe: botón, ventana y cuerpo donde se pinta la lista."""
    html = INDICE.read_text(encoding="utf-8")
    assert 'id="btn-rounds"' in html
    assert 'id="rounds-modal"' in html
    assert 'id="rounds-body"' in html


def test_la_pantalla_esta_conectada_al_servidor_no_solo_dibujada():
    """Sin esto, la ventana se abriría vacía para siempre."""
    js = APP_JS.read_text(encoding="utf-8")
    assert '"/api/me/rounds"' in js
    assert '"/api/topics/"' in js
    assert 'btn-rounds' in js


def test_la_pantalla_habla_en_lenguaje_natural_sin_jerga():
    """La regla del proyecto: el nombre dice el concepto, no lo abrevía.

    "anti-δ" puede vivir en un comentario del código (es el nombre del corpus),
    pero jamás debería llegar a los ojos de quien estudia.
    """
    html = INDICE.read_text(encoding="utf-8")
    assert "anti-δ" not in html
    assert "Repasar lo aprendido" in html

    js = APP_JS.read_text(encoding="utf-8")
    assert "es cuidado" in js  # la idea explicada, no el símbolo


def test_el_repaso_tiene_rostro_visual():
    """Sin estilo propio la lista se ve como un chorizo de texto."""
    css = ESTILOS.read_text(encoding="utf-8")
    assert ".round-item" in css
