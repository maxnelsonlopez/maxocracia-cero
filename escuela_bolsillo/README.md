# Escuela en el bolsillo

Suplementos imprimibles de educación funcional: leer, contar, pensar y cuidarse sin
necesitar internet, electricidad, materiales comprados ni un adulto al lado.

- Diseño y currículo: [`docs/theory/ESCUELA_EN_EL_BOLSILLO.md`](../docs/theory/ESCUELA_EN_EL_BOLSILLO.md)
- Fuente del cuaderno: [`cuaderno_00.md`](cuaderno_00.md)
- PDF: [`cuaderno_00.pdf`](cuaderno_00.pdf) (A5, 22 páginas)
- Anexo A: [`tablas_00.md`](tablas_00.md) + [`tablas_00.pdf`](tablas_00.pdf) (A5, 18 páginas)

## Qué hay en el cuaderno 0

Siete lecciones de entrada, cada una con la misma estructura de seis pasos (comprende,
mira cómo se hace, practica, comprueba, úsalo, sigue explorando):

1. Las primeras letras (m, p, s, l + vocales)
2. Palabras y frases
3. Sumar es juntar
4. Restar es quitar
5. Pensar con y, o, no
6. Cuidar tu cuerpo
7. Con la gente: pedir y poner límites

Más: la promesa, cómo usar el cuaderno, mapa de las diez herramientas, respuestas,
lista de "lo que ya sabes hacer", página de seguridad y nota para quien acompaña.

## Anexo A · Tablas

Referencia de bolsillo, aparte del cuaderno de lecciones: se consulta, no se lee. Catorce
tablas para llegar al resultado sin depender de nadie.

| # | Tabla | # | Tabla |
|---|---|---|---|
| 01 | Sumar | 08 | Tablas de verdad |
| 02 | Restar | 09 | Cuadrados y raíces |
| 03 | Multiplicar | 10 | Medidas y unidades |
| 04 | Dividir | 11 | El alfabeto |
| 05 | Fracciones | 12 | Meses y días |
| 06 | Divisiones con decimales (3 cifras) | 13 | Fórmulas de figuras |
| 07 | Números enteros | 14 | Palabras para argumentar |

**No se escriben a mano.** `generar_tablas.py` calcula cada número y reescribe
`tablas_00.md`; el guardián `tests/test_tablas.py` comprueba valores concretos (7 × 8 = 56,
12 ÷ 3 = 4, 1/3 = 0,333, 1/3 de 20 = 7) y que el Markdown no se haya editado por fuera.

```powershell
cd escuela_bolsillo
python generar_tablas.py
python "$env:USERPROFILE\.dsh\skills\editorial-pdf\assets\bookkit\cli.py" `
  tablas_00.md -o tablas_00.pdf --size a5 --ragged --preview
```

## Cómo se construye

Se compone con la skill `editorial-pdf` (motor `bookkit`), en A5:

```powershell
python "$env:USERPROFILE\.dsh\skills\editorial-pdf\assets\bookkit\cli.py" `
  escuela_bolsillo\cuaderno_00.md `
  -o escuela_bolsillo\cuaderno_00.pdf `
  --size a5 --ragged --preview
```

- `--size a5`: página de bolsillo (148 × 210 mm).
- `--ragged`: texto a la izquierda, porque Chrome en Windows no parte palabras.
- `--preview`: deja las páginas en `escuela_bolsillo/preview/` para revisarlas una por una.

**Antes de publicar, mirar todas las páginas.** Un PDF que no se ha mirado no está
terminado.

## Cómo se imprime barato

A5, dos páginas por hoja A4, doble faz, grapado al centro. El cuaderno está paginado en
múltiplos de cuatro para que el pliego cierre: 22 páginas no es múltiplo de 4, así que
la imprenta añadirá dos páginas en blanco al final (o se añaden a mano antes de imprimir).

Versión de bajo costo pendiente: blanco y negro, sin fondos de color.

## Estado

Borrador de trabajo. Los contenidos de salud, seguridad y protección infantil necesitan
revisión de especialistas antes de usarse como instrucción definitiva.

## Guardián

`tests/test_escuela_bolsillo.py` comprueba que cada lección tenga los seis pasos, que
cada lección tenga respuestas y que no queden marcadores pendientes.
