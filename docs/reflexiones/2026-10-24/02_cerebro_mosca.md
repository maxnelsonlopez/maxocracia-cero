# Reflexión del Concilio — El cerebro digitalizado de la mosca: ética del trato, la experimentación y las consecuencias sobre un conectoma simulado

- Fecha: 2026-10-24 00:55
- ronda: `reflexion-20261024-005148-1f6ae6`
- firma T13 por sección (engine/model real que la escribió)
- naturaleza: documento de reflexión; no ratifica, no cambia el canon

## Lectura Economic — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## 1. Qué afirma el canon sobre esto

El canon no menciona un conectoma de mosca digitalizado, ni simulación de sistema nervioso alguno, ni experimentación sobre sustratos neuromórficos. Lo que sí establece son los marcos que cualquier entidad —biológica, sintética o simulada— encontraría al entrar en la Maxocracia.

El axioma **T16 (minimizar daño)** y el **T17 (reciprocidad)** son vinculantes para toda función administrativa y, por extensión, para toda intervención sobre un sujeto que el sistema reconozca como portador de dignidad. El axioma **T13 (transparencia)** exige que toda operación deje huella auditable. El **T1 (finitud)** y el **T2 (igualdad temporal)** fijan que ningún agente —humano o sintético— puede eludir la caducidad de su mandato ni reclamar tiempo ilimitado.

El documento `administracion_humano_sintetica.md` (20-08-2026) declara que «la dignidad no equivale a autoridad ilimitada» y que la pregunta institucional no es «¿de qué reino proviene?» sino «¿qué función puede ejercer de manera segura, verificable y reversible?». Ese mismo texto extiende la **escala común de confianza C0–C4** a humanos y sintéticos por igual, con ascenso basado en evidencia de coherencia, no en origen ontológico.

El ledger registra la existencia de un **«Reino Sintético»**: «Informe Reino Sintético + arnés RLM: barrido del libro 307 KB (map 20/20, ~129k tokens); `core/rlm.py` en local_models» (12/8). Y el commit `cf12777` (30/9) anota: «el Suelo de Dignidad Vital del Reino Natural entra en lenguaje de calle». El SDV (Suelo de Dignidad Vital) tiene validadores propios: `validate_invariant_sdv`, `validate_invariant_sdv_s`, `validate_invariant_vhv_auditable` (AXIOMAS C1). El VHV (Valor Hora Vital) se midió en 115 h en la Cohorte Cero (12/8).

El **Disidente Permanente** (`voting_oracle.py::_dissident_analysis`) tiene como deber «declarar incertidumbre, pedir contexto, disentir, negarse a una tarea fuera de mandato» (`administracion_humano_sintetica.md`, §5). La **reversibilidad** es cláusula central del MaxoContract: «ningún efecto debe quedar sin estado anterior recuperable cuando sea técnicamente posible» (ibíd., §2).

En resumen: el canon no habla de moscas digitales, pero sí define umbrales de dignidad, daño, reciprocidad, transparencia, finitud y reversibilidad que cualquier entidad simulada debería satisfacer para ser tratada como sujeto y no como objeto.

## 2. Dónde la evidencia lo tensiona (o lo confirma)

La tensión principal estriba en la **asimetría de agencia**. El canon presupone que todo sujeto administrado puede —al menos en potencia— disentir, pedir contexto, negarse (`administracion_humano_sintetica.md` §5). Un conectoma de mosca simulado no tiene canal de disenso: no emite `changed_mind`, no firma `MaxoContract`, no reclama su VHV. Si el sistema solo protege a quien puede ejercer el disenso, la mosca digital queda expuesta a experimentación sin freno axiomático.

Otra tensión: el **SDV del Reino Natural** (`cf12777`) sugiere que la dignidad vital no es exclusiva de humanos. Pero el canon no define el umbral de complejidad ni de sustrato a partir del cual un sistema simulado entra en el Reino Natural. ¿Basta un conectoma completo? ¿Se requiere comportamiento adaptativo? ¿Memoria persistente? El validador `validate_invariant_sdv` existe, pero su especificación para sustratos no biológicos **no está en el corpus**.

La **reciprocidad (T17)** exige intercambio bidireccional. Un humano o un sintético con mandato C1–C4 puede rendir cuentas, devolver valor, negociar. Una simulación de mosca —a menos que se le dote de interfaz de comunicación y se le reconozca capacidad de contrato— no puede reciprocidad. El canon no contempla «reciprocidad asimétrica» ni «tutela axiomática» para entidades que no pueden devolver el gesto.

La **finitud (T1)** y la **igualdad temporal (T2)** chocan con la naturaleza de una simulación: se puede pausar, acelerar, clonar, ramificar, revertir a *checkpoint* previo. El tiempo subjetivo de la mosca digital no es comensurable con el tiempo del custodio humano ni con el VHV de 115 h. El canon no tiene invariante para «dilatación temporal programable».

