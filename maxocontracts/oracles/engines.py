"""
Registro de motores LLM para oráculos — proveedores intercambiables (Concilio).

Contrato OpenAI-compatible: `{base_url}/chat/completions`.

Cada motor se resuelve desde variables de entorno con el patrón
`{PROVIDER}_API_KEY` / `{PROVIDER}_BASE_URL` / `{PROVIDER}_MODEL`
(mismos nombres que ya usan `voting_oracle.py`, `live_oracle.py` y
`plataforma_educativa/app/score_engine.py`), de modo que añadir un
proveedor gratuito no reescribe nada: solo se registra y se configuran
sus variables.

Degradación elegante (canon: el proveedor es intercambiable, el fallo del
proveedor no es un fallo del sistema — `administracion_humano_sintetica.md`
§7): `available_engines()` solo incluye motores con clave configurada y
`chain_call()` intenta en orden, devolviendo el texto del primero que
responda junto con su par (engine, model) — la firma T13 del análisis que
produjo el resultado.

Diseño: `docs/architecture/concilio_oraculos_sinteticos_piloto.md` (§5).
"""

import json
import logging
import os
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple

import requests

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 120
DEFAULT_MAX_TOKENS = 4000

# HTTPs que merecen reintento (cuota, sobrecarga, picos transitorios)
RETRYABLE_STATUS = {429, 500, 502, 503, 529}


class EngineError(RuntimeError):
    """El motor (proveedor) falló: red, HTTP o respuesta ilegible."""


@dataclass
class EngineConfig:
    """Configuración resuelta de un motor LLM (OpenAI-compatible)."""

    name: str
    api_key: str
    base_url: str
    model: str
    json_mode: bool = True
    timeout: int = DEFAULT_TIMEOUT
    model_alternatives: Tuple[str, ...] = ()

    def endpoint(self) -> str:
        return f"{self.base_url.rstrip('/')}/chat/completions"


# Registro canónico de motores: qué variables de entorno y qué defaults.
ENGINE_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "nvidia": {
        "api_key_env": "NVIDIA_NIM_API_KEY",
        "base_url_env": "NVIDIA_NIM_BASE_URL",
        "model_env": "NVIDIA_NIM_MODEL",
        "default_base_url": "https://integrate.api.nvidia.com/v1",
        # deepseek-v4-flash-0731 devolvió 410 Gone el 13-10 (EOL desde
        # 09-21); el sucesor v4.1-flash no sirve para esta cuenta NIM
        # (404 "not found for account" en coder-6.7b, timeout en v4.1).
        # nemotron-super-120b verificado vivo el 13-10 (1s) y es también
        # :free en OpenRouter — misma calidad en ambos proveedores.
        "default_model": "nvidia/nemotron-3-super-120b-a12b",
        # NIM free es errático (timeouts de 120s observados el 15-10):
        # 60s corta el estancamiento por llamada a la mitad y la cadena
        # pasa a DeepSeek/u otro motor sin perder el ciclo.
        "default_timeout": 60,
        "json_mode": True,
    },
    "openrouter": {
        "api_key_env": "OPENROUTER_API_KEY",
        "base_url_env": "OPENROUTER_BASE_URL",
        "model_env": "OPENROUTER_MODEL",
        "default_base_url": "https://openrouter.ai/api/v1",
        "default_model": "nvidia/nemotron-3-ultra-550b-a55b:free",
        # Los modelos :free de OpenRouter ROTAN y se retiran sin aviso (09-09:
        # glm-4.5-air:free respondió 404 "unavailable for free"; 15-09-2026:
        # deepseek-r1-0528:free y qwen3.6-plus:free también cayeron). Lista
        # vigente según https://openrouter.ai/collections/free-models (09-2026).
        # La cadena prueba alternativas gratuitas y deja la config con la que
        # respondió. Límites free: 20 RPM; 50/día sin créditos, 1000/día con
        # 10+ créditos (docs/api-reference/limits). Cada 404/429 fallido TAMBIÉN
        # consume cuota: por eso la lista prioriza modelos vivos y el ciclo
        # pausa entre llamadas (CONCILIO_PAUSA_SEGUNDOS).
        "model_alternatives": (
            "nvidia/nemotron-3-super-120b-a12b:free",
            "nvidia/nemotron-3.5-lightning:free",
            "poolside/laguna-s-2.1:free",
            "thinkingmachines/inkling:free",
            "cohere/north-mini-code:free",
            "openrouter/free",
        ),
        "json_mode": True,
    },
    "deepseek": {
        "api_key_env": "DEEPSEEK_API_KEY",
        "base_url_env": "DEEPSEEK_BASE_URL",
        "model_env": "DEEPSEEK_MODEL",
        "default_base_url": "https://api.deepseek.com",
        "default_model": "deepseek-chat",
        "json_mode": True,
    },
    "local": {
        "api_key_env": "LOCAL_ORACLE_API_KEY",
        "base_url_env": "LOCAL_ORACLE_BASE_URL",
        "model_env": "LOCAL_ORACLE_MODEL",
        "default_base_url": "http://localhost:1337/v1",
        "default_model": "Qwen3-8B-Q4_K_M",
        "json_mode": False,
    },
}

