# Revisión técnica de salud y seguridad · Cuaderno 0

**Fecha**: 04-11-2026 · **Material**: `escuela_bolsillo/cuaderno_00.md` (7 lecciones, A5, revisión 2)
**Quién revisa**: agente de la jornada (DeepSeek) · **Estado**: borrador de trabajo —
**pendiente la validación por especialistas**.

---

## 1. Qué se revisó

Las siete lecciones, con foco en la 6 (*Cuidar tu cuerpo*) y la 7 (*Con la gente: pedir y poner
límites*), la página **Cuando algo no está bien** y la nota **Para quien acompaña**.

Criterio: las ocho condiciones de diseño del currículo (§2) y cinco reglas propias del material
de salud y protección.

| Regla | Qué exige |
|---|---|
| R1 | No pedir al niño que enfrente solo una situación de riesgo: primero alejarse y contar. |
| R2 | No dar cifras de salud sin fuente; si la cifra depende de la persona, decirlo y derivar a un adulto. |
| R3 | No dar dosis, medicamentos ni primeros auxilios de memoria. |
| R4 | No prometer secreto ni pedir al niño que guarde silencio. |
| R5 | Dejar claro que el material es orientativo y que no sustituye a un especialista ni a una autoridad. |

## 2. Hallazgos y correcciones

| # | Hallazgo | Gravedad | Decisión |
|---|---|---|---|
| 1 | «Entre 6 y 8 vasos de agua al día» se daba como respuesta única y universal. | alta | Se reformula: no hay una cifra igual para todos, horquilla de 5 a 8 vasos y derivación a un adulto. |
| 2 | El lavado de manos no incluía el revés de las manos, que el CDC sí pide. | media | Se añade al paso 3 y al ejercicio de ordenar los pasos. |
| 3 | Faltaba el momento «después de toser o sonarse la nariz». | baja | Se añade a la respuesta de la lección 6. |
| 4 | La página de seguridad empezaba por «Di no» sin decir que, si no puedes, no pasa nada. | alta | Se reformula el paso 1; «aléjate» queda como paso 2 y no se pide resistencia. |
| 5 | No se decía que el daño puede venir de alguien de la familia. | alta | Párrafo nuevo: aunque sea de tu familia, se cuenta; si pasa en casa, buscar a alguien de fuera. |
| 6 | No se nombraban las fotos, los regalos ni los encuentros a solas (captación). | media | Párrafo breve, sin detalles gráficos, que manda contarlo. |
| 7 | Los números de ayuda no decían que son gratuitos. | media | Se añade que son gratuitos y que el niño puede llamar él mismo. |
| 8 | La no validación por especialistas era un punto perdido en una lista. | alta | Pasa a recuadro `ojo` visible en «Para quien acompaña», con qué hacer ante una revelación. |
| 9 | El cuaderno decía «seis herramientas» y trabaja cinco capacidades. | baja | Se corrige el texto y la portada: 07 lecciones · 05 herramientas. |
| 10 | El currículo (§5) pide marcar el nivel de cada lección y no estaba. | baja | Se añade «Nivel 1 · Empiezo» en las siete lecciones. |
| 11 | La lección 6 no decía que pedir ayuda también es cuidarse. | media | Frase nueva en el paso 1 y otra en el paso 4 (orientación, no consejo médico). |
| 12 | La tercera línea de «Espacio para escribir» se iba sola a una página casi vacía (el cuaderno crecía a 23 páginas). | media | Dos líneas por lección; el cuaderno vuelve a 22 páginas y el pliego cierra. |
| 13 | El pie de las dos páginas finales dice «Respuestas y mapas». | baja | Se deja: el motor toma el pie del último capítulo. Anotado para cuando el motor permita pie por sección. |

## 3. Registro de afirmaciones

La lista completa vive en `escuela_bolsillo/salud_afirmaciones.py`; esta tabla es su lectura
humana. El guardián comprueba que las dos digan lo mismo y que el cuaderno también.

