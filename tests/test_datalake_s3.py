import io

import boto3
import pandas as pd
import pytest

moto = pytest.importorskip("moto")

from services import datalake_s3


@pytest.fixture
def s3(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-2")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "prueba")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "prueba")
    with moto.mock_aws():
        cliente = boto3.client("s3", region_name="us-east-2")
        cliente.create_bucket(
            Bucket="lago", CreateBucketConfiguration={"LocationConstraint": "us-east-2"}
        )
        monkeypatch.setattr(datalake_s3, "cliente_s3", lambda: cliente)
        monkeypatch.setenv("AWS_S3_BUCKET", "lago")
        yield cliente


def _leer(cliente):
    cuerpo = cliente.get_object(Bucket="lago", Key=datalake_s3.CLAVE_CONSOLIDADO)["Body"].read()
    return pd.read_csv(io.BytesIO(cuerpo))


def test_anexar_crea_y_une_sin_duplicar(s3):
    base = pd.DataFrame({"fecha": ["2026-09-29", "2026-09-30"], "producto": ["A", "A"], "total": [1, 2]})
    assert datalake_s3.anexar_a_consolidado(base, "lago") == 2

    lote = pd.DataFrame({"fecha": ["2026-09-30", "2026-10-01"], "producto": ["A", "A"], "total": [5, 7]})
    assert datalake_s3.anexar_a_consolidado(lote, "lago") == 3

    unido = _leer(s3)
    assert unido["fecha"].tolist() == ["2026-09-29", "2026-09-30", "2026-10-01"]
    # El dato más reciente del mismo día reemplaza al anterior.
    assert unido.loc[unido["fecha"] == "2026-09-30", "total"].item() == 5


def test_sincronizar_descarga_solo_si_cambia(s3, tmp_path, monkeypatch):
    monkeypatch.setattr(datalake_s3, "INTERVALO_REVISION_S", 0)
    destino = tmp_path / "clean" / "bitacora.csv"
    lote = pd.DataFrame({"fecha": ["2026-10-01"], "producto": ["A"], "total": [7]})
    datalake_s3.anexar_a_consolidado(lote, "lago")

    assert datalake_s3.sincronizar_desde_s3(str(destino)) is True
    assert pd.read_csv(destino)["total"].tolist() == [7]
    assert datalake_s3.sincronizar_desde_s3(str(destino)) is False

    otro = pd.DataFrame({"fecha": ["2026-10-02"], "producto": ["A"], "total": [9]})
    datalake_s3.anexar_a_consolidado(otro, "lago")
    assert datalake_s3.sincronizar_desde_s3(str(destino)) is True
    assert len(pd.read_csv(destino)) == 2


def test_sin_bucket_no_hace_nada(monkeypatch, tmp_path):
    monkeypatch.delenv("AWS_S3_BUCKET", raising=False)
    assert datalake_s3.sincronizar_desde_s3(str(tmp_path / "x.csv")) is False
