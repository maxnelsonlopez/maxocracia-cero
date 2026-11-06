# Revisión de MaxoContracts: quién administra la complejidad

**Fecha:** 06-11-2026
**Alcance:** `app/contracts_bp.py` (27 rutas, 4.023 líneas), `maxocontracts/core/`,
`frontend/app/contracts/builder/page.tsx` (72 KB), `docs/api/openapi.yaml`,
`docs/api/API.md`.
**Pregunta:** ¿la complejidad la administra el backend, y dónde está la fricción
que paga el usuario nuevo?

## 0. Resumen

El motor está sano y la teoría no se filtró al usuario: quien usa el oráculo no
escribe VHV a mano. La fricción no está en el fondo, está en **la frontera**, y
tiene tres formas concretas:

1. **Tres esquemas para el mismo dato.** El oráculo produce `assigned_participant`
   y `h`; la creación esperaba `assigned_participant_id` y `h`; la respuesta
   devuelve `r`. El frontend hacía de traductor, y cada traducción es un sitio
   donde se pierde un campo.
2. **Identificadores que inventa el cliente.** `contract_id` era obligatorio y
   el builder lo generaba con `Date.now()`: dos contratos en el mismo
   milisegundo colisionan, y el usuario carga con un detalle de implementación.
3. **Errores de uno en uno y descartes en silencio.** La creación devolvía el
   primer fallo; y un término mal formado se saltaba con `except Exception:
   pass`, se creaba el contrato sin él y el cliente recibía 201.

Lo corregido en esta jornada (M1 y M2) ataca las tres. El resto queda como plan.

## 1. Método

- Lectura del blueprint completo, del motor puro y del builder.
- Conteo de rutas, salidas de error y cobertura HTTP de la creación.
- 7 tests nuevos de frontera; 59 del subconjunto de contratos; suite raíz verde
  (1.339 antes de este cambio).

## 2. Lo que ya está bien (y no se toca)

Al crear un contrato el backend ya absorbe once políticas: inmutabilidad del
creador (409), resolución de participantes en cuatro formas, términos con VHV,
lenguaje civil obligatorio, obligaciones con parte responsable, asimetría T17,
piso de reflexión por perfil de protección, topes de exposición por humano,
oráculo exigido por perfil, sub-contratos con guarda de ciclos, y auditoría.

Eso **es** administrar la complejidad. El motor puro tiene 382 tests y no
necesita que se le mueva nada.

## 3. Hallazgos

| # | Hallazgo | Evidencia | Estado |
|---|---|---|---|
| H1 | Términos descartados en silencio: `if t_id:` ignoraba términos sin id y `except Exception: pass` ignoraba VHV inválido; respuesta 201 | `_attach_terms`, antes de esta jornada | **corregido** |
| H2 | Tres esquemas del mismo borrador (`assigned_participant` / `assigned_participant_id`; `h` / `r`) | `live_oracle.DEMO_DRAFT`, `_attach_terms`, `get_contract` | **corregido en entrada**; falta unificar la salida |
| H3 | Identificadores obligatorios del cliente | `create_contract`, `builder/page.tsx:557` (`maxo-ctr-${Date.now()}`) | **corregido** |
| H4 | Un error por viaje: seis salidas tempranas en la creación | `create_contract` | **corregido** (M2) |
| H5 | Cobertura HTTP de creación casi nula: 4 POST a `/contracts*` en toda la suite, ninguno crea | `tests/` | **parcial** (+7 tests) |
| H6 | El builder visual es la puerta de entrada y pide el modelo mental completo (nodos, SDV, oráculo, reciprocidad) | `frontend/app/contracts/builder/page.tsx` | abierto (M3) |
| H7 | La especificación documentaba 2 campos de un payload real de 6 y exigía `contract_id` | `docs/api/openapi.yaml`, `docs/api/API.md` | **corregido** |
| H8 | Tres puertas de creación con tres vocabularios: nodos (builder), frase (`/negotiate`), ids internos de Cohorte Cero (`/contracts/from-need`) | `builder/page.tsx`, `contracts_bp.negotiate_with_oracle`, `bridge_b.contract_from_need` | abierto (M3) |

