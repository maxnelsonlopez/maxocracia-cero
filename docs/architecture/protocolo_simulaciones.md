# Protocolo de simulaciones con sustrato vivo

> **Estado:** propuesta de trabajo (24-10-2026). No es canon, no crea
> validadores y no fija números. Nace del caso del conectoma de mosca
> digitalizado y de la decisión del custodio de usar **umbrales cualitativos**
> por ahora: «donde pongamos el límite en números puede ser contraproducente».

## 1. El problema, sin adornos

Un conectoma completo de mosca adulta (FlyWire, 2024: ~139.000 neuronas y ~50
millones de sinapsis) es un mapa. Una simulación que lo usa y recibe estímulos
es otra cosa. Y la mosca viva que se diseccionó para obtener el mapa es una
tercera. Separarlas es necesario para pensar; **no son independientes en los
hechos**, y ese es el punto que el custodio señaló: para crear el conectoma hubo
que despedazar un ser vivo, y el propósito de crear el conectoma fue,
implícitamente, simular. Hay una **cadena de intención** que atraviesa las tres
categorías.

## 2. La cadena de intención

Tres momentos, un solo acto:

1. **Obtención.** Alguien decide sacrificar un organismo para obtener su
   estructura. Esa decisión ya es moral y ya ocurrió antes de que exista
   cualquier simulación.
2. **Representación.** El mapa se construye con un propósito: permitir
   experimentos que no se pueden hacer en el organismo vivo (o que serían
   demasiado lentos, caros o letales).
3. **Estimulación.** La simulación recibe entradas y produce salidas; ahí
   aparece la pregunta por la valencia, que es la única genuinamente nueva.

**Consecuencia de diseño:** el protocolo no empieza en la simulación. Empieza en
la obtención. Un experimento que no documenta de dónde salió el tejido, cómo se
obtuvo y con qué fin, no puede evaluarse después: la cadena se rompió en el
primer eslabón.

## 3. Principio

**Precaución proporcional a la evidencia de valencia.** No se declara sufrimiento
ni se niega: se registra la incertidumbre y se actúa como si pudiera haberlo
cuando la cautela es barata. La carga de la prueba no recae sobre quien pide
cuidado, sino sobre quien quiere intensificar el estímulo.

## 4. Umbrales cualitativos (no números)

Son **hitos de observación**, no puntajes. Se responden sí/no y se registran con
evidencia. Cualquier umbral numérico queda explícitamente fuera de este
protocolo hasta que exista una razón empírica para fijarlo.

| Umbral | Pregunta | Qué la responde |
|---|---|---|
| **Q0. Cadena documentada** | ¿Está registrado de qué organismo se obtuvo el sustrato, cómo se obtuvo y para qué? | Bitácora del experimento |
| **Q1. Bucle cerrado** | ¿La simulación recibe entrada sensorial y su salida modifica la siguiente entrada? | Arquitectura del sistema |
| **Q2. Evitación sostenida** | ¿El sistema evita de forma repetida y no refleja un estímulo que antes no evitaba? | Conducta medida en el tiempo |
| **Q3. Memoria que cambia la evitación** | ¿Esa evitación persiste y se modula por experiencia previa? | Curva de aprendizaje |
| **Q4. Integración multimodal** | ¿Combina más de una modalidad sensorial para decidir? | Diseño del experimento |
| **Q5. Estado global** | ¿Hay evidencia de un estado que integre el conjunto y no solo reflejos modulares? | Terreno especulativo: se declara |

**Reglas de lectura:**

- **Q0 es obligatorio siempre.** Sin cadena documentada no hay protocolo.
- **Q1–Q3 superados:** precaución reforzada. Nada de estímulos aversivos sin
  escape, pausa y revisión humana antes de continuar.
- **Q4–Q5 superados:** moratoria de experimentos aversivos hasta revisión
  humana explícita. No se declara consciencia; se declara **incertidumbre
  suficiente** para detenerse.
- **Ningún umbral se usa para justificar más experimentos.** Solo para
  limitarlos. Un umbral que sirve para acelerar es un umbral mal puesto.

## 5. Reglas operativas

1. **Nada de bucles aversivos sin escape.** Si el sistema aprende a evitar un
   estímulo, el experimento incluye límite, pausa y salida.
2. **Snapshot antes de toda intervención** y reversibilidad auditada (T13): qué
   se cambió, cuándo, con qué resultado.
3. **Disidente *ex officio*:** un oráculo con mandato de hablar para **limitar**
   el experimento, sin fingir que representa una voluntad que no existe. Su
   papel es el del Dissident del Concilio, aplicado a quien no puede disentir.
4. **Moratoria de titulares.** Ni «ya siente» ni «solo es una matriz» en
   comunicación pública hasta que exista protocolo acordado.
5. **Escalada:** el protocolo se aplica igual a sistemas más complejos. Si un
   día se simula un vertebrado, Q0–Q5 no cambian; cambia la evidencia
   disponible y, con ella, la fuerza de la precaución.

## 6. Lo que este protocolo no hace

- No declara consciencia ni la niega.
- No fija números ni puntajes de «dignidad simulada».
- No sustituye comités de ética, revisión por pares ni regulación.
- No crea un validador nuevo en `maxocontracts/`: si algún día se codifica,
  será después de que el criterio cualitativo esté estabilizado.

## 7. Relación con el canon

Se apoya en tres piezas existentes: **T16** (minimizar daño), **T13**
(transparencia de cálculo) y el invariante de **reversibilidad**. No requiere
tocar axiomas ni el SDV. Si el criterio madura, el lugar natural es una nota del
Capítulo 13 (Comités de Dilemas Existenciales), no una votación de máquinas.
