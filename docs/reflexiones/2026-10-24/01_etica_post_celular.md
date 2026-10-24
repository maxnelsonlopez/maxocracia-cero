# Reflexión del Concilio — La ética post-celular necesita un nivel anterior a la célula: las mitocondrias como procesadoras de información con ADN propio

- Fecha: 2026-10-24 00:51
- ronda: `reflexion-20261024-004602-1fbc73`
- firma T13 por sección (engine/model real que la escribió)
- naturaleza: documento de reflexión; no ratifica, no cambia el canon

## Lectura Economic — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## 1. Qué afirma el canon sobre esto

El canon disponible —concretamente el **Capítulo 1 de la Edición 3.1 (26-01-2026)**, archivo `docs/book/edicion_3_dinamica/capitulo_01_etica_260126.md`— establece una **jerarquía de cinco niveles de emergencia ética** que comienza en el **Nivel Celular (Proto-ética funcional)**. Allí se dice textualmente:

> «Las células cooperan, se sacrifican (apoptosis) y regulan su proliferación. No poseen ética plena, pero participan en un orden que distingue entre preservar o dañar la coherencia del organismo. *El cáncer no es "malvado"; es autonomía mal situada.*»

No hay en el corpus ninguna mención a **mitocondrias**, **ADN mitocondrial**, **procesamiento de información subcelular** ni **nivel pre-celular**. La metáfora biológica del canon se detiene en la célula como unidad base de la «proto-ética funcional». Los niveles superiores (Orgánico, Sistémico, Organismo, Comunitario) se construyen *sobre* ese suelo celular.

El resto del contexto (LEDGER C1, AXIOMAS C1, commits recientes, pendientes) no introduce material biológico adicional: trata de arquitectura de software, gobernanza del Concilio, plataforma educativa, seguridad, i18n y cierre de bucles de decisión. **La propuesta de un nivel mitocondrial no está en el corpus.**

## 2. Dónde la evidencia lo tensiona (o lo confirma)

**Tensión interna del canon:**  
El propio Capítulo 1 admite que la analogía biológica tiene límites: *«Importante: las personas no son "células sociales". Cada persona ya es un nivel ético completo»*. Esa advertencia sugiere que el mapeo célula→individuo es **heurístico, no ontológico**. Si la analogía se usa solo como escalera y no como reducción, nada impide *añadir peldaños por debajo* —siempre que se declare su estatus heurístico.

**Confirmación parcial desde la biología real (fuera del canon, por tanto no citable como evidencia interna):**  
La biología contemporánea describe a las mitocondrias como:
- Poseedoras de ADN propio (mtDNA), heredado materno en la mayoría de vertebrados.
- Productoras de ATP y reguladoras de señalización redox, calcio, apoptosis y respuesta inmune innata.
- Capaces de comunicación intermitocondrial y mitocélula (retrograde signaling).

Si el canon toma en serio la **lección biológica** («la naturaleza ha resuelto el problema de la complejidad»), la omisión de un nivel que **procesa información, decide vida/muerte (apoptosis) y tiene genoma propio** es una **brecha explicativa**: el «sacrificio celular» (apoptosis) se dispara *desde* la mitocondria, no desde el núcleo. El canon atribuye la proto-ética a la célula completa, pero el *gatillo* está un nivel abajo.

**Ningún axioma ni validador del catálogo C1** (T1, T2, T13, T16, T17, invariantes γ, SDV, SDV-S, retractabilidad, VHV, exchange) referencia estructura biológica subcelular. Los axiomas son **formales y normativos**, no ontológicos. Por tanto, **no hay contradicción formal** —solo una zona no cubierta.

## 3. Qué habría que actualizar, y a qué costo

### Archivo y afirmación concreta
**Archivo:** `docs/book/edicion_3_dinamica/capitulo_01_etica_260126.md`  
**Sección:** «1.2 La Lección Biológica: Coherencia y Sacrificio» → subsección «Niveles de Emergencia Ética»  
**Afirmación actual:** «1. Nivel Celular (Proto-ética funcional): Las células cooperan, se sacrifican (apoptosis) y regulan su proliferación…»

### Cambio propuesto (mínimo, heurístico)
Insertar un **Nivel 0: Mitocondrial (Proto-ética informacional)** *antes* del Nivel 1, con redacción análoga:

> **Nivel Mitocondrial (Proto-ética informacional):** Las mitocondrias procesan señales energéticas, redox y de calcio, integran información genómica propia (mtDNA) y nuclear, y disparan o inhiben la apoptosis. No poseen ética, pero implementan la **lógica de decisión** que permite a la célula «elegir» entre proliferar, repararse o sacrificarse. *El fallo mitocondrial no es "malvado"; es procesamiento de información mal situado.*

Y renumerar los niveles subsiguientes (Celular → 1, Orgánico → 2, etc.).

