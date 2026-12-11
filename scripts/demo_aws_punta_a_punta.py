"""Demo de punta a punta en AWS: CSV por la API -> SQS -> Lambda -> clean/ -> pronóstico.

Uso:
    export RENTMETRICS_API_TOKEN=...   # desde Secrets Manager, nunca en el código
    python -m scripts.demo_aws_punta_a_punta --url https://<cloudfront> --salida reports/e5-demo-aws.json

Mide desde la respuesta de la ingesta hasta que el pronóstico público avanza un día.
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import time

import pandas as pd
import requests

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITE_S = 300


def primera_fecha(url: str, cabeceras: dict) -> tuple[str, float, dict]:
    inicio = time.perf_counter()
    r = requests.get(f"{url}/api/v1/pronostico", params={"horizonte_dias": 7}, headers=cabeceras, timeout=120)
    r.raise_for_status()
    datos = r.json()
    return str(datos["predicciones"][0]["fecha"])[:10], time.perf_counter() - inicio, datos


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--salida", default=os.path.join(RAIZ, "reports", "e5-demo-aws.json"))
    args = parser.parse_args()
    url = args.url.rstrip("/")
    cabeceras = {"Authorization": f"Bearer {os.environ['RENTMETRICS_API_TOKEN']}"}
    evidencia: dict = {"url": url, "inicio_utc": dt.datetime.now(dt.timezone.utc).isoformat()}

    # 0. Controles de seguridad visibles desde internet
    evidencia["sin_token_http"] = requests.get(f"{url}/api/v1/pronostico", timeout=30).status_code

    # 1. Pronóstico antes
    antes, latencia, _ = primera_fecha(url, cabeceras)
    evidencia["pronostico_antes"] = {"primera_fecha": antes, "latencia_s": round(latencia, 2)}

    # 2. Lote sintético: un día después de la última fecha observada
    bitacora = pd.read_csv(os.path.join(RAIZ, "clean", "bitacora_diaria_portafolio_clean.csv"))
    ultimo = bitacora[bitacora["fecha"] == bitacora["fecha"].max()]
    # El primer día pronosticado es el siguiente a la última observación:
    # se registran ventas reales para ese día.
    nueva_fecha = antes
    lote = ultimo[["producto", "unidades", "precio_unitario"]].copy()
    lote.insert(0, "fecha", nueva_fecha)
    lote["total"] = lote["unidades"] * lote["precio_unitario"]
    buffer = io.BytesIO(lote.to_csv(index=False).encode("utf-8"))

    t0 = time.perf_counter()
    r = requests.post(
        f"{url}/api/v1/upload-csv",
        files={"file": ("lote_demo.csv", buffer, "text/csv")},
        headers=cabeceras,
        timeout=60,
    )
    evidencia["ingesta"] = {"http": r.status_code, "respuesta": r.json(), "filas": len(lote), "fecha_lote": nueva_fecha}
    r.raise_for_status()

    # 3. Esperar a que el pronóstico avance
    while True:
        time.sleep(10)
        despues, latencia, datos = primera_fecha(url, cabeceras)
        transcurrido = time.perf_counter() - t0
        if despues > antes:
            evidencia["pronostico_despues"] = {"primera_fecha": despues, "latencia_s": round(latencia, 2)}
            evidencia["segundos_de_csv_a_pronostico"] = round(transcurrido, 1)
            evidencia["cumple_menos_de_5_min"] = transcurrido < LIMITE_S
            break
        if transcurrido > LIMITE_S * 2:
            evidencia["pronostico_despues"] = {"primera_fecha": despues}
            evidencia["segundos_de_csv_a_pronostico"] = None
            evidencia["cumple_menos_de_5_min"] = False
            break

    evidencia["fin_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    os.makedirs(os.path.dirname(args.salida), exist_ok=True)
    with open(args.salida, "w", encoding="utf-8") as f:
        json.dump(evidencia, f, ensure_ascii=False, indent=2, default=str)
    print(json.dumps(evidencia, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
