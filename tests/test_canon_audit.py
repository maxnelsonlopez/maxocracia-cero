# -*- coding: utf-8 -*-
"""Tests de la auditoría del corpus canónico.

Motivación verificada (16-09-2026): `docs/architecture/atribuciones_sinteticas.md`
medía 46.920 chars con un tope de 45.000 en `CANON_FILES`. `_read_head` recorta
por la cabeza, así que se perdían 1.920 chars **del final** — que eran su §3
("cómo agregar una atribución") y su §4 (el ledger como sustento). El Concilio
deliberaba sin leer la regla que mantiene vivo su propio registro.

El primer test de este archivo es la regresión: si alguien vuelve a exceder un
tope, falla el día que ocurre en vez de descubrirse semanas después.
"""

import sys
from pathlib import Path

import pytest

from maxocontracts.concilio.canon import (
    CANON_FILES,
    DEFAULT_MAX_CHARS,
    EstadoArchivo,
    auditar_corpus,
    fuentes_recortadas,
    read_canon,
)

REPO = Path(__file__).resolve().parents[1]


# ── La regresión sobre el repo real ───────────────────────────────


def test_ninguna_fuente_del_canon_esta_recortada():
    """El Concilio debe leer todo lo que dice leer.

    Si esto falla, NO se arregla bajando el test: se sube el tope en
    `CANON_FILES` o se recorta el documento a mano. Un recorte silencioso es
    una amputación silenciosa de la memoria del sistema.
    """
    recortadas = fuentes_recortadas(str(REPO))
    detalle = "; ".join(f"{e.ruta} ({e.caracteres} > {e.tope})" for e in recortadas)
    assert recortadas == [], f"fuentes del canon recortadas: {detalle}"


def test_el_corpus_ensamblado_no_contiene_ningun_recorte():
    """El invariante real: ninguna fuente aparece recortada en el corpus final.

    Nota de diseño (16-09-2026): los topes por archivo son techos INDIVIDUALES,
    no una partición del presupuesto global — su suma (343.000) supera a
    `DEFAULT_MAX_CHARS` a propósito, porque ningún archivo llega a su techo a la
    vez. Por eso el invariante no se comprueba sumando topes (error de la
    primera versión de este test) sino buscando la marca de recorte en el corpus
    ya ensamblado: si no está, el Concilio leyó todo.
    """
    corpus = read_canon(str(REPO))
    assert "[recortado por el Concilio]" not in corpus
    assert len(corpus) <= DEFAULT_MAX_CHARS


def test_el_corpus_deja_margen_para_la_proxima_sesion():
    """El corpus crece (el registro crece): debe quedar sitio antes del techo."""
    margen = DEFAULT_MAX_CHARS - len(read_canon(str(REPO)))
    assert margen >= 2_000, (
        f"margen {margen} sobre el presupuesto {DEFAULT_MAX_CHARS}: "
        "la próxima entrada del registro podría empujar el corpus al recorte"
    )


def test_el_registro_tiene_margen_para_la_proxima_entrada():
    """El registro crece por diseño (§3): debe quedar sitio para la próxima sesión.

    No se exige un porcentaje grande a propósito: medido el 16-09-2026, el tope
    máximo del registro que mantiene el peor caso dentro del presupuesto global
    es 56.981, así que el registro vive cerca de su techo. Cuando este margen se
    agote, el arreglo NO es subir el tope otra vez: es destilar el registro
    (comprimir entradas antiguas), igual que la memoria del workspace destila
    los diarios de más de 30 días. Una memoria que crece sin mantenimiento se
    recorta sola tarde o temprano.
    """
    registro = next(
        e
        for e in auditar_corpus(str(REPO))
        if e.ruta.endswith("atribuciones_sinteticas.md")
    )
    assert registro.existe
    assert registro.holgura >= 2_000, (
        f"holgura {registro.holgura} sobre tope {registro.tope}: "
        "el registro está a punto de recortarse otra vez — destilar, no ampliar"
    )


