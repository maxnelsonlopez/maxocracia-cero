# El Concilio que lee el mundo

> Escrito el 17 de octubre de 2026, a partir del diagnóstico de los diez ciclos
> sin cerrar (8 de septiembre – 15 de octubre) y de la investigación sobre Jev.
> Responde a tres preguntas del custodio: cómo flexibilizar las fuentes, cómo
> decidir qué investigar, y qué falta para que el Concilio administre el
> repositorio.

## 1. Lo que estaba roto (con evidencia, no con intuición)

Durante 39 días el Concilio propuso casi lo mismo: cuatro ideas repetidas unas
treinta veces, varias ya implementadas en el repositorio. Tres causas, cada una
en su sitio:

1. **La agenda es un documento, no el mundo.** `read_agenda()` lee la sección
   «Pendientes priorizados» de `docs/SESION_NEXT_PROMPT.md`. Ese texto no cambió
   en 39 días y se entregó idéntico a cada ciclo.
2. **La memoria estaba congelada.** El corpus inyecta los últimos cinco
   aprendizajes; había seis, todos del 9 de septiembre, porque nadie cerraba el
   bucle. Se cerraron los diez ciclos el 17 de octubre.
3. **No tiene ojos.** En `canon.py` se decidió —con razón— no copiar el
   historial de git al corpus: el canon vive al límite de tamaño. Pero nadie puso
   un resumen compacto en su lugar, así que el Concilio no podía saber que el
   índice del canon ya estaba hecho.

La lección, que ya está registrada en `aprendizaje.jsonl`: **saber que el bucle
está abierto no es saber qué ocurrió dentro.** El resumen de cada ciclo ya
avisaba «cierres pendientes: 10» y aun así la agenda se repitió.

## 2. Fuentes con fecha, no una fuente obligatoria

El problema que describió el custodio: el documento de continuidad se usa a
veces y a veces no; por eso crece y por eso envejece. Exigir que siempre esté
fresco es frágil: depende de una persona con tiempo y memoria. La alternativa
es al revés — **ninguna fuente es obligatoria, y cada una dice su edad.**

| Fuente | Qué aporta | Cuándo es confiable |
|---|---|---|
| **El repositorio** | qué cambió de verdad: últimos commits, archivos tocados, resultado de la suite | Siempre. Es el suelo. |
| **El documento de continuidad** | el criterio humano: qué importa, qué duele, qué se decidió | Fresco (< 7 días); pasado ese plazo se marca «posiblemente rancio» |
| **La memoria del Concilio** | aprendizajes, desacuerdos, lecturas del canon | Fresca por construcción cuando el cierre funciona |
| **La plataforma** | lo que la gente registra como necesidad | No existe todavía: es el premio |

La tensión entre estructura y flexibilidad no se resuelve eligiendo un lado; se
resuelve **poniendo la estructura en el formato y la flexibilidad en el
contenido**. La estructura es: cada fuente lleva fecha y se lee con su edad. La
flexibilidad es: ninguna es imprescindible, y el Concilio puede trabajar con
tres de cuatro.

Concretamente, lo primero que hay que construir es la primera fila: un resumen
de cambios reales desde el ciclo anterior (los últimos veinte asuntos de commit,
las rutas tocadas y si la suite está verde). Son unas veinte líneas, no una
copia del historial: respeta la decisión de no duplicar lo que git ya guarda.

La cuarta fila es la que responde a la visión de fondo. Ya existe la tabla: las
necesidades que alimentan el emparejamiento de la plaza, las propuestas
comunitarias y los dos parlamentos. Hoy **nada de eso llega al Concilio**. Ese
puente convierte la agenda de «las notas de Max» en «lo que la gente registra
que le falta» — y es el paso más maxocrático de todos, porque cambia quién
decide qué se construye.

## 3. Los pesos: qué dice Jev y qué conviene hacer

