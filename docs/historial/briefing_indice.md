# Índice de hitos — lo que ya está hecho (para el Concilio)

> **Para qué existe.** El Concilio re-propuso cuatro ideas ya hechas durante 39
> días porque su corpus no tenía mapa de lo construido. La tabla completa —con
> evidencia, commits y deuda por hito— vive en
> [`briefing_por_hitos.md`](briefing_por_hitos.md); esto es su destilado, una
> línea por familia de obra: lo justo para no re-proponer. Se actualiza **solo**
> cuando una familia cambia de estado, no en cada sesión.

---

| Fecha | Obra | Estado |
|---|---|---|
| ago 2026 | **Puente de Coherencia M1-M4**: motor de contratos, teoría↔código, tests, frontend; INV3 (VHV no ocultable) + 9 tests; renumeración T16/T17 | ✅ |
| 11-12/8 | **Gobernanza**: votación comunitaria por categoría (quórum, consenso 75%, emergencia, T13), oráculo de propuestas con firma `engine`, delegación de voto, parlamento de parámetros α β γ δ, atribuciones + Mantenimiento Óptimo, Puente de Llegada N0→N1 | ✅ |
| 12/8 | **Perfil Vital (RF-G5)**: `/perfil` con saldo Maxo, ledger T13 y transferencia; contrato ético desde el Muro de `/matching`; voto ponderado por TVI; CRUD admin | ✅ |
| ago 2026 | **Cohorte Cero ejecutada**: 50 contratos reales (aseo/préstamo/comida), 294 check-ins, 40 NPS (`scripts/seed_cohorte_cero.py`) | ✅ |
| 22-08 | **Cap 16.5 + compatibilidad canónica** (`f9697a5`): VHV vectorial doméstico, CEH por TVI vendido, pesos p₁p₂p₃; §16.5.13 escala vecinal; §16.5.14 crédito regenerativo (`a6844c8`, `2af0592`) | ✅ teoría y backend · 🔴 plantillas en el builder y primera unidad vecinal real |
| 22-08 | **Capa de Ternura en el libro** (Cap 7 §7.9, 8 §8.11, 13 §13.13, 15 §15.6) y **Oráculo Disidente Permanente** (Cap 14 §14.14) | ✅ |
| 22-08 | **γ doméstica + INV1-Hogar** (`8d48ba4`) y **Modo Escudo Doméstico**: la ESI roja no bloquea el registro propio; `wants_support` invisible al hogar | ✅ backend + UI (`fbe403c`) |
| 22-08 | **Red de Apoyo v1** (`bb8504c`): `/support/offers` afinadas por señal ESI, con opt-in | ✅ backend · 🔴 v2: que la comunidad publique sus ofertas |
| 22-08 | **Semana de la Verdad n=1**: protocolo de 7 días (`docs/guides/semana_de_la_verdad.md`) | ✅ protocolo · 🔴 ejecución humana |
| 28-08 | **Rama educativa M1-M8**: INV2-EDU, foro abierto, talleres + regla de oro (`skills.py`), grupos/ECEs, árbol (`tree.py`), Form Cero, puente siamés foro↔plaza | ✅ |
| 29-08 | **M9 Parlamento Educativo**: umbral años↔índice votable (CHECK 12-30, anti-flip-flop 14 días) | ✅ |
| 29-08 | **M10 Plaza Hablable** (`f2fc7f5`, `c447c9d`, `93543d3`): UI en lenguaje de calle con ayuda emergente (`InfoTip`), búsqueda en la plaza, hub educativo, Guía↔foro | ✅ |
| 29-08 | **M11 tejido y tríada en UI** (`d4c5a24`, `b6639ed`): `/workshops/tree`, concesión por modal (sin `prompt()`) | ✅ |
| 29-08 | **M12 síntesis de identidad del OEV** (Gemini implementó, DeepSeek corrigió): híbrido tokens+JWT, JIT, `/sync-mastery` fail-closed, sin auto-promoción de la escalera | ✅ (8/8 puente, 44/44) |
| 29-08 | **M13 vacuación sin muros** (evidencia por lote) y **M14 Ciudad del Saber** (mapa con niebla, sin ranking) | ✅ |
| 30-08 | **M15 Biblioteca de la Ciudad**: tabla `materials`, inserción por archivo + `sync_materials.py`, muro de luces SIN ranking, opt-in retractable | ✅ |
| 30-08 | **M16 la Ética**: rama orden 0, 12 temas en lenguaje común, jerga solo en el puente, estructura i18n, auditoría anti-jerga determinista | ✅ · **zh 31-10-2026** |
| 02-09 | **Endurecimiento de seguridad** (GLM): `SECRET_KEY` fail-closed (la escalera ya no se compra), CSP/HSTS, rate limit, 9 tests | ✅ fase inmediata · deuda 30-90 días en su plan |
| sep-oct | **Buscador educativo B2-B8**: corpus FTS5, score con TTL, Wikipedia/OpenAlex sin clave, juez nocturno + parlamento, Lupa, biblioteca privada en 3 niveles | ✅ · 🔴 escuela en producción corre B1; federación espera 4 interruptores |
| 04-10 | **SDV-E, el estándar del Reino Natural**: 26 documentos, fórmula con pesos, INV2-E, 9 ecosistemas, 678 fuentes | ✅ estándar · 🔴 **nada en el motor** |
| 17-10 | **El Concilio que lee el mundo**: cierre a 7 días, dedupe, correo que distingue urgencia, ronda de interpretación (`desacuerdos.jsonl`), 4 piezas sobrevivientes (`8b4e00e`, `80ac230`, `934f37a`, `16458ed`) | ✅ |
| 17-10 | **SDV-E en la escuela**: 5 guías de calle en la rama Naturaleza + 2 enlaces verificados | ✅ |
| 31-10 a 01-11 | **Traducciones**: libro chino al día (9.5, 16.5, notas del Cap. 1) e inglés al día con índice y mapa de siglas; Ética en chino (12 guías) con selector de lengua | ✅ · 🔴 revisión nativa del chino pendiente |

---

**Si una línea de aquí contradice al handoff, manda el handoff**: esto es memoria,
no estado. Lo que falta de lo antiguo vive en los cinco residuales de su §2.