# Orden preferido de la cadena (decisión del custodio 15-09-2026, temporal:
# OpenRouter principal mientras no hay ingresos para recargar DeepSeek
# —antes 09-09: DeepSeek principal—. Los gratuitos rotan y a veces caen,
# y la cadena los releva con la firma T13 del motor que respondió).
# Se puede forzar sin tocar código con CONCILIO_ENGINE_ORDER.
DEFAULT_ORDER: Tuple[str, ...] = ("openrouter", "nvidia", "deepseek", "local")

# Límites de los modelos :free de OpenRouter (docs/api-reference/limits):
# 20 req/min siempre; 50 req/día sin créditos, 1000/día con 10+ créditos.
# Un ciclo F0-F2 son 10 llamadas (5 firmas + 5 votos) + 3 de F4: cabe en la
# cuota free con 1 ciclo/día, siempre que no se queme cuota en reintentos.
OPENROUTER_FREE_RPM = 20
OPENROUTER_FREE_RPD_SIN_CREDITOS = 50
OPENROUTER_FREE_RPD_CON_CREDITOS = 1000

# --- Lista :free en vivo ----------------------------------------------------
# OpenRouter retira sus modelos :free sin aviso (podas documentadas: 09-09
# glm-4.5-air, 15-09 deepseek-r1/qwen3.6, 13-10 nemotron degradado). La API
# pública /api/v1/models (sin auth) devuelve la lista vigente: con ella la
# rotación prueba modelos vivos en vez de la lista estática que se pudre en
# ENGINE_DEFAULTS. Best-effort: si no hay red manda el cache y, en último
# término, la lista estática — nunca lanza.

OPENROUTER_FREE_URL = "https://openrouter.ai/api/v1/models"
FREE_CACHE_TTL_SECONDS = 6 * 3600  # 6h cubre varios ciclos/día
_FREE_CACHE_DEFAULT = os.path.join("scratch", "concilio", "openrouter_free.json")
# Clasificadores no votan: safety/embed/guard terminan en :free pero no razonan
_FREE_EXCLUIR = ("embed", "safety", "guard")

# Memo en proceso: los ciclos arrancan proceso nuevo, así que el archivo manda.
_FREE_MEMO: Dict[str, Any] = {"ts": 0.0, "models": []}


def _parsear_free(data: Any) -> List[str]:
    """Ids :free aptos para votar, con más contexto primero."""
    if not isinstance(data, list):
        return []
    filas: List[Tuple[str, int]] = []
    for m in data:
        if not isinstance(m, dict):
            continue
        mid = str(m.get("id") or "")
        if not mid.endswith(":free"):
            continue
        if any(p in mid.lower() for p in _FREE_EXCLUIR):
            continue
        try:
            ctx = int(m.get("context_length") or 0)
        except (TypeError, ValueError):
            ctx = 0
        filas.append((mid, ctx))
    filas.sort(key=lambda t: (-t[1], t[0]))
    return [mid for mid, _ in filas]


def _traer_free_data() -> Any:
    """GET a la API pública de OpenRouter (sin auth, timeout corto)."""
    resp = requests.get(OPENROUTER_FREE_URL, timeout=10)
    resp.raise_for_status()
    data = resp.json().get("data")
    if not isinstance(data, list):
        raise ValueError("respuesta de /models sin campo data")
    return data