**Qué es Jev** (verificado el 17-10-2026): un modelo de TypeSafe AI, creado por
Diogo Almeida, lanzado el 15 de septiembre de 2026. No genera texto: recibe un
estado y preguntas tipadas (sí/no, opción, puntuación) y devuelve
probabilidades calibradas con su confianza. Su nombre viene de la paradoja de
Jevons. Lo que probablemente se llamó «pesos» es **los pesos del modelo**
(descargables, corre en tu máquina), no votos ponderados.

**Qué hay en el prototipo local** (`local_models/core/`): `open_jev.py`
implementa el contrato, y `jev_triage()` ya usa esas preguntas para decidir tres
cosas de cada tarea: qué tan compleja es, si necesita investigación y qué tan
urgente es. Si «necesita investigación» pasa de 0,6, añade una misión de
investigador. **Ese ya es un mecanismo de decisión sobre qué investigar** — y es
exactamente la pregunta del custodio. Lo que no existe en ningún lado es
votación ponderada entre modelos: el Concilio hoy vota plano (un oráculo, un
voto, 75% de acuerdo, tres de quórum).

**La advertencia primero:** los pesos no son neutrales. Quien define el peso y
el umbral decide el resultado. Si el Concilio vota sus propios pesos, el que ya
gana se refuerza. Y el problema que acabamos de arreglar no era de votos: era un
bucle ciego. Un peso mal puesto habría hecho el bucle *más rápido*, no más
verdadero.

**Orden recomendado, de menos a más riesgo:**

1. **El portero, no el votante.** Usar preguntas tipadas para clasificar cada
   propuesta en cuatro caminos —investigar, cambiar el Concilio, cambiar sus
   instrucciones, nada— y que el Concilio decida solo sobre lo que pasa el
   filtro. Barato, rápido y sin tocar el 75%.
2. **La confianza que ya existe.** Cada oráculo ya declara confianza; hoy solo
   ordena propuestas. Que además decida destino: alta, voto pleno; media, voto
   con revisión; baja, abstención registrada. No rompe el quórum ni el consenso.
3. **Pesos de reputación.** Solo cuando 1 y 2 lleven tiempo funcionando. Con
   techo por motor, decaimiento temporal y una regla que no se negocia: **los
   pesos y umbrales viven fuera del ciclo que los usa**, versionados y auditados
   por el Disidente en un motor distinto.

## 4. El límite doctrinal

Para que el Concilio administre el repositorio hay que decir con precisión qué
administra:

- **El código sí.** Ramas, pruebas, integración continua, pantallas, refactores.
- **El canon no.** Axiomas, invariantes, AVA y umbrales no se tocan por votación
  de máquinas. Los valores se **interpretan** —para eso está la ronda de
  interpretación, que solo escucha y deja la minoría anotada— y nunca se
  **cambian** por máquina.

Esta línea no es desconfianza hacia los oráculos: es la única forma de que su
autonomía sea auditable. Un Concilio que puede reescribir su propia ley sin ojos
ni cierre no se perfecciona: se autoengaña más rápido.

## 5. Qué falta, en orden

1. **Ojos** — resumen de cambios reales desde el ciclo anterior. *Hecho el
   17-10-2026* (`canon.estado_del_repositorio`): la agenda abre con los últimos
   veinte asuntos de commit, y cada fuente declara su edad.
2. **Cierre no opcional** — si un ciclo ejecutable pasa varios días sin
   decisión, se registra solo como «no sabemos» con su evidencia. *Hecho el
   23-10-2026* (`4e90e2a`): `memoria.cerrar_vencidos` corre en F0, cierra a los
   `CONCILIO_CIERRE_DIAS` (7 por defecto), destila la memoria y `status` lo
   muestra. Ningún ciclo queda abierto más de siete días sin que alguien lo
   recuerde: lo cierra el sistema, no la memoria de una persona.
3. **Ronda de interpretación dentro del ciclo** — el comando ya existe
   (`scripts/concilio.py interpretar`); falta que el ciclo la convoque cada
   cierto número de ciclos. *(media obra)*