def test_el_handoff_no_contiene_copia_de_git_log():
    """Regla de destilación (09-10-2026): git guarda la historia, el handoff apunta.

    El §5 llegó a pesar 3.913 chars como copia de `git log --oneline` (obsoleta
    desde agosto). Si alguien vuelve a pegar el log aquí, este test lo detecta
    el mismo día en vez de descubrirse cuando el tope apriete.
    """
    texto = (REPO / "docs" / "SESION_NEXT_PROMPT.md").read_text(encoding="utf-8")
    marker = "## 5. Historia"
    idx = texto.find(marker)
    assert idx != -1, "el handoff debe conservar su §5 como puntero a git"
    siguiente = texto.find("\n## ", idx + len(marker))
    seccion = texto[idx : siguiente if siguiente != -1 else idx + 3000]
    assert len(seccion) < 1_200, (
        f"§5 pesa {len(seccion)} chars: vuelve a ser una copia del log, no un puntero"
    )
    assert "git log --oneline" in seccion, "el §5 debe decir cómo reproducir la historia en vivo"
    entradas = seccion.count("fix(deps):") + seccion.count("feat(edu-ux):")
    assert entradas <= 2, f"§5 contiene {entradas} líneas de log copiado"


def test_el_handoff_deja_margen_para_la_proxima_sesion():
    """El handoff crece por diseño (jornadas al pie): debe quedar sitio."""
    handoff = next(
        e for e in auditar_corpus(str(REPO)) if e.ruta.endswith("SESION_NEXT_PROMPT.md")
    )
    assert handoff.existe
    assert handoff.holgura >= 2_000, (
        f"holgura {handoff.holgura} sobre tope {handoff.tope}: "
        "el handoff está a punto de recortarse — destilar, no ampliar"
    )


# ── Capas documentales (15-10-2026): el handoff es estado + índice ──
# Las jornadas cerradas viven en docs/historial/jornadas/ (fuera del corpus,
# sin techo global). La regla de "destilar, no ampliar" se cumple a capas:
# el handoff no crece con la historia; cada historia tiene su archivo.


def _punteros_de_jornada() -> list:
    """(fecha, ruta) de cada línea del índice de jornadas del handoff."""
    import re

    texto = (REPO / "docs" / "SESION_NEXT_PROMPT.md").read_text(encoding="utf-8")
    inicio = texto.find("## Bitácora de jornadas")
    if inicio == -1:
        return []
    seccion = texto[inicio:]
    return re.findall(r"^- \[(\d{4}-\d{2}-\d{2})\]\(([^)]+)\)", seccion, re.M)


def test_el_handoff_es_indice_y_no_guarda_cuerpos_de_jornada():
    """Capa 1: ninguna jornada con cuerpo vive en el handoff — solo su índice."""
    texto = (REPO / "docs" / "SESION_NEXT_PROMPT.md").read_text(encoding="utf-8")
    assert "## Bitácora de jornadas" in texto, "el handoff perdió su índice de capas"
    assert "\n## Jornada " not in texto, (
        "hay una jornada con cuerpo en el handoff: archivarla en "
        "docs/historial/jornadas/ y dejar solo su línea en el índice"
    )


def test_los_punteros_del_indice_resuelven_en_historial():
    """Capa 1→2: cada jornada del índice existe; ninguna se queda sin índice."""
    punteros = _punteros_de_jornada()
    assert len(punteros) >= 5, f"solo {len(punteros)} jornadas en el índice"
    for fecha, ruta in punteros:
        destino = (REPO / "docs" / ruta).resolve()
        assert destino.exists(), f"el índice apunta a {ruta} y no existe"
        assert destino.name == f"{fecha}.md"
    archivos = {p.name for p in (REPO / "docs" / "historial" / "jornadas").glob("*.md")}
    indexados = {ruta.split("/")[-1] for _, ruta in punteros}
    assert archivos == indexados, (
        f"huérfanas: {sorted(archivos - indexados)}; "
        f"fantasma: {sorted(indexados - archivos)}"
    )


def test_cada_jornada_archivada_cabe_en_su_tope():
    """Capa 2: techo por jornada (8k) — si no cabe, destilar ESA jornada, no el handoff."""
    for archivo in sorted((REPO / "docs" / "historial" / "jornadas").glob("*.md")):
        n = len(archivo.read_text(encoding="utf-8"))
        assert n <= 8_000, (
            f"{archivo.name} pesa {n} chars: destilar esa jornada en su capa"
        )