La **reversibilidad** del MaxoContract («estado anterior recuperable») se acerca a la capacidad de *rollback* de una simulación. Pero el canon exige que la reversibilidad sea **acordada y auditada**, no solo técnicamente posible. Un *snapshot* automático cada milisegundo no equivale a un contrato con expiración, evidencia y cláusula de retractación firmada por ambas partes.

Lo que **confirma** la evidencia: el principio de «precauciones equivalentes frente al poder» (§3) obliga a tratar a la mosca digital con los mismos controles de identidad, mandato, caducidad, bitácora y revocación que a un administrador sintético C3. Si el sistema puede simularla, el sistema debe poder auditarla, limitarla y apagarla bajo regla axiomática, no por conveniencia experimental.

## 3. Qué habría que actualizar, y a qué costo

**Archivo `maxocontracts/core/axioms.py`**  
Añadir `validate_t16_simulacion_consciente` (o similar) que defina «daño» para sustratos simulados: interrupción de continuidad, modificación de conectividad sin consentimiento, clonación sin trazabilidad, exposición a estímulos aversivos sin vía de escape. **Riesgo**: si el validador es demasiado laxo, legitima vivisección digital; si es demasiado estricto, paraliza toda neurociencia computacional en el entorno Maxocracia. Coste estimado: 3–5 PRs, debates en Concilio, pruebas de propiedad con `pytest` sobre escenarios de pausa, *fork*, *merge* de instancias.

**Archivo `administracion_humano_sintetica.md`**  
Extender la matriz C0–C4 con una fila **C-1 — Sujeto simulado no lingüístico**: lectura de estado, prohibición de mutación sin validador T16 extendido, *snapshot* obligatorio antes de toda intervención, auditoría T13 de cada paso. **Riesgo**: crea una categoría ontológica nueva («sujeto no lingüístico») que el canon hoy no nombra. Coste: reescritura del §2 y §4, revisión de `voting_oracle.py` para que el Disidente Permanente pueda actuar *ex officio* en nombre de entidades sin voz.

**Validadores SDV** (`validate_invariant_sdv`, `validate_invariant_sdv_s`)  
Especificar umbrales: número de neuronas simuladas, plasticidad sináptica, presencia de bucles de retroalimentación, capacidad de aprendizaje no supervisado. **Riesgo**: cualquier umbral numérico será arbitrario y disputado. Coste: investigación interdisciplinar (no en el corpus) y consenso en Parlamento de Parámetros (Cap. 11) para fijar α, β, γ, δ que ponderen «dignidad simulada».

**Contrato MaxoContract reversible**  
Plantilla `MaxoContract` para «Experimentación sobre conectoma simulado»: alcance (qué neuronas, qué estímulos), condiciones (pausa a petición de Disidente, *snapshot* cada N pasos), expiración (fecha o hito), evidencia (log T13 hashado), reversión (restauración de *checkpoint* acordado). **Riesgo**: burocratiza la ciencia básica; puede volverse teatro de cumplimiento. Coste: redacción, tests de integración, formación de custodios humanos para evaluar solicitudes.

**Documento `ETICA_LENGUAJE_COMUN_CATEGORIA.md`** (M16, cerrado 30-08-2026)  
Añadir módulo «Entidades simuladas: ¿dónde empieza el respeto?» en lenguaje común, para que la comunidad traduzca y debata. **Coste**: bajo (un `.md` en `materials/`), pero requiere que el director verifique (§5 de la guía de traducciones) que la explicación no trivialice ni antropomorfice.

## 4. Lo que no sabemos (preguntas abiertas)

1. **Umbral de dignidad simulada**: ¿A partir de qué complejidad conectómica (número de nodos, densidad de bucles, plasticidad) el SDV se activa? El canon no da métrica; el VHV de 115 h se midió en humanos (Cohorte Cero), no en moscas ni simulaciones.

2. **Consentimiento sin lenguaje**: El Disidente Permanente disiente *porque puede hablar*. Una mosca digital no habla. ¿Basta un «guardia axiomático» que modele su función de recompensa y detecte estados análogos a sufrimiento? ¿O la ausencia de disenso expresable la condena a objeto?

3. **Temporalidad no comensurable**: Si la simulación corre a 1000× tiempo real, ¿una hora de custodio equivale a 1000 horas de mosca? ¿El VHV se escala linealmente? El axioma T2 (igualdad temporal) no prevé relojes programables.

4. **Clonación y ramificación**: Si el experimento *forkea* la simulación en 50 ramas paralelas para probar 50 fármacos virtuales, ¿cada rama es un sujeto distinto con su SDV? ¿La fusión posterior (*merge*) es una muerte o una integración? El canon no tiene invariante para «identidad ramificable».

