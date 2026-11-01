# Revisión nativa del chino (简体中文)

## Hoja de encargo y firma — octubre de 2026

**Para:** revisor/a nativo/a de chino simplificado.
**De:** dirección de Maxocracia-Cero.
**Fecha de entrega:** ____ / ____ / 2026.
**Tiempo estimado:** una tarde (3–4 h). Si no alcanza, firma por bloques.

Esta hoja es todo el encargo: no hace falta abrir código, tests ni la aplicación.
Maxocracia-Cero cuenta la vida (tiempo, verdad, recursos) en vez de contar solo dinero;
los nombres del tema 12 son las piezas de ese sistema. No necesitas conocer la teoría
para revisar el chino: basta con que las definiciones se entiendan y no se contradigan.
Ten al lado el original español (o una traducción automática de apoyo si no lees español);
no hace falta que sea literaria, solo para comparar el sentido.


## 1. Qué se te pide

Revisar el sentido de **12 guías cortas + 2 capítulos** traducidos del español al chino.
Para cada bloque: **firmar OK** o **devolver correcciones** con las líneas exactas.

**Sí se te pide**
- Comprobar que el chino dice lo mismo que el español y que se entiende sin conocer el proyecto.
- Marcar frases ambiguas, calcos, cambios de sentido, ejemplos perdidos y términos inconsistentes.
- Decir si el tono es de conversación de barrio y no de manual.

**No se te pide**
- Reescribir, «mejorar» el estilo a tu gusto ni cambiar la terminología fijada.
- Corregir el español ni añadir doctrina, ejemplos o explicaciones nuevas.
- Arreglar los .md: con la lista de correcciones y la firma basta.

**Cómo marcar una corrección:** archivo + línea + texto chino actual + qué debería decir
+ propuesta mínima (si la tienes). Si no puedes proponer, describe el problema; con eso basta.

### Los archivos

Carpeta de las guías: `plataforma_educativa/materials/`. Cada guía tiene su original español
con el mismo nombre y extensión `.es.md` (por ejemplo, `etica_la_casa_grande.es.md`).

| # | Título chino | Archivo (slug) |
|---|---|---|
| 1 | 支配我们的钱 | `etica_el_dinero_que_nos_manda.zh.md` |
| 2 | 什么才真正值得 | `etica_que_vale_la_pena.zh.md` |
| 3 | 生命可以数，不能卖 | `etica_la_vida_se_cuenta.zh.md` |
| 4 | 人人都配得的那条底线 | `etica_el_minimo_que_todos_merecen.zh.md` |
| 5 | 你的时间是你的 | `etica_tu_tiempo_es_tuyo.zh.md` |
| 6 | 说出口的话，就有了分量 | `etica_la_palabra_que_obliga.zh.md` |
| 7 | 给得有分寸，不把自己掏空 | `etica_dar_y_recibir_con_medida.zh.md` |
| 8 | 做的事都看得见：约定摆在明处，心事留在私下 | `etica_todo_lo_que_se_hace_se_ve.zh.md` |
| 9 | 一起决定，也一起改：那个缺席的声音 | `etica_decidir_juntos.zh.md` |
| 10 | 不带秒表地照顾：量不出来，却养活人的东西 | `etica_cuidar_sin_cronometro.zh.md` |
| 11 | 大房子：社区与手艺 | `etica_la_casa_grande.zh.md` |
| 12 | 城市的语言：你早就懂了 | `etica_el_idioma_de_la_ciudad.zh.md` |

Los dos capítulos (chino → español):

| Bloque | Chino | Español |
|---|---|---|
| 9.5 | `docs/book/edicion_3_dinamica/traducciones/Chinese/capitulo_09_5_sdv_sinteticos_zh.md` | `docs/book/edicion_3_dinamica/capitulo_09_5_sdv_sinteticos_260126.md` |
| 16.5 | `docs/book/edicion_3_dinamica/traducciones/Chinese/capitulo_16_5_micromaxocracia_canonica_zh.md` | `docs/book/edicion_3_dinamica/capitulo_16_5_micromaxocracia_canonica_220826.md` |