def _cache_libre(env: Optional[Mapping[str, str]] = None) -> str:
    entorno = env if env is not None else os.environ
    return (entorno.get("OPENROUTER_FREE_CACHE") or "").strip() or _FREE_CACHE_DEFAULT


def _leer_cache(ruta: str) -> Optional[List[str]]:
    try:
        with open(ruta, "r", encoding="utf-8") as fh:
            modelos = json.load(fh).get("models")
        return [str(m) for m in modelos] if isinstance(modelos, list) and modelos else None
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def _escribir_cache(ruta: str, modelos: List[str]) -> None:
    try:
        os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as fh:
            json.dump({"fetched_at": time.time(), "models": modelos}, fh, ensure_ascii=False)
    except OSError as exc:  # el cache es opcional: mejor seguir sin él
        logger.debug("no se pudo escribir cache :free (%s): %s", ruta, exc)


def fetch_openrouter_free(
    env: Optional[Mapping[str, str]] = None,
    fetcher: Optional[Callable[[], Any]] = None,
    ttl: float = FREE_CACHE_TTL_SECONDS,
) -> List[str]:
    """Ids :free vigentes de OpenRouter. Nunca lanza.

    Prioridad: memo del proceso → cache de archivo fresco (TTL) → API
    pública → cache viejo (degradado) → lista estática (última red).
    """
    ahora = time.time()
    if _FREE_MEMO["models"] and ahora - float(_FREE_MEMO["ts"]) < ttl:
        return list(_FREE_MEMO["models"])

    ruta = _cache_libre(env)
    vigente: Optional[List[str]] = None
    fresco = False
    vigente = _leer_cache(ruta)
    if vigente:
        try:
            fresco = (ahora - os.path.getmtime(ruta)) < ttl
        except OSError:
            fresco = False
        if fresco:
            _FREE_MEMO.update(ts=ahora, models=vigente)
            return list(vigente)

    try:
        modelos = _parsear_free((fetcher or _traer_free_data)())
        if modelos:
            _escribir_cache(ruta, modelos)
            _FREE_MEMO.update(ts=ahora, models=modelos)
            return list(modelos)
    except Exception as exc:  # red caída o cuerpo raro: degradar, nunca romper
        logger.warning("lista :free de OpenRouter no disponible: %s", exc)

    if vigente:  # cache viejo > lista estática (que ya se pudo podar)
        _FREE_MEMO.update(ts=ahora, models=vigente)
        return list(vigente)
    return list(ENGINE_DEFAULTS["openrouter"].get("model_alternatives", ()))


def refresh_openrouter_free(
    env: Optional[Mapping[str, str]] = None,
    fetcher: Optional[Callable[[], Any]] = None,
    ttl: float = FREE_CACHE_TTL_SECONDS,
) -> List[str]:
    """Actualiza `ENGINE_DEFAULTS["openrouter"]["model_alternatives"]` con la
    lista :free vigente (la estática queda de red de seguridad al final).

    El CLI la llama al inicio de cada ciclo; `resolve_engine()` lee
    ENGINE_DEFAULTS después, así que la rotación del ciclo sale viva.
    """
    vivas = fetch_openrouter_free(env=env, fetcher=fetcher, ttl=ttl)
    estaticas = tuple(ENGINE_DEFAULTS["openrouter"].get("model_alternatives", ()))
    unidas = tuple(dict.fromkeys([*vivas, *estaticas]))
    if vivas and unidas != estaticas:
        ENGINE_DEFAULTS["openrouter"]["model_alternatives"] = unidas
        logger.info("rotación :free refrescada (%d vivas, %d total)", len(vivas), len(unidas))
    return vivas


def resolve_engine(
    name: str, env: Optional[Mapping[str, str]] = None
) -> Optional[EngineConfig]:
    """Resuelve un motor desde el entorno; None si falta su API key."""
    spec = ENGINE_DEFAULTS.get(name)
    if spec is None:
        return None
    entorno: Mapping[str, str] = env if env is not None else os.environ
    api_key = (entorno.get(spec["api_key_env"]) or "").strip()
    if not api_key:
        return None
    base_url = entorno.get(spec["base_url_env"]) or spec["default_base_url"]
    model = entorno.get(spec["model_env"]) or spec["default_model"]
    timeout = int(spec.get("default_timeout") or DEFAULT_TIMEOUT)
    try:
        timeout = int(entorno.get(f"{name.upper()}_TIMEOUT") or timeout)
    except (TypeError, ValueError):
        pass
    return EngineConfig(
        name=name,
        api_key=api_key,
        base_url=base_url,
        model=model,
        json_mode=bool(spec["json_mode"]),
        timeout=timeout,
        model_alternatives=tuple(spec.get("model_alternatives", ())),
    )


