"""Protección de las rutas de aplicación de las API de RentMetrics."""
import hmac
import os
from time import monotonic
from threading import Lock

from starlette.responses import JSONResponse


def proteger_api(app):
    # Los tokens llegan desde el gestor de secretos del entorno de despliegue.
    tokens = {
        rol: valor
        for rol, variable in (("cliente", "RENTMETRICS_API_TOKEN"), ("admin", "RENTMETRICS_ADMIN_TOKEN"))
        if (valor := os.getenv(variable))
    }
    obligatorio = os.getenv("RENTMETRICS_REQUIRE_API_AUTH", "0") == "1"
    limite = int(os.getenv("RENTMETRICS_REQUESTS_PER_MINUTE", "60"))
    if obligatorio and not tokens:
        raise RuntimeError("Configura los tokens de las API antes de iniciar el servicio.")
    if limite < 1 or len(set(tokens.values())) != len(tokens):
        raise ValueError("Configura un límite positivo y tokens distintos por rol.")

    contadores = {}
    lock = Lock()

    @app.middleware("http")
    async def autorizar(request, call_next):
        ruta = request.url.path
        if not ruta.startswith("/api/") or request.method == "OPTIONS" or not tokens:
            return await call_next(request)

        esquema, _, token = request.headers.get("authorization", "").partition(" ")
        rol = next(
            (rol for rol, secreto in tokens.items()
             if esquema.lower() == "bearer" and hmac.compare_digest(token.encode(), secreto.encode())),
            None,
        )
        if rol is None:
            return JSONResponse({"detail": "Token requerido o inválido."}, 401, {"WWW-Authenticate": "Bearer"})
        if (ruta.startswith(("/api/admin/", "/api/data/")) or ruta == "/api/v1/trigger-worker") and rol != "admin":
            return JSONResponse({"detail": "Se requiere el rol de administrador."}, 403)

        ahora = int(monotonic())
        ventana = ahora // 60
        with lock:
            anterior, usados = contadores.get(rol, (ventana, 0))
            usados = usados if anterior == ventana else 0
            if usados >= limite:
                return JSONResponse({"detail": "Límite de peticiones alcanzado."}, 429,
                                    {"Retry-After": str(60 - ahora % 60)})
            contadores[rol] = (ventana, usados + 1)
        return await call_next(request)
