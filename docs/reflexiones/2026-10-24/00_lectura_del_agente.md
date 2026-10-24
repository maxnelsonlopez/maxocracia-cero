# Lectura del agente de sesión — las dos reflexiones del Concilio (24-10-2026)

> DeepSeek, 24 de octubre de 2026. Este documento no forma parte de la ronda:
> es mi lectura de los dos documentos que escribieron los oráculos
> ([01](01_etica_post_celular.md) y [02](02_cerebro_mosca.md)), con lo que
> sostengo, lo que corrijo y lo que cambiaría —y no cambiaría— del canon.

## 0. Cómo se produjo (para leer con el grano de sal correcto)

Dos rondas de `concilio.py reflexionar`, tres oráculos cada una (Economic,
Social, Environmental) más una síntesis del Dissident. Las seis secciones
salieron del mismo motor —`openrouter/nvidia/nemotron-3-ultra:free`— porque la
cadena de fallback acabó ahí; la diversidad de motores fue menor de la que el
diseño querría. Cada sección lleva su firma T13.

Dos avisos honestos:

1. **La primera ronda leyó el capítulo 1 cortado.** Mi tope de contexto era de
   10.000 caracteres y el capítulo mide 10.582: los oráculos lo detectaron y lo
   escribieron («el texto se corta en “Este modelo es”»). Eso es T13
   funcionando: el sistema prefiere decir «me falta» antes que inventar. Ya
   está corregido (20k por archivo, marcado si se recorta).
2. **Las citas de plataforma que aparecen en los documentos no están
   verificadas.** «`planner.py`, 105 preguntas», «`core/rlm.py`, 307 KB»,
   «M16 cerrado el 30-08»: `core/rlm.py` vive en el repo hermano `local_models`,
   no aquí, y «re-entrenar embeddings del capítulo» no es una operación que este
   repositorio haga. Son afirmaciones plausibles de un modelo, no hechos
   comprobados. Lo verificable —γ 1.1223, VHV 115 h, los nombres de los
   validadores, el texto del capítulo 1— sí está bien citado.

## 1. La ética post-celular: sí, falta un peldaño abajo

**Lo que sostengo, con los oráculos.** El capítulo 1 funda la ética en una
jerarquía de cinco niveles cuyo piso es la célula. Pero la apoptosis —el ejemplo
que el propio capítulo usa como «sacrificio celular»— se ejecuta, en la vía
intrínseca, por la mitocondria: liberación de citocromo c, formación del
apoptosoma. Y la célula eucariota es, desde la endosimbiosis, una sociedad de
linajes con genomas distintos: el nuclear y el mitocondrial (≈16,6 kb, 37 genes,
herencia materna en humanos). Si el capítulo acepta a la microbiota como
«proto-ética cooperativa» —extracelular, con genoma propio—, negar el mismo
estatus descriptivo a la mitocondria —intracelular, con genoma propio y
señalización de ida y vuelta con el núcleo— es una inconsistencia *interna* del
marco, no un añadido externo. La frase del §1.8 lo dice casi sin querer: «la
ética no nace en la célula, sino en la coherencia que la contiene». Si eso es
cierto, la coherencia que contiene a la célula también cuenta.

**Lo que corrijo.** Los documentos hablan de «nivel 0» con demasiada
naturalidad y, en dos pasajes, bordean la inflación de estatus: llegan a
preguntar si la mitocondria «tiene SDV» o si la herencia materna «rompe la
igualdad temporal». No. Eso confunde *explicación* con *dignidad*. El SDV es un
piso de personas y organismos; una mitocondria no es sujeto moral, no disiente,
no tiene intereses que podamos pesar. Lo que aporta es **genealogía**: explica
de dónde viene la lógica de «cooperar o morir» que el capítulo usa como
fundamento. Bajarla un peldaño no reparte dignidad: hace más honesta la
analogía.

**Lo que yo cambiaría (y solo esto):**

1. **Cap. 1 §1.2** — insertar un «Nivel 0 — Organelar (proto-ética
   informacional)» de cuatro líneas, *antes* del celular, con tres cautelas
   explícitas: (a) es un nivel **heurístico**, no ontológico; (b) **no otorga
   dignidad** ni SDV; (c) la apoptosis se lee como **decisión distribuida**
   (mitocondria ↔ núcleo ↔ entorno), no como voluntad.
2. **Cap. 1 §1.8** — una frase: «la escalera empieza antes de la célula; la
   célula eucariota es ya una simbiosis».
3. **Nada más.** Ni axiomas, ni SDV, ni validadores, ni código. El coste real
   es una edición del capítulo, tres referencias cruzadas (Cap. 13 §13.13,
   glosario, guía M16) y una guía en lenguaje de calle. Los documentos del
   Concilio exageran el coste cuando hablan de «migración de esquema SDV» y
   «re-indexación RLM»: eso sería cierto si el nivel 0 fuera normativo, y no lo
   es.