def available_engines(
    env: Optional[Dict[str, str]] = None, order: Optional[Tuple[str, ...]] = None
) -> List[EngineConfig]:
    """Motores listos para usar, en el orden de la cadena."""
    order = order if order is not None else DEFAULT_ORDER
    engines = []
    for name in order:
        cfg = resolve_engine(name, env=env)
        if cfg is not None:
            engines.append(cfg)
    return engines


def _retry_after_seconds(resp: Any, default: float = 0.0) -> float:
    """Segundos de espera que pide el proveedor (header Retry-After).

    OpenRouter devuelve 429 con `Retry-After` (y `X-RateLimit-Reset` en los
    límites de plataforma). Best-effort: cualquier valor ilegible → default.
    """
    try:
        headers = getattr(resp, "headers", None) or {}
        raw = (
            headers.get("Retry-After", "")
            or headers.get("retry-after", "")
            or headers.get("X-RateLimit-Reset", "")
        )
        return max(0.0, float(str(raw).strip().split(",")[0]))
    except (TypeError, ValueError, AttributeError):
        return default


def _request_headers(cfg: EngineConfig) -> Dict[str, str]:
    """Cabeceras por motor. OpenRouter recomienda HTTP-Referer + X-Title."""
    headers = {
        "Authorization": f"Bearer {cfg.api_key}",
        "Content-Type": "application/json",
    }
    if cfg.name == "openrouter":
        ref = (
            os.environ.get("OPENROUTER_SITE_URL") or "https://localhost/maxocracia"
        ).strip()
        title = (
            os.environ.get("OPENROUTER_APP_TITLE") or "Maxocracia-Concilio"
        ).strip()
        if ref:
            headers["HTTP-Referer"] = ref
        if title:
            headers["X-Title"] = title
    return headers