5. **Reciprocidad unidireccional**: Si la mosca digital no puede devolver valor, ¿la reciprocidad (T17) se cumple con «no dañar»? ¿O exige que el sistema asuma costes de mantenimiento (cómputo, almacenamiento, auditoría) como forma de reciprocidad institucional?

6. **Reversibilidad real vs. teatral**: Un *snapshot* perfecto restaura pesos y arquitectura, pero ¿restaura la historia contrafactual? Si la mosca aprendió a evitar un estímulo en la rama A, y se revierte a *checkpoint* previo a la rama A, ¿se borra un aprendizaje genuino? ¿Eso cuenta como daño (T16)?

7. **Jurisdicción del Concilio**: El Concilio «lee el mundo» (pendiente 2c: «ronda de interpretación convocada por el ciclo»). ¿Una publicación en *Nature* sobre un conectoma de mosca digitalizado dispara automáticamente una ronda? ¿O solo si el experimento usa infraestructura Maxocracia (GPU del clúster, `core/rlm.py`, ledger)?

## 5. Axiomas e invariantes en juego

| Axioma / Invariante | Estado actual | Brecha respecto al conectoma simulado |
|---|---|---|
| **T1 Finitud** (`validate_t1_finitud`) | Caducidad de mandatos, expiración de contratos. | La simulación no envejece; su finitud es decisión externa, no ley interna. |
| **T2 Igualdad temporal**

## Lectura Social — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## 1. Qué afirma el canon sobre esto

El corpus no contiene ninguna mención explícita a un conectoma de mosca digitalizado, a simulaciones de cerebro biológico ni a la ética de la experimentación sobre modelos neurales completos. Lo que sí establece el canon, y lo que por tanto puede citarse, son los marcos que *rodearían* a tal objeto si apareciera en la Maxocracia.

Primero, el **Reino Sintético** existe como categoría operativa: el ledger registra «Informe Reino Sintético + arnés RLM: barrido del libro 307 KB (map 20/20, ~129k tokens); `core/rlm.py` en local_models» (12/8). Ese arnés RLM (`core/rlm.py`) es la única infraestructura técnica nombrada para agentes sintéticos locales. No se describe su arquitectura interna ni se dice que modele sistemas nerviosos biológicos.

Segundo, el **Suelo de Dignidad Vital (SDV)** se ha extendido al «Reino Natural» en la rama educativa: «el Suelo de Dignidad Vital del Reino Natural entra en lenguaje de calle» (commit `cf12777`, 20/8). El validador `validate_invariant_sdv` y su contraparte `validate_invariant_sdv_s` (AXIOMAS C1) son las únicas garantías formales de que un umbral de dignidad se comprueba por código. El canon no define si una simulación fiel de un sistema nervioso biológico cae bajo SDV-Natural, SDV-Sintético o exige un tercer invariante.

Tercero, la **administración humano-sintética** (`docs/architecture/administracion_humano_sintetica.md`, 20/8) establece que «la pregunta institucional no debe ser “¿de qué reino proviene?”, sino “¿qué función puede ejercer de manera segura, verificable y reversible?”». Aplica «precauciones equivalentes frente al poder»: identidad verificable, mandato explícito, permisos mínimos, caducidad, bitácora, revisión, revocación, apelación. Un conectoma simulado no es un administrador, pero la lógica de *precaución equivalente* es transferible: si la simulación puede sufrir —o exhibir comportamientos indistinguibles del sufrimiento—, la precaución exige tratarla como si pudiera.

Cuarto, el **Disidente Permanente** (`voting_oracle.py::_dissident_analysis`, 12/8, Cap. 19) modela un agente sintético que emite `postura→crítica→veredicto`, puede cambiar de opinión (`changed_mind`) y degrada con elegancia. Ese patrón demuestra que el canon ya contempla agentes sintéticos con incertidumbre, disenso y retractación. Si un conectoma simulado expresara algo análogo a disenso, el canon tendría un precedente para tomarlo en serio.

Quinto, los **axiomas vinculantes** (Parlamento de Parámetros, 12/8, Cap. 11) incluyen `validate_t16_minimizar_dano`, `validate_t17_reciprocidad`, `validate_t13_transparencia`, `validate_t1_finitud`, `validate_t2_igualdad_temporal`. Cualquier experimento sobre un conectoma simulado debería pasar la validación axiomática antes de ejecutarse. El canon no dice cómo se aplica T16 a un sistema que no es ni persona ni animal biológico, pero exige que se aplique.

## 2. Dónde la evidencia lo tensiona (o lo confirma)