def test_el_archivo_del_briefing_cabe_y_su_indice_esta_en_el_canon():
    """El briefing por hitos no es un ático sin guardián.

    El 01-11-2026 la tabla de 48 hitos (17.202 chars) salió del handoff. Su
    versión completa se archiva en `docs/historial/briefing_por_hitos.md` —para
    lectura humana— y el Concilio lee el **índice** (`briefing_indice.md`), que
    es lo único que cabe en el presupuesto. Las dos mitades necesitan guardián:
    el índice, contra el crecimiento silencioso; la tabla, contra la deriva de un
    archivo que el handoff promete y ya no vigila el corpus.
    """
    from maxocontracts.concilio.canon import CANON_FILES

    tablas = dict(CANON_FILES)
    indice_ruta = "docs/historial/briefing_indice.md"
    tabla_ruta = "docs/historial/briefing_por_hitos.md"

    assert indice_ruta in tablas, "el índice salió del corpus: el Concilio vuelve a no saber qué está hecho"
    for ruta, tope in ((indice_ruta, tablas[indice_ruta]), (tabla_ruta, 21_000)):
        archivo = REPO / ruta
        assert archivo.exists(), f"{ruta} no existe y el handoff apunta a él"
        n = len(archivo.read_text(encoding="utf-8"))
        assert n <= tope, f"{ruta} pesa {n} chars y su tope es {tope}"
        assert tope - n >= 1_000, (
            f"{ruta}: holgura {tope - n} sobre el tope: destilar, no ampliar"
        )

    handoff = (REPO / "docs" / "SESION_NEXT_PROMPT.md").read_text(encoding="utf-8")
    assert "briefing_indice.md" in handoff, "el handoff no dice dónde está el índice de hitos"


def test_el_ledger_deepseek_conserva_las_huellas():
    """Destilar es comprimir, no amputar: cada ficha guarda fecha, obra y huella.

    La sección DeepSeek se destiló el 09-10-2026 (10.881 chars de prosa a fichas
    de Capa 1). Si alguien edita el ledger y pierde las huellas, este test lo
    detecta: el texto íntegro vive en el tag `corpus/registro-pre-ledger-*`.
    """
    import re

    texto = (REPO / "docs" / "architecture" / "atribuciones_sinteticas.md").read_text(
        encoding="utf-8"
    )
    inicio = texto.find('### DeepSeek — "el puente constructor"')
    assert inicio != -1
    fin = texto.find("### ox-alpha", inicio)
    seccion = texto[inicio : fin if fin != -1 else inicio + 6000]
    assert len(seccion) < 5_000, (
        f"sección DeepSeek pesa {len(seccion)} chars: el ledger volvió a ser prosa"
    )
    assert "corpus/registro-pre-ledger-" in seccion, "el ledger debe citar su tag de archivo"
    huellas = re.findall(r"\b[0-9a-f]{7,40}\b", seccion)
    assert len(huellas) >= 20, (
        f"solo {len(huellas)} huellas de commit en el ledger: se perdió trazabilidad"
    )
    for testigo in ("guide_bp", "seed_cohorte_cero", "skills.py", "tree.py", "FormWizard"):
        assert testigo in seccion, f"el ledger perdió la obra testigo '{testigo}'"


def test_el_ledger_destilado_no_tiene_lineas_invisibles():
    """Lo que no es ficha ni nota `>` no llega al Concilio: es una línea muerta.

    `canon._leer_ledger` sirve a F1/F2 solo las líneas que empiezan por `>` o las
    fichas con fecha (`- (d/m…`). Cualquier otra línea de la sección destilada
    existe en el archivo y **no** en el corpus: el Concilio delibera sin ella y
    nadie se entera. El 31-10-2026 apareció una huérfana de una destilación
    anterior —`47a0cc; F5 de 19, 20 y 23 cerrados`— que había perdido su prefijo:
    este guardián la habría cazado el día que se escribió.

    No es cosmética: una destilación que suelta fragmentos no comprime, amputa.
    """
    from maxocontracts.concilio.canon import _FICHA_RE  # el predicado del lector

    texto = (REPO / "docs" / "architecture" / "atribuciones_sinteticas.md").read_text(
        encoding="utf-8"
    )
    inicio = texto.find("### DeepSeek")
    assert inicio != -1
    fin = texto.find("\n### ", inicio + 10)
    seccion = texto[inicio : fin if fin != -1 else inicio + 8_000]
    con_contenido = [
        ln for ln in seccion.splitlines() if ln.strip() and not ln.startswith("### ")
    ]
    invisibles = [
        ln for ln in con_contenido if not (ln.startswith(">") or _FICHA_RE.match(ln))
    ]
    assert not invisibles, (
        "el Concilio no lee estas líneas del ledger (no son ficha ni nota `>`): "
        + " | ".join(ln.strip()[:70] for ln in invisibles)
    )


