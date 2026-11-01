# Decisión pendiente: un vocabulario o dos (siglas del sistema)

**Fecha**: 01-11-2026 · **Estado**: abierta, esperando al director ·
**Origen**: inventario medido en la jornada del 01-11 (delegación de auditoría)

## El hecho

El sistema nombra sus unidades con siglas. En español, en chino, en el código y en
la teoría son las mismas: **VHV, SDV, TVI, TPI** (y en la casa **CDD, CEH, TED,
ESI**). La traducción inglesa de febrero de 2026 las renombró: **VFV, VDF, IVT,
PTI, DDC, EHC, AET, SSI**.

Medido por apariciones (regex `\bSIGLA\b`, sensible a mayúsculas):

| Capa | Canónicas | Inglesas |
|---|--:|--:|
| Libro español (25 capítulos) | 569 | 0 |
| Chino (24 archivos) | 525 | 0 |
| Código y tests (330 archivos) | 651 | 0 |
| Teoría (18 docs) | 436 | 0 |
| Teoría SDV-E (26 docs) | 1.466 | 0 |
| **Inglés (24 archivos)** | **42** | **517** |

**No es un empate: es una desviación.** El chino conserva VHV/SDV/TVI junto al
nombre chino (生命足迹向量（VHV）); solo el inglés sustituyó la sigla.

## Las dos opciones

### A — Canonizar (recomendada)

Dejar VHV/SDV/TVI como únicos nombres y corregir la traducción inglesa, con glosa
en inglés («vital footprint vector (VHV)»).

- **Coste medido**: 517 sustituciones en 437 líneas de los 24 archivos del libro
  inglés; 600 si se incluye el resto de su corpus (paper de `docs/media`, Zenodo,
  CHANGELOG). Tres renombres de archivo (`chapter_07_vfv`, `chapter_08_vdf_h`,
  `chapter_09_vdf_a`).
- **No mecánico a ciegas**: 71 encabezados que despliegan el nombre, 54 líneas con
  el nombre junto a la sigla, 12 apariciones de 9 nombres ad-hoc
  (`VDF-Hen/Hens/Cows/Pigs/Fish/Sheep/Ducks/As`), 2 notas de traductor y 1 tabla.
- **Riesgo**: erratas en fórmulas o tablas, y enlaces rotos por los renombres.
  Mitigación: tabla de mapeo cerrada + sustitución por palabra completa + revisión
  del diff + test que prohíba VFV/VDF/IVT en la traducción.

### B — Doble registro permanente

Aceptar dos vocabularios y mantener el mapa para siempre.

- **Coste hoy**: el mapa ya existe **tres veces y no coincide** (README inglés,
  nota del cap. 9.5, nota del cap. 16.5, que añade UEP/PIU). Para que no se pierda
  harían falta 7 sitios, de los cuales **faltan 4**.
- **Cobertura actual**: **0 de 121 tests** menciona VFV/VDF/IVT; ni el español, ni
  el chino, ni el código, ni la teoría ven esos nombres.
- **Crecimiento**: ~22 apariciones por capítulo; cada capítulo nuevo exige otra
  nota. El cap. 16.5 ya mezcla 51 inglesas con 7 canónicas.
- **Riesgo**: el mapa se queda viejo sin que nadie lo note, en 4 capas que no lo
  leen.

## Recomendación

**A**, con glosa inglesa. Solo el inglés se desvió (3.689 siglas canónicas frente a
517), y el coste es **una edición única** frente a un mapa permanente en 7 sitios
que hoy ningún test vigila.

## Lo que NO se toca en ninguna opción

- Los nombres chinos: son traducción, no renombre (conservan la sigla al lado).
- `SDV-S` y `SDV-E`: son nombres de estándar en el corpus y en el código
  (`SDV_S`, `docs/theory/SDV-E/`); sobreviven a las dos opciones.
- El texto de la nota de traductor de los capítulos 9.5 y 16.5: se reescribe solo
  si se elige A.

## Si se elige A, el orden de ejecución

1. Tabla de mapeo cerrada, aprobada por el director (esta página).
2. Sustitución por palabra completa, archivo por archivo, con el diff a la vista.
3. Los 71 encabezados y las 54 líneas con nombre desplegado, a mano.
4. Renombrar los tres archivos y **verificar sus enlaces** en índices y README.
5. Test guardián: `VFV|VDF|IVT|DDC|EHC|AET|SSI` no aparece en
   `traducciones/English/` salvo en la tabla histórica de esta decisión.
