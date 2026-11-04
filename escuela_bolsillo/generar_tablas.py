# -*- coding: utf-8 -*-
"""Genera el Anexo A (tablas) de La escuela en el bolsillo.

Las tablas se calculan, no se transcriben: si un número está aquí, salió de una
operación. Volver a ejecutar el script reescribe `tablas_00.md` entero.

    python generar_tablas.py
"""

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SALIDA = Path(__file__).with_name("tablas_00.md")
MENOS = "−"


def num(x, cifras=0):
    """Número en formato español: coma decimal y redondeo a `cifras`."""
    q = Decimal(1).scaleb(-cifras)
    return str(Decimal(x).quantize(q, rounding=ROUND_HALF_UP)).replace(".", ",")


def tabla(cabecera, filas):
    lineas = ["| " + " | ".join(str(c) for c in cabecera) + " |",
              "|" + "|".join("---" for _ in cabecera) + "|"]
    for fila in filas:
        lineas.append("| " + " | ".join(str(c) for c in fila) + " |")
    return "\n".join(lineas)


def capitulo(titulo, intro, cuerpo, uso):
    return (f"## {titulo}\n\n{intro}\n\n{cuerpo}\n\n"
            f":::nota Cómo se usa\n{uso}\n:::\n")


# ---------------------------------------------------------------- sumar
filas = [[fila] + [fila + col for col in range(11)] for fila in range(11)]
SUMAR = capitulo(
    "Sumar",
    "Cruza una fila con una columna: donde se encuentran está la suma.",
    tabla(["＋"] + list(range(11)), filas),
    "Para sumar 7 + 5, busca el **7** en la fila de la izquierda y el **5** en la "
    "columna de arriba. Donde se cruzan está **12**.")

# ---------------------------------------------------------------- restar
filas = []
for fila in range(11):
    celdas = [fila]
    for col in range(11):
        celdas.append(fila - col if fila >= col else "—")
    filas.append(celdas)
RESTAR = capitulo(
    "Restar",
    "Cruza el número mayor con el que quitas. Las casillas con — darían un número "
    "negativo: esos están en la tabla de enteros.",
    tabla(["−"] + list(range(11)), filas),
    "Para restar 9 − 4, busca el **9** en la fila y el **4** en la columna. Donde se "
    "cruzan está **5**.")

# ---------------------------------------------------------------- multiplicar
filas = [[fila] + [fila * col for col in range(1, 11)] for fila in range(1, 11)]
MULTIPLICAR = capitulo(
    "Multiplicar",
    "Cruza una fila con una columna: donde se encuentran está el producto.",
    tabla(["×"] + list(range(1, 11)), filas),
    "Para multiplicar 7 × 8, busca el **7** en la fila y el **8** en la columna. "
    "Donde se cruzan está **56**.")

# ---------------------------------------------------------------- dividir
filas = [[divisor] + [divisor * res for res in range(1, 11)] for divisor in range(2, 11)]
DIVIDIR = capitulo(
    "Dividir",
    "En cada fila está la tabla de un divisor: los números que salen exactos y su "
    "resultado. La columna dice cuánto toca.",
    tabla(["÷"] + list(range(1, 11)), filas),
    "Para dividir 12 ÷ 3, busca la fila del **3** y encuentra el **12**: está en la "
    "columna **4**. Entonces 12 ÷ 3 = 4.")

# ---------------------------------------------------------------- fracciones
FRACCIONES = [
    ("1/2", "un medio", 1, 2), ("1/3", "un tercio", 1, 3), ("2/3", "dos tercios", 2, 3),
    ("1/4", "un cuarto", 1, 4), ("3/4", "tres cuartos", 3, 4),
    ("1/5", "un quinto", 1, 5), ("2/5", "dos quintos", 2, 5), ("3/5", "tres quintos", 3, 5),
    ("4/5", "cuatro quintos", 4, 5), ("1/8", "un octavo", 1, 8), ("3/8", "tres octavos", 3, 8),
    ("1/10", "un décimo", 1, 10), ("1/100", "un centésimo", 1, 100),
]
filas = [[f, lee, num(n / d, 3), num(100 * n / d, 1) + " %"] for f, lee, n, d in FRACCIONES]
TABLA_FRAC = tabla(["Fracción", "Se lee", "Decimal", "Porcentaje"], filas)

filas = [[f, num(12 * n / d, 0), num(20 * n / d, 0), num(100 * n / d, 0)]
         for f, _, n, d in FRACCIONES]
