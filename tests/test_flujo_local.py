import shutil
from datetime import timedelta
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from services.ingesta import database, main
from services.modelos import arima_forecaster
from services.modelos_api import main as modelos
from services.worker import cola, worker


def test_csv_local_actualiza_pronostico(tmp_path, monkeypatch):
    for env in ("AWS_S3_BUCKET", "AWS_SQS_QUEUE_URL"):
        monkeypatch.delenv(env, raising=False)
    monkeypatch.setenv("MODELOS_ACTUALIZAR_BITACORA", "1")

    for campo, carpeta in (("INBOX_DIR", "inbox"), ("DLQ_DIR", "dlq"), ("PROCESSING_DIR", "processing")):
        ruta = tmp_path / carpeta
        ruta.mkdir()
        monkeypatch.setattr(cola, campo, str(ruta))
    monkeypatch.setattr(main, "ROOT_DIR", str(tmp_path))
    monkeypatch.setattr(worker, "BASE_DIR", str(tmp_path))

    motor = create_engine(f"sqlite:///{tmp_path / 'demo.db'}")
    monkeypatch.setattr(database, "engine", motor)
    monkeypatch.setattr(database.SessionLocal, "kw", {**database.SessionLocal.kw, "bind": motor})
    database.Base.metadata.create_all(motor)

    bitacora = tmp_path / "clean" / "bitacora_diaria_portafolio_clean.csv"
    bitacora.parent.mkdir()
    shutil.copyfile(arima_forecaster.CLEAN_DATA_PATH, bitacora)
    monkeypatch.setattr(arima_forecaster, "CLEAN_DATA_PATH", str(bitacora))

    ingesta = TestClient(main.app)
    api_modelos = TestClient(modelos.app)
    uri = "/api/v1/pronostico?horizonte_dias=7"
    inicial = api_modelos.get(uri)
    assert inicial.status_code == 200, inicial.text
    fecha = pd.read_csv(bitacora)["fecha"].max()
    nuevo_dia = (pd.Timestamp(fecha) + timedelta(days=1)).date()
    columnas = "fecha,producto,unidades,precio_unitario,total\n"
    invalido = columnas + f"{nuevo_dia},Agua Dulce,10,215,2130\n"
    rechazo = ingesta.post("/api/v1/upload-csv", files={"file": ("lote.csv", invalido, "text/csv")})
    assert rechazo.status_code == 422
    datos = columnas + f"{nuevo_dia},Agua Dulce,10,215,2150\n"
    carga = ingesta.post("/api/v1/upload-csv", files={"file": ("lote.csv", datos, "text/csv")})
    assert carga.status_code == 202, carga.text
    lote = carga.json()["batch_id"]

    assert worker.procesar_un_ciclo_worker()["mensajes_procesados"] == 1
    with database.SessionLocal() as sesion:
        registro = sesion.query(database.OperacionDiariaModel).filter_by(ingesta_id=lote).one()
        assert registro.fecha == nuevo_dia
        assert registro.total == 2150
    assert str(nuevo_dia) in pd.read_csv(bitacora)["fecha"].values

    actualizado = api_modelos.get(uri)
    assert actualizado.status_code == 200, actualizado.text
    assert inicial.json()["predicciones"][0]["fecha"] == str(nuevo_dia)
    assert actualizado.json()["predicciones"][0]["fecha"] == str(nuevo_dia + timedelta(days=1))
