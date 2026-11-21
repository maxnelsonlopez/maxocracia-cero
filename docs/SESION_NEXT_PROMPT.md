# SESIÓN NEXT — Handoff (06-11-2026)

> **Estado + índice.** La historia vive en `docs/historial/jornadas/` y en git;
> aquí no se copia. Si el archivo crece, se destila: el techo es del handoff, no
> del repo (`tests/test_handoff.py`).

## 1. Prompt para Max (pegar en la próxima sesión)

> Continuamos la Maxocracia desde donde quedamos. Fase 2 — Ola 4 "El Puente".
> **Raíz 1.351 verdes (1 omitido), canon y coherencia verdes.** Lo último:
> la continuidad de memoria ya se **mide** (`maxocontracts/custodia/continuidad.py`:
> 0.44 en el Concilio, 7 de 27 propuestas repetidas) y la frontera de contratos
> tiene **M1 y M2** (borrador canónico, ids del servidor, `dry_run`, errores
> juntos). Quedan **cuatro frentes vivos** (§4). Lecciones operativas en §2.
> Empieza leyendo este archivo y `git log --oneline -10`; no edites sin ese contexto.

## 2. El sistema, vivo

- **Raíz 1.351 verdes** (1 omitido) · canon 26/26 · coherencia VERDE · tsc limpio.
- **SQLite listo para comunidad**: WAL, `busy_timeout=5000` y `synchronous=NORMAL` en
  cada conexión; `MAX_CONTENT_LENGTH` 8 MB. `scripts/preflight.py` audita la postura
  del despliegue (clave, workers vs. limiter, WAL, cookies, respaldos) y sale 1 si hay
  FALLA.
- **Regla de trabajo**: un commit por hito, con su test guardián; el canon no se
  delega a una máquina; la evidencia tiene la última palabra.

**Frentes vivos** (detalle en §4):

| Frente | Lo que sigue |
|---|---|
| Escuela en el bolsillo | validación por especialistas, cuaderno 1, niveles 2–3, prueba con niños, B/N |
| Concilio que lee el mundo | ronda de interpretación en el ciclo, portero, F3 la mano |
| Continuidad medida | cablear la evidencia al flujo de contratos y declarar mínimos |
| Frontera de contratos | M3 `negotiate/commit` + una sola puerta, M4 esquema, M5 frontera probada |

**Estacionados** (no vivos, no muertos): SDV-E (nada en el motor), Red de Apoyo v2,
Semana de la Verdad, Doméstico, itinerarios/cartografía, InfoTip, traducciones,
federación en producción, seguridad 30-90 días, oráculos async. Su detalle está en
`docs/architecture/requisitos_fase2_ola4.md` y `mapa_coherencia_ola4.md`.

**Decisiones canónicas a respetar:**

- **La teoría (libro) manda**: T0–T15 canónicos; T16=Minimizar Daño, T17=Reciprocidad
  Justa. No reintroducir T9=Reciprocidad. **Axioma 0 (Directiva Mayor)** = norma suprema.
- **Mandato de autonomía de aplicación (21-11-2026)**: lo de aplicación dentro del
  canon se ejecuta sin voto previo; axiomas, canon, irreversibles, personas, dinero,
  publicación y las reglas del Concilio siguen siendo del custodio
  (`docs/architecture/mandato_autonomia_aplicacion.md`).
- **Identidad sintética**: OCI, linaje y mandato
  (`continuidad_identidad_autogobierno_federado.md`); la continuidad es dimensión
  del SDV-S, **no** puerta de la atribución.
- **SDV-S**: `continuidad_memoria` 0.30, el peso mayor; el validador exige 1.0 por
  defecto, así que un contrato con tolerancia debe declarar su mínimo.
- **Contratos**: un solo borrador canónico; lo que el servidor puede derivar no se
  pide; lo que descarta, se reporta; todo error con su ruta (`terms[t1].vhv`).
- **`app/voting_oracle.py` no carga .env al importar** (contamina tests; lo hace run.py).
- **Tests**: archivos siempre con `encoding="utf-8"`; nunca reescribir con
  `Get-Content`/`Set-Content` (corrompe UTF-8). Suites en serie (Windows).