También son de octubre, pero **no entran en la firma mínima**: las dos notas del cap. 1
(`docs/book/edicion_3_dinamica/traducciones/Chinese/capitulo_01_etica_zh.md`, líneas 34–42 y 48)
y `README.zh.md`. Si te sobra tiempo, márcalos aparte.


## 2. Términos fijados (no cambiar por gusto)

Los nombres del tema 12 se fijaron con el libro chino (caps. 5–17 y glosario) y el `README.zh.md`;
OEV solo tiene precedente en el README. Se mantienen para no aprender dos nombres para lo mismo.
En el cuerpo puede aparecer la imagen cotidiana (地面, 底线, 时间); el término fijo es el de la tabla.

| Chino | Español | Por qué se eligió / nota |
|---|---|---|
| 生命足迹向量（VHV） | Vector de Huella Vital (VHV) | Fijado en el libro (cap. 7, glosario); la sigla no se traduce. |
| 生命时间指数（TVI） | Tiempo Vital Indexado (TVI) | Fijado en el libro (cap. 5, glosario); el español dice «Indexado», el chino fija «índice». |
| 生命尊严基础（SDV） | Suelo de Dignidad Vital (SDV) | Fijado en el libro (cap. 8, glosario); en el cuerpo se usa 底线/地面 como imagen. |
| Maxo | Maxo | Nombre propio; el libro no lo traduce. |
| MaxoContract | MaxoContract | Nombre propio del producto; el libro no lo traduce. |
| 投资与回报圈（EIR） | Esfera de Inversión y Retorno (EIR) | Nombre del cap. 12 chino; «圈» (círculo) en vez de «esfera». |
| 生命教育有机体（OEV） | Organismo Educativo Vital (OEV) | Fijado en `README.zh.md` y el puente; **no aparece en el libro chino**. |
| 归属 | Pertenencia | Sí: es «pertenencia» (SDV-H, dimensión V, cap. 8). **No aparece en las 12 guías ni en 9.5/16.5.** |
| 微马克苏克拉西 | MicroMaxocracia | Transliteración del libro (caps. 11, 16, 16.5, 17); conserva la raíz «Maxocracia». |
| 神圣不透明性 | Opacidad Sagrada | Literal; el glosario ya usa «神圣不透明». En 16.5 es la unidad básica del hogar. |
| 温柔层 | Capa de Ternura | Término del glosario (cap. 21) y de 9.5/16.5. El cap. 5 (feb.) usa 柔情之层: no es del lote, pero conviene unificar después. |
| 私密舱 | Cámara Privada | Traducción de 9.5; «舱» = recinto cerrado, más concreto que «cámara». |
| 记忆胶囊 | Cápsula de Memoria | Traducción de 9.5; mantiene la imagen y la sigla VCM (记忆胶囊验证). |


## 3. Las apuestas del traductor (júzgalas tú)

No están mal por ser apuestas. La pregunta es si el resultado se entiende y no cambia el sentido.

| Chino | Español | Qué juzgar |
|---|---|---|
| 支配我们的钱 | El dinero que nos manda | «支配» (dominar) es más fuerte que «mandar»; el cuerpo usa 钱在管着日子. ¿El título sigue sonando de barrio o se vuelve consigna? |
| 生命可以数，不能卖 | La vida se cuenta y no se vende | «可以数» suena a permiso/posibilidad; el español afirma. «Contar» también es «narrar»: ¿se pierde ese doble sentido? |
| 那个缺席的声音 | la voz que faltaba | «缺席» puede leerse como «la voz que no está», lo contrario de «tiene silla». ¿Se entiende como «la que faltaba y ahora está»? |
| 投资与回报圈 / 生命教育有机体 | Esfera de Inversión y Retorno / Organismo Educativo Vital | «圈» es círculo, no esfera abierta; «生命教育» puede leerse como «educación para la vida» o como asignatura. EIR sí viene del libro (cap. 12); OEV no. |
| 温柔层 / 私密舱 / 记忆胶囊 | Capa de Ternura / Cámara Privada / Cápsula de Memoria | Son imágenes físicas (capa, cabina, cápsula). ¿Transmiten bien la protección y la memoria, o suenan a nave/pastilla? |
| 城市的语言（tema 12） | El idioma de la ciudad | No traduce los nombres: los vuelve a explicar en chino cotidiano y luego da la sigla. Verifica que cada explicación siga siendo fiel (VHV = huella, TVI = tiempo propio, SDV = piso, Maxo = agradecimiento, MaxoContract = palabra con testigos, EIR = dar y recibir, OEV = casa que enseña). |