### H1 en detalle

Un contrato con tres obligaciones podía nacer con dos, y nadie se enteraba: ni
el usuario, ni el frontend, ni el test. Es el peor tipo de fricción porque no
se ve. La regla que queda escrita: **un término que no se puede leer vuelve como
error con su posición; nunca se descarta**.

### H2 en detalle

La respuesta de `GET /contracts/<id>` devuelve `vhv: {t, v, r}` y la entrada
esperaba `h`. Un cliente que leyera un contrato y lo volviera a crear perdía R
sin avisar. El backend ahora acepta las dos grafías; la salida del oráculo se
puede enviar tal cual.

## 4. El principio que ordena el resto

**Administrar la complejidad no es esconderla.** Administrar es decidir con
reglas explícitas y devolver lo decidido; esconder es descartar en silencio.
El `except: pass` era esconder; el mensaje con la posición del término es
administrar.

Tres corolarios para el resto del blueprint:

1. **Lo que el servidor puede derivar, no se pide.** Ids, valores por defecto,
   piso de reflexión, perfil de protección.
2. **Lo que el servidor descarta, se reporta.** Nada de 201 con pérdida.
3. **Todo error viaja con su ruta** (`terms[2].vhv`), no solo con su texto.

## 5. Plan

**M1 — creación canónica (hecho, 06-11-2026).**
`contract_id` y `term_id` opcionales; `r` y `h` aceptados; `assigned_participant`
y `assigned_participant_id` aceptados; término ilegible devuelve 400 con su
posición; `openapi.yaml` y `API.md` al día. 7 tests en
`tests/test_contracts_creacion_canonica.py`.
*Criterio:* el borrador del oráculo se crea tal cual y un término malo no
desaparece.

**M2 — errores juntos y vista previa (hecho, 06-11-2026).**
`POST /contracts/` acumula los errores del borrador en `errors: [{path, message,
code?}]` y acepta `dry_run` (cuerpo o `?dry_run=1`): valida todo —participantes,
términos, lenguaje civil, obligaciones, protección, topes, reflexión y padre— y
devuelve 200 con `valid` y `draft` canónico, sin escribir. `_armar_borrador` es la
pieza compartida con los sub-contratos, que dejan de duplicar la validación.
*Criterio:* un formulario con cuatro problemas se corrige en un viaje. 11 tests.

**M3 — una sola puerta, y que sea una frase.**
`POST /contracts/negotiate/commit` que crea desde la última respuesta del
oráculo sin pasar por el frontend, y que `from-need` devuelva un borrador
canónico (o acepte `party_id`) en vez de un objeto con su propio vocabulario.
El builder y `from-need` se declaran avanzados; la puerta de entrada es la
frase. *Criterio:* una frase del usuario produce un contrato en estado `draft`
sin que el cliente traduzca nada, y ninguna ruta nueva inventa un esquema.

**M4 — el esquema como contrato.**
`GET /contracts/schema` (o el `openapi.yaml` como fuente) con el borrador
canónico, los enums de estado y las formas de participante; el frontend genera
sus tipos desde ahí. *Criterio:* un campo nuevo no requiere tocar dos lenguajes.

**M5 — frontera probada.**
Un test HTTP por ruta: camino feliz y un error. Hoy hay 27 rutas y 4 POST en
toda la suite. *Criterio:* ninguna ruta sin al menos una prueba de su frontera.

## 6. Lo que no propongo

- **No mover validación al frontend.** Al contrario: cada campo derivable que
  se quite de la entrada es fricción que desaparece.
- **No retirar el builder visual.** Es poder para quien lo quiera; el problema
  es que sea la puerta. La puerta debe ser una frase.
- **No tocar el motor puro.** Está cubierto y coherente; el trabajo es de
  frontera.

## 7. Verificación de esta revisión

- `tests/test_contracts_creacion_canonica.py`: 11 verdes (M1 + M2).
- Subconjunto de contratos, protección, blindaje y oráculo: 114 verdes.
- Suite raíz completa en verde tras el cambio.
- `openapi.yaml` parsea; `API.md` refleja el payload real y el ensayo.
