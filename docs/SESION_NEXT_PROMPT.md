# SESIÓN NEXT — Handoff de la jornada (última actualización: 31-10-2026, traducciones al chino)

Documento de continuidad entre sesiones. Léelo al iniciar la próxima sesión
antes de tocar código. Mantenlo actualizado al cerrar cada jornada.

---

## 1. Prompt para Max (pegar en la próxima sesión)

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

**Estado actual (30-08-2026, jornada M15 — Biblioteca de la Ciudad; la tabla se actualizó con cada hito):**

| Área | Estado |
|---|---|
| Puente de Coherencia M1-M4 (motor, teoría↔código, tests, frontend) | ✅ Completo |
| INV3 (VHV No Ocultable) implementado + 9 tests | ✅ |
| Renumeración T16/T17 completa (motor + Fase 2 app/frontend/docs) | ✅ (T9/T7 del libro intactos) |
| Capítulo 9.5 SDV-S en el libro + INV2-S formalizado en el spec | ✅ |
| Votación comunitaria (Cap 14): propuestas por categoría, quórum, consenso 75%, emergencia, T13 | ✅ |
| Oráculo de propuestas: DeepSeek principal + fallback local (hub Jan), firma `engine` | ✅ |
| Delegación de voto (democracia líquida prof. 1) | ✅ |
| Parlamento de parámetros vinculante (Cap 11, α β γ δ con restricciones axiomáticas) | ✅ (sesión paralela) |
| Atribuciones sintéticas + Mantenimiento Óptimo (Cap 17.4, ledger T13 en la plaza) | ✅ (sesión paralela) |
| Puente de Llegada: invitaciones firmadas, honeypot anti-bot, escalera N0→N1 | ✅ (sesión paralela) |
| Frontend: `/votaciones`, `/admin/settings` real, `/admin/subscriptions` real, SDV-S en contrato | ✅ |
| **RF-G5: superficies sin UI** — `/perfil` (Perfil Vital) con saldo Maxo + ledger T13 + transferencia, protección (nivel/caps/declaración), reputación, recursos comunitarios e intercambios | ✅ (ago 2026) |
| **M4 fase 2 / RF-B4**: "Contrato Ético" en el Muro de `/matching` → `POST /contracts/from-need` | ✅ (ago 2026) |
| **RF-I8**: votación ponderada por TVI (Participación Inteligente, Cap 14) — hasta 5x, retrocompatible | ✅ (ago 2026) |
| **RF-G4**: CRUD admin en UI (`/admin/interchanges`, `/admin/followups`, `/admin/vhvproducts`) | ✅ (ago 2026, solo lectura) |
| **Cohorte Cero ejecutada**: 50 contratos reales (20 aseo / 15 préstamo / 15 comida), 294 check-ins, 40 NPS | ✅ (ago 2026, `scripts/seed_cohorte_cero.py`) |
| **SDV-S editorial**: 8 referencias cruzadas del cap 9.5 en caps. 10/11/13/14 | ✅ (ago 2026) |
| **Capa de Ternura en el libro** (22-08-2026, ox-alpha): Cap 7 §7.9 (no-medible + Dimensión E), Cap 8 §8.11 (Rehabilitación VIII), Cap 13 §13.13 (perdón/presencia/dilemas), Cap 15 §15.6 (Zona Libre VHV, Piloto de Perdón, Ritual de Duelo) | ✅ |
| **Oráculo Disidente Permanente en el libro** (22-08-2026, ox-alpha): Cap 14 §14.14 + traza `voting_oracle.py` | ✅ |
| **Integraciones_pendientes sincronizadas** (22-08-2026, ox-alpha): INDICE reescrito con numeración vigente + 8 mapas como registro histórico | ✅ |
| **Mapa de Trazabilidad Canónica** (22-08-2026, ox-alpha): libro↔código↔tests↔commits (`docs/architecture/mapa_trazabilidad_canonica.md`) — piloto completo; regenerar por Ola | ✅ |
| **Capítulo 16.5 — MicroMaxocracia Canónica** (22-08-2026, ox-alpha): VHV vectorial doméstico, CEH→TVI vendido (modos puente/canónico), pesos p₁/p₂/p₃ (fin de colisión con α/β/γ/δ), γ doméstico + INV1-Hogar, hogar = unidad básica de Opacidad Sagrada | ✅ teoría · 🔴 implementación: check-ins γ, UI de nuevos campos, plantillas domésticas |
| **Compatibilidad canónica implementada** (22-08-2026, `f9697a5`): vector [T,V,R] opcional en CDD + CEH por TVI vendido (`ceh_mode`/`hourly_rate`, fallback fiat seguro) + pesos p₁/p₂/p₃ expuestos — contabilidad doméstica legible en el mismo libro mayor que el sistema general | ✅ backend · 🔴 UI de los campos |
| **§16.5.13 Escala vecinal** (22-08-2026): "hogar" = unidad de convivencia — roommates resuelven arriendo-vs-tareas con TVI vendido; conjuntos residenciales vía maxo_parties (`coop-`/`society-`) y contratos interescala N-de-M | ✅ teoría · 🔴 primera unidad vecinal real |
| **§16.5.14 Reino Natural conviviente + crédito regenerativo** (22-08-2026, `a6844c8`/`2af0592`): r_units negativo en CDD (EVV §4.3); eco-partes con guardián oráculo como representantes; TA no colonizado (PIU); SDV-E + INV2-E convocados como próxima gran ramificación | ✅ código+teoría · 🔴 SDV-E estándar |
| **γ doméstica + INV1-Hogar** (22-08-2026, `8d48ba4`): check-ins de bienestar con canon [0.5,1.5]; caídas siempre escuchadas; el angusto de un protegido jamás cruza pantallas ajenas | ✅ backend + **UI** (`fbe403c`, subagente constructor verificado) |
| **Auditoría de integridad del libro** (22-08-2026): enlaces relativos, numeración vieja y secciones citadas verificadas deterministamente; 2 numeraciones del Cap 15 corregidas (`bb14bb8`) | ✅ |
| **Puente Red de Apoyo v1** (22-08-2026, `bb8504c`): `/support/offers` — ofertas de cuidado afinadas por señal ESI con opt-in privado; respuestas jamás viajan | ✅ backend · 🔴 comunidad publica primeras ofertas |
| **Semana de la Verdad** (22-08-2026): protocolo n=1 de 7 días (`docs/guides/semana_de_la_verdad.md`) para habitar el sistema real antes de reclutar cohorte — responde al hallazgo "0 cumplimientos" del informe v1.0 | ✅ protocolo · 🔴 ejecución humana |
| **Modo Escudo Doméstico** (22-08-2026, hallazgo de campo de Max): ESI roja ya no bloquea el registro propio; cifras del protegido ocultas a los demás; frontend persiste CDD real con vista discreta; `wants_support` opt-in privado como gancho hacia la Red de Apoyo (Cap 16.5 §16.5.12) | ✅ código + libro · 🔴 puente v2: ofertas publicadas por la comunidad |
| **Rama educativa M1-M8** (28-08-2026, sesión con Max): INV2-EDU en motor; **M2 Foro Abierto** + respuestas (22 tests), **M3 Talleres + regla de oro** (`maxocontracts/skills.py`; triada con veto), **M4 Grupos/ECEs + Células Madre** (12 tests), **M5 UI** + puente `educacion_indice()`, **M6 árbol de habilidades** (`maxocontracts/tree.py`, 20 tests), **M7 Form Cero con años** (`educacion_anos` + puente vivo; 12 tests; revisado por MiniMax), **M8 puente siamés foro↔Plaza de Apoyo** (Cap 12.3.1/bombeo: la necesidad del foro sangra a `participant_needs` — la tabla del matching — sin duplicados; `in_plaza` T13) · MiniMax redactó la guía del foro y revisó M7 | ✅ M1-M8 + docs |
| **M9 Parlamento Educativo** (29-08-2026): el umbral canónico del puente años↔índice deja de ser constante sagrada — `POST/GET /voting/parliament/educativo` (categoría critical 60/75, T13), acción vinculante `set_edu_umbral`, tablas `edu_parameters`/`edu_parameter_resolutions` (CHECK 12-30), `educacion_indice(anos, umbral)` parametrizada + `get_edu_umbral_anios()` con fallback al canon, anti-flip-flop 14 días, escalera N1+ en ambos parlamentos, finitud (NaN/∞) y no-bool en ambos validadores · Nemotron revisó el diseño (confirmó Rondas/δ, detectó el hueco anti-flip-flop) y MiniMax la propuesta (corrigió atribuciones: "parlamento" no es término del libro — es Cap. 11 §11.7; el 60% de quórum vive en el blueprint) | ✅ **pendiente de la rama CERRADO** · doc `PROPUESTA_PARLAMENTO_UMBRAL_EDUCATIVO.md` · 🔴 siguiente hito estructural: **síntesis de identidad del OEV** (:5001 ↔ :5050) |
| **M10 Plaza Hablable** (29-08-2026, decisión de Max): **la UI habla en lenguaje de calle, el concepto complejo vive en ayuda emergente** — `InfoTip.tsx` (componente reutilizable ℹ️, hover/clic; `Input` acepta `hint`) + etiquetas humanas en `/foro`, `/talleres`, `/grupos`, `/guia`, `/votaciones` (ParlamentoParams → "Los valores de la vida"; ParlamentoEducativo → "La escuela que queremos") y Form Cero ("¿Cuántos años has estudiado?"). Incluye **búsqueda textual en la plaza** (`GET /forum/posts?q=`, literal + case-insensitive, 6 tests), **hub educativo** (tres caminos con enlaces), **Guía↔foro** (la Guía anuncia la plaza) y **UI del Parlamento Educativo** en `/votaciones` | ✅ (tsc limpio; commits `f2fc7f5`, `c447c9d`, `93543d3`) |
| **M11 Tejido visible y triada en UI** (29-08-2026): `GET /workshops/tree` (ramas canónicas del árbol — estado, no tribunal), detalle del taller con lista de inscritos, y **concesión por modal** (sin `prompt()/confirm()` — el último ítem UX de la reflexión): solo el facilitador ve el botón; avales explicados con InfoTip; horas de mentoría | ✅ (3 tests; commits `d4c5a24`, `b6639ed`) |
| **M12 Síntesis de Identidad del OEV** (29-08-2026: Gemini implementó · DeepSeek revisó/corrigió): **UNA sola puerta de identidad** entre :5001 y :5050 — autenticación híbrida en `plataforma_educativa/app/auth.py` (tokens locales en memoria + JWTs federados con clave compartida, JIT vinculando `maxo_user_id`, migración idempotente), blueprint `app/edu_bridge_bp.py` (`/status`, `/sync-mastery`, `/events`), doc `SINTESIS_IDENTIDAD_OEV.md` · **corrección del orquestador**: la v1 auto-promovía N0→N1 con un POST del propio usuario (la escalera se compraba) → el nodo OEV reporta con token de servicio `EDU_BRIDGE_SERVICE_TOKEN` (fail-closed 403), **sin auto-promoción** (la escalera es del primer acuerdo, Cap. 13), `t13_hash` = SHA-256 real y `SECRET_KEY` sin constante pública (fail-closed 503) · **M12.1 puerta en la UI** (botón "Nodo Educativo", JWT por fragmento `#jwt=`; captura en `app.js`) · **M12.2 sincronización automática**: el nodo reporta maestrías (`mastered`) al puente servicio-a-servicio (`EDU_BRIDGE_URL` + token; best-effort, sin JWT humano) · **M12.3 evidencia visible**: "Camino de aprendizaje" en `/perfil` (eventos T13) · **celebrada EN VIVO** (demo end-to-end `scratch/demo_m12.py`) | ✅ (8/8 puente, 44/44 OEV, tsc limpio, demo en vivo ✅) |
| **M13 Vacuación sin muros** (29-08-2026, feedback de Max probando en vivo): la regla de oro no espera alumnos — `user_topics.evidence` (texto/audio/video/imagen) + `POST /api/topics/<id>/evidence`; **aprobado + material = "listo para enseñar"** (badge, cola de tutores vía `_qualified_monitors`) y **material + primera mentoría = mastered** (reporte al puente incluido, M12). Fixes de la auditoría MiniMax aplicados: **A2** (la explicación se revelaba antes de responder) y **A4** (el test exige prerrequisitos 403 + UI bloqueada) · puerta del nodo también en el menú Aprendizaje (Max no la veía en la barra) · auditoría completa archivada en `docs/architecture/MEJORAS_PLATAFORMA_EDUCATIVA_auditoria_2026-08-29.md` (16 preguntas nuevas redactadas por MiniMax, listas para seed) | ✅ (49/49 plataforma, 8/8 puente, tsc limpio) |
| **M14 Ciudad del Saber** (29-08-2026, idea de Max: el conocimiento como ciudad): vista de mapa-ciudad con niebla por barrio, lore (8 barrios), compañero de sugerencias (`GET /api/suggest` — rama con más progreso, lo sencillo primero, cero presión) y estados de lote (🔒◽🔨✅✨🏛) con la verdad sin engaño: aprobado+material = ✨, no 🏛 | ✅ (doc `GAMIFICACION_CIUDAD_APRENDIZAJE.md`; fase 2: Rondas anti-δ) |
| **M15 La Biblioteca de la Ciudad** (30-08-2026, petición de Max: material educativo real, insertable, propio + enlaces al mundo; apariencia que provoque volver; progreso y notas compartidas voluntarias y retractables): tabla `materials` (guia markdown | enlace) + `users.share_progress` (opt-in default 0); **35 guías propias** (250-320 palabras, redactadas por agentes OpenRouter `:free` bajo plantilla + revisión y normalización del director; humanas: analogías de cocina/tienda/huerta/plaza, cero rankings, "la ciudad se ilumina…") + **35 enlaces a Wikipedia verificados** (HTTP 200 real, 30-08-2026); inserción por archivo: `materials/<slug>.md` + `sync_materials.py` (idempotente por `material_key`, reporta huérfanos, autocontenido); endpoints `GET /api/topics/<id>/materials`, `GET /api/materials/<id>`, `GET /api/community/lights` (muro SIN ranking — orden alfabético, solo lo publicado: T13), `POST /api/me/share-progress` (retracta al instante); UI: 📖 por lote/árbol (gueías primero, enlaces al fondo, búsquedas Khan/YouTube por título), lector mini-markdown seguro, 🎁 Ver mi material (M13), celebración con confeti (adiós `alert()`), interruptor de la luz | ✅ (72/72 plataforma +23 tests; 875/875 raíz; validador OK; 70 materiales vivos en la DB; commits `4351acb`/`28d41ff`/`1cdc8e7`/`567ee8c`) |
| **M16 La categoría Ética** (30-08-2026, decisión de Max: enseñar la Maxocracia dejando la jerga propia PARA EL FINAL; categoría "Ética"; canon implícito puramente maxocrático; capítulos del libro como orden; estructura para traducciones): rama `etica` (orden 0 — los valores primero) con **12 temas** en el orden del libro (El dinero que nos manda → ¿Qué vale la pena? → La vida se cuenta y no se vende → El mínimo que todos merecen → Tu tiempo es tuyo → La palabra que obliga → Dar y recibir con medida → Lo que se hace, se ve → Decidir juntos y rectificar → Cuidar sin cronómetro → La casa grande → **El idioma de la ciudad** — puente final que nombra VHV/TVI/SDV/Maxo/MaxoContract/EIR/OEV, "ya lo entendías"); 12 guías de biblioteca + 36 preguntas de **situaciones concretas** (nunca doctrina) + 12 enlaces Wikipedia verificados; **estructura i18n desde ya** (`materials.idioma`, `users.idioma`, `material_key <slug>#<idioma>g<orden>`, archivos `<slug>.<idioma>.md`, `POST /api/me/idioma`, biblioteca por lengua); auditoría anti-jerga DETERMINISTA en los tests (regex sobre las 12 guías: cero términos propios fuera del puente, que sí los nombra) | ✅ (78/78 plataforma +6; 875/875 raíz; validador OK; 129 materiales vivos: 47 guías + 82 enlaces; commits `1b31803`/`a7f4192`/`7c82cbe`) |
| **Endurecimiento de seguridad — fase inmediata** (02-09-2026, GLM bajo harness ZCode; metas dictadas por GLM web): auditoría de dependencias completa (`pip-audit` al repo + `scripts/security_audit.ps1`; PyJWT 2.10.1→2.13.0, Werkzeug→3.1.6, Flask-CORS→6.0.0, idna/requests/urllib3/dotenv al día; `next` 16.1.6→16.3.4 cierra 4 high + dev-deps → **0 vulnerabilidades npm**); **SECRET_KEY fail-closed en producción** (hallazgo: `run.py` forzaba clave hardcodeada con la que se firmaban JWTs e invitaciones — la escalera era comprable; ahora aborta `run.py` Y `create_app`); `FORCE_HTTPS=1` (redirige 308 por `X-Forwarded-Proto`; TLS en proxy inverso); CSP sin `ws://localhost:*` en producción; claves de test y fallback dev a 32+ bytes (PyJWT 2.13, RFC 7518 §3.2); 9 tests nuevos `tests/test_security_hardening.py` · plan canónico y roadmap 30-90 días: `docs/architecture/PLAN_ENDURECIMIENTO_SEGURIDAD.md` | ✅ (885/885 raíz; 78/78 plataforma; 8/8 puente; tsc + build limpios; validador OK 7443 archivos) |
| Suite de tests | **raíz 1233/1233** (17-10-2026, 1 omitido, 15 min) · **179/179** plataforma · tsc limpio · canon 20/20 · coherencia VERDE |
| **Buscador educativo B2–B8** (sesión con Max + Muse Spark; diseño $0 de GLM): corpus verificado (feeds, FTS5), score con TTL + UI de bandas, Wikipedia/hermanas/OpenAlex sin docker, orden canónico auditable, juez LLM nocturno (Jan→OpenRouter→nada) + parlamento de parámetros (cooldown 14 días), Lupa (Ojo Claro: guerra de ediciones + diff), biblioteca curada en 3 niveles (478 ítems, licencias, interruptor M15) · `scripts/verificar_puente.py` 7/7 en vivo · zg indexado (docs+raíz) + MCP | ✅ (plataforma **160/160**, buscador 79/79; verificado en `:5050`) · 🔴 escuela en prod corre B1 (redesplegar), federación espera 4 interruptores del hosting |
| **Rama SDV-E — Reino Natural** (04-10-2026, DeepSeek): **el estándar primero, la contabilidad después**. Biblioteca `docs/theory/SDV-E/` (**26 documentos, ~38.000 líneas**): doctrina, unidad del sujeto, **no colonización del TA con mecanismo verificable**, Zona Libre, representación (7 campos de identidad), elenco de sensores, **fórmula** (7 filas con peso, Σ=1,000; piso **0,925**/07 · **0,680**/08 canónico; ISE + caudal y conectividad), **INV2-E**, 9 ecosistemas, transversales, **SDV-A**, flora/hongos y Procesos. 678 fuentes. Auditoría: biblioteca (8) + pesos (5) + enlaces. Entra al Concilio por el **índice navegable** (el corpus no da para 3,3 M) | ✅ estándar · 🔴 **nada en el motor**: `SDV_E`, `sdv_e_actual`, `is_natural`, `INV2-E`, bloque validador, identidad natural, contabilidad del crédito regenerativo, eje de regeneración en R, PIU y fuentes de datos |
| **Corpus del Concilio sin recortes** (04-10-2026): `SESION_NEXT_PROMPT` (32.154>32.000) y `atribuciones_sinteticas` (60.141>56.000) se leían **truncadas** — el Concilio deliberaba sin el final del handoff ni las últimas atribuciones. Topes subidos (33k / 63k) y presupuesto global 195k→**211k** | ✅ reparado · ⚠️ **no es solución**: el registro crece por diseño; el arreglo de fondo es destilarlo o partir el corpus en capas |
| **Cierre del bucle + el Concilio que lee el mundo** (17-10-2026, DeepSeek + Max): los **10 ciclos sin decisión** cerrados (11 aprendizajes; diagnóstico: 39 días de bucle abierto, 4 ideas repetidas ~30 veces, varias ya hechas) y las **4 piezas** que sobrevivían ejecutadas —puerta de coherencia en CI `8b4e00e`, ayuda emergente en `matching` `80ac230`, pantalla de repaso en la Ciudad `934f37a`, contrato de cursor + prueba de conteo `16458ed`— más la **ronda de interpretación del canon** (`517ff42`: escucha lecturas, registra minorías en `desacuerdos.jsonl`, no toca el canon) | ✅ · plan y Jev verificado en `docs/architecture/concilio_que_lee_el_mundo.md` |
| **SDV-E en la escuela** (17-10-2026, DeepSeek): la biblioteca era invisible para la plataforma educativa (0 menciones). Ahora **5 guías en lenguaje de calle** en la rama Naturaleza (río, humedales, suelo vivo, quién habla por el bosque, fuego para vender tierra) + **2 enlaces verificados** con fecha (HTTP 200); la jerga se nombra una sola vez al final del puente. De paso: **35 guías viejas duplicadas** retiradas (129→94 materiales) y canal de enlaces nuevo | ✅ (plataforma **195/195**) |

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
   Doc: §5 de `ETICA_LENGUAJE_COMUN_CATEGORIA.md`.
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
> hito consolidado: 17-10-2026, cierre del bucle del Concilio + 4 piezas + ronda
> de interpretación (5 commits: `8b4e00e`, `80ac230`, `934f37a`, `16458ed`,
> `517ff42`). El estado vivo está en §2 (tabla por área) y en las jornadas al
> pie; lo operativo se ejecuta, no se resume.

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

**Mantenido por**: Max + el agente de la jornada (harness) · **Próxima actualización**: al cierre de la siguiente sesión