TABLA_CANTIDAD = tabla(["Fracción", "de 12", "de 20", "de 100"], filas)

FRACCIONES_TXT = capitulo(
    "Fracciones",
    "Una fracción es una parte de algo. El número de abajo dice en cuántas partes se "
    "parte; el de arriba, cuántas se toman. También es una división sin hacer: 3/4 es "
    "lo mismo que 3 ÷ 4.",
    TABLA_FRAC + "\n\n<!-- pagebreak -->\n\nY esto es lo que vale cada fracción en una cantidad:\n\n" + TABLA_CANTIDAD,
    "Para saber cuánto es 3/4 de 20, busca **3/4** en la segunda tabla y mira la "
    "columna **de 20**: **15**.")

# ---------------------------------------------------------------- decimales
DIVISIONES = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8), (1, 9),
              (1, 10), (1, 11), (2, 3), (3, 4), (5, 6), (7, 8), (5, 8),
              (2, 7), (9, 10), (10, 3), (100, 3), (1, 100)]
pares = [(a, b) for a, b in DIVISIONES]
filas = []
for i in range(0, len(pares), 2):
    fila = []
    for a, b in pares[i:i + 2]:
        fila += [f"{a} ÷ {b}", num(a / b, 3)]
    while len(fila) < 4:
        fila.append("")
    filas.append(fila)
DECIMALES = capitulo(
    "Divisiones con decimales",
    "Cuando la división no es exacta, el resultado tiene coma. Aquí está con tres "
    "cifras decimales, redondeado. Y toda división se puede escribir como fracción: "
    "1 ÷ 3 = 1/3 = 0,333.",
    tabla(["División", "Resultado", "División", "Resultado"], filas),
    "Para dividir 7 ÷ 8, busca la fila y lee **0,875**. Si el resultado no aparece, "
    "haz la cuenta y compárala con la tabla.")

# ---------------------------------------------------------------- enteros
enteros_reglas = tabla(
    ["Operación", "Regla", "Ejemplo"],
    [["sumar, signos iguales", "se suman y se conserva el signo",
      f"3 + 2 = 5 · ({MENOS}3) + ({MENOS}2) = {MENOS}5"],
     ["sumar, signos distintos", "se restan y gana el signo del mayor",
      f"5 + ({MENOS}3) = 2 · ({MENOS}5) + 3 = {MENOS}2"],
     ["restar un negativo", "restar un negativo es sumar",
      f"5 {MENOS} ({MENOS}3) = 8"],
     ["multiplicar o dividir", "mismo signo: positivo · distinto signo: negativo",
      f"({MENOS}2) × ({MENOS}3) = 6 · ({MENOS}12) ÷ 4 = {MENOS}3"]])
enteros_ejemplos = tabla(
    ["Cuenta", "Resultado", "Por qué"],
    [[f"({MENOS}4) + ({MENOS}6)", f"{MENOS}10", "mismo signo"],
     [f"({MENOS}4) + 6", "2", "distintos: gana el +"],
     ["4 " + MENOS + " 6", f"{MENOS}2", "bajo cero"],
     [f"({MENOS}4) {MENOS} ({MENOS}6)", "2", "restar es sumar"],
     [f"({MENOS}2) × ({MENOS}3)", "6", "mismo signo: positivo"],
     [f"({MENOS}12) ÷ 4", f"{MENOS}3", "distintos: negativo"]])
ENTEROS = capitulo(
    "Números enteros",
    "Los enteros incluyen el cero, los positivos y los negativos. Un negativo es una "
    "cantidad por debajo de cero: una deuda, una temperatura bajo cero, un piso de "
    "estacionamiento hacia abajo.",
    "**Las reglas**\n\n" + enteros_reglas + "\n\n**Ejemplos**\n\n" + enteros_ejemplos,
    "Para sumar " + MENOS + "7 + 4: signos distintos, 7 − 4 = 3, gana el signo del mayor "
    "(el menos). Resultado: " + MENOS + "3.")

# ---------------------------------------------------------------- verdad
V, F = "Verdadero", "Falso"
tabla_no = tabla(["A", "No A"], [[V, F], [F, V]])
tabla_yo = tabla(["A", "B", "A y B", "A o B"],
                 [[V, V, V, V], [V, F, F, V], [F, V, F, V], [F, F, F, F]])