4. **El portero** — clasificar propuestas en cuatro caminos. *Hecho el
   21-11-2026* (`concilio/portero.py`): clasifica contra la memoria antes del
   corte a tres; v1 corre tras F2, y el filtro previo a F1 es el siguiente paso.
5. **La mano (F3)** — propuesta ratificada → rama → pruebas → revisión del diff
   → decisión. El ejecutor ya existe con el guardián de git; falta el bucle.
6. **Los pesos** — solo después de 1 a 5.

Los pasos 1 y 2 son baratos y atacan la causa, no el síntoma. El 6, sin los
anteriores, sería darle un volante nuevo a un coche sin faros.

**Validación inesperada (23-10-2026):** el primer ciclo después de cerrar el
bucle volvió a pedir, en sus puestos 1 y 2, exactamente los pasos 2 y 4 —y en
el 3, una herramienta que ya existía—. No es que el Concilio no lea: propone
desde lo que le duele, y lo que le duele es su propio bucle.

## 6. La autonomía por peldaños (23-10-2026)

El custodio pidió tres cosas que parecen una: que el proyecto se mejore solo,
enterarse por commits y no por ruido, y que lo interrumpan solo si hay algo que
una máquina no debe decidir. Este es el contrato que hoy cumple el sistema, y
el que falta.

**Lo que ya hace solo:**

| Pieza | Qué hace | Dónde |
|---|---|---|
| Cierre no opcional | A los 7 días sin F5 registra «no sabemos» con evidencia y destila la memoria | `memoria.cerrar_vencidos`, F0 de `cycle.py` |
| Dedupe | Una idea ocupa un puesto, aunque dos oráculos la escriban distinto | `propuestas.deduplicar` |
| Portero | Una idea ya ratificada o revocada no vuelve a ocupar un puesto; si todo lo elegido es duplicado, el ciclo queda en cola sin pedir F5 | `portero.filtrar`, F2 de `cycle.py` |
| Regla del correo | Avisa a los 3 días, cierra a los 7; cinco motivos, ninguno inventado. El arranque lo dispara al cerrar un ciclo | `importancia.evaluar`, `notificar --si-importante`, `autostart_concilio.py` |

**La regla del correo, en concreto.** Interrumpe cuando: (1) hay una decisión
vencida, (2) dos de los últimos tres ciclos no alcanzaron quórum, (3) el último
ciclo tiene un rechazo axiomático (AVA), (4) una propuesta elegida toca la ley
del sistema, (5) el Concilio lleva más de siete días sin correr. Nada más. Todo
lo demás se ve en `status` cuando el custodio quiere, no cuando al sistema le
apetece.

**Lo que no hace, y por qué.** El ciclo todavía no escribe código. Hacerlo sin
portero (paso 4) es darle la mano a un oráculo que aún no distingue «investigar»
de «cambiar el Concilio»; y hacerlo sin F3 en rama es dejar que un modelo toque
`main` sin revisión. El peldaño siguiente, cuando toque, tiene tres condiciones
no negociables:

1. **Rama, nunca `main`.** El Concilio propone un diff en `concilio/<ciclo>`; el
   custodio fusiona o descarta. Un commit que aparece solo es un commit que
   alguien puede auditar.
2. **Guard y pruebas verdes.** El ejecutor guardado ya bloquea lo que atenta
   contra el historial; el diff no sale de la rama si la suite no pasa.
3. **El canon sigue fuera.** Axiomas, invariantes, AVA y umbrales se interpretan
   (ronda de interpretación) pero no se cambian por votación de máquinas. Es la
   línea del §4, y es lo único que hace auditable la autonomía.

El límite útil para pensar el resto: **la máquina puede administrar el código y
cerrar su propio bucle; la persona sigue siendo la única que puede salir a
hablar con la gente.** Automatizar lo primero no es un adorno: es lo que libera
el tiempo de lo segundo.
