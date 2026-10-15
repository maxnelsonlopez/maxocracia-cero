# Backlog UX mundana — mejoras pequeñas verificadas (15-10-2026)

Backlog de mejoras "mundanas" de frontend/UI/UX: cosas pequeñas, medibles y
verificadas contra el código real (cada conteo es de grep, no de memoria).
Sirve de insumo a (a) las sesiones de agente (un item por hito, con test
guardián) y (b) al Concilio cuando el custodio le inyecte la directiva — el
mandato §5 del AGENDA ya pide mejoras; este documento les da candidatos
concretos sin alucinaciones.

**Gate de cualquier item de esta lista**: `npx tsc --noEmit` + `npm run build`
en `frontend/`, y que `tests/test_backlog_ux.py` quede verde (el test exige
que esta tabla **coincida con el código**: al migrar alerts, actualizar esta
tabla en el mismo commit).

## 1. `alert()` restantes por archivo (80 en total)

Los `alert()` nativos bloquean la interfaz y son hostiles en celular. El repo
ya tiene el patrón de reemplazo: **`Pregunta.tsx`** (M11, hoja inferior —
migrado 15-10 en los 3 usos de `window.prompt`/`window.confirm` que quedaban)
y los toasts/confeti de M15. Cada migración: `Toast` simple + este doc actualizado.

| alert() | Archivo |
|---:|---|
| 33 | `contracts/[id]/ContractDetailsClient.tsx` |
| 18 | `matching/page.tsx` |
| 10 | `micromax/page.tsx` |
| 9 | `contracts/builder/page.tsx` |
| 5 | `admin/users/page.tsx` |
| 2 | `vhv/calculator/page.tsx` |
| 2 | `admin/participants/page.tsx` |
| 1 | `participar/ParticiparClient.tsx` |
| **80** | **total** |

**Sugerencia de ataque**: crear `components/ui/Toast.tsx` (mensaje +
severidad, autoexpiración, sin bloquear) y migrar primero el archivo con más
`alert()` de cada página (errores de red → toast de error; éxitos → toast de
éxito). `ContractDetailsClient.tsx` concentra el 41%: migrarlo solo ya deja
la app mayoritariamente no-bloqueante.

## 2. `window.prompt` / `window.confirm` nativos — CERRADO (15-10-2026)

Los 3 usos que quedaban migraron a `Pregunta.tsx` (guardián: la columna
"prompt/confirm" del conteo de arriba debe quedar **fuera de esta tabla**
porque la tabla solo lista archivos con `alert()` — el test verifica
explícitamente que `window.prompt(` y `window.confirm(` no reaparezcan):

| Página | Uso | Migrado a |
|---|---|---|
| `contracts/[id]/ContractDetailsClient.tsx:338` | evidencia T13 de cumplimiento/incumplimiento | `Pregunta` con input |
| `contracts/builder/page.tsx:196` | confirmación de carga de plantilla | `Pregunta` confirmar |
| `admin/synthetic-sessions/page.tsx:326` | confirmación de revocación de sesión | `Pregunta` confirmar |

## 3. Otros items mundanos verificados (mapa + pendientes del handoff)

| # | Item | Fuente | Tamaño |
|---|---|---|---|
| 1 | **N+1 de `reply_count` en el foro** (COUNT GROUP BY + paginación por cursor) | pendiente #6 del handoff; `/foro` consume `/forum/posts` | medio |
| 2 | **CRUD admin parcial**: `/admin/participants` usa `/forms/participants`; interchange/followup/vhvproduct sin página propia | `mapa_frontend_ola4.md` §3 | decisión de producto |
| 3 | **Oráculos síncronos (120 s) → colas/async** cuando el parlamento vote de verdad | pendiente #6 del handoff | grande (no mundano) |
| 4 | **Monitor con aviso al celular** (Healthchecks) para `start.maxocracia.com` | jornada 22–26/09 archivada | ops |

## Cómo regenerar el conteo (PowerShell)

```powershell
Get-ChildItem frontend\app -Recurse -Filter *.tsx | ForEach-Object {
  $t = [IO.File]::ReadAllText($_.FullName)
  $a = [regex]::Matches($t, '\balert\(').Count
  $p = [regex]::Matches($t, 'window\.(prompt|confirm)\(').Count
  if ($a -or $p) { "$a`t$p`t$($_.FullName)" }
}
```
