import numpy as np
import pandas as pd
import pytest

from scripts import estimar_markov_e4 as markov


def test_clasificar_semana_umbrales():
    assert markov.clasificar_semana(100, float("nan")) == "nuevo"
    assert markov.clasificar_semana(95, 100) == "al_corriente"
    assert markov.clasificar_semana(80, 100) == "en_riesgo"
    assert markov.clasificar_semana(50, 100) == "moroso"


def test_matriz_estimada_de_la_bitacora_es_estocastica():
    resultado = markov.estimar()
    matriz = np.array(resultado["matriz"])
    assert matriz.shape == (4, 4)
    assert np.allclose(matriz.sum(axis=1), 1, atol=1e-3)
    # La matriz no es la identidad: hay cambios de estado observados.
    assert not np.allclose(matriz, np.eye(4))
    assert resultado["transiciones"] == int(np.array(resultado["conteos"]).sum())
    for distribucion in resultado["proyeccion_por_semanas"].values():
        assert sum(distribucion.values()) == pytest.approx(1, abs=1e-3)


def test_estado_nuevo_solo_al_inicio():
    fechas = pd.date_range("2025-01-06", periods=7 * 12, freq="D")
    bitacora = pd.DataFrame({"fecha": fechas, "propiedad": "A", "total": 100.0})
    semanal = markov.estados_semanales(bitacora)
    assert (semanal["estado"].iloc[: markov.VENTANA_REFERENCIA] == "nuevo").all()
    assert (semanal["estado"].iloc[markov.VENTANA_REFERENCIA :] == "al_corriente").all()
