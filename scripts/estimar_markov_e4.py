"""Cadena de Markov del ciclo de vida de cobranza por inmueble (E4).

Estados semanales de cada inmueble, calculados con la bitácora diaria limpia:

* ``nuevo``: el inmueble aún no tiene 8 semanas de historial para compararse.
* ``al_corriente``: cobro semanal >= 90 % de su mediana de las 8 semanas previas.
* ``en_riesgo``: cobro entre 75 % y 90 % de esa referencia.
* ``moroso``: cobro < 75 % de la referencia (caída severa de cobranza).

La referencia es propia de cada inmueble, de modo que un terreno caro y un
vehículo barato se miden contra su propio comportamiento. La matriz se estima
contando transiciones entre semanas consecutivas (máxima verosimilitud) y se
proyecta a ``n`` semanas con potencias de la matriz.

Uso: ``python -m scripts.estimar_markov_e4 [--pasos 4 12]``
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ESTADOS = ["nuevo", "al_corriente", "en_riesgo", "moroso"]
VENTANA_REFERENCIA = 8
UMBRAL_CORRIENTE = 0.90
UMBRAL_RIESGO = 0.75

RAIZ = Path(__file__).resolve().parents[1]
ARCHIVO = RAIZ / "clean" / "bitacora_diaria_portafolio_clean.csv"
SALIDA = RAIZ / "reports" / "e4-markov.json"


def clasificar_semana(cobro: float, referencia: float) -> str:
    if not np.isfinite(referencia) or referencia <= 0:
        return "nuevo"
    razon = cobro / referencia
    if razon >= UMBRAL_CORRIENTE:
        return "al_corriente"
    if razon >= UMBRAL_RIESGO:
        return "en_riesgo"
    return "moroso"


def estados_semanales(bitacora: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una fila por inmueble y semana con su estado."""
    datos = bitacora.copy()
    datos["fecha"] = pd.to_datetime(datos["fecha"])
    columna = "propiedad" if "propiedad" in datos.columns else "producto"
    semanal = (
        datos.groupby([columna, pd.Grouper(key="fecha", freq="W-SUN")])["total"]
        .sum()
        .reset_index()
        .rename(columns={columna: "inmueble", "fecha": "semana", "total": "cobro"})
        .sort_values(["inmueble", "semana"])
    )
    # Se descartan semanas incompletas en los extremos de la serie.
    dias = datos.groupby(pd.Grouper(key="fecha", freq="W-SUN"))["fecha"].nunique()
    completas = dias[dias == 7].index
    semanal = semanal[semanal["semana"].isin(completas)]

    semanal["referencia"] = semanal.groupby("inmueble")["cobro"].transform(
        lambda s: s.shift(1).rolling(VENTANA_REFERENCIA, min_periods=VENTANA_REFERENCIA).median()
    )
    semanal["estado"] = [
        clasificar_semana(c, r) for c, r in zip(semanal["cobro"], semanal["referencia"])
    ]
    return semanal.reset_index(drop=True)


def contar_transiciones(semanal: pd.DataFrame) -> np.ndarray:
    indice = {e: i for i, e in enumerate(ESTADOS)}
    conteos = np.zeros((len(ESTADOS), len(ESTADOS)), dtype=int)
    for _, grupo in semanal.groupby("inmueble"):
        secuencia = grupo.sort_values("semana")["estado"].tolist()
        for origen, destino in zip(secuencia, secuencia[1:]):
            conteos[indice[origen], indice[destino]] += 1
    return conteos


def matriz_transicion(conteos: np.ndarray) -> np.ndarray:
    filas = conteos.sum(axis=1, keepdims=True)
    if (filas == 0).any():
        vacios = [ESTADOS[i] for i in np.where(filas.ravel() == 0)[0]]
        raise ValueError(f"Sin transiciones observadas desde: {vacios}")
    return conteos / filas


def distribucion_estacionaria(matriz: np.ndarray) -> np.ndarray:
    """Distribución de largo plazo sobre los estados recurrentes (excluye 'nuevo')."""
    sub = matriz[1:, 1:]
    sub = sub / sub.sum(axis=1, keepdims=True)
    valores, vectores = np.linalg.eig(sub.T)
    v = np.real(vectores[:, np.argmin(np.abs(valores - 1))])
    v = v / v.sum()
    return np.concatenate([[0.0], v])


def estimar(archivo: Path = ARCHIVO, pasos: tuple[int, ...] = (4, 12)) -> dict:
    bitacora = pd.read_csv(archivo, encoding="utf-8")
    semanal = estados_semanales(bitacora)
    conteos = contar_transiciones(semanal)
    matriz = matriz_transicion(conteos)

    ultima = semanal.sort_values("semana").groupby("inmueble").tail(1)
    actual = np.array([(ultima["estado"] == e).mean() for e in ESTADOS])

    proyecciones = {
        str(n): dict(zip(ESTADOS, (actual @ np.linalg.matrix_power(matriz, n)).round(4).tolist()))
        for n in pasos
    }
    return {
        "fuente": archivo.relative_to(RAIZ).as_posix() if archivo.is_relative_to(RAIZ) else archivo.name,
        "estados": ESTADOS,
        "reglas": {
            "ventana_referencia_semanas": VENTANA_REFERENCIA,
            "al_corriente": f"cobro >= {UMBRAL_CORRIENTE:.0%} de la mediana previa",
            "en_riesgo": f"{UMBRAL_RIESGO:.0%} <= cobro < {UMBRAL_CORRIENTE:.0%}",
            "moroso": f"cobro < {UMBRAL_RIESGO:.0%}",
        },
        "inmuebles": int(semanal["inmueble"].nunique()),
        "semanas": int(semanal["semana"].nunique()),
        "transiciones": int(conteos.sum()),
        "conteos": conteos.tolist(),
        "matriz": matriz.round(4).tolist(),
        "distribucion_actual": dict(zip(ESTADOS, actual.round(4).tolist())),
        "proyeccion_por_semanas": proyecciones,
        "distribucion_largo_plazo": dict(
            zip(ESTADOS, distribucion_estacionaria(matriz).round(4).tolist())
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pasos", type=int, nargs="+", default=[4, 12])
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args()
    resultado = estimar(pasos=tuple(args.pasos))
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
