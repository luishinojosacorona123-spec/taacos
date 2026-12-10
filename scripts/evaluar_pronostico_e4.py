"""Evalúa SARIMA y el ingenuo semanal en ventanas temporales reproducibles."""
import json

import numpy as np
from statsmodels.tsa.statespace.sarimax import SARIMAX

from services.modelos.arima_forecaster import cargar_serie_diaria_agregada


def pronosticar_gru(train, horizonte):
    import torch
    from torch import nn

    torch.manual_seed(42)
    longitud = 28
    valores = np.asarray(train, dtype=np.float32)
    media, escala = valores.mean(), max(valores.std(), 1.0)
    normalizados = (valores - media) / escala
    ventanas = np.lib.stride_tricks.sliding_window_view(normalizados, longitud + horizonte)
    x = torch.tensor(ventanas[:, :longitud].copy()).unsqueeze(-1)
    y = torch.tensor(ventanas[:, longitud:].copy())

    recurrente = nn.GRU(input_size=1, hidden_size=12, batch_first=True)
    salida = nn.Linear(12, horizonte)
    optimizador = torch.optim.Adam([*recurrente.parameters(), *salida.parameters()], lr=0.01)
    perdida = nn.MSELoss()
    for _ in range(60):
        optimizador.zero_grad()
        _, estado = recurrente(x)
        error = perdida(salida(estado[-1]), y)
        error.backward()
        optimizador.step()

    with torch.no_grad():
        entrada = torch.tensor(normalizados[-longitud:]).reshape(1, longitud, 1)
        _, estado = recurrente(entrada)
        proyeccion = salida(estado[-1])[0].numpy() * escala + media
    return np.maximum(proyeccion, 0)


def evaluar(incluir_gru=False):
    serie = cargar_serie_diaria_agregada()
    horizonte = 7
    real, sarima, ingenuo = [], [], []
    gru = []
    ventanas = []
    for corte in range(len(serie) - 8 * horizonte, len(serie), horizonte):
        train = serie.iloc[corte - 210:corte]
        test = serie.iloc[corte:corte + horizonte]
        ajuste = SARIMAX(
            train, order=(1, 1, 1), seasonal_order=(1, 0, 1, 7),
            enforce_stationarity=False, enforce_invertibility=False,
        ).fit(disp=False, maxiter=100)
        ventanas.append({
            "inicio_prueba": str(test.index[0].date()),
            "fin_prueba": str(test.index[-1].date()),
            "convergencia": bool(ajuste.mle_retvals["converged"]),
        })
        real.extend(test.to_numpy())
        sarima.extend(ajuste.forecast(horizonte).to_numpy())
        ingenuo.extend(train.iloc[-horizonte:].to_numpy())
        if incluir_gru:
            gru.extend(pronosticar_gru(train, horizonte))

    resultados = {}
    modelos = {"SARIMA": sarima, "Ingenuo semanal": ingenuo}
    if incluir_gru:
        modelos["GRU"] = gru
    for modelo, prediccion in modelos.items():
        errores = np.array(real) - np.array(prediccion)
        resultados[modelo] = {
            "MAE_MXN": round(float(np.abs(errores).mean()), 2),
            "RMSE_MXN": round(float(np.sqrt(np.mean(errores ** 2))), 2),
        }
    return {"ventanas": ventanas, "observaciones": len(real), "resultados": resultados}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gru", action="store_true", help="Incluye una GRU entrenada con PyTorch.")
    args = parser.parse_args()
    print(json.dumps(evaluar(incluir_gru=args.gru), ensure_ascii=False, indent=2))