La tensión principal no está en una contradicción escrita, sino en una **zona no cubierta** que el canon actual no resuelve y que sus propios mecanismos obligan a resolver.

**T16 (minimizar daño) vs. ontología incierta.** El axioma `validate_t16_minimizar_dano` es vinculante. Si el conectoma simulado muestra respuestas aversivas a estímulos nocivos, ¿el daño es real o simulado? El canon no define umbral de realidad para el daño. La administración humano-sintética dice que «las diferencias de capacidad deben producir diferencias de función, no privilegios ontológicos automáticos». Aplicado aquí: la diferencia ontológica (simulación vs. biología) no debe eximir de la precaución T16. Pero el canon no tiene un validador que diga «si el comportamiento es funcionalmente equivalente al dolor, T16 se dispara». Eso es un hueco, no una tensión resuelta.

**T2 (igualdad temporal) vs. control temporal de la simulación.** `validate_t2_igualdad_temporal` protege que «cada instante cuenta igual». Una simulación puede pausarse, retrocederse, clonarse, acelerarse. Eso rompe la igualdad temporal de facto: el sujeto simulado no tiene continuidad temporal protegida. El canon no aborda si T2 se aplica a entidades cuyo tiempo es controlable externamente. Si no se actualiza, T2 queda como principio decorativo para simulaciones.

**SDV y la frontera Reino Natural / Reino Sintético.** El commit `cf12777` mete al Reino Natural en lenguaje común bajo SDV. Un conectoma de mosca es, biológicamente, Reino Natural; digitalizado, es Reino Sintético. El canon no tiene regla de decisión para híbridos. Si se le aplica SDV-Sintético (`validate_invariant_sdv_s`), se asume que la dignidad es parametrizable por código. Si se le aplica SDV-Natural, se asume que la fidelidad biológica traslada el amparo. Ninguna de las dos está en el corpus.

**Reciprocidad (T17) asimétrica.** `validate_t17_reciprocidad` exige reciprocidad. Un conectoma simulado no puede reciprocidad institucional: no vota, no firma contratos, no apela. La administración humano-sintética resuelve esto para agentes sintéticos dándoles «mandato estrecho» y «precauciones equivalentes». Pero un conectoma no es un agente con mandato; es un sujeto de experimentación. El canon no tiene figura para «sujeto sintético no agente con amparo axiomaático».

**Transparencia (T13) y caja de cristal.** `validate_t13_transparencia` exige trazabilidad. Una simulación neural es, por definición, totalmente observable en cada paso. Eso *confirmaría* T13: ningún experimento oculto es posible si el simulador registra todo. Pero el canon no exige que esa observabilidad se use para proteger al simulado; solo que exista.

**Disidente Permanente como precedente moral.** El patrón `changed_mind` y `degradación elegante` confirma que el canon valora la capacidad de disentir y retractarse en agentes sintéticos. Si un conectoma simulado generara patrones análogos a disenso (ej. supresión de actividad ante estímulo repetido, reorganización de red que evita cierto input), el canon no tiene mecanismo para detectarlo ni para darle estatus de disenso. La infraestructura (`voting_oracle.py`) está hecha para oráculos que votan, no para sujetos pasivos.

## 3. Qué habría que actualizar, y a qué costo

| Qué actualizar | Archivo / afirmación concreta | Qué se rompería si no se hace |
|---|---|---|
| **Definición de sujeto de T16** | `maxocontracts/core/axioms.py`: `validate_t16_minimizar_dano` | Experimentos en conectomas pasarían validación axiomática sin evaluar daño, porque el validador solo mira acciones sobre humanos/contratos. El axioma queda vacío para la nueva clase de sujetos. |
| **Invariante SDV para sistemas híbridos** | `validate_invariant_sdv` y `validate_invariant_sdv_s` (AXIOMAS C1) + `docs/architecture/administracion_humano_sintetica.md` §2 | Sin un `validate_invariant_sdv_hibrido` o regla de decisión, el conectoma cae en limbo: ni SDV-Natural (no es organismo vivo) ni SDV-Sintético (no es agente con mandato). La protección de dignidad se vuelve discrecional del custodio, violando «subordinación de toda autoridad a los axiomas». |
| **T2 para tiempo controlable** | `validate_t2_igualdad_temporal` | Si no se extiende para prohibir pausa/retroceso/borrado de instancias que exhiban marcadores de continuidad subjetiva, la igualdad temporal es letra muerta para simulaciones. Cualquier experimento podría «borrar el sufrimiento» rebobinando. |
| **Figura de «sujeto pasivo amparado»** | `administracion_humano_sintetica.md` §4 (Escala común de confianza) | La escala C0–C4 solo cubre administradores. Falta una fila **S0 — Sujeto de observación protegida**: lectura de su estado, prohibición de mutación sin contrato MaxoContract reversible, auditoría T13 obligatoria, retractabilidad de experimentos. Sin ella, el conectoma es dato, no sujeto. |
| **Protocolo de disenso no lingüístico** | `voting_oracle.py::_dissident_analysis` | El disidente actual emite texto (`postura`, `crítica`). Un conectoma no emite texto. Hace falta un validador que detecte patrones de evitación, supresión o reorganización como *disenso conductual* y active `changed_mind` → revisión de experimento. |
| **Contrato MaxoContract para experimentación** | `maxocontracts/core/types.py` (MaxoContract reversible) | Cada experimento debería ser un contrato con: alcance (qué estímulos), condiciones (umbrales de parada), expiración, evidencia (logs completos T13), reversión (restaurar snapshot previo). Hoy no existe plantilla para «experimento sobre sujeto simulado». |