tabla_si = tabla(["A", "B", "Si A, entonces B"],
                 [[V, V, V], [V, F, F], [F, V, V], [F, F, V]])
VERDAD = capitulo(
    "Tablas de verdad",
    "Una frase puede ser verdadera o falsa. Estas tablas dicen qué pasa cuando se "
    "juntan dos frases con **no**, **y**, **o**, o con **si… entonces**.",
    "**No** cambia la verdad por su contrario.\n\n" + tabla_no
    + "\n\n**Y** exige que las dos partes sean verdaderas; **O** se conforma con que una lo sea.\n\n"
    + tabla_yo
    + "\n\n**Si… entonces** solo falla cuando la primera es verdadera y la segunda no.\n\n"
    + tabla_si,
    "«Llueve y hace sol»: si llueve es verdadero y hace sol es falso, la frase entera es "
    "falsa, porque **y** exige las dos.")

# ---------------------------------------------------------------- cuadrados
filas = [[n, n * n, n + 10, (n + 10) * (n + 10)] for n in range(1, 11)]
CUADRADOS = capitulo(
    "Cuadrados y raíces",
    "El cuadrado de un número es multiplicarlo por sí mismo. La raíz cuadrada hace el "
    "camino contrario: busca qué número, multiplicado por sí mismo, da ese resultado.",
    tabla(["Número", "Cuadrado", "Número", "Cuadrado"], filas),
    "Para saber la raíz de 144, busca **144** en una columna de cuadrados: está junto al "
    "**12**.")

# ---------------------------------------------------------------- medidas
medidas = tabla(
    ["Unidad", "Equivale a", "Unidad", "Equivale a"],
    [["1 kilómetro (km)", "1.000 m", "1 kilogramo (kg)", "1.000 g"],
     ["1 metro (m)", "100 cm", "1 gramo (g)", "1.000 mg"],
     ["1 centímetro (cm)", "10 mm", "1 litro (L)", "1.000 mL"],
     ["1 hora (h)", "60 min", "1 día", "24 h"],
     ["1 minuto (min)", "60 s", "", ""]])
prefijos = tabla(
    ["Prefijo", "Significa", "Ejemplo"],
    [["kilo (k)", "× 1.000", "1 km = 1.000 m"],
     ["hecto (h)", "× 100", "1 hm = 100 m"],
     ["deca (da)", "× 10", "1 dam = 10 m"],
     ["deci (d)", "÷ 10", "1 dm = 0,1 m"],
     ["centi (c)", "÷ 100", "1 cm = 0,01 m"],
     ["mili (m)", "÷ 1.000", "1 mm = 0,001 m"]])
MEDIDAS = capitulo(
    "Medidas y unidades",
    "Medir es comparar con una unidad. Estas son las de longitud, masa, capacidad y "
    "tiempo que se usan todos los días.",
    medidas + "\n\n**Los prefijos** dicen cuántas veces cabe la unidad.\n\n" + prefijos,
    "Para pasar 3 kilómetros a metros, multiplica por 1.000: **3.000 metros**. Para "
    "pasar 250 centímetros a metros, divide entre 100: **2,5 metros**.")

# ---------------------------------------------------------------- alfabeto
letras = "abcdefghijklmnñopqrstuvwxyz"
filas = []
for i in range(0, len(letras), 2):
    par = letras[i:i + 2]
    fila = []
    for c in par:
        fila += [c, c.upper()]
    while len(fila) < 4:
        fila.append("")
    filas.append(fila)
ALFABETO = capitulo(
    "El alfabeto",
    "El español tiene 27 letras. Cada una tiene su forma minúscula y su forma mayúscula.",
    tabla(["Minúscula", "Mayúscula", "Minúscula", "Mayúscula"], filas),
    "Las mayúsculas se usan al empezar una frase y en los nombres propios. Todo lo "
    "demás va en minúscula.")

# ---------------------------------------------------------------- meses
meses = [("enero", 31), ("febrero", 28), ("marzo", 31), ("abril", 30), ("mayo", 31),
         ("junio", 30), ("julio", 31), ("agosto", 31), ("septiembre", 30),
         ("octubre", 31), ("noviembre", 30), ("diciembre", 31)]
filas = [[i + 1, m, d] for i, (m, d) in enumerate(meses)]
MESES = capitulo(
    "Meses y días",
    "El año tiene 12 meses. Febrero tiene 28 días, y 29 en los años bisiestos.",
    tabla(["Número", "Mes", "Días"], filas),
    "Para saber cuántos días faltan para tu cumpleaños, cuenta los días del mes en que "
    "estás y suma los de los meses que faltan.")

