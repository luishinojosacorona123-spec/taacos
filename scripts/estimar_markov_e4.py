"""Estima transiciones mensuales de cobranza por inmueble."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


def estimar_transiciones(archivo: Path, pasos: int = 3) -> dict:
    meses = defaultdict(dict)
    with archivo.open(encoding="utf-8", newline="") as datos:
        for fila in csv.DictReader(datos):
            meses[fila["propiedad"]][int(fila["num_mes"])] = int(float(fila["ingreso_renta"]) > 0)

    conteos = np.zeros((2, 2), dtype=int)
    for inmueble in meses.values():
        for mes, estado in inmueble.items():
            if mes + 1 in inmueble:
                conteos[estado, inmueble[mes + 1]] += 1

    observaciones = conteos.sum(axis=1, keepdims=True)
    if not observaciones.all():
        raise ValueError("Se necesitan transiciones observadas desde ambos estados.")
    matriz = conteos / observaciones
    return {
        "estados": ["sin cobro", "con cobro"],
        "conteos": conteos.tolist(),
        "matriz": matriz.round(4).tolist(),
        "meses_proyectados": pasos,
        "probabilidades_por_estado_inicial": np.linalg.matrix_power(matriz, pasos).round(4).tolist(),
    }


if __name__ == "__main__":
    archivo = Path(__file__).resolve().parents[1] / "clean" / "portafolio_inmuebles_clean.csv"
    print(json.dumps(estimar_transiciones(archivo), ensure_ascii=False, indent=2))
