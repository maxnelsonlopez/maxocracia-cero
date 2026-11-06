# -*- coding: utf-8 -*-
"""Registro de las afirmaciones de salud y seguridad del cuaderno 0.

Cada cosa que el cuaderno afirma sobre el cuerpo, la higiene, la protección o las
líneas de ayuda se registra aquí con su estado y su fuente. Igual que las tablas
del Anexo A, esto no se escribe a mano dos veces: el cuaderno, la revisión
(`revision_00_salud_seguridad.md`) y el guardián (`tests/test_salud_seguridad.py`)
se comprueban unos contra otros.

Estados:

- ``verificado``: contrastado con una fuente institucional en línea. Lleva URL.
- ``principio``: criterio de protección infantil de consenso; no es una cifra ni
  un diagnóstico, así que no lleva URL obligatoria.
- ``orientativo``: consejo general no validado por especialistas. El cuaderno lo
  presenta como orientación y deriva a un adulto o a un servicio.
- ``aviso``: advertencia editorial sobre el alcance del material.

Regla de oro: lo que no se puede verificar se marca ``orientativo`` y se deriva;
nunca se presenta como hecho. Y ninguna afirmación de este registro puede dar
dosis, medicamentos ni primeros auxilios de memoria.
"""

AFIRMACIONES = [
    {
        "texto": "dos veces, más o menos veinte segundos",
        "estado": "verificado",
        "fuente": "CDC, About Handwashing (mínimo 20 segundos; cantar «Happy Birthday» "
                  "dos veces): https://www.cdc.gov/clean-hands/about/",
        "nota": "Se conserva la canción como reloj, que es lo que entiende un niño.",
    },
    {
        "texto": "Frota palma con palma y también el revés de las manos",
        "estado": "verificado",
        "fuente": "CDC, About Handwashing (dorso de las manos, entre los dedos y bajo "
                  "las uñas): https://www.cdc.gov/clean-hands/about/",
        "nota": "El cuaderno simplifica los cinco pasos del CDC en seis pasos numerables.",
    },
    {
        "texto": "después de toser o sonarte la nariz",
        "estado": "verificado",
        "fuente": "CDC, About Handwashing (momentos clave: tras toser, estornudar o "
                  "sonarse la nariz): https://www.cdc.gov/clean-hands/about/",
        "nota": "Se añadió junto a los tres momentos que el cuaderno ya nombraba.",
    },
    {
        "texto": "entre 5 y 8 vasos",
        "estado": "orientativo",
        "fuente": "Sin cifra única: la necesidad de agua varía con edad, talla, clima, "
                  "actividad y salud. La horquilla se da como orientación y se deriva a "
                  "un adulto.",
        "nota": "Sustituye a «entre 6 y 8 vasos», que se leía como una regla igual para todos.",
    },
    {
        "texto": "pregunta a un adulto cómo conseguir agua limpia",
        "estado": "orientativo",
        "fuente": "No sustituye una evaluación del agua local; el cuaderno no puede saber "
                  "si el agua de una casa es potable.",
        "nota": "Cubre el caso de agua no segura sin dar instrucciones de potabilización.",
    },
    {
        "texto": "Estas ideas de salud son una orientación, no lo que diría un médico",
        "estado": "aviso",
        "fuente": "Advertencia editorial del propio cuaderno.",
        "nota": "Va en el paso «Comprueba» de la lección 6, en lenguaje de niño.",
    },
    {
        "texto": "no han sido validados por especialistas",
        "estado": "aviso",
        "fuente": "Advertencia editorial; ver §4 de la revisión.",
        "nota": "Recuadro «ojo» de la página «Para quien acompaña».",
    },
    {
        "texto": "Si puedes y es seguro, di **no** con voz firme",
        "estado": "principio",
        "fuente": "Guías de protección infantil: decir no, alejarse y contarlo, en ese "
                  "orden y solo si es seguro.",
        "nota": "Antes decía «Di no, si puedes», que podía leerse como una obligación.",
    },
    {
        "texto": "No es tu culpa",
        "estado": "principio",
        "fuente": "Guías de protección infantil: la culpa nunca es del niño.",
        "nota": "Se conserva palabra por palabra: es la frase que más se recuerda.",
    },
    {
        "texto": "Sigue hasta que alguien te escuche",
        "estado": "principio",
        "fuente": "Guías de protección infantil: si el primer adulto no ayuda, contarlo a otro.",
        "nota": "Contra el silencio que produce una revelación no creída.",
    },
    {
        "texto": "Aunque quien te haga daño sea alguien de tu familia",
        "estado": "principio",
        "fuente": "Guías de protección infantil: el agresor suele ser alguien conocido y "
                  "el niño necesita permiso explícito para contarlo.",
        "nota": "Se añade la salida: si pasa dentro de casa, buscar a alguien de fuera.",
    },
    {
        "texto": "no tienes que ir a ningún lugar con alguien que no conoces",
        "estado": "principio",
        "fuente": "Guías de protección infantil: regla clara y sin excepciones para "
                  "desplazamientos.",
        "nota": "Responde la pregunta 8 de la lección 7, que antes quedaba abierta.",
    },
    {
        "texto": "Son gratuitas y puedes llamar tú mismo",
        "estado": "verificado",
        "fuente": "Línea 141 del ICBF (atención a niños, niñas y adolescentes), gratuita, "
                  "y línea 123 de emergencias: https://www.icbf.gov.co/",
        "nota": "El niño necesita saber que no hace falta saldo ni permiso para llamar.",
    },
    {
        "texto": "escúchalo sin interrogarlo",
        "estado": "principio",
        "fuente": "Guías de protección infantil: ante una revelación, escuchar sin "
                  "interrogar y no prometer secreto.",
        "nota": "Va dirigido a quien acompaña, no al niño.",
    },
    {
        "texto": "Contarlo no es traicionar: es cuidarte",
        "estado": "principio",
        "fuente": "Guías de protección infantil: contrarresta la lealtad mal entendida "
                  "con el agresor.",
        "nota": "Cierra la página de seguridad con una idea que el niño puede repetir.",
    },
]
