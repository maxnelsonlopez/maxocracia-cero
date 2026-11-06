import os

from flask import Flask, request

from .limiter import init_limiter
from .utils import close_db, init_db


def _dotform_to_dirform(path: str):
    """Convierte una ruta de payload RSC en forma de puntos a la forma
    de directorios usada por la exportación estática de Next.js.

    Ejemplos:
      admin/network/__next.admin.network.txt  -> admin/network/__next.admin/network.txt
      admin/network/__next.admin.network.__PAGE__.txt
        -> admin/network/__next.admin/network/__PAGE__.txt
      micromax/__next.micromax.txt            -> micromax/__next.micromax.txt

    Devuelve siempre barras "/" (independiente del sistema operativo).
    """
    head, _, tail = path.rpartition("/")
    if not tail.startswith("__next.") or not tail.endswith(".txt"):
        return None
    segments = tail[len("__next.") : -len(".txt")].split(".")
    if not segments:
        return None
    first, rest = segments[0], segments[1:]
    parts = [head] if head else []
    parts.append(f"__next.{first}")
    parts.extend(rest)
    return "/".join(parts) + ".txt"


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DATABASE"] = db_path or os.path.join(
        os.path.dirname(__file__), "..", "comun.db"
    )
    # Fail-closed: en producción la SECRET_KEY no puede caer a un fallback
    # conocido (con ella se firman JWTs e invitaciones). Fuera de producción
    # el fallback de desarrollo mantiene la conveniencia documentada.
    secret_key = os.environ.get("SECRET_KEY")
    if not secret_key:
        if os.environ.get("FLASK_ENV") == "production":
            raise RuntimeError(
                "ERROR DE SEGURIDAD: SECRET_KEY no definida en producción. "
                "Defínela en el entorno antes de crear la aplicación."
            )
        secret_key = "dev-secret"
    app.config["SECRET_KEY"] = secret_key

    # Cookies de sesión (Flask-Admin usa session): nunca en claro ni en
    # peticiones cruzadas. Secure solo en producción para no romper el
    # desarrollo local sobre http://localhost.
    is_production = os.environ.get("FLASK_ENV") == "production"
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=is_production,
    )

    # Proxy inverso (cloudflared/Cloudflare): con TRUST_PROXY=1 se confía en
    # exactamente un salto (X-Forwarded-For / X-Forwarded-Proto). Así el
    # rate limiting ve la IP real (CF-Connecting-IP) y no la de cloudflared.
    # NO activar si la app queda expuesta sin proxy delante.
    if os.environ.get("TRUST_PROXY") == "1":
        from werkzeug.middleware.proxy_fix import ProxyFix

        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    # Inicializar rate limiter
    init_limiter(app)

    # Narrador humano de la actividad (terminal; silenciable con LOG_HUMANO=0)
    from .actividad import init_actividad

    init_actividad(app)

    # Logging JSON sanitizado (plan de seguridad §3.4) — opt-in en producción
    if os.environ.get("LOG_JSON") == "1":
        from .logging_config import setup_json_logging

        setup_json_logging()

    # Tope de cuerpo por petición: un JSON de 8 MB es un error del cliente, no
    # una razón para que el proceso se quede sin memoria. Configurable por
    # despliegue (MAX_CONTENT_MB) para formularios con adjuntos.
    app.config["MAX_CONTENT_LENGTH"] = (
        int(os.environ.get("MAX_CONTENT_MB", "8") or 8) * 1024 * 1024
    )

    # Permitir CORS en desarrollo y para el dev server de Next.js
    from flask_cors import CORS

    origenes = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        os.environ.get("FRONTEND_URL", ""),
    ]
    CORS(
        app,
        supports_credentials=True,
        origins=[origen for origen in origenes if origen],
    )

    # Inicializar SQLAlchemy y Admin
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + app.config["DATABASE"]
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    from .extensions import db

    db.init_app(app)

    from .admin import init_admin

    init_admin(app)

    # register teardown
    app.teardown_appcontext(close_db)

    # initialize database if not exists
    if not os.path.exists(app.config["DATABASE"]):
        with app.app_context():
            init_db(app)
    else:
        # Migración segura de BDs existentes: el schema es idempotente
        # (CREATE ... IF NOT EXISTS / INSERT OR IGNORE), así que re-ejecutarlo
        # crea las tablas nuevas (votación, parlamento, guía, ledger del
        # oráculo) sin tocar los datos existentes.
        with app.app_context():
            init_db(app)

    # register blueprints
    from .arrivals import arrivals_bp
    from .auth import bp as auth_bp
    from .bridge_b import bridge_bp
    from .contracts_bp import contracts_bp, init_contracts_metrics_tables
    from .edu_bridge_bp import edu_bridge_bp, init_edu_bridge_tables
    from .forms_bp import forms_bp
    from .forms_manager import init_multi_offers_needs_tables
    from .forum_bp import forum_bp, init_forum_tables
    from .groups_bp import groups_bp, init_groups_tables
    from .guide_bp import guide_bp, init_guide_tables
    from .inbox import inbox_bp
    from .interchanges import bp as interchanges_bp
    from .maxo_bp import bp as maxo_bp
    from .micromax import init_micromax_tables
    from .micromax_bp import micromax_bp
    from .parties_bp import parties_bp
    from .protection_bp import protection_bp
    from .reputation_bp import bp as reputation_bp
    from .resources_bp import bp as resources_bp
    from .stripe_integration import stripe_bp
    from .subscriptions import init_subscription_tables, subscriptions_bp
    from .synthetic_sessions import (
        init_synthetic_session_tables,
        synthetic_sessions_bp,
    )
    from .tvi_bp import tvi_bp
    from .users import bp as users_bp
    from .verifier_bp import verifier_bp
    from .vhv_bp import vhv_bp
    from .voting_bp import voting_bp
    from .workshops_bp import init_workshops_tables, workshops_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(interchanges_bp)
    app.register_blueprint(reputation_bp)
    app.register_blueprint(resources_bp)
    app.register_blueprint(maxo_bp)
    app.register_blueprint(vhv_bp)
    app.register_blueprint(tvi_bp)
    app.register_blueprint(forms_bp)
    app.register_blueprint(contracts_bp)
    app.register_blueprint(parties_bp)
    app.register_blueprint(protection_bp)
    app.register_blueprint(verifier_bp)
    app.register_blueprint(bridge_bp)
    app.register_blueprint(arrivals_bp)
    app.register_blueprint(stripe_bp)
    app.register_blueprint(subscriptions_bp)
    app.register_blueprint(micromax_bp)
    app.register_blueprint(voting_bp)
    app.register_blueprint(synthetic_sessions_bp)

    app.register_blueprint(guide_bp)
    app.register_blueprint(inbox_bp)
    app.register_blueprint(forum_bp)
    app.register_blueprint(workshops_bp)
    app.register_blueprint(groups_bp)
    app.register_blueprint(edu_bridge_bp)

    # Inicializar tablas específicas si no existen
    init_subscription_tables(app)
    init_micromax_tables(app)
    init_multi_offers_needs_tables(app)
    init_contracts_metrics_tables(app)
    init_guide_tables(app)
    init_forum_tables(app)
    init_workshops_tables(app)
    init_groups_tables(app)
    init_edu_bridge_tables(app)
    init_synthetic_session_tables(app)

    # placeholder imports to ensure modules loaded
    # other optional blueprints can be imported here

    # HTTPS forzado (opt-in de producción): waitress no habla TLS, el
    # frontend lo termina un proxy inverso; X-Forwarded-Proto dice el
    # esquema real que vio el proxy. Actívalo con FORCE_HTTPS=1.
    @app.before_request
    def force_https():
        if (
            os.environ.get("FORCE_HTTPS") == "1"
            and request.headers.get("X-Forwarded-Proto", "http") != "https"
        ):
            from flask import redirect

            return redirect(request.url.replace("http://", "https://", 1), code=308)
        return None

    # Add security headers
    @app.after_request
    def add_security_headers(response):
        # print("DEBUG: Aplicando cabeceras de seguridad...")
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

        # Content Security Policy. El WebSocket de localhost y eval solo
        # existen en desarrollo (HMR de Next.js); en producción la exportación
        # estática no los necesita (verificado: sin eval/new Function en los
        # chunks) y se los niega. 'unsafe-inline' es inevitable: Next inyecta
        # el bootstrap RSC inline en cada HTML exportado.
        connect_src = "'self' https://api.stripe.com"
        script_src = "'self' 'unsafe-inline'"
        if os.environ.get("FLASK_ENV") != "production":
            connect_src += " ws://localhost:* wss://localhost:*"
            script_src += " 'unsafe-eval'"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            f"script-src {script_src}; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "img-src 'self' data: blob: https:; "
            "font-src 'self' data: https://fonts.gstatic.com; "
            f"connect-src {connect_src}; "
            "object-src 'none'; base-uri 'self'; frame-ancestors 'none'; "
            "form-action 'self';"
        )

        # Strict Transport Security: siempre en tests, y en producción cuando
        # el proxy confirma HTTPS (X-Forwarded-Proto con ProxyFix) o cuando la
        # petición llega por el borde de Cloudflare (CF-Connecting-IP, que solo
        # el túnel inyecta). Los navegadores ignoran HSTS servido por http.
        if (
            request.is_secure
            or app.config.get("TESTING", False)
            or request.headers.get("CF-Connecting-IP")
        ):
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )

        return response

    # Serve Next.js SPA
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def catch_all(path):
        from flask import jsonify, send_from_directory
        from werkzeug.exceptions import MethodNotAllowed, NotFound

        dist_dir = os.path.join(os.path.dirname(__file__), "static", "dist")

        # 1. Intentar servir el archivo exacto (ej: /_next/static/..., .txt, .js, etc.)
        target_path = os.path.join(dist_dir, path)
        if os.path.exists(target_path) and not os.path.isdir(target_path):
            return send_from_directory(dist_dir, path)

        # 1b. Payloads RSC de segmentos en forma de puntos (navegación cliente de Next).
        # La exportación estática los escribe como directorios (__next.admin/network.txt)
        # pero el router los solicita como __next.admin.network.txt.
        if "__next." in path and path.endswith(".txt"):
            dot_path = _dotform_to_dirform(path)
            if dot_path and os.path.exists(os.path.join(dist_dir, dot_path)):
                return send_from_directory(dist_dir, dot_path)

        # 2. Intentar servir .html si existe (ej: /upgrade -> upgrade.html)
        html_file = f"{path}.html"
        if os.path.exists(os.path.join(dist_dir, html_file)):
            return send_from_directory(dist_dir, html_file)

        # 3. Intentar servir index.html en la carpeta (ej: /admin/sdv -> admin/sdv/index.html)
        folder_index = os.path.join(path, "index.html")
        if os.path.exists(os.path.join(dist_dir, folder_index)):
            return send_from_directory(dist_dir, folder_index)

        # 4. Check if the path matches a registered backend route but with a different method.
        from werkzeug.routing import Map, Rule

        non_catch_all_rules = [
            Rule(rule.rule, methods=rule.methods, endpoint=rule.endpoint)
            for rule in app.url_map.iter_rules()
            if rule.endpoint != "catch_all" and rule.endpoint != "static"
        ]
        temp_map = Map(non_catch_all_rules)
        temp_adapter = temp_map.bind_to_environ(request.environ)
        try:
            temp_adapter.match()
        except MethodNotAllowed as e:
            # Re-raise to let Flask handle the 405 error
            raise e
        except NotFound:
            # Not matched by any registered route.
            pass

        # 5. Si llegamos aquí y el path coincide con un prefijo de API conocido,
        # devolvemos un 404 real en lugar del SPA.
        backend_prefixes = [
            "auth/",
            "api/",
            "subscriptions/",
            "forms/",
            "contracts/",
            "vhv/",
            "tvi/",
            "users/",
            "interchanges/",
            "stripe/",
            "reputation/",
            "resources/",
            "micromax/",
        ]
        if any(path.startswith(pref) for pref in backend_prefixes):
            return jsonify({"error": f"Endpoint '{path}' no encontrado"}), 404

        # 6. SPA Fallback: Servir el index.html principal para que Next.js router tome control
        if not app.config.get("TESTING") and os.path.exists(
            os.path.join(dist_dir, "index.html")
        ):
            return send_from_directory(dist_dir, "index.html")

        return jsonify({"error": f"Endpoint '{path}' no encontrado"}), 404

    @app.errorhandler(404)
    def handle_not_found(e):
        # Si algo llega aquí es porque no coincidió con NINGUNA ruta (ni el catch_all)
        # o porque algún blueprint hizo abort(404)
        from flask import jsonify

        if request.path.startswith("/api/"):
            return jsonify({"error": "API route not found"}), 404
        # Re-intentar catch_all para ver si es una ruta de Next.js
        return catch_all(request.path.lstrip("/"))

    @app.route("/favicon.ico")
    def favicon():
        from flask import Response

        return Response(status=204)

    return app