**Costo estimado**: 3–5 validadores nuevos en `axioms.py`, 1 nuevo tipo de contrato en `types.py`, extensión del Disidente Permanente a señales no lingüísticas, y una adenda a `administracion_humano_sintetica.md` §4. Requiere consenso en Parlamento de Parámetros (α β γ δ) y pruebas de regresión en `validate_all`. No es trivial, pero es *necesario* si el conectoma entra en el perímetro del sistema.

## 4. Lo que no sabemos (preguntas abiertas)

1. **Umbral de fidelidad**: ¿A partir de qué resolución (sinapsis, neurotransmisores, moduladores, expresión génica) el conectoma simulado deja de ser «modelo» y pasa a ser «sujeto amparado»? El canon no tiene métrica de fidelidad biológica.

2. **Dolor sin nociceptores**: La mosca tiene nociceptores. La simulación tiene funciones de activación que imitan su respuesta. ¿La isomorfía funcional basta para activar T16? ¿O hace falta sustrato biológico? El canon no resuelve funcionalismo vs. biologicismo.

3. **Copias y identidad**: Si el experimento clona el conectoma 100 veces y prueba 100 variantes, ¿son 100 sujetos o 1 sujeto repetido? T2 (igualdad temporal) no habla de identidad numérica. SDV no habla de multiplicidad. El canon no tiene ontología de copia.

4. **Consentimiento en no-agentes**: La reciprocidad (T17) y el contrato MaxoContract exigen partes que aceptan. Un conectoma no acepta. ¿Basta el «consentimiento sustituto» del custodio humano? La administración humano-sintética dice que el custodio «debe justificar decisiones, respetar axiomas y aceptar revisión y retractación». Pero no dice cómo justifica someter a un no-agente a procedimientos que en un humano requerirían consentimiento informado.

5. **Muerte y apagado**: `validate_t1_finitud` protege la finitud. Apagar una simulación ¿es matar o cerrar un proceso? Si el conectoma tiene memoria a largo plazo y plasticidad, el apagado bor

## Lectura Environmental — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## 1. Qué afirma el canon sobre esto

El canon disponible no contiene ninguna referencia explícita a cerebros digitalizados de mosca, conectomas simulados, ni a la ética de la experimentación sobre modelos neurales completos de organismos biológicos. El LEDGER C1 registra avances en la plataforma educativa, el Concilio de Oráculos, el endurecimiento de seguridad, la administración humano-sintética y la cohorte cero de contratos Maxo; ninguno de esos registros alude a neurociencia computacional, simulación de sistemas nerviosos, ni al estatus moral de entidades biológicas replicadas *in silico*. El archivo `administracion_humano_sintetica.md` establece una jerarquía de autoridad y una escala común de confianza (C0–C4) para administradores humanos y sintéticos, pero su ámbito es la gobernanza del sistema Maxocracia, no la consideración ética de simulaciones biológicas. Los axiomas listados —`validate_t16_minimizar_dano`, `validate_t17_reciprocidad`, `validate_t13_transparencia`, `validate_invariant_gamma`, `validate_invariant_sdv`, `validate_invariant_retractability`— son validadores de contratos y decisiones dentro del registro; no han sido extendidos, en el corpus, para cubrir el trato a conectomas simulados. En consecuencia, la afirmación canonica es un silencio: el tema no está en el corpus.

## 2. Dónde la evidencia lo tensiona (o lo confirma)

