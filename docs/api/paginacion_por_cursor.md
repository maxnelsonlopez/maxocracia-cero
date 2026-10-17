# La paginación de la plaza, y por qué es por cursor

> Contrato de `GET /forum/posts`. Escrito el 17 de octubre de 2026 al cerrar
> una hipótesis que llevaba abierta desde el 9 de septiembre: *"documentar el
> contrato del cursor y añadir una prueba que cuente las consultas"*.

## La razón

La plaza se mueve: alguien publica mientras tú pasas de página. Con
desplazamiento (`OFFSET`), cada entrada nueva al principio empuja todo hacia
abajo, y la página siguiente **repite** lo que ya viste. Al revés, si alguien
borra o cierra una entrada, la página siguiente **salta** una que no viste.

El cursor evita las dos cosas porque no dice "dame el trozo número 3": dice
"dame lo que venga después de esta entrada concreta". Aunque la plaza cambie,
la frontera se queda donde estaba.

## El contrato

| Elemento | Valor |
|---|---|
| Forma del cursor | `<created_at>\|<id>` — por ejemplo `2026-10-15T19:47:39\|1042` |
| Orden | `(created_at, id)` **descendente**: lo más nuevo primero |
| Frontera | estrictamente menor que el cursor: `(created_at, id) < (?, ?)` |
| `next_cursor` | el último elemento de la página; `null` si no hay más |
| `limit` | entero entre 1 y 100 (por defecto 50) |
| Cursor inválido | `400` con el formato esperado en el mensaje |

El cursor es **opaco para quien consume la API**: se guarda y se devuelve tal
cual. Nadie debería construirlo a mano ni interpretarlo; su forma puede
cambiar sin aviso y solo el servidor la conoce.

## El coste: dos consultas por página

Una página cuesta siempre **dos consultas SELECT**, sea de 2 entradas o de 100:

1. la página en sí (`SELECT … LIMIT ?`);
2. el conteo de respuestas de todas las entradas de la página en un solo
   `GROUP BY`.

La segunda existe porque antes se contaba **una vez por entrada** — el clásico
N+1, que con 50 entradas hacía 51 consultas. Se mató el 9 de septiembre de 2026
y se cierra con una cerca: `tests/test_foro_paginacion.py` mide las consultas
reales y falla si aparece una tercera.

## Qué rompe este contrato

- Pedir el autor de cada entrada dentro del bucle (el autor ya viene en el
  `JOIN`).
- Volver a contar respuestas por entrada en vez de usar el `GROUP BY`.
- Ordenar por una columna que no sea `(created_at, id)`: el cursor dejaría de
  ser una frontera válida.
- Cambiar el orden de la comparación a `>` sin invertir también el `ORDER BY`:
  la paginación devolvería la misma página para siempre.

## Cómo comprobarlo

```powershell
.venv\Scripts\python.exe -m pytest tests/test_foro_paginacion.py -q
```

Cinco pruebas: coste constante con 2 y con 10 entradas, recorrido completo sin
repetir ni saltar, una entrada nueva que no desplaza la segunda página, la
última página avisando con `null`, y el cursor mal formado devolviendo `400`.