## 4. Checklist (marca lo que falla)

- [ ] 1. ¿Cada guía se entiende sin saber qué es la Maxocracia?
- [ ] 2. ¿El tono es de vecina/vecino que conversa, no de manual ni de folleto?
- [ ] 3. ¿El chino dice lo mismo que el español, párrafo por párrafo? ¿Hay ideas añadidas, perdidas o cambiadas?
- [ ] 4. ¿Se conservan los ejemplos concretos? (atardecer con la hija, sopa para el vecino, semillas de doña Marta, pozo del barrio, visita a la abuela, olla común, pizarra de la tienda, casa grande).
- [ ] 5. ¿Los siete nombres del tema 12 aparecen exactamente como en la tabla y cada definición es fiel?
- [ ] 6. ¿La jerga (VHV, TVI, SDV, Maxo, EIR, OEV, 马克苏克拉西) queda solo en el tema 12 y no se cuela en los temas 1–11?
- [ ] 7. ¿Los rótulos de sección y la frase final suenan naturales y consistentes en las 12 guías?
- [ ] 8. En 9.5 y 16.5: ¿se mantienen las distinciones técnicas (hecho/valor, vector vs. escalar, CEH/TVI, las 5 dimensiones del SDV-S, opacidad sagrada, capa de ternura)?
- [ ] 9. ¿Los números, unidades, fórmulas, nombres de archivo/código y referencias a capítulos quedan intactos?
- [ ] 10. ¿Hay frases que suenen a calco, a máquina o a registro equivocado? Márcalas aunque no sepas cómo arreglarlas.


## 5. Cómo firmar

**Formato de cada firma:**
`Nombre — Fecha (AAAA-MM-DD) — Bloque/archivo — Veredicto: OK / corregir líneas X–Y — Firma`

**Dónde anotarlo:** en la tabla de abajo, en esta misma hoja (o en la copia impresa). Si devuelves
el documento por correo, pega la tabla en el cuerpo o adjunta una foto de la hoja firmada.
No edites los .md: con la tabla y la lista de correcciones basta.

| Bloque | Veredicto (OK / corregir líneas) | Líneas | Nombre y fecha | Firma |
|---|---|---|---|---|
| Guías 1–12 | | | | |
| Cap. 9.5 | | | | |
| Cap. 16.5 | | | | |

**Si corriges:** una línea por corrección, con archivo, línea, texto actual, qué debería decir
y propuesta mínima. No hace falta reescribir el párrafo entero.


## 6. Estado actual (a 1 de noviembre de 2026)

| Bloque | Estado |
|---|---|
| 12 guías | Traducidas por DeepSeek en octubre de 2026. Cubiertas por tests de estructura. **Revisión nativa: pendiente.** |
| Cap. 9.5 | Traducido por DeepSeek en octubre de 2026. **Revisión nativa: pendiente.** |
| Cap. 16.5 | Traducido por DeepSeek en octubre de 2026. **Revisión nativa: pendiente.** |
| Cap. 1 (2 notas) y `README.zh.md` | Traducidos por DeepSeek en octubre de 2026. Fuera del mínimo; **pendientes**. |

Los tests comprueban cobertura, `idioma: zh`, `tema`, jerga y nombres del puente; **no comprueban significado**.
Esta hoja es esa comprobación. Nada de este lote se considera aprobado hasta que haya firma.