| Afirmación en el cuaderno | Estado | Fuente / por qué |
|---|---|---|
| dos veces, más o menos veinte segundos | verificado | CDC, *About Handwashing*: al menos 20 segundos. |
| Frota palma con palma y también el revés de las manos | verificado | CDC: dorso, entre los dedos y bajo las uñas. |
| después de toser o sonarte la nariz | verificado | CDC: momentos clave para lavarse las manos. |
| entre 5 y 8 vasos | orientativo | Sin cifra única: varía con edad, talla, clima, actividad y salud. |
| pregunta a un adulto cómo conseguir agua limpia | orientativo | El cuaderno no puede saber si el agua de una casa es potable. |
| Estas ideas de salud son una orientación, no lo que diría un médico | aviso | Advertencia editorial en el paso «Comprueba» de la lección 6. |
| no han sido validados por especialistas | aviso | Advertencia editorial; ver §4. |
| Si puedes y es seguro, di **no** con voz firme | principio | Protección infantil: decir no, alejarse y contarlo, solo si es seguro. |
| No es tu culpa | principio | Protección infantil: la culpa nunca es del niño. |
| Sigue hasta que alguien te escuche | principio | Protección infantil: si el primer adulto no ayuda, contarlo a otro. |
| Aunque quien te haga daño sea alguien de tu familia | principio | Protección infantil: el agresor suele ser alguien conocido. |
| no tienes que ir a ningún lugar con alguien que no conoces | principio | Protección infantil: regla sin excepciones para desplazamientos. |
| Son gratuitas y puedes llamar tú mismo | verificado | ICBF, línea 141, y línea 123 de emergencias. |
| escúchalo sin interrogarlo | principio | Protección infantil: escuchar sin interrogar y no prometer secreto. |
| Contarlo no es traicionar: es cuidarte | principio | Protección infantil: contrarresta la lealtad mal entendida. |

## 4. Lo que sigue sin validar

- **Agua**: la horquilla de 5 a 8 vasos es una orientación general. No considera edad, peso,
  lactancia, enfermedad renal ni clima extremo. Requiere revisión de pediatría o nutrición.
- **Lavado de manos**: el cuaderno supone agua y jabón. Sin agua corriente, hace falta una
  versión revisada (no se dan instrucciones de potabilización).
- **Primeros auxilios**: no hay ninguno, a propósito (R3). Si se añaden, exigen revisión clínica.
- **Salud mental y duelo**: no se tratan. La página de seguridad no es un protocolo de crisis.
- **Accesibilidad**: falta versión para baja visión, dislexia y lenguas distintas del español.
- **Contexto**: el 123 y el 141 son de Colombia. El texto remite a un adulto en otros países,
  pero la adaptación local queda pendiente.

## 5. Qué vigila el guardián y qué no

`tests/test_salud_seguridad.py` comprueba que el registro, el cuaderno y esta revisión digan lo
mismo; que no haya dosis ni lenguaje de enfrentamiento; que la página de seguridad conserve los
cuatro pasos, las líneas de ayuda y el «No es tu culpa»; y que la advertencia de no validación
siga en su sitio.

No puede comprobar que el consejo sea clínicamente correcto, que el lenguaje sea el adecuado para
cada edad ni que la impresión se lea bien en papel barato. Eso lo mira una persona.

## 6. Fuentes

- CDC, *About Handwashing* (20 segundos, dorso de las manos, momentos clave):
  <https://www.cdc.gov/clean-hands/about/>
- ICBF (línea 141 de atención a niños, niñas y adolescentes; línea 123 de emergencias):
  <https://www.icbf.gov.co/>
- Principios de protección infantil (decir no, alejarse, contarlo, no es tu culpa, seguir hasta
  que alguien escuche): guías de consenso de NSPCC y PROTEGELES, sin cifra ni diagnóstico.

La fuente del CDC se leyó en línea el 04-11-2026. El 141 se cita por referencia
institucional (ICBF) y las guías de protección como consenso: no se usan como fuente de un
dato concreto, sino de un criterio de actuación.

## 7. Protocolo para los cuadernos 1–6

1. Toda afirmación de salud, seguridad o protección entra en `salud_afirmaciones.py` con estado
   y fuente **antes** de publicarse.
2. Antes de publicar: `pytest tests/test_salud_seguridad.py tests/test_escuela_bolsillo.py`.
3. Si el cuaderno cambia, la tabla de §3 y el registro cambian en el mismo commit.
4. Lo que no se pueda verificar se marca `orientativo` y se deriva; nunca se presenta como hecho.
5. La revisión de un especialista se registra con nombre, fecha y qué miró. Hasta entonces, el
   material es borrador y así se dice en el cuaderno.
