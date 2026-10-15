# -*- coding: utf-8 -*-
"""Backlog UX mundana vivo (15-10-2026).

Auditoría Mimo + Max: el backlog de alert() por archivo debe COINCIDIR con el
código real. Si alguien migra alerts sin actualizar el doc (o actualiza el doc
sin migrar), el test falla el mismo día — el backlog no puede ser ficción.

Además: los 3 usos de window.prompt/window.confirm migrados a Pregunta.tsx
(15-10) no deben reaparecer.
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FRONT = REPO / "frontend" / "app"
BACKLOG = REPO / "docs" / "architecture" / "backlog_ux_mundana.md"


def _filas_de_alerts() -> list:
    """(conteo, ruta) de cada fila de la tabla §1 del backlog."""
    texto = BACKLOG.read_text(encoding="utf-8")
    filas = re.findall(r"^\| (\d+) \| `([^`]+)` \|", texto, re.M)
    return [(int(n), ruta) for n, ruta in filas]


def _total_declarado() -> int:
    texto = BACKLOG.read_text(encoding="utf-8")
    m = re.search(r"\| \*\*(\d+)\*\* \| \*\*total\*\* \|", texto)
    assert m, "el backlog perdió su fila de total"
    return int(m.group(1))


def _conteo_alerts(ruta: str) -> int:
    texto = (FRONT / ruta).read_text(encoding="utf-8")
    return len(re.findall(r"\balert\(", texto))


def test_la_tabla_de_alerts_coincide_con_el_codigo():
    """Guardián de exactitud: doc == código, o el doc se actualiza hoy."""
    filas = _filas_de_alerts()
    assert len(filas) >= 8, f"solo {len(filas)} filas en la tabla del backlog"
    for declarado, ruta in filas:
        real = _conteo_alerts(ruta)
        assert real == declarado, (
            f"{ruta}: el backlog dice {declarado} alert() y hay {real} — "
            "actualizar docs/architecture/backlog_ux_mundana.md (§1)"
        )
    assert sum(n for n, _ in filas) == _total_declarado(), (
        "la suma de la tabla no cuadra con la fila de total"
    )


def test_no_reaparecen_prompt_confirm_nativos():
    """Los 3 migrados a Pregunta.tsx (15-10) no deben volver a window.*."""
    reincidentes = []
    for archivo in FRONT.rglob("*.tsx"):
        texto = archivo.read_text(encoding="utf-8")
        if re.search(r"window\.(prompt|confirm)\(", texto):
            reincidentes.append(str(archivo.relative_to(FRONT)).replace("\\", "/"))
    assert reincidentes == [], (
        f"window.prompt/confirm nativos en {reincidentes}: usar components/ui/Pregunta.tsx"
    )


def test_los_migrados_siguen_usando_pregunta():
    """Anti-regresión: las 3 páginas migradas conservan el import de Pregunta."""
    for ruta in (
        "contracts/[id]/ContractDetailsClient.tsx",
        "contracts/builder/page.tsx",
        "admin/synthetic-sessions/page.tsx",
    ):
        texto = (FRONT / ruta).read_text(encoding="utf-8")
        assert "components/ui/Pregunta" in texto, (
            f"{ruta} perdió el import de Pregunta (¿volvió al prompt nativo?)"
        )