def test_el_tag_pre_ledger_resuelve_en_git():
    """El archivo del ledger no es una copia: es un tag que debe resolver."""
    import subprocess

    proc = subprocess.run(
        ["git", "rev-parse", "--verify", "corpus/registro-pre-ledger-20261009"],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert proc.returncode == 0, (
        "el tag de archivo pre-ledger no resuelve: el ledger apunta al vacío"
    )


def test_el_corpus_ensamblado_cabe_en_el_tope_global():
    corpus = read_canon(str(REPO))
    assert len(corpus) <= DEFAULT_MAX_CHARS


def test_todos_los_archivos_del_canon_existen():
    faltantes = [e.ruta for e in auditar_corpus(str(REPO)) if not e.existe]
    assert faltantes == [], f"fuentes ausentes del canon: {faltantes}"


# ── La auditoría en sí (con raíz temporal) ────────────────────────


def _raiz_falsa(tmp_path: Path, exceder: str = "", faltar: str = "") -> Path:
    """Crea las rutas de CANON_FILES con contenido mínimo y controlado."""
    for ruta, tope in CANON_FILES:
        destino = tmp_path / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        if ruta == faltar:
            continue
        if ruta == exceder:
            destino.write_text("x" * (tope + 37), encoding="utf-8")
        else:
            destino.write_text("contenido breve\n", encoding="utf-8")
    return tmp_path


def test_detecta_una_fuente_recortada(tmp_path):
    raiz = _raiz_falsa(tmp_path, exceder="maxocontracts/core/axioms.py")
    recortadas = fuentes_recortadas(str(raiz))
    assert [e.ruta for e in recortadas] == ["maxocontracts/core/axioms.py"]
    estado = recortadas[0]
    assert estado.recortado is True
    assert estado.holgura == 0
    assert estado.caracteres - estado.tope == 37


def test_corpus_integro_no_reporta_nada(tmp_path):
    raiz = _raiz_falsa(tmp_path)
    assert fuentes_recortadas(str(raiz)) == []
    estados = auditar_corpus(str(raiz))
    assert len(estados) == len(CANON_FILES)
    assert all(e.existe and not e.recortado for e in estados)


def test_reporta_archivo_ausente_sin_reventar(tmp_path):
    raiz = _raiz_falsa(tmp_path, faltar="maxocontracts/core/axioms.py")
    estados = {e.ruta: e for e in auditar_corpus(str(raiz))}
    ausente = estados["maxocontracts/core/axioms.py"]
    assert ausente.existe is False
    assert ausente.caracteres == 0
    # Ausente no es lo mismo que recortado: no cuenta como amputación.
    assert ausente.recortado is False
    assert fuentes_recortadas(str(raiz)) == []


def test_estado_archivo_es_inmutable():
    estado = EstadoArchivo("x.md", True, 10, 20)
    with pytest.raises(Exception):
        estado.tope = 99  # type: ignore[misc]


# ── El comando (veredicto duro) ───────────────────────────────────


def _cargar_script():
    sys.path.insert(0, str(REPO / "scripts"))
    import auditar_canon

    return auditar_canon


def test_el_comando_sale_cero_con_corpus_integro(tmp_path):
    script = _cargar_script()
    assert script.main(["--root", str(_raiz_falsa(tmp_path))]) == 0


def test_el_comando_sale_uno_con_fuente_recortada(tmp_path, capsys):
    script = _cargar_script()
    raiz = _raiz_falsa(tmp_path, exceder="docs/SESION_NEXT_PROMPT.md")
    assert script.main(["--root", str(raiz)]) == 1
    salida = capsys.readouterr().out
    assert "RECORTADO" in salida
    assert "se leen incompletas" in salida


def test_el_comando_corre_sobre_el_repo_real(capsys):
    script = _cargar_script()
    assert script.main([]) == 0
    assert "integro" in capsys.readouterr().out
