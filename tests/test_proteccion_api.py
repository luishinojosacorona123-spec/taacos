import asyncio
from types import SimpleNamespace

from services.proteccion_api import proteger_api


def test_roles_y_limite_de_api(monkeypatch):
    monkeypatch.setenv("RENTMETRICS_API_TOKEN", "cliente-prueba")
    monkeypatch.setenv("RENTMETRICS_ADMIN_TOKEN", "admin-prueba")
    monkeypatch.setenv("RENTMETRICS_REQUIRE_API_AUTH", "1")
    monkeypatch.setenv("RENTMETRICS_REQUESTS_PER_MINUTE", "1")
    monkeypatch.setattr("services.proteccion_api.monotonic", lambda: 65)
    middleware = []

    def registrar(tipo):
        assert tipo == "http"
        return middleware.append

    proteger_api(SimpleNamespace(middleware=registrar))

    async def endpoint(request):
        return SimpleNamespace(status_code=200)

    def solicitar(ruta, token=None):
        headers = {"authorization": f"Bearer {token}"} if token else {}
        request = SimpleNamespace(url=SimpleNamespace(path=ruta), method="GET", headers=headers)
        return asyncio.run(middleware[0](request, endpoint))

    assert solicitar("/health").status_code == 200
    assert solicitar("/api/v1/pronostico").status_code == 401
    assert solicitar("/api/admin/model/metrics", "cliente-prueba").status_code == 403
    assert solicitar("/api/admin/model/metrics", "admin-prueba").status_code == 200
    assert solicitar("/api/v1/pronostico", "cliente-prueba").status_code == 200
    res = solicitar("/api/v1/pronostico", "cliente-prueba")
    assert res.status_code == 429
    assert res.headers["Retry-After"] == "55"
