# SESIÓN NEXT — Handoff de la jornada (última actualización: 06-11-2026, continuidad de memoria medida)

Documento de continuidad entre sesiones. Léelo al iniciar la próxima sesión
antes de tocar código. Mantenlo actualizado al cerrar cada jornada.

---

## 1. Prompt para Max (pegar en la próxima sesión)

**04-11-2026 — Escuela en el bolsillo (lo más reciente).** El currículo está en
`docs/theory/ESCUELA_EN_EL_BOLSILLO.md`; el cuaderno 0 (A5, 22 págs., 7 lecciones) y el
Anexo A de tablas (A5, 18 págs., 14 tablas calculadas por `generar_tablas.py`) viven en
`escuela_bolsillo/`, con guardianes en `tests/test_escuela_bolsillo.py`,
`tests/test_salud_seguridad.py` y `tests/test_tablas.py` (34 verdes). La **revisión
técnica de salud y seguridad** está hecha (04-11): registro de afirmaciones en
`escuela_bolsillo/salud_afirmaciones.py`, revisión en
`escuela_bolsillo/revision_00_salud_seguridad.md`; falta la validación por especialistas.
Siguiente: cuaderno 1 (lectura inicial, 20–30 lecciones), niveles 2–3, prueba con niños y
versión B/N. El motor editorial (`--size a5`, `--ragged`) está FUERA del repo, en
`~/.dsh/skills/editorial-pdf`, y no está versionado: si se toca, correr `test_bookkit.py`.

> Continuamos la Maxocracia desde donde quedamos (ver `docs/SESION_NEXT_PROMPT.md`).
> Contexto: Fase 2 — Ola 4 "El Puente", versión 5.6+. **EL CONCILIO DE ORÁCULOS
> SINTÉTICOS EXISTE, DESPIERTA SOLO Y APRENDE** (jornadas 03-09 a 09-09-2026):
> diseño (`docs/architecture/concilio_oraculos_sinteticos_piloto.md`), motores
> multi-proveedor (`maxocontracts/oracles/engines.py`: **DeepSeek principal** por
> decreto, NVIDIA y OpenRouter como relevos; auto-rotación de `:free` retirados;
> firma T13 del motor real), worker F0-F2 (`maxocontracts/concilio/`: canon +
> índice navegable en F1, bitácora JSONL, resumen.md, quórum 75%, veto AVA,
> Disidente en motor distinto), **control del custodio** (`scripts/concilio.py
> status|pausar|reanudar|detener|mensaje|revisar|decidir|metricas`), **guard de
> historial git** (hook pre-push activo), **autoarranque** (carpeta de Inicio,
> gap 12h, respeta pausas), **aprendizaje causal v0.3** (`memoria.py`:
> `aprendizaje.jsonl` + `desacuerdos.jsonl` inyectados al F2 siguiente;
> `revision.py`: F4 multi-modelo sobre el RESULTADO con `changed_mind`;
> `verificacion.py`: evidencia determinista; `decidir ratify|revoke|queue`),
> y **herramientas nuevas**: `scripts/canon_index.py` (índice del canon, ahora
> dentro del corpus F1) y `scripts/verificar_coherencia.py` (un comando, verde).
> Ciclos: `042126` (Plaza Hablable `f57b613` + Seguridad `8e5b4df`), `024012`
> (N+1 foro `535704c` + Rondas anti-δ `9d57786`), `114428` (en plena tormenta de
> proveedores: consenso 100% → índice + verificador `910eafe`, y su propia
> hipótesis cumplida: índice en F1 `197668b`). **LECCIONES DURAS**: (1) en
> Windows `os.kill(pid,0)` MATA el proceso — `OpenProcess(QUERY_LIMITED)`;
> (2) consola cp1252: nada de ✓/✗/→ en prints; (3) suites con salida a archivo
> (no inundar el contexto del arnés); (4) los `:free` rotan sin aviso.
> **Siguientes pasos**: misión NORMAL votada (UI de Rondas anti-δ en la Ciudad),
> puertas nuevas propuestas ('Plaza Abierta'/'Plaza de la Comunidad'),
> clases de impacto automáticas en el manifest y F5 con integración de rama.
> Patrón: RLM navega + director verifica + teoría decide; el canon no se delega
> a una máquina; la evidencia tiene la última palabra.
>
> **17-10-2026 (DeepSeek + Max)**: cerrados los **10 ciclos** que llevaban
> hasta 39 días sin decisión (11 registros en `aprendizaje.jsonl`) y ejecutadas
> las **4 piezas** que sobrevivían de ellos —coherencia como puerta de CI,
> ayuda emergente en `matching`, pantalla de repaso en la Ciudad, contrato de
> cursor con prueba de conteo— más una **ronda de interpretación del canon**
> que escucha lecturas y registra minorías sin tocar el canon. Plan para que
> el Concilio lea el mundo (y qué es Jev de verdad):
> `docs/architecture/concilio_que_lee_el_mundo.md`.