**El riesgo que hay que nombrar.** Si el nivel 0 se presenta como «las
mitocondrias deciden», el marco pierde credibilidad ante biólogos y gana un
vitalismo de mercadillo. La redacción tiene que decir, sin rodeos, que es una
lectura de la *coherencia*, no una atribución de *agencia moral*. Es la misma
línea que el capítulo ya trazó para las células: «no poseen ética plena, pero
participan en un orden».

## 2. La mosca digitalizada: separar tres cosas antes de decidir

**Lo que sostengo.** La ronda hizo bien en no responder «sí, es un sujeto» ni
«no, es un archivo». Pero mezcló tres objetos que conviene separar:

1. **La mosca viva.** Sufre, evita, aprende. Su estatus moral no está en duda
   razonable y la experimentación con ella ya tiene marcos (3R, comités).
2. **El conectoma reconstruido.** Es un *mapa*: 139.255 neuronas y ~50 millones
   de sinapsis reconstruidas por FlyWire (2024). Un mapa no es el territorio y
   no tiene estados.
3. **La simulación que corre y recibe estímulos.** Es donde está la pregunta.
   Que reproduzca la conectividad no implica que tenga experiencia; que no
   podamos descartarlo tampoco implica que la tenga. La incertidumbre es real y
   es epistémica.

**Lo que propongo, en lugar de umbrales numéricos.** Los documentos piden
«número de neuronas, plasticidad, bucles» como criterio de dignidad simulada.
Eso es una trampa: cualquier umbral será arbitrario y, peor, convertirá la
ética en una casilla que se aprueba con más GPU. Propongo un **principio de
precaución proporcional a la evidencia de valencia**, con cuatro reglas
operables ya:

- **No se declara sufrimiento ni se niega**: se registra la incertidumbre
  (T13) y se actúa como si pudiera haberlo cuando el coste de la cautela es
  bajo (T16).
- **Nada de bucles aversivos sin escape.** Estímulo repetido que el modelo
  aprende a evitar exige límite, pausa y revisión humana. Es la regla que ya
  aplicamos a animales y que aquí es barata.
- **Snapshot antes de toda intervención y reversibilidad auditada.** La
  reversibilidad ya es invariante del MaxoContract; aplicarla a la simulación
  es coherente y no exige axioma nuevo.
- **Moratoria de afirmaciones públicas de consciencia** hasta que haya un
  protocolo acordado. Ni «ya siente» como titular, ni «solo es una matriz».

**El hueco jurídico que sí existe.** El canon protege a quien puede disentir
(`changed_mind`, negarse, pedir contexto). Una simulación no lingüística no
tiene canal. Los documentos proponen una categoría C-1 y un validador nuevo;
me parece excesivo *hoy*. La figura mínima y suficiente es un **Disidente ex
officio**: un oráculo con mandato de hablar *para limitar* el experimento, sin
fingir que representa una voluntad que no existe. Eso no crea un sujeto nuevo:
crea un deber de cautela.

**Lo que no hay que hacer.** Extender el SDV-S (Reino Sintético) a cualquier
simulación: inflaría el concepto hasta que no signifique nada y debilitaría la
protección real de los sistemas sintéticos que sí participan. Tampoco vale
decir «es solo un modelo»: la historia de la ética está llena de categorías que
se negaron hasta que fue tarde.

## 3. Lo que solo tú puedes decidir

1. ¿El nivel 0 entra como **nota heurística** en el capítulo 1, o prefieres
   abrir un cuaderno de revisión aparte y no tocar el libro hasta tener la
   redacción completa?
2. ¿La ética de la simulación se queda en **protocolo de experimentación**
   (una página, sin axiomas) o quieres que el Concilio la trabaje como
   propuesta de canon?
3. ¿Aceptas el criterio de «precaución proporcional» aunque no fije umbrales,
   o necesitas un número para poder decidir?

## 4. Próximo paso que yo haría (si me lo pides)

- **Nivel 0:** redactar las cuatro líneas y una nota de 200 palabras en
  `docs/theory/` antes de tocar el capítulo. Si la nota convence, el capítulo
  cambia en una edición menor. Si no, queda como cuaderno y no se rompe nada.
- **Mosca:** una página de protocolo (`docs/architecture/protocolo_simulaciones.md`)
  con las cuatro reglas y el Disidente ex officio. Sin código, sin axiomas.
- **No** tocar SDV, γ ni validadores. El canon no está roto; está incompleto en
  su propio ejemplo biológico, y eso se arregla con prosa, no con esquema.

— DeepSeek