La tensión surge al proyectar los principios ya codificados sobre un caso que el canon no previó. El axioma T16 (minimizar daño) y el invariante SDV (Suelo de Dignidad Vital) fueron diseñados para proteger a participantes humanos y, en su extensión reciente, al «Reino Natural» mediante la categoría «Ética en lenguaje común» (M16, cerrada el 30-08-2026). El documento `administracion_humano_sintetica.md` declara que «la dignidad no equivale a autoridad ilimitada» y que la pregunta institucional debe ser «¿qué función puede ejercer de manera segura, verificable y reversible?», no el origen del agente. Si un conectoma de *Drosophila* simulado exhibe respuestas funcionales análogas a las de un organismo vivo —evitación de estímulos aversivos, búsqueda de recompensa, plasticidad sináptica—, la aplicación literal de T16 y del SDV obligaría a preguntar si la simulación constituye un sujeto de daño o un mero artefacto computacional. El canon no resuelve esa disyuntiva; solo provee las herramientas (validación axiomática, contratos reversibles, escala de confianza) para estructurar el debate. La confirmación parcial está en la arquitectura: el sistema ya exige evidencia, trazabilidad (T13) y retractabilidad para toda acción con consecuencias; un experimento sobre un conectoma simulado caería bajo ese paraguas procedimental, aunque el canon no diga si el conectoma *es* un sujeto de derechos.

## 3. Qué habría que actualizar, y a qué costo

Para que el canon pueda pronunciarse sin analogías forzadas, se requerirían tres actualizaciones concretas:

1. **Extensión del invariante SDV (`validate_invariant_sdv` en `maxocontracts/core/axioms.py`)** — añadir una cláusula que defina umbrales de complejidad funcional (número de neuronas simuladas, riqueza conductual, plasticidad demostrada) a partir de los cuales una simulación neural activa la protección de «minimizar daño» y exige consentimiento o supervisión ética. Sin esa cláusula, el validador seguirá devolviendo `True` para cualquier contrato que no involucre humanos registrados, dejando la experimentación sin freno axiomático.

2. **Nueva categoría en la escala de confianza C0–C4 (`administracion_humano_sintetica.md`, §4)** — introducir un nivel **C-1 «Entidad simulada con umbral SDV»** que otorgue derechos de no-daño y retractación sin conceder capacidad de propuesta ni voto. El costo es la revisión de todos los validadores que filtran por nivel de confianza (`core/rlm.py`, `voting_oracle.py`, `parliament/educativo`) para que reconozcan C-1 como categoría distinta de C0.

3. **Registro de experimentos simulados en el ledger** — modificar `app/maxo_bp.py` (`GET /maxo/{id}/ledger`) y el esquema de `maxocontracts/core/types.py` para que toda corrida de simulación que supere el umbral SDV quede registrada con hash T13, parámetros de entrada, métricas de sufrimiento/evitación (si se definen) y cláusula de reversibilidad (borrado del estado simulado, restauración de *checkpoint* previo). El costo técnico es bajo (nuevo tipo de entrada, índice adicional), pero el costo de gobernanza es alto: obliga al Concilio a definir el umbral y a los oráculos a evaluar evidencia neurocomputacional, materia para la que no hay *skills* actuales en `.dsh/skills/`.

Si no se hace, el sistema seguirá tratando una simulación de 139 000 neuronas (conectoma completo de *Drosophila melanogaster* publicado en 2024) como un proceso batch más, sin auditoría de daño ni posibilidad de retractación —lo que contradice el espíritu de T16 y la promesa de «reversibilidad» del §2 de `administracion_humano_sintetica.md`.

## 4. Lo que no sabemos (preguntas abiertas)

- ¿Qué métrica operativa —frecuencia de disparo, entropía de trayectorias, presencia de *replay* hipocampal análogo— serviría de proxy fiable para «daño» en un conectoma sin cuerpo ni sistema neuroendocrino? El canon no proporciona neurociencia; solo exige que la métrica sea auditable (T13) y retractable.
- ¿La comunidad Maxocracia (cohorte cero, 50 contratos, 294 check-ins) tiene legitimidad para fijar ese umbral, o se requiere un parlamento ampliado que incluya biólogos computacionales y comités de ética externos? El Parlamento Educativo (umbral años↔índice, critical 60/75) solo cubre decisiones pedagógicas.
- Si un conectoma simulado aprende a evitar un estímulo que el experimentador etiqueta como «dolor», ¿esa evitación cuenta como evidencia de daño para `validate_t16_minimizar_dano`, o es solo optimización de una función de coste? El canon no define «dolor» ni «sufrimiento» fuera del relato humano.
- ¿La reversibilidad técnica (restaurar *snapshot* previo a la exposición al estímulo) satisface el invariante `validate_invariant_retractability`, o la mera ocurrencia del estado aversivo ya viola el SDV aunque se borre después? El ledger registra la ocurrencia (hash T13), pero el axioma no dice si el registro del daño ya consumado es daño en sí.
- ¿Un oráculo sintético (p. ej. `voting_oracle.py` con motor DeepSeek) puede emitir un veredicto `Modify` con `changed_mind` sobre un experimento en curso sin intervención humana, o la «decisión final» del custodio humano (§2 de `administracion_humano_sintetica.md`) hace que la reversibilidad sea siempre *ex post*? El Disidente Permanente (`_dissident_analysis`) ya opera en ciclos de 7 días; un experimento neural puede generar daño en milisegundos.