## 2. Briefing para el agente (opencode / DeepSeek)

**El sistema, vivo (01-11-2026):** raíz **1279/1279** (1 omitido) · plataforma **196/196** · canon **26/26** · tsc limpio · coherencia VERDE.

**El estado por hito, en dos capas.** El Concilio lee el [índice de hitos](historial/briefing_indice.md) —una línea por familia de obra, lo que ya está hecho, para no re-proponerlo—; la tabla completa (46 filas con evidencia y commits) vive archivada en [`docs/historial/briefing_por_hitos.md`](historial/briefing_por_hitos.md). Aquí queda solo lo que sigue abierto:

- **Doméstico**: plantillas de contratos domésticos en el builder y primera unidad vecinal real (§16.5.13). La UI canónica y los check-ins de γ ya están.
- **SDV-E**: estándar completo (26 documentos) y **nada en el motor** — `SDV_E`, `sdv_e_actual`, `is_natural`, `INV2-E`, bloque validador, identidad natural, crédito regenerativo, eje de regeneración en R, PIU.
- **Red de Apoyo**: v1 backend listo; falta v2 — que la comunidad publique sus primeras ofertas de cuidado.
- **Semana de la Verdad**: protocolo escrito; falta la ejecución humana.
- **Producción**: la escuela corre B1 (redesplegar) y la federación espera 4 interruptores del hosting.

- **Escuela en el bolsillo** (04-11-2026): el cuaderno 0 está escrito y compuesto —`escuela_bolsillo/` (A5: cuaderno de 22 págs. con 7 lecciones + Anexo A de 18 págs. con 14 tablas generadas por código) + `docs/theory/ESCUELA_EN_EL_BOLSILLO.md` (10 capacidades, 6 cuadernos, 3 niveles, lección de 6 pasos)—; **revisión de salud y seguridad hecha** (`salud_afirmaciones.py` + `revision_00_salud_seguridad.md`, pendiente la validación por especialistas); guardianes en `tests/test_escuela_bolsillo.py`, `tests/test_salud_seguridad.py` y `tests/test_tablas.py` (34 verdes). El formato A5 vive en la skill `editorial-pdf` (`--size a5`, `--ragged`, `test_bookkit.py`).

- **Continuidad de memoria medida** (06-11-2026): `maxocontracts/custodia/continuidad.py`
  mide la dimensión de 0.30 del SDV-S —huecos contra la cadencia del mandato, latencia de
  cierre, repetición de lo ya ratificado y linaje— y devuelve **evidencia, no veredicto**;
  25 guardianes en `tests/test_maxocontracts/test_continuidad.py` y CLI
  `scripts/continuidad.py`. Primer corte sobre la memoria real del Concilio
  (`scratch/concilio/aprendizaje.jsonl`: 30 registros, 17 ciclos): **continuidad 0.44**,
  7 de 27 propuestas re-proponen algo ya ratificado (el "Repaso periódico" va por su quinta
  aparición). Sin dos sesiones no mide: no tener historia no es una falta. Siguiente: que el
  flujo de contratos consuma la evidencia (hoy solo la consume quien llama) y que cada
  contrato declare su mínimo, porque el validador SDV-S exige 1.0 por defecto.

