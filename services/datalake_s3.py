"""Acceso compartido a la zona clean/ del data lake en S3.

Las credenciales salen de la cadena estándar de boto3 (rol de tarea ECS, rol
de Lambda o variables de entorno locales); nunca se escriben en el código.
"""
from __future__ import annotations

import io
import logging
import os
import threading
import time
from functools import lru_cache
from tempfile import NamedTemporaryFile

import pandas as pd

CLAVE_CONSOLIDADO = os.getenv(
    "AWS_S3_DAILY_CLEAN_KEY", "clean/bitacora_diaria_portafolio_clean.csv"
)
INTERVALO_REVISION_S = float(os.getenv("DATALAKE_INTERVALO_REVISION_S", "20"))

logger = logging.getLogger("uvicorn.error")
_candado = threading.Lock()
_ultima_revision: dict[str, float] = {}
_ultimo_etag: dict[str, str] = {}


def bucket_configurado() -> str | None:
    return (os.getenv("AWS_S3_BUCKET") or "").strip() or None


@lru_cache(maxsize=1)
def cliente_s3():
    import boto3

    return boto3.client("s3")


def sincronizar_desde_s3(ruta_local: str, clave: str = CLAVE_CONSOLIDADO) -> bool:
    """Descarga ``clave`` a ``ruta_local`` si cambió en S3. Devuelve True si actualizó.

    Revisa el ETag como máximo una vez cada ``INTERVALO_REVISION_S`` segundos.
    Sin bucket configurado no hace nada (modo local).
    """
    bucket = bucket_configurado()
    if not bucket:
        return False
    with _candado:
        ahora = time.monotonic()
        if ahora - _ultima_revision.get(ruta_local, -1e9) < INTERVALO_REVISION_S:
            return False
        _ultima_revision[ruta_local] = ahora
        etag = cliente_s3().head_object(Bucket=bucket, Key=clave)["ETag"]
        if etag == _ultimo_etag.get(ruta_local) and os.path.exists(ruta_local):
            return False
        logger.info("datalake: descargando s3://%s/%s (ETag %s) a %s", bucket, clave, etag, ruta_local)
        os.makedirs(os.path.dirname(ruta_local), exist_ok=True)
        with NamedTemporaryFile(dir=os.path.dirname(ruta_local), delete=False) as temporal:
            ruta_temporal = temporal.name
        try:
            cliente_s3().download_file(bucket, clave, ruta_temporal)
            os.replace(ruta_temporal, ruta_local)
        finally:
            if os.path.exists(ruta_temporal):
                os.remove(ruta_temporal)
        _ultimo_etag[ruta_local] = etag
        logger.info("datalake: %s actualizado (%d bytes)", ruta_local, os.path.getsize(ruta_local))
        return True


def anexar_a_consolidado(
    lote: pd.DataFrame, bucket: str, clave: str = CLAVE_CONSOLIDADO, intentos: int = 5
) -> int:
    """Une ``lote`` al consolidado de clean/ sin duplicar (fecha, producto).

    Usa escritura condicional (If-Match con el ETag leído) para que dos
    ejecuciones simultáneas de la Lambda no se pisen. Devuelve el total de filas.
    """
    from botocore.exceptions import ClientError

    s3 = cliente_s3()
    for intento in range(intentos):
        try:
            objeto = s3.get_object(Bucket=bucket, Key=clave)
            etag = objeto["ETag"]
            base = pd.read_csv(io.BytesIO(objeto["Body"].read()), encoding="utf-8")
        except ClientError as error:
            if error.response["Error"]["Code"] not in ("NoSuchKey", "404"):
                raise
            etag, base = None, lote.iloc[0:0]

        unido = pd.concat([base, lote], ignore_index=True)
        unido = unido.drop_duplicates(subset=["fecha", "producto"], keep="last")
        unido = unido.sort_values(["fecha", "producto"]).reset_index(drop=True)
        cuerpo = unido.to_csv(index=False).encode("utf-8")

        condicion = {"IfMatch": etag} if etag else {"IfNoneMatch": "*"}
        try:
            s3.put_object(
                Bucket=bucket, Key=clave, Body=cuerpo, ContentType="text/csv", **condicion
            )
            return len(unido)
        except ClientError as error:
            codigo = error.response["Error"]["Code"]
            if codigo not in ("PreconditionFailed", "ConditionalRequestConflict", "412", "409"):
                raise
            time.sleep(0.2 * (intento + 1))
    raise RuntimeError("No se pudo actualizar el consolidado de clean/ tras varios intentos.")
