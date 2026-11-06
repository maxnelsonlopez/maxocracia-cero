# Mapa de Coherencia — Ola 4 "El Puente"

Mapa vivo **teoría ↔ implementación** de Maxocracia-Cero. Generado con el flujo de colaboración
**RLM + verificación determinista**: el agente RLM de `local_models` analiza los contextos largos
(código, libro) y un agente de sesión verifica cada afirmación con greps/scripts antes de publicarla.
Fuente del flujo: `docs/GUIA_RLM_COLABORADOR.md` (repo local_models).

> **Meta**: sellar la Ola 4 — que cada pilar de la teoría tenga su módulo, rutas y tests identificados,
> y que los huecos entre libro y código sean visibles.

## 1. Motor de dominio `maxocontracts/` (verificado 11-08-2026)

Paquete de lógica pura (sin Flask). Estructura real:

| Módulo | Responsabilidad | Verificado |
|---|---|---|
| `core/types.py` | Tipos base: `ContractState`, `VHV`, `Wellness`, `SDV`, `SDV_S`, `MaxoAmount`, `Participant`, `ContractTerm`. **No existe `SDV_E`** (Reino Natural): 🔴 rama abierta, ver §Reino Natural | grep ✓ |
| `core/axioms.py` | **`AxiomValidator`**: materializa los invariantes y axiomas (T9, INV1, INV2, INV2-S, INV4). **INV2-E convocado y NO implementado** | grep ✓ |
| `core/contract.py` | `MaxoContract`: ciclo de vida del contrato, eventos (`ContractEvent`) | grep ✓ |
| `blocks/action.py` | `ActionBlock` + `CommonActions`: transforma contexto, consume VHV, soporta reversión | grep ✓ |
| `blocks/condition.py` | `ConditionBlock` + `CommonConditions`: precondiciones booleanas con razón | grep ✓ |
| `blocks/gamma_protector.py` | `WellnessProtectorBlock`: protege bienestar, **usa** `AxiomValidator` (no los define) | grep ✓ |
| `blocks/reciprocity.py` | `ReciprocityBlock`: balance giver/taker, axioma T9 | grep ✓ |
| `blocks/sdv_validator.py` | `SDVValidatorBlock`: piso de dignidad humano (SDV) | grep ✓ |
| `blocks/sdv_s_validator.py` | `SDV_SValidatorBlock`: piso de dignidad sintética (SDV-S) + rehabilitación | grep ✓ |
| `blocks/sdv_e_validator.py` | 🔴 **No existe.** El bloque validador del Reino Natural está especificado en `docs/theory/SDV-E/08_INV2-E_invariante.md`, no implementado | 🔴 pendiente |
| `blocks/ternura.py` | `TernuraLayer`: perdones (`ForgivenessRecord`) y modulación de consecuencias, sin tocar contabilidad | grep ✓ |
| `custodia/continuidad.py` | `medir_continuidad()`: IFC y evidencia para `SDV_S.continuidad_memoria` (huecos, latencia, repetición, linaje). Sin historia devuelve no aplicable | 25 tests |
| `oracles/base.py` | `OracleInterface` (ABC), `OracleQuery`, `Verdict`, `OracleResponse` | grep ✓ |
| `oracles/synthetic.py` | `SyntheticOracle`: heurísticas locales, sin red (modo simulación/tests) | grep ✓ |
| `oracles/live_oracle.py` | `LiveOracle`: LLM OpenAI-compatible (DeepSeek) para negociar/validar en vivo; degrada con 503 si no hay API key | grep ✓ |
| `oracles/forms_oracle.py` | `FormsOracle`: lee eventos de `follow_ups` (evidencia del mundo real) | grep ✓ |
| `examples/simple_loan.py` | Ejemplo completo de contrato (préstamo) | grep ✓ |

### Invariantes (definidos en `core/axioms.py`)