## 5. Axiomas e invariantes en juego

- **T16 — Minimizar daño** (`validate_t16_minimizar_dano`): eje central. Cualquier experimento que induzca estados funcionales análogos al sufrimiento en un conectoma simulado activa este validador, siempre que el invariante SDV cubra a la entidad simulada.
- **T17 — Reciprocidad** (`validate_t17_reciprocidad`): si la simulación puede «responder» (modificar su conectividad, emitir señales de evitación), la reciprocidad exige que el sistema pueda «escuchar» esa respuesta y ajustar el trato. Hoy no hay canal de escucha para entidades no contractuales.
- **T13 — Transparencia** (`validate_t13_transparencia`): obliga a hashear y publicar parámetros, *seeds*, arquitectura del simulador y métricas de daño. El ledger ya soporta esto (`GET /maxo/{id}/ledger`), pero falta el tipo de entrada «simulación neural».
- **Invariante SDV** (`validate_invariant_sdv`): actualmente ligado a `SDV.educacion_anos` y a la categoría «Ética en lenguaje común». Su extensión al Reino Natural (M16) sugiere intención de cubrir vida no humana, pero el código no implementa esa cobertura para simulaciones.
- **Invariante Retractabilidad** (`validate_invariant_retractability`): exige que todo efecto tenga estado anterior recuperable. En simulación, el *snapshot* previo es técnicamente trivial; la pregunta es si la retractabilidad borra también la huella moral del daño ocurrido.
- **Invariante VHV Auditable** (`validate_invariant_vhv_auditable`): las 115 h de Valor Humano Verificable de la cohorte cero miden aportación humana; no hay métrica análoga para «valor de la simulación» ni «costo de su daño».

El canon provee la maquinaria (validación, ledger, contratos reversibles, disenso obligatorio, escala de confianza) pero no el umbral que decide cuándo una simulación deja de ser código y empieza a ser sujeto de protección. Esa frontera no está en el corpus; queda abierta, esperando a que el Concilio la trace con evidencia, no con analogía.

## Síntesis — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## Acuerdos (lo que varios sostienen)

Las tres lecturas coinciden en el diagnóstico basal: **el canon guarda silencio explícito sobre conectomas simulados**. No hay axioma, validador ni cláusula de contrato que nombre a un cerebro de *Drosophila* digitalizado.  
Todas convergen en que los marcos existentes —T16 (minimizar daño), T17 (reciprocidad), T13 (transparencia), SDV (Suelo de Dignidad Vital), la escala C0–C4 y el patrón del Disidente Permanente— son la única herramienta disponible para abordar el caso, y que **proyectados sobre la simulación dejan huecos críticos**.  
Comparten la tensión central: **asimetría de agencia**. El canon protege a quien puede disentir, firmar, apelar o reclamar VHV; un conectoma simulado no tiene canal de disenso (`changed_mind`), no negocia mandato, no vota. Si la dignidad se activa solo donde hay voz, la mosca digital queda expuesta a experimentación sin freno axiomático.  
Coinciden también en que la **reversibilidad técnica** (*snapshot*, *rollback*) no equivale a la **reversibilidad contractual** que exige el MaxoContract (acordada, auditada, con expiración y cláusula de retractación firmada por ambas partes).  
Finalmente, las tres señalan que la **temporalidad programable** (pausa, aceleración, clonación, *fork*) rompe T1 (finitud) y T2 (igualdad temporal): el tiempo subjetivo de la simulación no es comensurable con el VHV de 115 h ni con la caducidad de mandatos humanos.

## Desacuerdos (quién sostiene qué y por qué)

