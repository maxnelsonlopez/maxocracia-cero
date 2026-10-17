# -*- coding: utf-8 -*-
"""Contrato de la paginación del foro — y la cerca del conteo de consultas.

Hipótesis que quedó abierta el 9 de septiembre de 2026 (ciclo 024012) y se
ratificó en el cierre del 17 de octubre: "documentar el contrato del cursor y
añadir una prueba que cuente las consultas". El N+1 se había matado el día
anterior; lo que faltaba era la cerca para que no volviera y la razón escrita
de por qué se pagina por cursor y no por desplazamiento.

Contrato (resumen; el detalle vive en `docs/api/paginacion_por_cursor.md`):

- El cursor tiene la forma `<created_at>|<id>` y es opaco para el cliente.
- El orden es `(created_at, id)` descendente: lo nuevo primero.
- `next_cursor` vale `None` en la última página.
- Una página cuesta siempre dos consultas: la página y el conteo de respuestas.
"""

import app.forum_bp as forum_bp
from app.utils import get_db

# La página (1) + el conteo de respuestas con GROUP BY (1). Si aparece una
# tercera, es que volvió una consulta por entrada: el N+1 que se mató el 9-9.
CONSULTAS_POR_PAGINA = 2


def _publicar(auth_client, cantidad, prefijo="Entrada"):
    for i in range(cantidad):
        resp = auth_client.post(
            "/forum/posts",
            json={
                "kind": "question",
                "title": f"{prefijo} {i}",
                "body": "cuerpo de prueba para la paginación",
            },
        )
        assert resp.status_code == 201


def _sondear(auth_client, monkeypatch, url):
    """Mide cuántas consultas SELECT cuesta una petición del foro."""
    sentencias = []

    def conexion_espiada():
        conn = get_db()
        conn.set_trace_callback(sentencias.append)
        return conn

    with monkeypatch.context() as m:
        m.setattr(forum_bp, "get_db", conexion_espiada)
        resp = auth_client.get(url)
    assert resp.status_code == 200
    selects = [s for s in sentencias if s.strip().upper().startswith("SELECT")]
    return resp.get_json(), selects


def test_una_pagina_cuesta_lo_mismo_con_dos_entradas_que_con_diez(
    auth_client, monkeypatch
):
    """El guardián del N+1: el coste no puede crecer con el tamaño de la página."""
    _publicar(auth_client, 2)
    _, corta = _sondear(auth_client, monkeypatch, "/forum/posts?limit=20")

    _publicar(auth_client, 8, prefijo="Extra")
    datos, larga = _sondear(auth_client, monkeypatch, "/forum/posts?limit=20")

    assert datos["count"] >= 8  # la página sí creció...
    assert len(larga) == len(corta)  # ...pero las consultas no
    assert len(larga) <= CONSULTAS_POR_PAGINA


def test_el_cursor_recorre_la_plaza_sin_repetir_ni_saltar(auth_client):
    """La promesa del keyset: la unión de las páginas es la plaza entera."""
    _publicar(auth_client, 7)
    completos = auth_client.get("/forum/posts?limit=100").get_json()["posts"]
    esperados = [p["id"] for p in completos]

    vistos, cursor = [], None
    for _ in range(20):  # tope defensivo: si el cursor no avanza, el test lo dice
        url = "/forum/posts?limit=3"
        if cursor:
            url += f"&cursor={cursor}"
        data = auth_client.get(url).get_json()
        vistos.extend(p["id"] for p in data["posts"])
        cursor = data["next_cursor"]
        if not cursor:
            break

    assert vistos == esperados


def test_una_entrada_nueva_no_desplaza_la_segunda_pagina(auth_client):
    """Con desplazamiento por OFFSET esto fallaría: es la razón del cursor."""
    _publicar(auth_client, 4)
    primera = auth_client.get("/forum/posts?limit=2").get_json()

    _publicar(auth_client, 1, prefijo="Recién llegada")
    segunda = auth_client.get(
        f"/forum/posts?limit=2&cursor={primera['next_cursor']}"
    ).get_json()

    ids_primera = {p["id"] for p in primera["posts"]}
    ids_segunda = {p["id"] for p in segunda["posts"]}
    assert not (ids_primera & ids_segunda)


def test_la_ultima_pagina_avisa_que_no_hay_mas(auth_client):
    _publicar(auth_client, 2)
    data = auth_client.get("/forum/posts?limit=100").get_json()
    assert data["next_cursor"] is None


def test_un_cursor_mal_formado_se_rechaza_con_400(auth_client):
    """Un cursor roto no puede devolver la plaza entera en silencio."""
    assert auth_client.get("/forum/posts?cursor=sin-barra").status_code == 400
    respuesta = auth_client.get("/forum/posts?cursor=2026-01-01T00:00:00|abc")
    assert respuesta.status_code == 400