# ---------------------------------------------------------------- fórmulas
formulas = tabla(
    ["Figura", "Perímetro", "Área"],
    [["Cuadrado", "4 × lado", "lado × lado"],
     ["Rectángulo", "2 × (base + altura)", "base × altura"],
     ["Triángulo", "suma de los tres lados", "base × altura ÷ 2"],
     ["Círculo", "2 × π × radio", "π × radio × radio"]])
superficies = tabla(
    ["Unidad", "Equivale a"],
    [["1 metro cuadrado (m²)", "10.000 cm²"],
     ["1 centímetro cuadrado (cm²)", "100 mm²"],
     ["1 metro cúbico (m³)", "1.000 litros"],
     ["1 decímetro cúbico (dm³)", "1 litro"]])
FORMULAS = capitulo(
    "Fórmulas de figuras",
    "El perímetro es el borde; el área es lo de adentro. π (pi) vale, más o menos, 3,1416.",
    formulas + "\n\n**El área y el volumen también se miden**\n\n" + superficies,
    "Un rectángulo de 3 m de base y 2 m de altura: perímetro 2 × (3 + 2) = **10 m**; "
    "área 3 × 2 = **6 m²**.")

# ---------------------------------------------------------------- conectores
conectores = tabla(
    ["Conector", "Para qué sirve", "Ejemplo"],
    [["porque", "dar la razón", "No salí porque llovía."],
     ["por eso", "mostrar la consecuencia", "Llovía, por eso no salí."],
     ["pero", "contrastar", "Quería salir, pero llovía."],
     ["sin embargo", "contrastar con más fuerza", "Estaba cansado; sin embargo, terminé."],
     ["por ejemplo", "poner un caso", "Hay frutas, por ejemplo, la naranja."],
     ["además", "añadir otro argumento", "Es barato; además, dura mucho."],
     ["primero / después", "ordenar", "Primero se hierve; después se sirve."],
     ["si… entonces", "condición", "Si llueve, entonces me quedo."],
     ["en conclusión", "cerrar", "En conclusión, conviene esperar."]])
CONECTORES = capitulo(
    "Palabras para argumentar",
    "Argumentar es dar razones. Estas palabras conectan una idea con otra y hacen que "
    "se entienda el camino.",
    conectores,
    "«No compro el helado **porque** no tengo dinero; **por eso** mejor guardo lo que "
    "me queda». Las dos palabras dicen la razón y la consecuencia.")

CAPITULOS = [SUMAR, RESTAR, MULTIPLICAR, DIVIDIR, FRACCIONES_TXT, DECIMALES, ENTEROS,
             VERDAD, CUADRADOS, MEDIDAS, ALFABETO, MESES, FORMULAS, CONECTORES]

FRONT = """---
title: Tablas
subtitle: Anexo A · Para consultar
kicker: La escuela en el bolsillo · Referencia
author: Maxocracia · Escuela en el bolsillo
date: Noviembre de 2026
description: Catorce tablas para encontrar resultados sin depender de nadie. Se consultan, no se memorizan; con el uso, algunas se aprenden solas.
stats: 14|tablas,01|anexo
toc_title: Las tablas
toc_group: Las tablas
---

##### Cómo se leen las tablas

Cada tabla tiene **filas** (las líneas horizontales) y **columnas** (las verticales).

Buscas el primer número en la fila, el segundo en la columna, y miras dónde se cruzan.

Por ejemplo, en la tabla de sumar: el **7** está en la fila de la izquierda y el **5** en la columna de arriba. Donde se cruzan está **12**. Entonces 7 + 5 = 12.

##### No hace falta memorizarlas

Las tablas están para consultarlas. Nadie tiene que saberlas de memoria: se miran, se usan y, sin darse cuenta, algunas se acaban aprendiendo.

Si una tabla no responde tu pregunta, hay otra que sí, o se puede calcular. Y si el resultado no está, eso también es una respuesta: significa que hay que hacer la cuenta.

"""

TEXTO = FRONT + "\n" + "\n".join(CAPITULOS)

if __name__ == "__main__":
    SALIDA.write_text(TEXTO, encoding="utf-8", newline="\n")
    print(f"escrito {SALIDA} ({len(TEXTO)} caracteres, {TEXTO.count('## ')} capítulos)")