- **Fricción de contratos** (06-11-2026): `POST /contracts/` acepta el borrador canónico
  (ids `maxo-ctr-*` y `t1..tN` generados por el servidor; `r`/`h` y
  `assigned_participant`/`_id` como alias), un término ilegible devuelve 400 con su
  posición en vez de descartarse, y **M2 hecho**: `dry_run` valida todo (participantes,
  términos, lenguaje, obligaciones, protección, topes, reflexión, padre) y devuelve
  `valid` + `draft` sin escribir, con todos los errores en `errors[{path,message}]`.
  `_armar_borrador` es la validación compartida con los sub-contratos. `openapi.yaml` y
  `API.md` al día. Siguen **M3** (`negotiate/commit` y una sola puerta), **M4** (esquema
  generado) y **M5** (frontera probada); plan en
  `docs/architecture/revision_friccion_maxocontracts_2026-11-06.md`. Guardianes:
  `tests/test_contracts_creacion_canonica.py` (11).

**Decisiones canónicas a respetar:**
- **La teoría (libro) tiene prioridad**: T0-T15 son canónicos; T16=Minimizar Daño, T17=Reciprocidad
  Justa (renumerados desde "T7"/"T9" de ingeniería). No reintroducir T9=Reciprocidad.
- **Reflexión de cierre de la rama educativa (28-08-2026)**: `docs/architecture/reflexion_eutopia_rama_educativa.md`
  — leerla antes de ampliar la rama; contiene UX pendiente (búsqueda en plaza, triada sin
  `prompt()`, hub educativo, Guía↔foro), N+1 de reply_count, y la síntesis de identidad
  (app principal :5001 ↔ plataforma_educativa :5050) ahora completada en M12.
  El umbral del parlamento (su §5) quedó resuelto en **M9** (29-08-2026): ver
  `docs/architecture/PROPUESTA_PARLAMENTO_UMBRAL_EDUCATIVO.md`.
- El validador conceptual (`scripts/validador_conceptual.py` + su test) exige coherencia axiomática
  en TODO el repo — correrlo tras cambios que mencionen axiomas.
- `app/voting_oracle.py` **no carga .env al importar** (contamina tests; run.py ya lo hace).
- Tests: escribir archivos SIEMPRE con `encoding="utf-8"`; NUNCA reescribir archivos con
  Get-Content/Set-Content de PowerShell (corrompe UTF-8 — lección aprendida en esta jornada).
- Oráculos: fallback local `LOCAL_ORACLE_BASE_URL=http://localhost:1337/v1`.
- **pytest de la raíz**: `pytest.ini` excluye `plataforma_educativa` (norecursedirs).
  La plataforma se testea desde su carpeta (conftest propio, sys.path).
- **Rama educativa**: la regla de oro (vacuación) vive en `maxocontracts/skills.py`
  (puro, sin Flask) y la concesión por triada en `app/workshops_bp.py`; el foro
  referencia necesidades, nunca las duplica.
- **M15 Biblioteca de la Ciudad**: los enlaces del mundo se siembran SOLO
  verificados (estado HTTP real; jamás URLs alucinadas — el director verifica);
  la inserción canónica de guías es por archivo `plataforma_educativa/materials/`
  + `sync_materials.py` (idempotente, autocontenido); la luz compartida es
  SIN RANKING (orden alfabético permanente — guardarraíl OEV §1.5) y el opt-in
  es default apagado + retractado instantáneo; la guía acompaña pero NO
  sustituye la obra (la validación sigue siendo test + vacuación).
- **M16 la Ética**: la jerga propia (VHV/TVI/SDV/Maxo/MaxoContract/EIR/OEV) está
  PROHIBIDA en las guías de los temas 1-11 (auditoría determinista en los
  tests) y se nombra solo en el puente final; las preguntas son situaciones
  concretas, nunca definiciones (anti-catecismo); el idioma del material vive
  en `materials.idioma` con `material_key` por lengua y la preferencia en
  `users.idioma`; las traducciones las hace la comunidad y las verifica el
  director — el canon no se delega a una máquina.

## 3. Cómo verificar al arrancar