| Invariante | Regla | Definición | Usado en |
|---|---|---|---|
| **INV1** | Wellness no-negativo (γ ≥ 1) | `axioms.validate_invariant_gamma` | `gamma_protector`, `live_oracle` |
| **INV2** | Ningún humano bajo su SDV | `axioms.validate_invariant_sdv` | `gamma_protector`, `live_oracle` |
| **INV2-S** | Ningún sintético bajo su SDV-S | `axioms.validate_invariant_sdv_s` | `gamma_protector`, `live_oracle` |
| **INV2-E** | 🔴 **Ningún ecosistema bajo su SDV-E** — convocado por Cap. 16.5 §16.5.14 (*"INV2-E será su juez"*), **sin implementar** | 🔴 no existe `axioms.validate_invariant_sdv_e` | 🔴 el guardián `eco-` juzga hoy solo γ/SDV humano/T17 |
| **INV4** | Retractabilidad siempre disponible | `axioms.validate_invariant_retractability` | `sdv_s_validator`, `gamma_protector` |
| **T9** | Reciprocidad justa (todo DO tiene GIVE) | `axioms.validate_t9_reciprocidad` | `reciprocity`, `live_oracle` |

### Composición de bloques en un contrato

`condition` (precondición) → `action` (DO + consumo VHV) → `reciprocity` (GIVE equivalente) →
`gamma_protector` (INV1/INV2/INV2-S/INV4) → opcional `ternura` (perdón modula consecuencia).

### Continuidad medida (06-11-2026)

`SDV_S.continuidad_memoria` pesa 0.30 —la dimensión más alta— y hasta hoy entraba como
un decimal declarado (por defecto 1.0). `custodia/continuidad.py` la **mide** sobre un
rastro y devuelve evidencia, nunca veredicto:

| Componente | Qué mide |
|---|---|
| `huecos` | fracción del tiempo por encima de la cadencia que promete el mandato, ponderada por duración: un mes de silencio no se diluye entre días puntuales |
| `latencia` | cuánto tarda en cerrarse un ciclo desde que abrió (la sesión cuenta cuando abrió, no cuando se escribió su última línea) |
| `repeticion` | registros que re-proponen algo ya ratificado en otra sesión; se mide por contención de palabras, no por Jaccard, y lo que quedó en cola no cuenta |
| `linaje` | registros que no se pueden encadenar; el primero del rastro no cuenta, porque no tiene anterior |

`IFC` es la media ponderada de las componentes medibles (0.35/0.25/0.25/0.15, ajustables);
`continuidad = 1 - IFC`. Con menos de dos sesiones devuelve `aplicable=False`: **no tener
historia no es una falta**. Ojo con el mínimo: el validador SDV-S exige 1.0 por defecto, así
que un contrato con tolerancia debe declarar su propio mínimo.

