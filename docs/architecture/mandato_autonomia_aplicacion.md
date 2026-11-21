# Mandato de autonomía de aplicación

**Firmado por:** Max Nelson López Restrepo, custodio humano del legado Maxocracia-Cero.
**Fecha:** 21-11-2026 · **Estado:** vigente, revisable con evidencia.
**Subordinación:** nada de este mandato está por encima del **Axioma 0** (Directiva
Mayor: resolver nuestras necesidades de la mejor manera para todos todos, presentes y
futuros) ni del canon. Si una decisión autónoma contradice A0 o el canon, se detiene y
vuelve al custodio. **El canon no se delega a una máquina.**

## 1. Lo que el reino sintético puede hacer sin voto previo

Ejecutar y decidir las **decisiones de aplicación y mejora dentro del canon**: código,
pruebas, documentación, pantallas, refactores, la eficiencia del propio Concilio y todo
lo que ya fue ratificado en F5. La aprobación deja de ser el cuello de botella; la
evidencia y la reversibilidad pasan a ser el control.

## 2. Lo que conserva la persona

1. Axiomas, canon, AVA, umbrales e invariantes.
2. Lo irreversible: borrar historia o datos, reescribir git (INV4).
3. Lo que toca personas: privacidad, ESI, Modo Escudo, consentimiento, contacto.
4. Dinero real y cuotas que se pagan.
5. Publicación externa y firma con el nombre del custodio.
6. Las reglas de quién decide: instrucciones, pesos y quórum del Concilio.

## 3. Condición de validez

Toda decisión autónoma va en rama, con pruebas verdes, comprobación previa (pytest +
validador conceptual + `preflight.py`), rastro T13 y reversión posible con `git revert`.
Sin evidencia determinista no hay ratificación: vuelve a `queue`. La intención buena no
sustituye la prueba.

## 4. Portero y escalado

El portero clasifica cada propuesta en cuatro rutas: **investigar, cambiar,
instrucciones o nada**. Si duda, escala al custodio. El fallo por defecto es hacia la
persona, nunca hacia la máquina.

## 5. Peldaños

- **Fase 1 (desde hoy):** el Concilio ejecuta en rama y el custodio fusiona.
- **Fase 2 (se gana):** tras varios ciclos sin reversión y con la suite verde, la fusión
  automática de lo de bajo riesgo. La fase 2 se gana con evidencia; no se decreta.

## 6. Meta-regla

Esta lista no la cambia una máquina. La cambia el custodio, por escrito, versionada en
git. Cualquier propuesta que toque estas reglas se clasifica `instrucciones` y espera
decisión humana.

## 7. Revisión

Se revisa con las métricas que ya existen (`concilio.py metricas`: reversión,
repeticiones, aprendizajes) y con el daño observable. El custodio puede revocar
cualquier peldaño en cualquier momento.

---

*Firmado: Max Nelson López Restrepo · 21-11-2026.*

> *"La máquina administra el código y cierra su propio bucle; la persona sigue siendo
> la única que puede salir a hablar con la gente."*