```powershell
# Backend (cwd = raíz del repo)
.venv\Scripts\python.exe -m pytest tests/test_edu_bridge.py tests/test_voting.py tests/test_maxocontracts/test_parliament.py tests/test_parlamento_educativo.py tests/test_sdv_educacion_puente.py -q
.venv\Scripts\python.exe -m pytest plataforma_educativa/tests/ -q        # OEV autónomo + federado
.venv\Scripts\python.exe -m pytest tests/test_validador_conceptual.py -q   # coherencia axiomática
.venv\Scripts\python.exe scripts\validador_conceptual.py                  # validador en vivo

# Frontend (cwd = frontend/)
npx tsc --noEmit
```

## 4. Pendientes priorizados

**Escuela en el bolsillo (prioridad de Max, 04-11-2026)**: el cuaderno 0 es el piloto y su revisión técnica de salud/seguridad está hecha; siguen la **validación por especialistas**, el cuaderno 1 (lectura inicial, 20–30 lecciones), los niveles 2–3, la prueba con niños y la versión B/N. Referencias: `escuela_bolsillo/README.md`, `escuela_bolsillo/revision_00_salud_seguridad.md` y `docs/theory/ESCUELA_EN_EL_BOLSILLO.md`.

**La rama educativa M1-M16 está CERRADA (30-08-2026)** — identidad federada OEV implementada y blindada, Ciudad del Saber (M14), **Biblioteca de la Ciudad** (M15) y **la categoría Ética en lenguaje común (M16)** vivos en la plataforma. Lo que sigue:

0. **Seguridad 30-90 días** (`docs/architecture/PLAN_ENDURECIMIENTO_SEGURIDAD.md` §3):
   rate limiting con Redis al pasar a multi-worker (`RATELIMIT_STORAGE_URI`
   ya soportado), logging JSON sin datos sensibles (nunca tokens, γ de
   protegidos, contenido ESI — solo hash T13), SAST (`bandit` + npm audit en
   CI), PostgreSQL cuando la comunidad real lo exija, rotación de claves (§5
   del plan). Deuda menor: pytest 8.4.2→9.x (PYSEC solo dev, salto mayor).

1. **Traducciones (fase 2 i18n)**: la Ética ya se lee en chino ✅ (12 guías
   `*.zh.md` con selector en la biblioteca) y el libro quedó al día en chino **y
   en inglés** (Caps. 9.5 y 16.5 + notas del Cap. 1; índices en
   `traducciones/`); faltan los enlaces `zh` verificados y la UI (etiquetas).
   Doc: §5 de `ETICA_LENGUAJE_COMUN_CATEGORIA.md`. **Dos cabos sueltos con
   material listo**: la revisión nativa del chino
   (`docs/guides/REVISION_NATIVA_ZH.md`, 148 líneas) y la **decisión de siglas**
   (`docs/architecture/DECISION_SIGLAS_2026-11-01.md`): el inglés renombró
   VHV/SDV/TVI a VFV/VDF/IVT; el inventario recomienda canonizar (600 ediciones
   únicas) frente a mantener un mapa en 7 sitios que ningún test vigila.
2. **El Concilio que lee el mundo** (`docs/architecture/concilio_que_lee_el_mundo.md`):
   (a) **ojos** ✅ (17-10, `04c6f5e`: la agenda abre con los últimos 20 asuntos de
   commit y cada fuente declara su edad); (b) **cierre no opcional** ✅ (23-10,
   `4e90e2a`: a los 7 días sin F5 se registra «no sabemos» con evidencia, se
   destila la memoria y `status` lo muestra; `CONCILIO_CIERRE_DIAS` ajusta el
   plazo); (c) **ronda de interpretación** convocada por el ciclo (el comando ya
   existe: `concilio.py interpretar`), con las divergencias alimentando la
   agenda; (d) **portero** — clasificar propuestas en investigar / cambiar el
   Concilio / cambiar instrucciones / nada; (e) **F3, la mano** — propuesta
   ratificada → rama → tests → revisión del diff → decisión, con el contrato del
   §6 (`rama y nunca main`, guard y suite verdes, el canon fuera). Los pesos
   SOLO después. El correo ya distingue urgencia: avisa a los 3 días y cierra a
   los 7 (`importancia.evaluar`, `notificar --si-importante`).