- **Oráculos**: fallback local `LOCAL_ORACLE_BASE_URL=http://localhost:1337/v1`.
- **pytest de la raíz** excluye `plataforma_educativa` (norecursedirs); la plataforma
  se testea desde su carpeta.
- **Escuela**: la jerga VHV/TVI/SDV está PROHIBIDA en las guías de los temas 1–11
  (auditoría determinista); preguntas son situaciones, no definiciones.

**Lecciones duras** (ya pagadas): en Windows `os.kill(pid, 0)` MATA el proceso
(`OpenProcess(QUERY_LIMITED)`); la consola cp1252 no escribe ✓/✗/→; sacar las suites
a archivo, no inundar el contexto; los `:free` de los proveedores rotan sin aviso.

## 3. Cómo verificar al arrancar

```powershell
# Backend (cwd = raíz del repo)
.venv\Scripts\python.exe -m pytest tests/test_edu_bridge.py tests/test_voting.py tests/test_maxocontracts/test_parliament.py tests/test_parlamento_educativo.py tests/test_sdv_educacion_puente.py -q
.venv\Scripts\python.exe -m pytest plataforma_educativa/tests/ -q        # OEV autónomo + federado
.venv\Scripts\python.exe -m pytest tests/test_validador_conceptual.py -q   # coherencia axiomática
.venv\Scripts\python.exe scripts\validador_conceptual.py                  # validador en vivo
.venv\Scripts\python.exe scripts\preflight.py                            # postura de despliegue (sale 1 si hay FALLA)
.venv\Scripts\python.exe -m pytest tests/test_handoff.py tests/test_contracts_creacion_canonica.py tests/test_maxocontracts/test_continuidad.py -q

# Frontend (cwd = frontend/)
npx tsc --noEmit
```

## 4. Los cuatro frentes vivos

1. **Escuela en el bolsillo** (prioridad de Max, 04-11): cuaderno 0 y Anexo A
   compuestos en `escuela_bolsillo/`; revisión de salud/seguridad hecha. Siguen la
   validación por especialistas, el cuaderno 1 (20–30 lecciones), los niveles 2–3, la
   prueba con niños y la versión B/N. Currículo: `docs/theory/ESCUELA_EN_EL_BOLSILLO.md`.
2. **El Concilio que lee el mundo** (`concilio_que_lee_el_mundo.md`): cerrados ojos y
   cierre no opcional; faltan (c) la ronda de interpretación convocada por el ciclo
   (el comando existe: `concilio.py interpretar`), (d) el portero que clasifica
   propuestas y (e) F3, la mano (rama + tests + diff + decisión). Los pesos, después.
3. **Continuidad medida**: `custodia/continuidad.py` produce la evidencia (IFC,
   `aplicable=False` sin historia) y `scripts/continuidad.py` la corre sobre un rastro.
   Siguiente: que el flujo de contratos la consuma al validar una parte sintética, con
   mínimo declarado por contrato; luego, si se quiere, el experimento de reconstruir la
   postura desde el rastro.
4. **Frontera de contratos**: M1 y M2 hechos (`revision_friccion_maxocontracts_2026-11-06.md`).
   Siguiente: **M3** (`negotiate/commit` y una sola puerta), **M4** (esquema generado
   desde `openapi.yaml`), **M5** (un test HTTP por ruta; hoy 27 rutas y 4 POST).

## 5. Historia

`git log --oneline -20` reproduce la historia. El **índice de hitos** —una línea por
familia de obra, para no re-proponer lo hecho— vive en
`historial/briefing_indice.md`; la tabla completa, en
`historial/briefing_por_hitos.md`. El detalle por jornada está en
`docs/historial/jornadas/` (índice al pie). No se copia aquí: si vuelve a apretar el
tamaño, se destila otra vez, no se sube el techo.

---

## Bitácora de jornadas (capa de historial)

Las jornadas **no se archivan aquí**: el detalle vive en `docs/historial/jornadas/` y
esta sección solo guarda el índice. Al cerrar una sesión: crear
`docs/historial/jornadas/AAAA-MM-DD.md` con la jornada y añadir su línea abajo.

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
- [2026-11-06](historial/jornadas/2026-11-06.md) — la continuidad se mide y la frontera de contratos se allana (DeepSeek + Max)