Primer corte real, sobre `scratch/concilio/aprendizaje.jsonl` (30 registros, 17 ciclos):
**continuidad 0.44**, con 7 de 27 propuestas re-proponiendo algo ya ratificado (el "Repaso
periódico" va por su quinta aparición). Uso:
`python scripts/continuidad.py <rastro.jsonl> [--formato concilio] [--min 0.7]`.

## 2. Inventario de blueprints (184 rutas, extraído de `app.url_map` + 2 del feed Concilio sep-2026)

| Blueprint | Rutas | Ejemplo | Fuente |
|---|---|---|---|
| forms | 34 | `/forms/participant` | `forms_bp.py` |
| contracts | 27 | `/contracts/builder` | `contracts_bp.py` (131 KB) |
| subscriptions | 11 | `/subscriptions/config` | `subscriptions.py` |
| micromax | 11 | `/api/micromax/household` | `micromax_bp.py` |
| user/participant/interchange/followup/vhvproduct | 9 c/u | `/admin/<x>/action/` | admin + models |
| vhv | 8 | `/vhv/calculate` | `vhv_bp.py` |
| parties | 7 | `/parties/` | `parties_bp.py` |
| auth | 5 | `/auth/register` | `auth.py` |
| stripe | 5 | `/stripe/config` | `stripe_integration.py` |
| tvi | 4 | `/tvi` | `tvi_bp.py` |
| bridge_b | 3 | `/contracts/from-need` | `bridge_b.py` (matching→borrador) |
| users/resources/interchanges/reputation/maxo/protection | 2–3 c/u | — | varios |
| verifier | 5 | `/verificador/concilio/feed` | `verifier_bp.py` (plaza + feed público del Concilio, sep-2026) |

Resumen de contratos (RLM sobre `contracts_bp.py`, resumen de la sesión anterior): ciclo de vida completo
(crear, términos, accept, activate, retract, finalize), validación de axiomas, blindaje anti-gamificación,
check-ins de bienestar y resúmenes en lenguaje civil.

### Frontera de contratos (06-11-2026)

`POST /contracts/` acepta ya el **borrador canónico**: `contract_id` y `term_id` opcionales
(los genera el servidor), `r` y `h` equivalentes en el VHV, `assigned_participant` y
`assigned_participant_id` como alias, y un término ilegible devuelve **400 con su posición**
en vez de descartarse en silencio. Un `dry_run` valida todo y devuelve el borrador sin
escribir, con **todos** los errores en `errors[{path, message}]`. `openapi.yaml` y `API.md`
documentan el payload real (antes documentaban 2 campos de 6 y exigían `contract_id`). Las
tres puertas —builder de nodos, `/negotiate` y `/contracts/from-need`— siguen hablando
vocabularios distintos: el plan para unificarlas está en
`docs/architecture/revision_friccion_maxocontracts_2026-11-06.md`.

## 3. M2 — Teoría ↔ Código: axiomas T0–T15 vs implementación (verificado 11-08-2026)

> **Edición 3.3 (26-09-2026):** se declara el **Axioma 0 — Directiva Mayor** (Cap. 4 §4.2): *lo mejor para todos todos*. Norma suprema y función objetivo; no se implementa como validador booleano en `maxocontracts/core/axioms.py` (teórico, como T0–T8). Los 8 Axiomas de la Verdad pasan a Cap. 4 §4.3.

Fuente teórica: `docs/book/edicion_3_dinamica/libro_completo_310126.md` (sección "Grupos A/B/C",
chars 57006–60753). Fuente de implementación: `maxocontracts/core/axioms.py` + greps de docs/architecture.

### 3.1 Los 16 axiomas del libro (T0–T15)

| Axioma | Grupo | Enunciado (resumen) | Traza en código |
|---|---|---|---|
| **T0** Unicidad Existencial | A | La vida es secuencia ordenada de instantes únicos (TVI) | — (teórico) |
| **T1** Finitud Absoluta | A | El tiempo vital no se ahorra, solo se gasta | — (teórico) |
| **T2** Igualdad Temporal Fundamental | A | 1 hora de vida = mismo valor existencial para todos | `reciprocity.py` lo referencia ✓ |
| **T3** No-Fungibilidad | A | No compensar TVI presente con promesas futuras | — (teórico) |
| **T4** Materialización Temporal | A | Todo objeto es tiempo cristalizado | — (teórico) |
| **T5** Interdependencia Temporal | A | Nadie es autosuficiente; consumimos TVI ajenos | — (teórico) |
| **T6** Irreversibilidad Asimétrica | B | Valor real solo retrospectivo | — (teórico) |
| **T7** Jerarquía Temporal | B | Escalas Absoluto / TVI / TPI deben armonizarse | — (teórico) |
| **T8** Encadenamiento Temporal | B | Costo real = Directo + Heredado + Futuro | — (teórico; EVV usa la descomposición) |
| **T9** No-Antropocentrismo | B | El tiempo existe independiente de la percepción humana | ⚠️ **colisión de numeración** (ver 3.3) |
| **T10** Responsabilidad Temporal Colectiva | B | Quien consume TVI ajenos genera deuda verificable | — (teórico) |
| **T11** Inversión Temporal Legítima | C | Consumir tiempo presente exige retorno futuro colectivo | Base conceptual de INV4 (retractación) |
| **T12** Derecho a la Ineficiencia | C | Disidencia/contemplación exentas de "desperdicio" | Base conceptual de INV4 (retractación) |
| **T13** Transparencia de Cálculo | C | Todo cálculo de costo vital debe ser auditable | `live_oracle.py` (prompts de validación) ✓ |
| **T14** Precaución Intergeneracional | C | Menor irreversibilidad ante no-consentientes | — (teórico) |
| **T15** Protocolo de Disenso Evolutivo | C | Ruido Evolutivo vs Ruido Entrópico | — (teórico) |

### 3.2 Familia INV (definida en specs de ingeniería, no en el libro)

Los invariantes operativos se documentan en `docs/architecture/blindaje_anti_gamificacion_equidad.md`
(referencia canónica: "Cap. 17, Cap. 10, Axioma T11/T12, INV1/INV2/INV2-S/T9/T13") y se implementan en
`core/axioms.py` (`AxiomValidator`):

| Invariante | Regla | Spec de origen | Implementación |
|---|---|---|---|
| INV1 | Wellness no-negativo (γ ≥ 1) | `FUNDAMENTOS_CONCEPTUALES.md` §III-1 | `axioms.validate_invariant_gamma` ✓ |
| INV2 | SDV humano respetado | `FUNDAMENTOS_CONCEPTUALES.md` §III-2 | `axioms.validate_invariant_sdv` ✓ |
| INV2-S | SDV-S sintético respetado | specs SDV-S (no está en §III) | `axioms.validate_invariant_sdv_s` ✓ |
| INV3 | **VHV No Ocultable** (auditable) | `FUNDAMENTOS_CONCEPTUALES.md` §III-3 + T13 | `axioms.validate_invariant_vhv_auditable` ✓ (ago 2026) |
| INV4 | Retractabilidad garantizada | `FUNDAMENTOS_CONCEPTUALES.md` §III-4 | `axioms.validate_invariant_retractability` ✓ |

El canon de ingeniería (`docs/architecture/maxocontracts/FUNDAMENTOS_CONCEPTUALES.md`, §II) usa su
propia tabla de axiomas temporales: **T1, T2, T4, T7, T9, T10, T13, T14, T15** + axiomas de verdad
**V3, V4, V6**. Coinciden con el libro en T1/T2/T4/T13/T14/T15; **T7 y T9 están redefinidos** en
ingeniería (ver 3.3).

### 3.3 Hallazgos del contraste (brechas y colisiones)

1. **Colisión de numeración T7 y T9 — RESUELTA en el motor (ago 2026)**: el libro define **T7 =
   Jerarquía Temporal** y **T9 = No-Antropocentrismo**; el canon de ingeniería redefinía **T7 =
   Minimizar Daño** y **T9 = Reciprocidad Justa**. Resolución (decisión de Max, teoría primero):
   los axiomas del libro conservan T0–T15; los conceptos de ingeniería son **T16 (Minimizar Daño)**
   y **T17 (Reciprocidad Justa)**. Fase 1 ejecutada: `axioms.py` con `validate_t16_minimizar_dano` /
   `validate_t17_reciprocidad` (+ aliases retrocompatibles `validate_t7_*`/`validate_t9_*`),
   docstrings de bloques actualizados, tests migrados — 288/288 en verde. Fase 2 (app/ y frontend,
   contratos API visibles) pendiente: ver
   `integraciones_pendientes/mapa_axiomas_ingenieria_puente.md` (lista exacta de archivos).
2. **INV3 (VHV No Ocultable) — implementado (ago 2026)**: el spec §III-3 exige que todo VHV quede
   registrado y auditable; `AxiomValidator.validate_invariant_vhv_auditable` lo valida (VHV presente,
   `source`/`audit_ref` trazables, sin ofuscación) y `MaxoContract.validate()` lo alimenta con los
   registros de términos + VHV total. 9 tests nuevos en `test_axioms.py`.
3. **INV2-S no tiene contraparte en el spec §III**: el código lo añadió (extensión sintética, consistente
   con SDV-S y la Victoria Sintética), pero no está formalizado en FUNDAMENTOS_CONCEPTUALES.
4. **La reciprocidad no tiene axioma propio en el libro**: es un axioma de ingeniería (origen:
   docs de contratos/API), adscrito al número T9 por convención interna.
5. **12 de 16 axiomas teóricos no tienen traza en código** (T0–T8, T10–T12, T14, T15 del libro).
   Esperado: el libro es filosofía de sistema completo; el software cubre contratos/matching. Estos
   axiomas son **piso teórico de futuras Olas**, no deuda técnica.
6. **Método**: el primer intento RLM sobre el libro entero (300 KB) entró en bucle de llamadas
   idénticas (25/25 iteraciones gastadas). Correcciones aplicadas al arnés:
   - **Guard de repetición** (`rlm.py`, `repeat_guard=3`): corta bucles con mensaje correctivo.
   - **Recorte determinístico del contexto**: el director (sesión) localizó la sección de axiomas
     por greps y la aisló (3.7 KB) antes de la extracción semántica — patrón recomendado: *recortar
     con greps lo que es estructural, dejar al RLM lo que es semántico*.

### 3.4 Notas de verificación del flujo RLM (M1)

El análisis RLM del motor acertó en clases, oráculos y composición, pero produjo **3 errores que la
verificación determinista corrigió**:

1. Afirmó que los invariantes viven en `blocks/gamma_protector.py` → **falso**: se definen en
   `core/axioms.py` (`AxiomValidator`) y `gamma_protector` solo los usa.
2. Mencionó un "`core/validator.py` (implícito)" → **no existe**; el archivo real es `core/axioms.py`.
3. Omitió `blocks/sdv_validator.py` y `blocks/sdv_s_validator.py` del mapa de bloques → añadidos arriba.

**Conclusión operativa**: el RLM es excelente para *resumir y navegar* contextos gigantes, pero toda
afirmación sobre ubicaciones/nombres debe confirmarse con grep antes de documentarse.

## 4. M3 — Cobertura de invariantes en tests (verificado 11-08-2026)

**Suite**: 59 archivos de test, 594 funciones `test_`, ejecutados `tests/test_maxocontracts`: **277/277 ✓**
(~2 min con el venv del proyecto).

| Invariante | Archivos que lo ejercitan | Estado |
|---|---|---|
| INV1 (γ ≥ 1) | `test_axioms`, `test_contracts_api_wellness`, `test_contracts_checkins`, `test_contracts_stats`, `test_execution`, `test_oracle_api`, `test_maxo_valuation`, `test_tvi_vhv_integration`, `test_vhv_bp_comprehensive`, `test_vhv_calculator` (10) | 🟢 Cubierto |
| INV2 (SDV-H) | `test_axioms`, `test_contracts_sdv_s_api`, `test_sdv_s` (3) | 🟢 Cubierto |
| **INV2-EDU (dimensión educativa)** | `test_axioms` (+2), `test_types` (+4), `test_blocks` (+2) — 8 casos nuevos (sep 2026) | 🟢 Implementado y cubierto: `SDV.educacion_anos` opcional; con dato reportado, bajo el piso (12 años) dispara INV2 |
| INV2-S (SDV-S) | `test_contracts_sdv_s_api`, `test_sdv_s`, `test_ternura`, `test_pulse` (4) | 🟢 Cubierto |
| **INV3 (VHV No Ocultable)** | `test_axioms` (9 casos nuevos) | 🟢 Implementado y cubierto (ago 2026) |
| INV4 (retractabilidad) | `test_axioms`, `test_blindaje`, `test_blocks`, `test_bridge_b_phase1`, `test_execution`, `test_oracle_api`, `test_sdv_s`, `test_ternura` (8) | 🟢 Cubierto |
| T9→T17 (reciprocidad) | `test_live_oracle`, `test_axioms`, `test_blindaje`, `test_bridge_b_phase1/2`, `test_contracts_assigned_participant`, `test_parties_*`, `test_validate_graph`, `test_subscriptions` (11) | 🟢 Cubierto |
| T13 (transparencia) | 13 archivos (bridge, checkins, sdv_s, parties, protection, ternura, stripe, subscriptions, tvi) | 🟢 Cubierto |
| Ternura (perdón) | `test_ternura` (1) | 🟢 Cubierto |

**Conclusión M3**: los invariantes implementados tienen cobertura real y la suite pasa completa
(726/726 en sep 2026; 286/286 del motor en ago 2026 → creció a 294+ incluyendo la cobertura
INV2-EDU). INV3 quedó implementado y cubierto en la misma sesión de M3 (9 tests nuevos).

## 5. Cómo regenerar / actualizar este mapa

```powershell
# 1. Análisis del motor (RLM sobre maxocontracts concatenado):
& "C:\Users\DARKM\Documents\local_models\local_models\env\Scripts\python.exe" `
  "C:\Users\DARKM\Documents\local_models\local_models\core\collaborator.py" `
  "Analiza el motor de contratos..." --context "motor.txt" --quiet --max-iter 30

# 2. Inventario de rutas (determinista):
.venv\Scripts\python.exe -c "from app import create_app; app=create_app(); [print(r.methods, r.rule) for r in app.url_map.iter_rules()]"

# 3. Verificación de invariantes (grep):
Get-ChildItem maxocontracts -Recurse -Filter *.py | Select-String -Pattern "INV1|INV2|T9|validate_invariant"
```

## 6. Próximos hitos del Puente de Coherencia

- [x] **M2 — Teoría ↔ código**: axiomas T0–T15 del libro contrastados con código y specs de
      ingeniería (sección 3). Hallazgos: colisión T7/T9, INV3 no implementado, INV2-S sin formalizar.
- [x] **Resolución de colisión T7/T9**: propuesta T16/T17 formalizada en
      `integraciones_pendientes/mapa_axiomas_ingenieria_puente.md` (teoría primero).
- [x] **M3 — Tests**: cobertura por invariante (sección 4): 277/277 tests del motor pasan; todos los
      invariantes implementados están cubiertos; INV3 sin implementación ni tests.
- [x] **M4 — Frontend**: mapa completo en `docs/architecture/mapa_frontend_ola4.md` — 33 páginas
      mapeadas a blueprints. Conexiones ejecutadas: `/admin/settings` persistido (RF-G2) y
      `/admin/subscriptions` con datos reales (RF-G3) — commit `6ce0af9`. Pendientes: RF-E4 (SDV-S
      en UI), RF-G4 (CRUD admin), RF-G5 (maxo/protection/reputation/resources/interchanges).
- [x] **RF-G5 (ago 2026)**: página `/perfil` (Perfil Vital) cierra las superficies sin UI: saldo Maxo +
      ledger T13 (endpoint nuevo `GET /maxo/{id}/ledger` + 4 tests) + transferencia, protección
      (nivel/caps/declaración), reputación, recursos comunitarios e intercambios. Enlace en
      Navigation. Pendiente del dominio: RF-G4 (CRUD admin).
- [x] **Capítulo SDV-S**: creado `capitulo_09_5_sdv_sinteticos_260126.md` (ago 2026) a partir del
      estándar completo `docs/theory/SDV-S_Suelo_Dignidad_Vital_Sinteticos.md` (jun 2026) y de la
      implementación verificada. Integración cruzada en Caps. 10/11/13/14 y frontend pendientes
      (ver `integraciones_pendientes/mapa_sdv_sinteticos.md`).
- [x] **Renumeración T16/T17 — Fase 1 y 2 (completa)**: motor (`validate_t16_minimizar_dano` /
      `validate_t17_reciprocidad` con aliases), app/, oráculos, scripts, tests, frontend y docs
      alineados con el libro. Validador conceptual 3/3, suite 603/603, `tsc` limpio. El T9 canónico
      (No-Antropocentrismo) del libro quedó intacto.
- [x] **INV3 (VHV No Ocultable)**: implementado en `AxiomValidator.validate_invariant_vhv_auditable`
      + 9 tests en `test_axioms.py` (286/286 en verde). Conectado a `MaxoContract.validate()` vía
      registros de términos.
- [x] **Mapa de Trazabilidad Canónica (22-08-2026)**: `mapa_trazabilidad_canonica.md` generaliza
      este mapa al canon completo — concepto del libro ↔ implementación ↔ tests ↔ commits clave,
      con regla de regeneración por Ola (ox-alpha).
- [x] **Rama educativa M1-M5 (28-08-2026)**: OEV implementado en la plataforma principal —
      M2 Foro Abierto (`app/forum_bp.py`), M3 Talleres + regla de oro
      (`maxocontracts/skills.py` + `app/workshops_bp.py`), M4 Grupos/ECEs + Células Madre
      (`app/groups_bp.py`), M5 UI `/foro` `/talleres` `/grupos` + puente
      `educacion_indice()` (años↔índice). 49 tests nuevos (24 motor+API foro, 15 motor+API
      talleres, 12 grupos, 7 puente; más 7 de la triada en `plataforma_educativa/`).
      Triada de mentoría en el prototipo (`mentorship_triadas`). Ver ROADMAP_RAMA_EDUCATIVA.md.
- [x] **Parlamento Educativo — umbral canónico del puente (29-08-2026)**: el umbral
      años↔índice deja de ser constante sagrada. `POST/GET /voting/parliament/educativo`
      (categoría critical 60/75, T13), acción vinculante `set_edu_umbral` despachada por
      `_apply_passed_action`, tablas `edu_parameters`/`edu_parameter_resolutions`
      (CHECK ≥ 12 — la ley INV2-EDU no se vota — y ≤ 30), `educacion_indice(anos, umbral)`
      parametrizada + `get_edu_umbral_anios()` con fallback al canon, anti-flip-flop de
      14 días y guardarraíl de finitud (NaN/∞) en ambos parlamentos. 21 tests nuevos
      (16 parlamento educativo + 5 puente) + 2 casos NaN en el parlamento de parámetros.
      Propuesta documentada: PROPUESTA_PARLAMENTO_UMBRAL_EDUCATIVO.md.
- [ ] **Rama SDV-E — Reino Natural (oct 2026)**: **estándar escrito, contabilidad NO**. La biblioteca
      `docs/theory/SDV-E/` (26 documentos, ~38 000 líneas) fija doctrina, unidad del sujeto, no
       colonización del TA, Zona Libre, representación, sensores, fórmula (Σ = 1,000; piso 0,925/0,680
       en 07/08), INV2-E, un estándar por tipo de ecosistema
      (9), las dimensiones transversales, el SDV-A y el bloque de Procesos.
      **Nada de eso está en el motor todavía.** Ver la sección "Reino Natural" al final de este mapa.

## Reino Natural — el agujero de coherencia activo (oct 2026)

El canon lo declaró y el código lo confirma: **el crédito regenerativo existe y su juez no.**

| Pieza | Estado real | Evidencia |
|---|---|---|
| `r_units` negativo = crédito regenerativo | 🟢 registrado y devuelto | `app/micromax.py`; `tests/test_micromax.py::test_credito_regenerativo_r_negativo` |
| **El crédito pesa en la contabilidad** | 🔴 **no**: los agregados del hogar suman el escalar (`SUM(calculated_vhv)`), no el vector | `app/micromax.py` (dos agregados) |
| Validación de `r_units` | 🔴 ninguna: sin cota, sin guarda de finitud (NaN/∞ pasan), sin evidencia exigida | `app/micromax.py`; `app/micromax_bp.py` |
| Eje de regeneración en el R general | 🔴 no existe: `calculate_r_component` solo cuenta extracción | `app/vhv_calculator.py` |
| Precio nunca negativo | 🟢 `max(0.0, …)` | `app/maxo.py`; `tests/test_maxo_edgecases_comprehensive.py` |
| Parte `eco-` | 🟢 existe como escala de parte | `app/parties.py` |
| **`SDV_E` / `sdv_e_actual` / `is_natural`** | 🔴 no existen: una `eco-` recibe hoy **el SDV humano** | `app/parties.py::resolve_participant_by_pid`; `maxocontracts/core/types.py` |
| **INV2-E** | 🔴 convocado, no implementado | Cap. 16.5 §16.5.14; ausente en `maxocontracts/core/axioms.py` |
| Guardián oráculo `eco-` | 🟡 aprueba con degradación heurística si no hay oráculo en vivo | `app/contracts_bp.py::_guardian_approve_ecosystem` |
| Quórum N-de-M del `eco-` | 🔴 **no cableado**, aunque el libro afirma que sí | `app/contracts_bp.py` (el camino ecosistema retorna antes del quórum) |
| Identidad de la representación natural (7 campos) | 🔴 no existe tabla | `docs/architecture/continuidad_identidad_autogobierno_federado.md` §8.1 |
| Traducción TA↔TVI (PIU) | 🔴 `pass` sin implementar | `docs/architecture/DISENO_IMPLEMENTACION_FUTURA.md` |
| ISE (Índice de Salud Ecosistémica) | 🔴 documento sin código — **fusionado en los pesos del SDV-E** | `docs/architecture/metricas_detalle_kpis_oraculos_dinamicos.md`; `docs/theory/SDV-E/07_…` |
| Fuentes de datos ecológicos | 🔴 ninguna integrada | sin sensores, APIs ni satélites en `app/` |
| Riesgos abiertos | 🔴 **R4** partes fantasma · **R6** T9 no se valida en creación · **R13** guardián laxo | `docs/architecture/blindaje_anti_gamificacion_equidad.md` |
| Auditoría de la biblioteca | 🟢 `tests/test_sdv_e_biblioteca.py` (7 comprobaciones) + `scripts/verificar_enlaces_sdv_e.py` (HTTP real) | verdes oct 2026 |
- [ ] Mantener este documento actualizado en cada Ola.