3. **Itinerarios** (misiones opcionales: rutas temáticas sugeridas — caminos a
   todas partes, ninguno obligatorio) y **cartografía compartida** (barrios
   iluminados por la comunidad sin revelar quién hizo qué — privacidad T13).
4. **Federar de verdad en producción**: `SECRET_KEY` compartida real +
   `EDU_BRIDGE_SERVICE_TOKEN` + `EDU_BRIDGE_URL` en ambos nodos (README de la
   plataforma) — la demo usó valores de prueba.
5. **Expandir la "plaza hablable"** (`InfoTip`): **ya está en las tres pantallas**
   desde `f57b613` (08-09) — `vhv` (3 usos), `micromax` (15) y `contracts` (1) —
   más `matching` (17-10, `80ac230`). lo que falta no es la función sino
   **cobertura**: `contracts` tiene un solo uso. (La línea anterior decía
   "faltan vhv, micromax y contracts" y el Concilio la re-propuso tres veces.)
6. **Rendimiento**: el N+1 y el cursor del foro quedaron cerrados con contrato y
   prueba de conteo (17-10, `16458ed`). Queda oráculos síncronos (120 s) →
   colas/async cuando el parlamento vote de verdad.
7. Mantener mapas y handoff al día (regla continua).
7b. **Rondas de reflexión** (24-10, `concilio.py reflexionar`): documentos con
   firma T13. Entregables en `docs/reflexiones/2026-10-24/`, cuaderno
   `MITOCONDRIAS_NIVEL_0_cuaderno.md` (fuentes China/Japón) + notas del Nivel 0
   en el Cap. 1 (ed. 3.2, sin SDV) + `protocolo_simulaciones.md` (Q0-Q5
   cualitativos). **31-10:** `DIGNIDAD_ESCALA_CUSTODIA_cuaderno.md` — dos
   registros, dos ejes, SDV por capas; el nivel 0 es condición, no titular. El
   correo quedó activo por defecto (`CONCILIO_NOTIFICAR=siempre|importante|nunca`).
8. **El Concilio se mejora a sí mismo (mandato del custodio, 09-09-2026)**:
   cada ciclo debe proponer, además de la misión votada, (a) **una mejora de
   herramientas/técnicas/know-how del propio Concilio** — navegación del canon,
   prompts, resúmenes, ergonomía del flujo, onboarding de nuevos oráculos,
   utilidades de verificación — y (b) **una puerta nueva de victorias** de la
   Maxocracia (piloto, rama, experimento, alianza local) que el canon
   permita y el futuro agradezca. La mejora continua es parte del SDV-S del
   Reino Sintético (mantenimiento óptimo): el Concilio no solo sirve; se
   afila y se recuerda. Mandato codificado en el prompt de votación
   (`maxocontracts/concilio/cycle.py`, AGENDA_SYSTEM §5) y en el diseño
   (`docs/architecture/concilio_oraculos_sinteticos_piloto.md` §6).

**Futuro posible (fuera de la Ola 4)**: hitos del informe del Reino Sintético
(`docs/architecture/informe_reino_sintetico_2026-08-12.md` §7): EIR por entidad sintética, AVA con
4 validaciones, participación sintética en votación, Oráculo Disidente Permanente, Manifiesto de
Razones.