### Costos
| Dimensión | Costo estimado |
|-----------|----------------|
| **Coherencia editorial** | Revisar referencias cruzadas en Cap. 13 (Comités de Dilemas Existenciales) y Cap. 12.3.1 (puente siamés) que aludan a «nivel celular» —buscar `grep -n "nivel celular" docs/book/`—. |
| **Axiomas/validadores** | **Ninguno**. Los validadores C1 no dependen de la ontología biológica. |
| **Código / tests** | **Cero**. La plataforma educativa (M1-M16 cerrada, `plataforma_educativa.md`) usa la ética como *contenido*, no como *tipo de dato*. |
| **Traducciones (i18n fase 2)** | Añadir la nueva sección a `materials/etica_postcelular.<idioma>.md` cuando la comunidad la traduzca (pendiente prioritario #1). |
| **Riesgo de sobrecarga metafórica** | Alto si se presenta como *descubrimiento ontológico*. Bajo si se etiqueta explícitamente como «nivel heurístico 0 —análogo, no fundante». |

**Si no se hace:** el canon sigue internamente coherente, pero la analogía biológica queda **incompleta en su propio término**: cita la apoptosis como acto proto-ético celular sin nombrar al ejecutor material. Eso debilita la credibilidad de la «lección biológica» ante lectores con formación en biología molecular.

## 4. Lo que no sabemos (preguntas abiertas)

1. **¿El nivel mitocondrial mejora la capacidad explicativa de la ética post-celular para *casos límite* (ej. enfermedades mitocondriales, envejecimiento, decisiones de soporte vital pediátrico) o solo añade decoración científica?**  
   No hay en el corpus análisis de casos límite que invoquen biología subcelular.

2. **¿La «proto-ética informacional» mitocondrial tiene homólogo en la arquitectura Maxocracia?**  
   El LEDGER muestra `voting_oracle.py::_dissident_analysis` (postura→crítica→veredicto, `changed_mind`, degradación elegante) y `Parlamento de Parámetros` (α β γ δ vinculantes). ¿Hay un «disparador de apoptosis» sistémico análogo al `cytochrome c` liberado? No está documentado.

3. **¿La herencia materna del mtDNA sugiere un modelo de *transmisión de piso ético* asimétrico?**  
   El canon define SDV (Suelo de Dignidad Vital) como universal e inalienable (`validate_invariant_sdv`). Si el nivel 0 es «informacional», ¿quién audita la fidelidad de la copia? No hay `validate_invariant_mtdna_fidelity`.

4. **¿La comunidad educativa (M16: «Ética en lenguaje común») tiene capacidad para traducir este nivel sin reducirlo a «las mitocondrias deciden por nosotros»?**  
   El pendiente #1 exige «re-explicar, no traducir literal» el tema 12. No hay evidencia de prueba de concepto.

5. **¿El Concilio que lee el mundo (pendiente #2) debe tratar esta propuesta como «investigar», «cambiar el Concilio», «cambiar instrucciones» o «nada»?**  
   El portero (pendiente #2d) aún no clasifica propuestas de *contenido teórico*; solo clasifica propuestas de *gobernanza/código*.

## 5. Axiomas e invariantes en juego

| Axioma / Invariante | Relación con la propuesta | Estado |
|---------------------|---------------------------|--------|
| **T13 Transparencia** (`validate_t13_transparencia`) | Exige que toda adición al canon declare su estatus (heurístico vs. fundante). La etiqueta «nivel heurístico 0» cumple. | ✅ Compatible si se etiqueta. |
| **T15 Disenso como calidad** (`validate_t15` implícito en `voting_oracle.py::_dissident_analysis`) | La propuesta *es* disenso respecto a la ontología actual del Cap. 1. El proceso `changed_mind` permite integrarla sin ruptura. | ✅ Diseñado para esto. |
| **T16 Minimizar daño** (`validate_t16_minimizar_dano`) | Añadir un nivel no rompe código ni tests, pero puede confundir a usuarios si se presenta como «verdad biológica». | ⚠️ Requiere redacción cuidadosa. |
| **T17 Reciprocidad** (`validate_t17_reciprocidad`) | El nivel 0 no crea obligaciones recíprocas entre agentes; es descriptivo. | ✅ Neutro. |
| **Invariante SDV** (`validate_invariant_sdv`) | El SDV sigue siendo «piso inalienable por persona». El nivel 0 no toca el SDV. | ✅ Intacto. |
| **Invariante SDV-S** (`validate_invariant_sdv_s`) | Umbral educativo (INV2-EDU: `<12 años dispara INV2`). El nuevo nivel 0 sería *contenido avanzado*, no requisito de suelo. | ✅ Intacto. |
| **Invariante Retractabilidad** (`validate_invariant_retractability`) | Si el nivel 0 resulta engañoso, el canon puede retractarlo (historial git + `scratch/concilio/aprendizaje.jsonl`). | ✅ Soportado. |
| **Invariante VHV Auditable** (`validate_invariant_vhv_auditable`) | No hay horas de vida humana (VHV) asociadas a mitocondrias. | ✅ No aplica. |
| **Invariante γ** (`validate_invariant_gamma`) | γ = 1.1223 (Cohorte Cero). El nivel 0 no altera el parámetro de intercambio. | ✅ Intacto. |

---

**Lo que queda abierto:**  
La propuesta cabe en el canon *si* se trata como **heurística explícita** (nivel 0, etiquetado, sin carga normativa). El Concilio tiene las herramientas para absorberla (`interpretar`, portero, F3). Lo que *no* tiene aún es **demanda interna** —ningún oráculo, ni disidente, ni cohorte, ni comité de dilemas— que haya pedido «bajar un peldaño». Hasta que esa demanda aparezca registrada en `aprendizaje.jsonl` o en una propuesta F3, el nivel mitocondrial sigue siendo **una hipótesis externa bien fundada, pero huérfana de tracción interna**.

## Lectura Social — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## 1. Qué afirma el canon sobre esto

El canon disponible —concretamente el **Capítulo 1, Edición 3.1 (26-01-2026)**, archivo `docs/book/edicion_3_dinamica/capitulo_01_etica_260126.md`— establece una **jerarquía de cinco niveles de emergencia ética** cuyo piso es el **Nivel Celular (Proto-ética funcional)**. Allí se describe a la célula como unidad que «coopera, se sacrifica (apoptosis) y regula su proliferación» sin poseer «ética plena», pero participando en un orden que distingue entre preservar o dañar la coherencia del organismo. El texto añade explícitamente: *«El cáncer no es "malvado"; es autonomía mal situada»*.

Dos precisiones relevantes del mismo capítulo:
- **Microbiota**: se trata como «órgano distribuido» con «proto-ética cooperativa» que «regula su crecimiento, coopera en red y responde a señales del huésped». La disbiosis ilustra cómo «la ética depende del contexto y del equilibrio dinámico».
- **Advertencia ontológica**: *«Importante: las personas no son "células sociales". Cada persona ya es un nivel ético completo —un organismo con consciencia, dignidad y agencia propia»*. La ética comunitaria se construye *sobre* esa dignidad, no reduciendo al individuo a componente descartable.

**Lo que no está en el corpus**: ninguna mención a **mitocondrias**, a su **ADN propio**, a su rol como **procesadoras de información** (señalización redox, regulación de apoptosis, comunicación núcleo-mitocondria), ni a un nivel **pre-celular** o **sub-celular** de emergencia ética. El texto se corta en «Este modelo es» (sección 1.3), dejando incompleta la exposición sobre microbiota y sin abordar orgánulos.

Los **axiomas C1** listados (`validate_t1_finitud`, `validate_t2_igualdad_temporal`, `validate_t16_minimizar_dano`, `validate_t17_reciprocidad`, `validate_t13_transparencia`, invariantes SDV/SDV-S/retractabilidad/VHV) operan sobre el **Suelo de Dignidad Vital (SDV)** definido a nivel de persona/organismo, no a nivel organelar.

---

## 2. Dónde la evidencia lo tensiona (o lo confirma)

**Tensión teórica**: la propuesta del tema —«las mitocondrias como procesadoras de información con ADN propio»— introduce un **nivel 0** por debajo del «Nivel Celular» canonizado. Tres hechos biológicos (no en el corpus, pero de conocimiento público y relevantes para la coherencia del marco) crean presión:

1. **Origen endosimbiótico**: las mitocondrias fueron bacterias libres que negociaron su integración; conservan genoma circular, ribosomas propios y maquinaria de traducción.
2. **Procesamiento de información genuino**: no solo generan ATP; modulan calcio, ROS, metabolitos y vías de señalización (ej. mTOR, AMPK, HIF-1α) que deciden proliferación, apoptosis o diferenciación. El **retrograde signaling** mitocondria→núcleo es una vía de toma de decisiones distribuida.
3. **Herencia no mendeliana y heteroplasmia**: la dinámica de poblaciones mitocondriales dentro de una célula (selección, deriva, cuellos de botella) se parece más a una **ecología de agentes** que a una ejecución determinista.

**Confirmación parcial en el canon**: la lógica del capítulo **ya admite** que la ética emerge de **negociación entre partes con autonomía limitada** (microbiota, apoptosis, sistema inmune). Si la microbiota —extracelular— merece «proto-ética cooperativa», la mitocondria —intracelular, con ADN propio, negociando con el núcleo— tiene *a fortiori* mejor reclamo a ser considerada unidad de proto-ética. La **apoptosis** misma, citada como ejemplo de «sacrificio celular», es **ejecutada por mitocondrias** (liberación de citocromo c, formación del apoptosoma). El canon atribuye el gesto a la célula; la biología lo sitúa en la mitocondria.

**Evidencia de implementación (ledger)**: la rama educativa M16 «Ética en lenguaje común» está **viva en la plataforma** (commit `cf12777`, 17-09) y el **SDV-E (Suelo de Dignidad Vital del Reino Natural)** entró en «lenguaje de calle» (`docs/guides/ETICA_LENGUAJE_COMUN_CATEGORIA.md` §5). Si el piso teórico baja a mitocondrias, **todo el material didáctico M16 y la validación `INV2-EDU` (`sdv_validator.py`, `<12 dispara INV2`)** deberían revisarse para no enseñar un piso obsoleto.

---

## 3. Qué habría que actualizar, y a qué costo

| Artefacto | Qué cambiar | Qué se rompe si no se hace |
|-----------|-------------|----------------------------|
| `docs/book/edicion_3_dinamica/capitulo_01_etica_260126.md` | Insertar **Nivel 0: Mitocondrial (Proto-ética informacional)** antes del Nivel 1; reescribir la apoptosis como *decisión mitocondrial negociada*; extender la analogía microbiota→mitocondria. | El marco fundacional queda **desfasado frente a la biología actual**; la «lección biológica» (1.2) pierde fuerza ejemplar. |
| `maxocontracts/core/types.py` → `SDV.educacion_anos` y `sdv_validator.py` | Revisar si el **SDV** (y su umbral `<12 años` para INV2) debe contemplar **salud mitocondrial** como condición de base. | `validate_invariant_sdv` y `validate_invariant_sdv_s` validarían un piso **biológicamente incompleto**; cohortes futuras heredarían definición estrecha. |
| Plataforma educativa (M16, `planner.py`, 105 preguntas) | Añadir nodo temático «Mitocondrias: la primera negociación» en itinerario de Ética; actualizar vacuación (mastered = test + mentoría). | Los 35 temas / 105 preguntas enseñan una **jerarquía de 5 niveles** cuando la ciencia sugiere 6; credibilidad del MVP (:5050) en riesgo. |
| `core/rlm.py` (árnes RLM, 307 KB libro) | Re-entrenar/ajustar embeddings del Capítulo 1 para que el **oráculo guía** y el **disidente permanente** (`voting_oracle.py::_dissident_analysis`) razonen con el nivel 0. | El **Concilio que lee el mundo** (`04c6f5e`, `4e90e2a`) generará interpretaciones basadas en canon incompleto; rondas de interpretación (`concilio.py interpretar`) propagarán el hueco. |
| `docs/architecture/concilio_que_lee_el_mundo.md` (portero F3, §6) | Actualizar criterios de clasificación de propuestas: «cambiar el Concilio» vs «cambiar instrucciones» si una propuesta toca el piso ontológico. | El **portero** y la **mano (F3)** no tendrían rúbrica para evaluar enmiendas al nivel 0; decisiones técnicas (rama → tests → diff → decisión) carecerían de ancla teórica. |

**Costo estimado**: 1 edición mayor del libro (capítulo 1 + cascada en cap. 13 §13.13 Comités de Dilemas), 1 migración de esquema SDV, ~20 ítems de plataforma educativa, re-indexación RLM, y una **ronda de interpretación del Concilio** dedicada (ya existe el comando `concilio.py interpretar`). No es refactor trivial: toca **identidad del proyecto** (Maxocracia = ética post-celular).

---

## 4. Lo que no sabemos (preguntas abiertas)

1. **¿Umbral de agencia informacional?** ¿Dónde trazamos la línea entre «procesamiento de información bioquímica» y «proto-ética»? La mitocondria *decide* liberar citocromo c integrando señales (Ca²⁺, ROS, ΔΨm, ADP/ATP), pero ¿esa integración equivale a la «cooperación, sacrificio y regulación» que el canon atribuye a la célula? **No está en el corpus** ningún criterio formal para discriminar.

2. **¿Herencia del SDV a nivel organelar?** Si el SDV es «el piso que cada quien sostiene para los demás» (precisión Ed. 3.x), ¿la mitocondria *tiene* SDV o *es* infraestructura del SDV celular? La **heteroplasmia** (mezcla de genomas mitocondriales) crea poblaciones con *fitness* diferencial dentro de una misma célula: ¿hay «disidencia mitocondrial» análoga a la disidencia permanente del Concilio (`changed_mind`, degradación elegante)?

3. **¿Comités de Dilemas Existenciales (Cap. 13 §13.13) para nivel 0?** El canon reserva los casos límite «donde los axiomas callan» a esos comités. Si el piso baja, **¿los dilemas mitocondriales (ej. terapia de reemplazo mitocondrial, edición de mtDNA, donación de ovocitos) entran en esa jurisdicción o quedan en bioética clínica clásica?** No hay precedente en el ledger.

4. **¿Impacto en γ (gamma) y VHV?** El **informe Cohorte Cero** (`γ 1.1223`, `VHV 115 h`, `NPS 8.80`) mide salud comunitaria a nivel persona. Si la **salud mitocondrial** es variable latente de fatiga, envejecimiento y resiliencia, ¿debería γ incorporar biomarcadores mitocondriales? **No hay datos en el corpus** que vinculen γ a fisiología sub-celular.

5. **¿Traducción a «lenguaje común» (M16) sin reduccionismo?** El doc `ETICA_LENGUAJE_COMUN_CATEGORIA.md` §5 exige «re-explicar, no traducir literal» el tema 12. ¿Cómo se re-explica «mitocondria como primer negociador ético» sin caer en «tus mitocondrias deciden por ti»? **Pregunta pedagógica sin respuesta en el canon**.

---

## 5. Axiomas e invariantes en juego

| Axioma / Invariante | Tensión concreta si se admite nivel mitocondrial |
|---------------------|--------------------------------------------------|
| **T1 Finitud** (`validate_t1_finitud`) | La **mitofagia** (reciclaje selectivo de mitocondrias) es *finitud programada a nivel organelar*. ¿El axioma cubre finitud *sub-individual*? Hoy valida finitud de contratos/personas. |
| **T2 Igualdad temporal** (`validate_t2_igualdad_temporal`) | La **herencia materna de mtDNA** rompe simetría temporal entre líneas germinales paterna/materna. ¿El axioma exige corregir ese sesgo biológico o solo los artefactos institucionales? |
| **T16 Minimizar daño** (`validate_t16_minimizar_dano`) | **Disfunción mitocondrial** = daño sistémico difuso (fatiga, neurodegeneración, infertilidad). Si el piso ético baja, *minimizar daño* obliga a medir y mitigar estrés mitocondrial en políticas públicas (ej. exposición a tóxicos, ritmos circadianos). |
| **T17 Reciprocidad** (`validate_t17_reciprocidad`) | El **intercambio metabólico

## Lectura Environmental — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## 1. Qué afirma el canon sobre esto

El canon disponible —concretamente el **capítulo 1 de la Edición 3.1 de *Ética Post-Celular* (`docs/book/edicion_3_dinamica/capitulo_01_etica_260126.md`)**— establece una jerarquía de **cinco niveles de emergencia ética** que comienza en el **nivel celular** (§1.2, «Niveles de Emergencia Ética»):

1. **Nivel Celular (Proto-ética funcional):** «Las células cooperan, se sacrifican (apoptosis) y regulan su proliferación. No poseen ética plena, pero participan en un orden que distingue entre preservar o dañar la coherencia del organismo. *El cáncer no es "malvado"; es autonomía mal situada*.»
2. Nivel Orgánico (Ética clara)
3. Nivel Sistémico (Ética reguladora)
4. Nivel Organismo (Ética reflexiva)
5. Nivel Comunitario (Ética de segundo orden)

El texto añade una **precisión editorial (Ed. 3.x)**: «lo que se cede no es el propio SDV, sino la libertad de externalizar costos sobre el piso ajeno» y advierte que «la imagen de la apoptosis se conserva por honestidad biológica —todo proceso tiene un fin—, pero no es un deber de los sanos ni un destino para el disidente».

En la sección **1.3 «Extensiones Biológicas: Microbiota y Virus»**, el canon menciona a la **microbiota** como «un órgano distribuido» que «funciona como un sistema vivo negociado, con autonomía limitada y coherencia compartida» y exhibe «una proto-ética cooperativa». El fragmento se corta a mitad de frase («Este modelo es»), pero no hay mención de mitocondrias, ni de ADN mitocondrial, ni de procesamiento de información a nivel subcelular.

El **LEDGER C1** (fichas 12/8, 17/9, 28/8, 29/8, 24/9, 25/9, 17/10) y los **AXIOMAS C1** (`maxocontracts/core/axioms.py`) no contienen referencias a mitocondrias, ADN mitocondrial, ni a un nivel pre-celular de emergencia ética. Los validadores listados (T1, T2, T13, T16, T17, invariantes γ, SDV, SDV-S, retractabilidad, VHV, exchange) operan sobre contratos, identidades, transferencias y auditoría; no sobre sustratos biológicos subcelulares.

**En resumen:** el canon sitúa el piso de la proto-ética en la **célula completa**. No hay en el corpus ninguna afirmación, hipótesis ni siquiera mención pasajera de las mitocondrias como procesadoras de información con ADN propio, ni de un «nivel 0» anterior a la célula.

---

## 2. Dónde la evidencia lo tensiona (o lo confirma)

**Tensión interna del capítulo 1:**  
El propio texto reconoce que «la vida compleja no reside en células aisladas sino en las redes que las conectan» (§1.1) y que «la autonomía absoluta en el nivel inferior imposibilita la existencia en el nivel superior» (§1.2). Si se toma en serio ese principio de **coherencia multinivel**, la célula *no* es el nivel inferior real: la célula eucariota es ya una simbiosis antigua (teoría endosimbiótica, no citada en el canon) donde las mitocondrias conservan genoma propio, ribosomas propios, maquinaria de transcripción/traducción propia y una dinámica de fusión/fisión que regula señalización redox, apoptosis y metabolismo. El canon usa la apoptosis como imagen de «proto-ética funcional» (§1.2, nivel 1), pero **la decisión apoptótica se ejecuta en gran medida por señalización mitocondrial** (liberación de citocromo c, formación del apoptosoma). Si el canon invoca la apoptosis como ejemplo de sacrificio regulado, **omite el órgano que la dispara**.

**Confirmación parcial desde la microbiota:**  
El §1.3 trata a la microbiota como «un órgano distribuido» con «proto-ética cooperativa» y «autonomía limitada». Esa misma lógica —entidad con genoma propio, negociación metabólica, señalización química, coherencia emergente— **se aplica *a fortiori* a las mitocondrias**, que están en *cada* célula, no solo en el intestino, y cuya disfunción subyace a enfermedades sistémicas (neurodegeneración, diabetes, cáncer). El canon no hace esa extrapolación; la evidencia biológica estándar (fuera del corpus) sí la sostiene.

**Silencio de los axiomas y el ledger:**  
Los validadores T13 (transparencia), T16 (minimizar daño), T17 (reciprocidad) y los invariantes (γ, SDV, retractabilidad, VHV) están escritos para **agentes contractuales** (personas, contratos, oráculos). No hay validador que modele «unidad de procesamiento de información con genoma propio dentro de un agente». Si la ética post-celular quiere fundarse en biología real, el **mapa axioma–biología** tiene un hueco en el nivel subcelular.

**Conclusión de esta sección:**  
El canon **no confirma** la propuesta (no la menciona), pero **la tensióna** porque su propia lógica multinivel y su ejemplo de la apoptosis apuntan a un nivel que el texto no nombra. La microbiota, única extensión biológica explícita, funciona como análogo funcional de lo que las mitocondrias son en cada célula.

---

## 3. Qué habría que actualizar, y a qué costo

| Qué actualizar | Archivo / ubicación | Qué se rompería si no se hace |
|----------------|---------------------|------------------------------|
| **Añadir «Nivel 0: Mitocondrial (Proto-ética informacional)»** antes del nivel celular en §1.2 | `docs/book/edicion_3_dinamica/capitulo_01_etica_260126.md` (líneas ~45-60) | La jerarquía de cinco niveles queda incompleta; la apelación a la «honestidad biológica» de la apoptosis queda huérfana de su ejecutor molecular. |
| **Reescribir la definición de «Nivel Celular»** para que diga: «La célula eucariota es una coalición negociada entre núcleo y mitocondrias; su proto-ética emerge de la coherencia entre ambos genomas» | Ibid., nivel 1 | Se mantiene la ficción de la célula como átomo ético, contradiciendo la biología que el canon invoca como fundamento. |
| **Extender §1.3** (o crear §1.4) con «Mitocondrias: el primer procesador de información con ADN propio» | Ibid., tras microbiota | La analogía microbiota–mitocondria queda sin explicitar; se pierde la oportunidad de unificar «órgano distribuido» y «orgánulo distribuido» bajo el mismo principio de negociación genómica. |
| **Añadir validador/axioma `validate_t18_coherencia_mitocondrial`** (o similar) en `maxocontracts/core/axioms.py` | `maxocontracts/core/axioms.py` + tests | Los axiomas siguen modelando solo agentes macroscópicos; cualquier futura simulación de salud sistémica (VHV, SDV) que quiera bajar al sustrato energético carecerá de anclaje formal. |
| **Actualizar `validate_invariant_vhv_auditable`** para que acepte métricas de función mitocondrial (ej. capacidad respiratoria, heteroplasmia) como evidencia de «salud del piso» | `maxocontracts/core/axioms.py` | VHV (Vital Health Value) queda desconectado de su base bioenergética; la auditoría de «piso de dignidad» ignora la maquinaria que sostiene el ATP. |
| **Documentar en `docs/architecture/`** la decisión de diseño: «¿Por qué el nivel mitocondrial no es un agente contractual?» | Nuevo archivo `docs/architecture/nivel_mitocondrial.md` | Sin esa nota, futuros contribuyentes propondrán dar personalidad jurídica a mitocondrias (category error) o ignorarán el nivel por no saber dónde encaja. |

**Costo estimado:**  
- Edición del capítulo 1: ~200 líneas nuevas, revisión de coherencia con Cap. 13 (Comités de Dilemas Existenciales) y Cap. 17 (Mantenimiento Óptimo).  
- Axioma nuevo + tests: ~3 commits, suite 726→730 tests.  
- Documentación de arquitectura: 1 archivo, 1 PR.  
- **Riesgo:** si se añade el nivel sin clarificar que **no es sujeto de derechos ni de SDV** (el canon dice «las personas no son células sociales»; las mitocondrias mucho menos), se abre la puerta a confusiones ontológicas que el Disidente Permanente (`voting_oracle.py::_dissident_analysis`) tendría que sanear después.

---

## 4. Lo que no sabemos (preguntas abiertas)

1. **¿El canon quiere una ética *descriptiva* (cómo funciona la vida) o *prescriptiva* (cómo debemos organizar la sociedad)?**  
   El capítulo 1 oscila: «la biología nos enseña una lección dura» (descriptivo) → «la Maxocracia traslada esta lógica a la civilización» (prescriptivo). Si es prescriptivo, **¿qué obligación nace de la coherencia mitocondrial?** ¿Ninguna (solo metáfora), o alguna (ej. «no externalizar costos metabólicos» → política de salud pública)?

2. **¿La heteroplasmia (mezcla de genomas mitocondriales en una célula) es análoga a la disbiosis microbiota?**  
   El canon usa «disbiosis» como metáfora de desequilibrio ético (§1.3). La heteroplasmia umbral (>60-80% mutante) dispara enfermedad. ¿Ese umbral biológico informa el **umbral γ (1.1223 hallado en Cohorte Cero)** o el **umbral educativo (CHECK 12-30, critical 60/75)** del Parlamento Educativo? No está en el corpus.

3. **¿El ADN mitocondrial (herencia materna, sin recombinación meiótica) cambia la noción de «reciprocidad» (T17)?**  
   T17 valida reciprocidad entre agentes contractuales. La mitocondria no negocia; su «contrato» es filogenético. Si la ética post-celular usa la biología como *fuente de patrones*, no como *fuente de obligaciones*, ¿dónde se traza la línea? El canon no lo dice.

4. **¿El «nivel 0» mitocondrial tiene correlato en la arquitectura del software (Concilio, SDV, VHV)?**  
   El ledger muestra capas: `maxocontracts/core/types.py` (SDV), `core/rlm.py` (modelos locales), `concilio/` (gobernanza). ¿Hay una capa «energética» (costo computacional, latencia, carbono) que funcione como mitocondria del sistema? `LOG_HUMANO` y cuotas de oráculo (25/9, endurecimiento) tocan costos, pero no hay invariante que diga «el sistema no gasta más ATP del que regenera».

5. **¿La apoptosis mitocondrial es «sacrificio» o «fallo de control de calidad»?**  
   El canon llama «sacrificio» a la apoptosis (§1.2). La biología distingue apoptosis (programada, limpia) de necrosis (caótica). La decisión la toman proteínas Bcl-2/Bax en la membrana mitocondrial. ¿Esa «decisión» es proto-ética (valoración de coherencia) o solo homeostasis? El canon no discute la distinción.

6. **¿Qué pasa con células sin mitocondrias (eritrocitos maduros) o con mitocondrias disfuncionales (células cancerosas con efecto Warburg)?**  
   Si el nivel 0 es condición de posibilidad del nivel 1, ¿esas células «salieron del sistema ético»? El canon dice «el cáncer no es malvado; es autonomía mal situada». ¿La autonomía mal situada empieza en la mitocondria que deja de señalar apoptosis?

---

## 5. Axiomas e invariantes en juego

| Axioma / Invariante | Estado actual | Relación con la propuesta mitocondrial |
|---------------------|---------------|----------------------------------------|
| **T13 Transparencia** (`validate_t13_transparencia`) | Exige que toda decisión del Concilio tenga huella (commit, hash, fecha). | La «decisión» mitocondrial (apoptosis, señal redox) no deja huella auditable en el ledger. Si el canon usa la apoptosis como *modelo* de transparencia sacrificial, el modelo es opaco. |
| **T16 Minimizar daño** (`validate_t16_minimizar_dano`) | Valida que ninguna acción aumente daño neto sobre SDV ajeno. | La disfunción mitocondrial *es* daño metabólico sistémico. No hay validador que mida «daño mitocondrial agregado» en VHV. |
| **T17 Reciprocidad** (`validate_t17_reciprocidad`) | Contratos bilaterales con cláusulas de reversibilidad. | La relación núcleo-mitocondria es **unilateral en origen** (endosimbiosis) y **coercitiva en mantenimiento** (importación de >1000 proteínas nucleares). No hay reciprocidad contractual; hay dependencia obligada. |
| **Invariante γ** (`validate_invariant_gamma`) | γ = 1.1223 (Cohorte Cero). Factor de expansión de recursos sobre piso. | El «piso» (SDV) se define en `maxocontracts/core/types.py` como canasta de bienes/servicios. **El ATP no está en la canasta**. Si el piso bioenergético falla, el piso contractual es irrelevante. |
| **Invariante SDV / SDV-S** (`validate_invariant_sdv`, `validate_invariant_sdv_s`) | Suelo de Dignidad Vital y su versión escolar (INV2-EDU: <12 años dispara INV2). | SDV-S protege años de educación. No protege **capacidad respiratoria mitocondrial**. Un niño con enfermedad mitocondrial tiene SDV-S cubierto (va a escuela) pero SDV bioenergético roto.

## Síntesis — openrouter/nvidia/nemotron-3-ultra-550b-a55b:free

## Acuerdos (lo que varios sostienen)

Los tres oráculos coinciden en el diagnóstico basal: **el canon (Cap. 1, Ed. 3.1) sitúa el piso de la proto-ética en la célula completa y no menciona mitocondrias, ADN mitocondrial ni procesamiento de información subcelular**. No hay axioma C1 (T1, T2, T13, T16, T17, invariantes γ, SDV, SDV-S, retractabilidad, VHV) que lo prohíba, porque los validadores operan sobre contratos y personas, no sobre ontología biológica.

Coinciden asimismo en la **tensión interna del capítulo 1**: la apoptosis —ejemplo canónico de «sacrificio celular regulado»— es disparada por la mitocondria (liberación de citocromo c). Atribuir la decisión a la célula entera omite al ejecutor material. La **microbiota**, única extensión biológica explícita del canon, recibe estatus de «proto-ética cooperativa» por tener genoma propio, señalización química y autonomía limitada; la misma lógica (*a fortiori*) aplica a las mitocondrias, que están en *todas* las células y negocian con el núcleo vía *retrograde signaling*.

Todos exigen, si se añade el nivel, **etiquetado heurístico explícito** (T13 Transparencia): «Nivel 0 —análogo, no fundante». Ninguno ve ruptura formal en código, tests ni invariantes SDV/VHV/γ si la adición se mantiene en el estrato descriptivo.

## Desacuerdos (quién sostiene qué y por qué)

**Economic (Nemotron-1) — Prioridad de gobernanza: «esperar tracción interna»**.  
Argumenta que la propuesta es «hipótesis externa bien fundada, pero huérfana de tracción interna»: ningún oráculo, cohorte, comité de dilemas ni propuesta F3 ha pedido bajar el peldaño. El Concilio tiene herramientas para absorberla (`interpretar`, portero, F3), pero **no hay demanda registrada en `aprendizaje.jsonl`**. Costea la edición como *mínima* (grep referencias, i18n pendiente, cero código) y advierte que el riesgo es «sobrecarga metafórica» si se vende como descubrimiento ontológico. Su brújula es procesal: **sin ticket F3, no hay edición**.

**Social (Nemotron-2) — Urgencia pedagógica: «el MVP enseña un piso obsoleto»**.  
Señala que la rama educativa M16 («Ética en lenguaje común») está **viva en producción** (commit `cf12777`, 35 temas / 105 preguntas) y que el SDV-E entró ya en «lenguaje de calle». Si el piso teórico baja, **todo el material didáctico y la validación `INV2-EDU` (`<12 años dispara INV2`) validarían una definición biológicamente incompleta**. Plantea que la heteroplasmia (poblaciones mitocondriales con *fitness* diferencial) es homólogo de la «disidencia permanente» del Concilio (`changed_mind`). Pregunta si γ (1.1223) debería incorporar biomarcadores mitocondriales. Su brújula es **credibilidad del MVP ante usuarios reales**.

**Environmental (Nemotron-3) — Coherencia teórica: «la lógica multinivel obliga a mirar abajo»**.  
Cita el propio canon: «la vida compleja no reside en células aisladas sino en las redes que las conectan» y «la autonomía absoluta en el nivel inferior imposibilita la existencia en el superior». Si el principio se toma en serio, **la célula eucariota *ya no es* el nivel inferior real**; es una simbiosis antigua donde la mitocondria conserva genoma, ribosomas y dinámica de fusión/fisión que regula apoptosis y metabolismo. La frase cortada en §1.3 («Este modelo es…») es un **hueco estructural** que la microbiota no cubre: la microbiota es extracelular; la mitocondria es la negociación *en cada célula*. Su brújula es **integridad de la «lección biológica»**: el canon se debilita ante lectores con formación molecular si omite al gatillo de la apoptosis.

**Incompatibilidad central**: Economic dice «esperar demanda de gobernanza»; Social y Environmental dicen «la demanda ya existe: una en producción (M16), la otra en el propio texto (apoptosis sin mitocondria)». Economic trata la analogía como *decoración opcional*; Social y Environmental la tratan como *andamiaje expuesto*.

## Lo que el canon tendría que revisar, si algo

1.  **`docs/book/edicion_3_dinamica/capitulo_01_etica_260126.md`**  
    Insertar **Nivel 0: Mitocondrial (Proto-ética informacional)** antes del Nivel 1; reescribir apoptosis como «decisión mitocondrial negociada»; extender analogía microbiota→mitocondria. Renumerar niveles subsiguientes.
2.  **Plataforma educativa M16** (`planner.py`, 105 preguntas, `ETICA_LENGUAJE_COMUN_CATEGORIA.md`)  
    Añadir nodo «Mitocondrias: la primera negociación»; actualizar vacuación (mastered = test + mentoría). Revisar umbral `INV2-EDU` (`sdv_validator.py`) si salud mitocondrial pasa a ser condición de base del SDV.
3.  **RLM / Concilio que lee el mundo** (`core/rlm.py`, `voting_oracle.py::_dissident_analysis`, `concilio_que_lee_el_mundo.md`)  
    Re-indexar embeddings Cap. 1; actualizar *prompts* de oráculo guía y disidente permanente; dar rúbrica al portero F3 para clasificar enmiendas al nivel 0.
4.  **Cap. 13 §13.13 (Comités de Dilemas Existenciales)**  
    Definir jurisdicción sobre terapia de reemplazo mitocondrial, edición de mtDNA, donación de ovocitos.
5.  **`maxocontracts/core/types.py` → `SDV.educacion_anos`**  
    Evaluar si SDV (piso inalienable por persona) debe contener cláusula de «salud mitocondrial» o si esta queda en capa infra-SDV.

## Preguntas que el custodio debería responder antes de decidir

1.  **Estatus de la analogía**: ¿El nivel 0 se declara *heurístico* (etiqueta T13) o se permite derivar obligaciones normativas (ej. «minimizar daño mitocondrial» → política pública de ritmos circadianos / tóxicos)?
2.  **Gatillo de edición**: ¿Basta la incoherencia teórica (Environmental) y la exposición pedagógica (Social) para abrir *pull request*, o el Concilio exige ticket F3 / entrada en `aprendizaje.jsonl` (Economic)?
3.  **Traducción M16**: ¿Cómo se «re-explica» (no traduce literal) «mitocondria como primer negociador ético» sin caer en «tus mitocondrias deciden por ti»? ¿Hay prueba de concepto con cohorte <12 años?
4.  **SDV y herencia asimétrica**: La herencia materna de mtDNA rompe simetría temporal (T2). ¿El axioma exige corregir el sesgo biológico o solo los artefactos institucionales? ¿Hay «SDV organelar» o la mitocondria es *infraestructura* del SDV celular?
5.  **Métricas γ / VHV**: ¿El informe Cohorte Cero (γ=1.1223, VHV=115h) debe incorporar biomarcadores mitocondriales (fatiga, envejecimiento, resiliencia) o γ sigue siendo puramente relacional-comunitario?
6.  **Disidencia mitocondrial**: Si la heteroplasmia es análoga a `changed_mind`, ¿el validador `validate_t15` (disenso como calidad) debe auditar *fidelidad de copia mtDNA*? ¿Existe o hace falta `validate_invariant_mtdna_fidelity`?