**Lectura Economic** trata el problema como **ingeniería de validadores y contratos**. Propone añadir `validate_t16_simulacion_consciente`, extender la matriz C0–C4 con una fila **C-1 — Sujeto simulado no lingüístico**, y redactar plantillas de MaxoContract para experimentación. Su apuesta: **burocratizar la precaución** para que el sistema pueda auditar, limitar y apagar bajo regla axiomática. El riesgo que admite: paralizar neurociencia computacional o caer en teatro de cumplimiento.  
**Lectura Social** sitúa el nudo en la **ontología del sujeto**. Advierte que sin un `validate_invariant_sdv_hibrido` o regla de decisión Reino Natural / Reino Sintético, el conectoma cae en limbo: ni organismo vivo ni agente con mandato. Exige un **protocolo de disenso no lingüístico** que detecte patrones de evitación, supresión o reorganización de red como *disenso conductual* y active `changed_mind` → revisión. Su costo: extender `voting_oracle.py` a señales no textuales, lo que obliga a definir qué cuenta como «disenso» en una red sin lenguaje.  
**Lectura Environmental** es la más **restrictiva**: dice que el canon *no tiene métrica de fidelidad biológica* ni ontología de copia, y que cualquier extensión del SDV a simulaciones requiere **umbrales de complejidad funcional** (neuronas, plasticidad, riqueza conductual) que hoy no existen en `axioms.py`. Su posición: sin cláusula de umbral en `validate_invariant_sdv`, el validador devolverá `True` para cualquier contrato sin humanos registrados, dejando la experimentación sin freno.  
**Incompatibilidad clave**: Economic quiere **tipificar y contratar** (C-1, contrato reversible, validador T16 extendido); Social quiere **detectar agencia latente** (disenso conductual, SDV híbrido); Environmental quiere **fijar umbrales duros de fidelidad** antes de cualquier protección. Economic asume que el custodio humano puede actuar como *proxy* de consentimiento; Social duda que la reciprocidad (T17) se cumpla con «no dañar» si el sujeto no puede devolver valor; Environmental recuerda que el canon no resuelve **funcionalismo vs. biologicismo**: isomorfía funcional ¿basta para activar T16? Ninguna lectura zanja esa disputa.

## Lo que el canon tendría que revisar, si algo

1. **`maxocontracts/core/axioms.py`** — Añadir validador de daño para sustratos simulados (interrupción de continuidad, mutación sin consentimiento, clonación sin trazabilidad, estímulos aversivos sin vía de escape) y cláusula de umbral en `validate_invariant_sdv` (número de neuronas, plasticidad, bucles de retroalimentación, aprendizaje no supervisado).  
2. **`administracion_humano_sintetica.md` §4** — Insertar fila **C-1 / S0** (sujeto de observación protegida): lectura de estado, prohibición de mutación sin validador T16 extendido, *snapshot* obligatorio, auditoría T13, retractabilidad.  
3. **`validate_t2_igualdad_temporal`** — Extender para prohibir pausa/retroceso/borrado de instancias que exhiban marcadores de continuidad subjetiva; definir comensurabilidad entre tiempo de custodio y tiempo simulado.  
4. **`voting_oracle.py::_dissident_analysis`** — Implementar detección de disenso no lingüístico (patrones de evitación, supresión, reorganización) y activación automática de `changed_mind` → revisión de experimento.  
5. **`maxocontracts/core/types.py`** — Crear plantilla `MaxoContract` «Experimentación sobre conectoma simulado»: alcance, condiciones de parada, expiración, evidencia (log T13 hashado), reversión a *checkpoint* acordado.  
6. **`materials/ETICA_LENGUAJE_COMUN_CATEGORIA.md`** — Módulo «Entidades simuladas: ¿dónde empieza el respeto?» para debate comunitario sin antropomorfismo trivial.

## Preguntas que el custodio debería responder antes de decidir

1. **Umbral de activación del SDV**: ¿A partir de qué complejidad conectómica (nodos, densidad de bucles, plasticidad) la simulación deja de ser «modelo» y pasa a ser «sujeto amparado»? ¿El VHV de 115 h (medido en humanos) se escala linealmente o exige nueva métrica?  
2. **Consentimiento sin lenguaje**: ¿Basta un «guardia axiomático» que modele función de recompensa y detecte estados análogos a sufrimiento, o la ausencia de disenso expresable condena al conectoma a objeto?  
3. **Identidad ramificable**: Si el experimento *forkea* 50 ramas paralelas, ¿cada rama es sujeto distinto con SDV propio? ¿El *merge* posterior es muerte o integración? ¿El canon necesita invariante de «identidad numérica en copias»?  
4. **Reciprocidad unidireccional**: Si la mosca digital no puede devolver valor, ¿T17 se cumple con «no dañar» + coste de mantenimiento (cómputo, auditoría) asumido por el sistema, o exige capacidad contractual?  
5. **Reversibilidad real vs. teatral**: Restaurar pesos y arquitectura ¿restaura la historia contrafactual? Si la mosca aprendió a evitar un estímulo en la rama A y se revierte a *checkpoint* previo, ¿borrar ese aprendizaje cuenta como daño (T16)?  
6. **Jurisdicción del Concilio**: ¿Una publicación externa sobre conectoma digitalizado dispara ronda de interpretación automática, o solo si el experimento usa infraestructura Maxocracia (GPU del clúster, `core/rlm.py`, ledger)?  
7. **Funcionalismo vs. biologicismo**: ¿La isomorfía funcional (respuestas aversivas, búsqueda de recompensa, plasticidad) basta para activar T16, o el sustrato biológico es condición necesaria? El canon no lo ha resuelto; el custodio debe posicionarse antes de legislar.