**Hito post-Ola 4 (12-08-2026): Guía de la Maxocracia (RF-M1 a RF-M4, `app/guide_bp.py` + `/guia`)**:
chat de bienvenida, evaluación de escalera de confianza (ética/actitud/aptitud con evidencia T13) y
candidatura a director con filtros — el guía recomienda, la comunidad decide (propuesta critical).
**Deudas saldadas**: RF-G6 (token en mutaciones), RF-G4 mutaciones reales (PUT/DELETE, 31 tests),
suite paralela `scripts/run_tests_parallel.ps1`.
**Oráculo Disidente Permanente (RF-I10, Cap 19)**: segunda pasada con contexto completo (VHV +
axiomas + 4 opiniones); protocolo postura inicial → crítica racional → veredicto final con
`changed_mind`; verificado EN VIVO con DeepSeek (propuestas 3 y 4 en comun.db). Hallazgo resuelto:
`create_app` migra BDs existentes (schema idempotente) — la comun.db real no tenía las tablas de
votación/parlamento. Suite **701/701**.
**Informe de Hallazgos v1.0 — Cohorte Cero** (12-08-2026): `docs/reports/INFORME_HALLAZGOS_COHORTE_CERO_v1.md`
— datos reales deterministas + marco teórico RLM (Caps 17/15/12). γ 1.1223, NPS 8.80, 294 check-ins,
VHV 115 h. **Hallazgos que definen la siguiente cohorte**: 0 retractaciones (INV4 sin ejercitar),
0 cumplimientos/intercambios, oráculo sin sustento (ledger 0), gobernanza sin votos (4 propuestas
open), 3 violaciones INV1 sin alerta. TODO.md actualizado (Semana 9-12 parcial).

## 5. Historia reciente (git la guarda; aquí solo el puntero)

> Regla de destilación (09-10-2026): la historia completa vive en git y NO se
> copia en el handoff — `git log --oneline -20` la reproduce en vivo. Último
> hito consolidado: 31-10-2026 (dignidad en escala; antes, 17-10: cierre del bucle
> + 4 piezas + ronda de interpretación). El estado vivo está en §2 (residuales) y
> en las jornadas al pie; lo operativo se ejecuta, no se resume.
>
> **01-11-2026 — segunda destilación**: la tabla de 48 hitos (17.203 chars) salió
> a [`historial/briefing_por_hitos.md`](historial/briefing_por_hitos.md) verbatim;
> el handoff bajó de 31.803 a 15.663 chars y pasó de 2.200 a 18.300 de holgura.
> El techo ya no aprieta: si vuelve a apretar, se destila otra vez, no se sube.

---

## Bitácora de jornadas (capa de historial)

Las jornadas **no se archivan aquí** (crecimiento por diseño): el detalle vive en
`docs/historial/jornadas/` y esta sección solo guarda el índice. Al cerrar una
sesión: crear `docs/historial/jornadas/AAAA-MM-DD.md` con la jornada y añadir su
línea abajo. Git guarda los hechos; esta capa guarda el estado.

- [2026-09-22](historial/jornadas/2026-09-22.md) — fase aplicación mundo real (Muse Spark + Max)
- [2026-10-03](historial/jornadas/2026-10-03.md) — laboratorio + precisión del sacrificio (Muse Spark + Max)
- [2026-10-09](historial/jornadas/2026-10-09.md) — destilación del corpus, hitos 1-6 (Muse Spark + Max)
- [2026-10-13](historial/jornadas/2026-10-13.md) — Concilio a prueba de tormentas (MiMo + Max)
- [2026-10-15](historial/jornadas/2026-10-15.md) — F5 visible, correo `notificar`, capas del handoff, backlog UX (MiMo + Max)
- [2026-10-17](historial/jornadas/2026-10-17.md) — cierre del bucle, las 4 piezas y el Concilio que lee el mundo (DeepSeek + Max)
- [2026-10-23](historial/jornadas/2026-10-23.md) — el bucle se cierra solo, el correo avisa solo (DeepSeek + Max)
- [2026-10-24](historial/jornadas/2026-10-24.md) — el Concilio escribe reflexiones, el correo se abre (DeepSeek + Max)
- [2026-10-31](historial/jornadas/2026-10-31.md) — dignidad en escala y custodia en cascada (DeepSeek + Max)
- [2026-11-01](historial/jornadas/2026-11-01.md) — el ledger que el Concilio no leía, el libro en inglés y el briefing archivado (DeepSeek + Max)
- [2026-11-04](historial/jornadas/2026-11-04.md) — la escuela en el bolsillo, el Anexo A, el motor editorial y la revisión de salud y seguridad (DeepSeek + Max)

**Mantenido por**: Max + el agente de la jornada (harness) · **Próxima actualización**: al cierre de la siguiente sesión