def call_engine(
    cfg: EngineConfig,
    messages: List[Dict[str, str]],
    temperature: float = 0.2,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    want_json: bool = False,
    timeout: Optional[int] = None,
    max_retries: int = 2,
    backoff_seconds: float = 2.0,
) -> str:
    """Una llamada a un motor. Devuelve el texto de la primera elección.

    Reintenta con backoff ante errores transitorios (429/5xx, incluido el
    529 "Service temporarily overloaded" observado en NVIDIA NIM) y ante
    fallos de conexión. En 429 honra `Retry-After`. Rota a la siguiente
    alternativa cuando el modelo está retirado (404 con mensaje de retiro,
    o 410 Gone de modelos EOL) y cuando la respuesta 200 viene sin
    estructura `choices` (prosa de un :free degradado); en OpenRouter los
    límites free son por cuenta, pero repartir entre modelos evita el
    model-level throttling del proveedor. Lanza EngineError al agotar los
    intentos; la firma externa (engine, model) la reporta el llamador.
    """
    payload: Dict[str, Any] = {
        "model": cfg.model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    # response_format solo en motores que lo soportan (el patrón local reintenta
    # sin él; aquí se evita enviarlo cuando el motor lo declara inseguro).
    if want_json and cfg.json_mode:
        payload["response_format"] = {"type": "json_object"}
    headers = _request_headers(cfg)

    last_error: Optional[str] = None
    alternatives = list(cfg.model_alternatives)
    extra_tries = len(alternatives)
    for attempt in range(max_retries + 1 + extra_tries):
        if attempt:
            time.sleep(backoff_seconds * attempt)
        try:
            resp = requests.post(
                cfg.endpoint(),
                json=payload,
                headers=headers,
                timeout=timeout or cfg.timeout,
            )
        except requests.RequestException as exc:
            last_error = f"[{cfg.name}] no se pudo contactar: {exc}"
            logger.warning("%s (intento %d/%d)", last_error, attempt, max_retries)
            continue
        # Modelo retirado/cambiado (OpenRouter :free rota sin aviso; NIM
        # devuelve 410 Gone con modelos EOL — 13-10: deepseek-v4-flash-0731,
        # muerto desde 09-21): probar la siguiente alternativa y actualizar
        # cfg.model — así la firma T13 posterior sigue siendo la verdad del
        # motor que respondió.
        if resp.status_code in (404, 410) and alternatives:
            body = resp.text.lower()
            if resp.status_code == 410 or (
                "unavailable" in body or "not found" in body or "model" in body
            ):
                nuevo = alternatives.pop(0)
                logger.warning(
                    "[%s] modelo %s retirado (HTTP %s: %s); probando %s",
                    cfg.name,
                    cfg.model,
                    resp.status_code,
                    resp.text[:120],
                    nuevo,
                )
                cfg.model = nuevo
                payload["model"] = nuevo
                continue
        if resp.status_code in RETRYABLE_STATUS:
            espera = _retry_after_seconds(resp)
            last_error = f"[{cfg.name}] HTTP {resp.status_code}: {resp.text[:200]}"
            if attempt < max_retries:
                logger.warning(
                    "%s (intento %d/%d)", last_error, attempt + 1, max_retries
                )
                if espera:
                    time.sleep(min(espera, 60.0))
                continue
            # Reintentos del mismo modelo agotados: en OpenRouter se rota al
            # siguiente :free (cada 429/5xx fallido también consume cuota
            # diaria: no tiene sentido insistir en el mismo modelo caído).
            if alternatives:
                nuevo = alternatives.pop(0)
                logger.warning(
                    "[%s] %s persistente; rotando %s -> %s",
                    cfg.name,
                    resp.status_code,
                    cfg.model,
                    nuevo,
                )
                cfg.model = nuevo
                payload["model"] = nuevo
                if espera:
                    time.sleep(min(espera, 60.0))
                continue
            raise EngineError(last_error)
        if resp.status_code != 200:
            raise EngineError(
                f"[{cfg.name}] HTTP {resp.status_code}: {resp.text[:200]}"
            )
        try:
            data = resp.json()
            return str(data["choices"][0]["message"]["content"] or "")
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            # 200 con cuerpo sin estructura (prosa/HTML de un :free degradado
            # — 13-10: nemotron-3-ultra devolvió cuerpo sin `choices` y eso
            # mataba el ciclo entero). Rota a la siguiente alternativa; sin
            # alternativas, reintenta el mismo (transitorio) y solo lanza
            # al agotar los intentos.
            last_error = f"[{cfg.name}] respuesta ilegible: {exc}"
            if alternatives:
                nuevo = alternatives.pop(0)
                logger.warning(
                    "%s (modelo %s); probando %s", last_error, cfg.model, nuevo
                )
                cfg.model = nuevo
                payload["model"] = nuevo
                continue
            if attempt < max_retries:
                logger.warning(
                    "%s (intento %d/%d)", last_error, attempt + 1, max_retries
                )
                continue
            raise EngineError(last_error) from exc
    raise EngineError(last_error or f"[{cfg.name}] sin respuesta")


def chain_call(
    system: str,
    user: str,
    env: Optional[Dict[str, str]] = None,
    order: Optional[Tuple[str, ...]] = None,
    want_json: bool = False,
    temperature: float = 0.2,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    timeout: Optional[int] = None,
    max_retries: int = 2,
) -> Tuple[str, EngineConfig]:
    """Prueba los motores disponibles en orden y devuelve (texto, motor usado).

    La identidad del motor (name/model) es la firma T13 del resultado:
    el llamador debe persistirla junto al análisis. `max_retries` acota los
    reintentos por motor (el fallback del Concilio usa 1: cada intento de
    120s en un proveedor caído alarga el ciclo minutos).
    """
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    engines = available_engines(env=env, order=order)
    if not engines:
        raise EngineError("Ningún motor configurado (faltan API keys)")
    errors = []
    for cfg in engines:
        try:
            text = call_engine(
                cfg,
                messages,
                temperature=temperature,
                max_tokens=max_tokens,
                want_json=want_json,
                timeout=timeout,
                max_retries=max_retries,
            )
            logger.info(
                "motor %s/%s respondió (%d chars)", cfg.name, cfg.model, len(text)
            )
            return text, cfg
        except EngineError as exc:
            errors.append(str(exc))
            logger.warning("motor %s falló, siguiente: %s", cfg.name, exc)
    raise EngineError("Todos los motores fallaron: " + " | ".join(errors))
