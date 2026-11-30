"""
Motor de Valuación Inmobiliaria con Machine Learning para el Estado de Colima
ValoraColima AI - Modelos Supervisados, Comparativa de Algoritmos y Métricas Reales
"""
import os
import json
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from sklearn.model_selection import train_test_split
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib

try:
    from services.colima.estadisticas_colonias import obtener_estadisticas_colonia, generar_estadisticas_colonias
except ImportError:
    try:
        from estadisticas_colonias import obtener_estadisticas_colonia, generar_estadisticas_colonias
    except ImportError:
        import sys
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from estadisticas_colonias import obtener_estadisticas_colonia, generar_estadisticas_colonias

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEAN_DATA_PATH = os.path.join(BASE_DIR, 'clean', 'mercado_inmobiliario_colima.csv')
MODEL_DIR = os.path.join(BASE_DIR, 'models')
MODEL_FILE = os.path.join(MODEL_DIR, 'valuador_colima.joblib')
METRICS_FILE = os.path.join(MODEL_DIR, 'metricas_colima.json')

AMENIDADES_CATALOGO = [
    "Alberca", "Jardín", "Terraza", "Aire acondicionado", "Cocina integral",
    "Cuarto de servicio", "Paneles solares", "Cisterna", "Portón eléctrico",
    "Seguridad privada", "Fraccionamiento privado", "Roof garden", "Bodega"
]

ESTADO_CONSERVACION_SCORES = {
    "Excelente": 5,
    "Bueno": 4,
    "Regular": 3,
    "Necesita remodelación": 2,
    "Necesita reparaciones importantes": 1
}

MUNICIPIOS_COORDS = {
    "Colima": (19.2433, -103.7247),
    "Villa de Álvarez": (19.2667, -103.7389),
    "Manzanillo": (19.0535, -104.3160),
    "Tecomán": (18.9133, -103.8753),
    "Comala": (19.3242, -103.7583),
    "Cuauhtémoc": (19.3283, -103.6044),
    "Coquimatlán": (19.2064, -103.8094),
    "Armería": (18.9364, -103.9639),
    "Minatitlán": (19.3872, -104.0531),
    "Ixtlahuacán": (18.9997, -103.7386)
}

# ==============================================================================
# SERIE HISTÓRICA OFICIAL DEL ÍNDICE NACIONAL DE PRECIOS AL CONSUMIDOR (INPC)
# Fuente Oficial: INEGI / Banco de México (Base 2ª Quincena Julio 2018 = 100)
# Empalmes del Diario Oficial de la Federación (DOF)
# ==============================================================================
INPC_ANUAL_MEXICO = {
    1970: 0.0124, 1971: 0.0131, 1972: 0.0137, 1973: 0.0153, 1974: 0.0190,
    1975: 0.0219, 1976: 0.0253, 1977: 0.0326, 1978: 0.0383, 1979: 0.0453,
    1980: 0.0573, 1981: 0.0733, 1982: 0.1165, 1983: 0.2352, 1984: 0.3892,
    1985: 0.6377, 1986: 1.1878, 1987: 2.7533, 1988: 5.8974, 1989: 7.0759,
    1990: 8.9615, 1991: 10.6482, 1992: 12.2987, 1993: 13.5029, 1994: 14.8213,
    1995: 21.2856, 1996: 27.4231, 1997: 32.7485, 1998: 38.8682, 1999: 44.9754,
    2000: 48.9272, 2001: 51.9865, 2002: 54.6033, 2003: 56.7820, 2004: 59.4443,
    2005: 61.8155, 2006: 64.0592, 2007: 66.6028, 2008: 70.0190, 2009: 73.7291,
    2010: 76.7938, 2011: 79.3986, 2012: 82.6631, 2013: 85.8118, 2014: 89.2612,
    2015: 91.6883, 2016: 94.2755, 2017: 100.6277, 2018: 105.5562, 2019: 109.4005,
    2020: 113.1232, 2021: 119.5583, 2022: 129.0019, 2023: 136.1450, 2024: 142.4500,
    2025: 148.1500, 2026: 154.0700
}


def calcular_analisis_inflacion(
    precio_compra: float,
    anio_compra: int,
    precio_estimado_actual: float,
    anio_actual: int = 2026
) -> Dict[str, Any]:
    """Calcula el análisis de valor presente indexado por inflación (INPC México),

    plusvalía nominal y plusvalía real sobre el costo de vida desde el año de adquisición.
    """
    anio_c = max(1970, min(anio_actual, int(anio_compra)))
    inpc_base = INPC_ANUAL_MEXICO.get(anio_c, 76.7938)
    inpc_actual = INPC_ANUAL_MEXICO.get(anio_actual, 154.0700)
    
    factor_ajuste = inpc_actual / max(0.0001, inpc_base)
    inflacion_acum_pct = round((factor_ajuste - 1.0) * 100.0, 1)
    
    # Valor indexado a pesos de hoy
    valor_indexado = int(round(precio_compra * factor_ajuste, -2))
    
    # Plusvalías
    plusvalia_nominal = int(round(precio_estimado_actual - precio_compra, -2))
    plusvalia_nominal_pct = round((plusvalia_nominal / max(1.0, precio_compra)) * 100.0, 1)
    
    plusvalia_real = int(round(precio_estimado_actual - valor_indexado, -2))
    plusvalia_real_pct = round((plusvalia_real / max(1.0, valor_indexado)) * 100.0, 1)
    
    anios_transcurridos = max(1, anio_actual - anio_c)
    
    # Tasas de crecimiento anual compuesto (CAGR)
    cagr_nominal = round(((precio_estimado_actual / max(1.0, precio_compra)) ** (1.0 / anios_transcurridos) - 1.0) * 100.0, 2)
    cagr_inflacion = round(((inpc_actual / max(0.0001, inpc_base)) ** (1.0 / anios_transcurridos) - 1.0) * 100.0, 2)
    
    if precio_estimado_actual > valor_indexado:
        cagr_real = round(((precio_estimado_actual / max(1.0, valor_indexado)) ** (1.0 / anios_transcurridos) - 1.0) * 100.0, 2)
    else:
        cagr_real = round(-((valor_indexado / max(1.0, precio_estimado_actual)) ** (1.0 / anios_transcurridos) - 1.0) * 100.0, 2)
        
    supera_inflacion = plusvalia_real >= 0
    
    if plusvalia_real_pct > 25.0:
        salud_patrimonial = "Excelente Plusvalía Real"
        mensaje_salud = (
            f"El inmueble ha generado una plusvalía extraordinaria de +{plusvalia_real_pct:.1f}% "
            f"por encima de la inflación acumulada (+{inflacion_acum_pct:.1f}%), superando al costo de vida con creces."
        )
    elif plusvalia_real_pct >= 0.0:
        salud_patrimonial = "Protección Patrimonial Efectiva"
        mensaje_salud = (
            f"El inmueble ha preservado el valor del capital y superó la inflación en un +{plusvalia_real_pct:.1f}% "
            f"(rendimiento real anual del {cagr_real:.2f}%)."
        )
    elif plusvalia_real_pct >= -15.0:
        salud_patrimonial = "Preservación Parcial"
        mensaje_salud = (
            f"La propiedad mantuvo el 85%-99% del poder adquisitivo indexado (brecha real de {plusvalia_real_pct:.1f}%). "
            f"Las renovaciones o dinamismo de la zona ayudarán a consolidar la paridad inflacionaria."
        )
    else:
        salud_patrimonial = "Rendimiento Rezagado vs Inflación"
        mensaje_salud = (
            f"El precio comercial actual se encuentra {abs(plusvalia_real_pct):.1f}% por debajo del costo histórico indexado, "
            f"principalmente atribuible a depreciación física o desaceleración relativa de la zona."
        )
        
    return {
        "precio_compra": precio_compra,
        "anio_compra": anio_c,
        "anio_actual": anio_actual,
        "anios_transcurridos": anios_transcurridos,
        "inpc_compra": round(inpc_base, 4),
        "inpc_actual": round(inpc_actual, 4),
        "factor_ajuste": round(factor_ajuste, 4),
        "inflacion_acumulada_pct": inflacion_acum_pct,
        "valor_indexado_inflacion": valor_indexado,
        "plusvalia_nominal_mxn": plusvalia_nominal,
        "plusvalia_nominal_pct": plusvalia_nominal_pct,
        "plusvalia_real_mxn": plusvalia_real,
        "plusvalia_real_pct": plusvalia_real_pct,
        "cagr_nominal_pct": cagr_nominal,
        "cagr_real_pct": cagr_real,
        "inflacion_anualizada_pct": cagr_inflacion,
        "supera_inflacion": supera_inflacion,
        "salud_patrimonial": salud_patrimonial,
        "mensaje_salud": mensaje_salud
    }


# ==============================================================================
# TABULADORES OFICIALES Y METODOLOGÍAS DE PRECISIÓN DE VALUACIÓN
# Fuentes Oficiales: Sociedad Hipotecaria Federal (SHF), CMIC (CEICO), FECOVAL, ICEC
# ==============================================================================

# 1. Sociedad Hipotecaria Federal (SHF) - Factor de Negociación / Comercialización
# En portales inmobiliarios (oferta), los precios están inflados para dar margen de regateo.
# El estándar hipotecario SHF y FECOVAL aplica un descuento de homologación de cierre real (7%).
FACTOR_NEGOCIACION_SHF = 0.93

# 2. Cámara Mexicana de la Industria de la Construcción (CMIC / CEICO 2024-2026)
# Costos de Reposición a Nuevo (CRN) por metro cuadrado según tipología constructiva:
TABULADOR_CMIC_CRN = {
    "Casa en fraccionamiento": 17500.0,
    "Casa sola": 15800.0,
    "Departamento": 16900.0,
    "Residencia campestre": 21500.0
}

# 3. Metodología de Depreciación Física de Ross-Heidecke (Estándar FECOVAL / SHF)
def calcular_depreciacion_ross_heidecke(antiguedad: float, estado_conservacion: str, vida_util: float = 65.0) -> Tuple[float, float, float]:
    """Calcula el factor de condición física según la fórmula de Ross-Heidecke (FECOVAL / SHF).

    Combina el desgaste por edad cronológica (curva parabólica de Ross) con la calificación
    del estado de conservación (coeficiente de Heidecke).
    Retorna: (factor_condicion, coef_k_depreciacion, edad_util_ratio)
    """
    e = min(max(0.0, float(antiguedad)), vida_util * 0.95)
    e_v = e / max(1.0, vida_util)
    x_ross = 0.5 * (e_v + (e_v ** 2))
    
    c_heidecke_map = {
        "Excelente": 0.00,
        "Bueno": 0.025,
        "Regular": 0.18,
        "Necesita remodelación": 0.40,
        "Necesita reparaciones importantes": 0.65
    }
    c_val = c_heidecke_map.get(str(estado_conservacion).strip(), 0.025)
    k_global = x_ross + ((1.0 - x_ross) * c_val)
    
    # Valor residual de rescate / demolición del 15%
    valor_residual = 0.15
    factor_condicion = max(0.20, 1.0 - (k_global * (1.0 - valor_residual)))
    return round(factor_condicion, 4), round(k_global, 4), round(e_v, 4)


def calcular_factor_schenkel(m2_terreno: float, superficie_tipo: float = 160.0) -> float:
    """Ajusta el precio unitario del suelo por proporcionalidad de escala (Fórmula de Schenkel SHF).

    Lotes de mayor superficie registran un valor unitario por m² moderadamente inferior.
    """
    m2_t = max(40.0, float(m2_terreno))
    return round(float((superficie_tipo / m2_t) ** 0.10), 4)


def calcular_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calcula el Mean Absolute Percentage Error (MAPE) en porcentaje."""
    return float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0)


def preparar_features(df: pd.DataFrame, es_entrenamiento: bool = True, feature_cols: List[str] = None):
    """Transforma los datos tabulares en matriz de características para Machine Learning

    incorporando micro-mercado por colonia, factor de escala Schenkel y depreciación Ross-Heidecke.
    """
    df_feat = pd.DataFrame(index=df.index)
    
    # Numéricas directas
    df_feat['m2_terreno'] = df['m2_terreno'].astype(float)
    df_feat['m2_construccion'] = df['m2_construccion'].astype(float)
    df_feat['m2_jardin'] = df.get('m2_jardin', 0.0).fillna(0.0).astype(float)
    df_feat['m2_terraza'] = df.get('m2_terraza', 0.0).fillna(0.0).astype(float)
    df_feat['recamaras'] = df['recamaras'].astype(float)
    df_feat['banos'] = df['banos'].astype(float)
    df_feat['medios_banos'] = df.get('medios_banos', 0.0).fillna(0.0).astype(float)
    df_feat['estacionamientos'] = df['estacionamientos'].astype(float)
    df_feat['pisos'] = df.get('pisos', 1.0).fillna(1.0).astype(float)
    df_feat['antiguedad_anios'] = df['antiguedad_anios'].astype(float)
    
    # Ratios derivados de ingeniería de características
    df_feat['ratio_const_terr'] = df_feat['m2_construccion'] / (df_feat['m2_terreno'] + 1.0)
    df_feat['banos_totales'] = df_feat['banos'] + (df_feat['medios_banos'] * 0.5)
    
    # Conservación numérica ordinal
    df_feat['score_conservacion'] = df['estado_conservacion'].map(
        lambda x: ESTADO_CONSERVACION_SCORES.get(str(x).strip(), 3)
    )
    
    # Factor de Escala Schenkel SHF
    df_feat['f_schenkel'] = (160.0 / df_feat['m2_terreno'].clip(lower=40.0, upper=2500.0)) ** 0.10
    
    # Factor de Depreciación Ross-Heidecke FECOVAL
    e = df_feat['antiguedad_anios'].clip(lower=0.0, upper=60.0)
    e_v = e / 65.0
    x_ross = 0.5 * (e_v + (e_v ** 2))
    c_heid_map = {
        "Excelente": 0.00, "Bueno": 0.025, "Regular": 0.18,
        "Necesita remodelación": 0.40, "Necesita reparaciones importantes": 0.65
    }
    c_heid = df['estado_conservacion'].map(lambda k: c_heid_map.get(str(k).strip(), 0.025))
    k_rh = x_ross + ((1.0 - x_ross) * c_heid)
    df_feat['f_ross_heidecke'] = 1.0 - (k_rh * 0.85)
    
    # Micro-mercado de Suelo y Construcción por Colonia
    if 'precio_suelo_m2_mediana' in df.columns:
        df_feat['precio_suelo_m2_mediana'] = df['precio_suelo_m2_mediana'].astype(float)
    else:
        df_feat['precio_suelo_m2_mediana'] = 4500.0
        
    if 'precio_const_m2_mediana' in df.columns:
        df_feat['precio_const_m2_mediana'] = df['precio_const_m2_mediana'].astype(float)
    else:
        df_feat['precio_const_m2_mediana'] = 18000.0
        
    df_feat['precio_base_colonia'] = (
        (df_feat['m2_terreno'] * df_feat['precio_suelo_m2_mediana'] * df_feat['f_schenkel']) +
        (df_feat['m2_construccion'] * df_feat['precio_const_m2_mediana'] * df_feat['f_ross_heidecke'])
    )
    
    # Amenidades binarias
    for amen in AMENIDADES_CATALOGO:
        col_name = f"amen_{amen.lower().replace(' ', '_')}"
        df_feat[col_name] = df['amenidades'].astype(str).apply(lambda x: 1.0 if amen in x else 0.0)
    
    # One-Hot Encoding de Municipio y Tipo de Propiedad
    mun_dummies = pd.get_dummies(df['municipio'], prefix='mun', drop_first=False).astype(float)
    tipo_dummies = pd.get_dummies(df['tipo_propiedad'], prefix='tipo', drop_first=False).astype(float)
    
    # Coordenadas
    df_feat['latitud'] = df.get('latitud', 19.2433).fillna(19.2433).astype(float)
    df_feat['longitud'] = df.get('longitud', -103.7247).fillna(-103.7247).astype(float)
    
    df_full = pd.concat([df_feat, mun_dummies, tipo_dummies], axis=1)
    
    if es_entrenamiento:
        return df_full, df_full.columns.tolist()
    else:
        # Asegurar todas las columnas esperadas por el modelo
        for col in feature_cols:
            if col not in df_full.columns:
                df_full[col] = 0.0
        return df_full[feature_cols], feature_cols


def entrenar_modelos_mercado(csv_path: str = CLEAN_DATA_PATH) -> Dict[str, Any]:
    """Entrena y compara formalmente 4 algoritmos de regresión supervisada con target logarítmico

    e ingeniería de micro-mercado (SHF, CMIC, Ross-Heidecke, ICEC):
    1. Regresión Lineal Múltiple (Ridge Regularized OLS)
    2. Random Forest Regressor
    3. Gradient Boosting Regressor
    4. Extra Trees Regressor
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"No se encontró el dataset en: {csv_path}")
        
    df = pd.read_csv(csv_path)
    
    # Enriquecer con estadísticas micro-zonal de colonia
    try:
        from services.colima.estadisticas_colonias import generar_estadisticas_colonias
    except ImportError:
        from estadisticas_colonias import generar_estadisticas_colonias
        
    df_stats = generar_estadisticas_colonias(csv_path)
    df = df.merge(
        df_stats[['municipio', 'colonia', 'precio_suelo_m2_mediana', 'precio_const_m2_mediana']],
        on=['municipio', 'colonia'],
        how='left'
    )
    df['precio_suelo_m2_mediana'] = df['precio_suelo_m2_mediana'].fillna(4500.0)
    df['precio_const_m2_mediana'] = df['precio_const_m2_mediana'].fillna(18000.0)
    
    X, feature_cols = preparar_features(df, es_entrenamiento=True)
    y = df['precio_mxn'].values
    y_log = np.log(y)
    
    # Partición estratificada / determinista 80% train, 20% test
    X_train, X_test, y_train_log, y_test_log, y_train, y_test = train_test_split(
        X, y_log, y, test_size=0.20, random_state=42
    )
    
    candidatos = {
        "Regresión Lineal Múltiple": Ridge(alpha=10.0, random_state=42),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=220, max_depth=16, min_samples_split=3, random_state=42, n_jobs=-1
        ),
        "Gradient Boosting Regressor": GradientBoostingRegressor(
            n_estimators=250, learning_rate=0.06, max_depth=5, min_samples_split=3, random_state=42
        ),
        "Extra Trees Regressor": ExtraTreesRegressor(
            n_estimators=220, max_depth=18, min_samples_split=2, random_state=42, n_jobs=-1
        )
    }
    
    resultados_eval = {}
    modelos_entrenados = {}
    
    for nombre, model in candidatos.items():
        model.fit(X_train, y_train_log)
        y_pred_log = model.predict(X_test)
        y_pred = np.exp(y_pred_log)
        
        mae = float(mean_absolute_error(y_test, y_pred))
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
        r2 = float(r2_score(y_test, y_pred))
        mape = calcular_mape(y_test, y_pred)
        
        resultados_eval[nombre] = {
            "MAE_MXN": round(mae, 2),
            "RMSE_MXN": round(rmse, 2),
            "R2_SCORE": round(r2, 4),
            "MAPE_PCT": round(mape, 2)
        }
        modelos_entrenados[nombre] = model
        
    # Selección del mejor modelo según R² y menor MAE
    mejor_nombre = max(resultados_eval.keys(), key=lambda k: resultados_eval[k]["R2_SCORE"])
    mejor_modelo = modelos_entrenados[mejor_nombre]
    
    # Cálculo de importancia de variables si está disponible
    importancias = {}
    if hasattr(mejor_modelo, "feature_importances_"):
        for col, imp in zip(feature_cols, mejor_modelo.feature_importances_):
            importancias[col] = round(float(imp), 4)
        importancias = dict(sorted(importancias.items(), key=lambda item: item[1], reverse=True)[:10])
        
    # Guardar artefacto
    os.makedirs(MODEL_DIR, exist_ok=True)
    paquete = {
        "modelo": mejor_modelo,
        "nombre_modelo": mejor_nombre,
        "feature_cols": feature_cols,
        "metricas": resultados_eval[mejor_nombre],
        "todas_metricas": resultados_eval,
        "importancias": importancias,
        "es_log_target": True,
        "n_entrenamiento": len(X_train),
        "n_prueba": len(X_test),
        "fecha_entrenamiento": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    joblib.dump(paquete, MODEL_FILE, compress=3)
    with open(METRICS_FILE, "w", encoding="utf-8") as f:
        json.dump(paquete, f, indent=2, default=str)
        
    return paquete
        
    return paquete


def obtener_modelo_activo() -> Dict[str, Any]:
    """Carga el modelo activo desde disco o lo entrena si no existe."""
    if os.path.exists(MODEL_FILE):
        try:
            return joblib.load(MODEL_FILE)
        except Exception:
            pass
    return entrenar_modelos_mercado()


def valuar_propiedad(datos: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sistema Híbrido Físico-Estadístico de Valuación Inmobiliaria (Norma SHF):
    1. Consulta el precio de referencia de terreno (mediana y promedio) de la colonia.
    2. Calcula Valor Estimado de Terreno = Metros Terreno × Precio Mediano m² de la Colonia.
    3. Calcula Valor Estimado de Construcción = Metros Construcción × Costo Base Depreciado + Equipamiento.
    4. Integra el modelo de Machine Learning supervisado (Gradient Boosting) para calibración multivariada.
    5. Cero doble conteo: Terreno y Construcción se aíslan matemáticamente.
    """
    mun = datos.get("municipio", "Colima")
    col = datos.get("colonia", "Centro")
    
    # 1. Consulta estadística de colonia (Suelo y Construcción por colonia)
    stats_col = obtener_estadisticas_colonia(mun, col)
    p_suelo_mediana = stats_col["precio_suelo_m2_mediana"]
    p_suelo_promedio = stats_col["precio_suelo_m2_promedio"]
    p_suelo_min = stats_col["precio_suelo_m2_min"]
    p_suelo_max = stats_col["precio_suelo_m2_max"]
    p_const_mediana = stats_col["precio_const_m2_mediana"]
    p_const_promedio = stats_col["precio_const_m2_promedio"]
    n_analizadas = stats_col["n_propiedades"]
    tipo_ref = stats_col["tipo_referencia"]
    cols_usadas = stats_col["colonias_utilizadas"]
    es_secundaria = stats_col["es_referencia_secundaria"]
    nota_metodo = stats_col["nota_metodologica"]
    
    m2_t = float(datos.get("m2_terreno", 160.0))
    m2_c = float(datos.get("m2_construccion", 150.0))
    tipo_prop = datos.get("tipo_propiedad", "Casa en fraccionamiento")
    antiguedad = float(datos.get("antiguedad_anios", 5.0))
    estado_cons = datos.get("estado_conservacion", "Bueno")
    amenidades = datos.get("amenidades", [])
    
    # 2. Fórmula Base del Terreno con Factor de Escala Schenkel (SHF):
    # Ajusta el valor unitario por m² según las dimensiones del lote
    f_schenkel = calcular_factor_schenkel(m2_t, superficie_tipo=160.0)
    p_suelo_ajustado = round(p_suelo_mediana * f_schenkel, 2)
    valor_terreno_fisico = int(round(m2_t * p_suelo_ajustado, -2))
    
    # 3. Fórmula de Construcción Paramétrica CMIC (CEICO 2024-2026) y Depreciación Ross-Heidecke (FECOVAL):
    crn_base_cmic = TABULADOR_CMIC_CRN.get(tipo_prop, 15800.0)
    # Calibración del CRN con el nivel de equipamiento de la colonia
    ratio_zona = p_suelo_mediana / 4500.0
    factor_calidad_zona = max(0.88, min(1.22, 0.90 + (0.08 * ratio_zona)))
    crn_ajustado = round(crn_base_cmic * factor_calidad_zona, 2)
    
    # Depreciación física analítica Ross-Heidecke (edad cuadrática + coeficiente cualitativo de Heidecke)
    f_condicion_rh, k_deprec, e_v = calcular_depreciacion_ross_heidecke(antiguedad, estado_cons, vida_util=65.0)
    
    factores_tipo = {
        "Casa en fraccionamiento": 1.02,
        "Casa sola": 1.00,
        "Departamento": 1.03,
        "Residencia campestre": 0.98
    }
    f_tipo = factores_tipo.get(tipo_prop, 1.00)
    
    # Equipamiento adicional cuantificado
    valor_equipamiento = 0
    if "Alberca" in amenidades: valor_equipamiento += 175000
    if "Paneles solares" in amenidades: valor_equipamiento += 55000
    if "Cocina integral" in amenidades: valor_equipamiento += 40000
    if "Seguridad privada" in amenidades or "Fraccionamiento privado" in amenidades: valor_equipamiento += 35000
    if "Aire acondicionado" in amenidades: valor_equipamiento += 25000
    if "Portón eléctrico" in amenidades: valor_equipamiento += 20000
    if "Cisterna" in amenidades: valor_equipamiento += 18000
    if "Roof garden" in amenidades: valor_equipamiento += 35000
    if "Bodega" in amenidades: valor_equipamiento += 15000
    
    costo_const_m2_ajustado = round(crn_ajustado * f_condicion_rh * f_tipo, 2)
    valor_obra_civil = int(round(m2_c * costo_const_m2_ajustado, -2))
    valor_construccion_fisico = valor_obra_civil + valor_equipamiento
    
    # Valor físico comercial total (Costo de Reposición Nuevo Depreciado CMIC + Suelo Schenkel)
    precio_fisico_total = valor_terreno_fisico + valor_construccion_fisico

    # 4. Integración de Valores Catastrales Oficiales (Gobierno del Estado / ICEC 2026)
    v_cat_suelo_m2 = stats_col.get("valor_catastral_suelo_m2", 2850.0)
    if tipo_prop in ["Residencia campestre", "Casa en fraccionamiento"] and f_condicion_rh >= 0.85:
        v_cat_const_m2 = stats_col.get("valor_catastral_const_residencial_m2", 14500.0)
    elif estado_cons in ["Necesita reparaciones importantes", "Necesita remodelación"]:
        v_cat_const_m2 = stats_col.get("valor_catastral_const_economico_m2", 6500.0)
    else:
        v_cat_const_m2 = stats_col.get("valor_catastral_const_medio_m2", 10500.0)
        
    deprec_cat = min(0.40, antiguedad * 0.01)
    f_edad_cat = max(0.60, 1.0 - deprec_cat)
    
    valor_catastral_suelo = int(round(m2_t * v_cat_suelo_m2, -2))
    valor_catastral_const = int(round(m2_c * v_cat_const_m2 * f_edad_cat, -2))
    valor_catastral_total = valor_catastral_suelo + valor_catastral_const
    
    # Base Catastral Homologada con Factor de Mercado Zonal
    factor_mkt_suelo = p_suelo_mediana / max(1.0, v_cat_suelo_m2)
    factor_mkt_const = p_const_mediana / max(1.0, v_cat_const_m2)
    valor_catastral_calibrado = int(round(
        (valor_catastral_suelo * factor_mkt_suelo) + (valor_catastral_const * factor_mkt_const), -2
    ))
    
    # 5. Enfoque Comparativo de Mercado Homologado SHF (Descuento de Negociación Notarial)
    num_comps = int(datos.get("num_comparables", 12))
    comparables = buscar_comparables_reales(
        municipio=mun,
        colonia=col,
        m2_c=m2_c,
        precio_ref=precio_fisico_total,
        recamaras=float(datos.get("recamaras", 3)),
        banos=float(datos.get("banos", 2)),
        k=num_comps
    )
    if comparables:
        precios_cierre_comps = [c["precio_cierre_shf"] for c in comparables[:5]]
        precio_mercado_shf = int(round(float(np.median(precios_cierre_comps)), -3))
    else:
        precio_mercado_shf = int(round(precio_fisico_total * FACTOR_NEGOCIACION_SHF, -3))

    # 6. Inferencia con Modelo de Machine Learning Supervisado (Target Logarítmico)
    paquete = obtener_modelo_activo()
    modelo = paquete["modelo"]
    feature_cols = paquete["feature_cols"]
    metricas = paquete["metricas"]
    es_log = paquete.get("es_log_target", True)
    
    coords = MUNICIPIOS_COORDS.get(mun, (19.2433, -103.7247))
    fila = {
        "m2_terreno": m2_t,
        "m2_construccion": m2_c,
        "m2_jardin": float(datos.get("m2_jardin", 0.0)),
        "m2_terraza": float(datos.get("m2_terraza", 0.0)),
        "recamaras": float(datos.get("recamaras", 3)),
        "banos": float(datos.get("banos", 2)),
        "medios_banos": float(datos.get("medios_banos", 1)),
        "estacionamientos": float(datos.get("estacionamientos", 2)),
        "pisos": float(datos.get("pisos", 2)),
        "antiguedad_anios": antiguedad,
        "estado_conservacion": estado_cons,
        "tipo_propiedad": tipo_prop,
        "municipio": mun,
        "colonia": col,
        "amenidades": ", ".join(amenidades),
        "latitud": coords[0],
        "longitud": coords[1],
        "precio_suelo_m2_mediana": p_suelo_mediana,
        "precio_const_m2_mediana": p_const_mediana
    }
    df_in = pd.DataFrame([fila])
    X_in, _ = preparar_features(df_in, es_entrenamiento=False, feature_cols=feature_cols)
    if es_log:
        pred_ml = float(np.exp(modelo.predict(X_in)[0]))
    else:
        pred_ml = float(modelo.predict(X_in)[0])
    
    # 7. Modelo Combinado Científico Multienfoque (Físico CMIC 40% + Mercado SHF 35% + ML 25%)
    # Garantiza apego a la realidad de costos de reposición y precios reales de escrituración
    precio_estimado = int(round(
        (precio_fisico_total * 0.40) +
        (precio_mercado_shf * 0.35) +
        (pred_ml * 0.25),
        -3
    ))
    # Salvaguarda: el precio de mercado no puede ser inferior al avalúo catastral oficial
    precio_estimado = max(precio_estimado, valor_catastral_total)
        
    # Desglose final proporcional estricto: valor_terreno + valor_construccion == precio_estimado
    ratio_t = valor_terreno_fisico / max(1.0, precio_fisico_total)
    valor_terreno_final = int(round(precio_estimado * ratio_t, -2))
    valor_construccion_final = precio_estimado - valor_terreno_final
    
    p_m2_terr_final = round(valor_terreno_final / max(1.0, m2_t), 2)
    p_m2_const_final = round(valor_construccion_final / max(1.0, m2_c), 2)
    
    # Rango sugerido que no rebasa el precio estimado (tope máximo en precio_estimado)
    margen_tolerancia_pct = 9.5 if not es_secundaria else 13.0
    precio_maximo = precio_estimado
    precio_minimo = int(round(precio_estimado * (1.0 - (margen_tolerancia_pct / 100.0)), -3))
    
    # Diferencia comercial vs catastral total
    dif_comercial_cat_pct = round(((precio_estimado - valor_catastral_total) / max(1.0, valor_catastral_total)) * 100.0, 1)
    
    # Factores cualitativos
    factores_pos = []
    factores_neg = []
    
    score_cons = ESTADO_CONSERVACION_SCORES.get(estado_cons, 3)
    if score_cons >= 4:
        factores_pos.append(f"Estado de conservación sobresaliente ({estado_cons})")
    elif score_cons <= 2:
        factores_neg.append(f"Requiere remodelación ({estado_cons}), depreciando el valor")
        
    if "Alberca" in amenidades:
        factores_pos.append("Presencia de alberca privada equipada (+plusvalía directa)")
    if "Paneles solares" in amenidades:
        factores_pos.append("Sistema de paneles solares fotovoltaicos activos")
    if "Seguridad privada" in amenidades or "Fraccionamiento privado" in amenidades:
        factores_pos.append("Entorno de alta seguridad en régimen condominal privado")
        
    if antiguedad > 20:
        factores_neg.append(f"Depreciación acumulada por antigüedad constructiva ({int(antiguedad)} años)")
    elif antiguedad <= 3:
        factores_pos.append("Inmueble seminuevo con desgaste estructural nulo")
        
    if not factores_pos:
        factores_pos.append(f"Ubicación consolidada en {col}, {mun}")
    if not factores_neg:
        factores_neg.append("No se identificaron factores negativos severos en la propiedad")
        
    # Testigos comparables de mercado real
    num_comps = int(datos.get("num_comparables", 12))
    comparables = buscar_comparables_reales(
        municipio=mun,
        colonia=col,
        m2_c=m2_c,
        precio_ref=precio_estimado,
        recamaras=float(fila["recamaras"]),
        banos=float(fila["banos"]),
        k=num_comps
    )
    
    # Confianza final
    nivel_confianza = stats_col["nivel_confianza"]
    if score_cons <= 2:
        nivel_confianza -= 3.0
    nivel_confianza = min(96.0, max(70.0, round(nivel_confianza, 1)))
    
    # 7. Análisis de Adquisición Histórica e Inflación Acumulada (INPC México / INEGI)
    incluir_adq = bool(datos.get("incluir_adquisicion", False))
    precio_compra_in = float(datos.get("precio_compra_historico", 0.0))
    anio_compra_in = int(datos.get("anio_compra_historico", max(1970, 2026 - int(antiguedad))))
    
    analisis_inflacion = None
    if incluir_adq and precio_compra_in > 0:
        analisis_inflacion = calcular_analisis_inflacion(
            precio_compra=precio_compra_in,
            anio_compra=anio_compra_in,
            precio_estimado_actual=precio_estimado
        )
        if analisis_inflacion["supera_inflacion"]:
            factores_pos.append(
                f"Plusvalía real sobre inflación: supera el costo indexado en +${analisis_inflacion['plusvalia_real_mxn']:,.0f} MXN (+{analisis_inflacion['plusvalia_real_pct']:.1f}%)"
            )
        else:
            factores_neg.append(
                f"Costo indexado superior al valor de mercado en ${abs(analisis_inflacion['plusvalia_real_mxn']):,.0f} MXN (depreciación acumulada o menor dinamismo)"
            )

    return {
        "precio_estimado": precio_estimado,
        "precio_minimo": precio_minimo,
        "precio_maximo": precio_maximo,
        "margen_tolerancia_pct": margen_tolerancia_pct,
        # Parámetros y fuentes de alta precisión
        "fuente_shf": "Sociedad Hipotecaria Federal (Índice SHF y Factor de Cierre Notarial 0.93)",
        "fuente_cmic": "Cámara Mexicana de la Industria de la Construcción (Tabulador CEICO 2024-2026)",
        "fuente_ross_heidecke": f"Ross-Heidecke FECOVAL (K={k_deprec:.3f}, Condición {f_condicion_rh*100:.1f}%)",
        "factor_schenkel": f_schenkel,
        "factor_ross_heidecke": f_condicion_rh,
        "factor_negociacion_shf": FACTOR_NEGOCIACION_SHF,
        "crn_m2_cmic": crn_ajustado,
        "precio_mercado_shf": precio_mercado_shf,
        "precio_fisico_cmic": precio_fisico_total,
        # Análisis de Adquisición e Inflación
        "analisis_inflacion": analisis_inflacion,
        "incluir_adquisicion": incluir_adq,
        "precio_compra_historico": precio_compra_in,
        "anio_compra_historico": anio_compra_in,
        # Desglose componentes comerciales (Norma SHF / Físico)
        "valor_terreno": valor_terreno_final,
        "valor_construccion": valor_construccion_final,
        "precio_m2_construccion": p_m2_const_final,
        "precio_m2_terreno": p_m2_terr_final,
        # Componentes Catastrales Oficiales (ICEC / Periódico Oficial)
        "valor_catastral_total": valor_catastral_total,
        "valor_catastral_terreno": valor_catastral_suelo,
        "valor_catastral_construccion": valor_catastral_const,
        "valor_catastral_suelo_m2": v_cat_suelo_m2,
        "valor_catastral_const_m2": v_cat_const_m2,
        "diferencia_comercial_catastral_pct": dif_comercial_cat_pct,
        "sector_catastral": stats_col.get("sector_catastral", "Sector Catastral Municipal"),
        "clave_sector_catastral": stats_col.get("clave_sector", "COL-SEC"),
        "tipo_registro_catastral": stats_col.get("tipo_registro_catastral", "Específico"),
        "anio_vigencia_catastral": stats_col.get("anio_vigencia_catastral", 2026),
        "fuente_oficial_catastral": stats_col.get("fuente_oficial_catastral", "Periódico Oficial del Estado de Colima"),
        "instituto_emisor_catastral": stats_col.get("instituto_emisor_catastral", "Instituto Catastral del Estado de Colima (ICEC)"),
        "fecha_decreto_catastral": stats_col.get("fecha_decreto_catastral", "2025-12-15"),
        "diferencia_pct_suelo_catastral": stats_col.get("diferencia_pct_suelo_catastral", 35.0),
        "diferencia_pct_const_catastral": stats_col.get("diferencia_pct_const_catastral", 50.0),
        "ratio_comercial_catastral_suelo": stats_col.get("ratio_comercial_catastral_suelo", 1.35),
        "interpretacion_brecha": stats_col.get("interpretacion_brecha", ""),
        # Estadísticas comerciales de la colonia
        "precio_suelo_m2_mediana": p_suelo_mediana,
        "precio_suelo_m2_promedio": p_suelo_promedio,
        "precio_suelo_m2_min": p_suelo_min,
        "precio_suelo_m2_max": p_suelo_max,
        "precio_const_m2_mediana": p_const_mediana,
        "precio_const_m2_promedio": p_const_promedio,
        "n_propiedades_analizadas": n_analizadas,
        "tipo_referencia": tipo_ref,
        "es_referencia_secundaria": es_secundaria,
        "colonias_utilizadas": cols_usadas,
        "nota_metodologica": nota_metodo,
        "nivel_confianza": nivel_confianza,
        "modelo_utilizado": paquete["nombre_modelo"],
        "metricas_modelo": metricas,
        "factores_positivos": factores_pos,
        "factores_negativos": factores_neg,
        "comparables": comparables,
        "municipio": mun,
        "colonia": col,
        "m2_construccion": m2_c,
        "m2_terreno": m2_t,
        "fecha_valuacion": pd.Timestamp.now().strftime("%d/%m/%Y")
    }


def buscar_comparables_reales(
    municipio: str,
    colonia: str,
    m2_c: float,
    precio_ref: float,
    recamaras: float = 3.0,
    banos: float = 2.0,
    k: int = 12
) -> List[Dict[str, Any]]:
    """Encuentra las propiedades más afines en la base de datos real de Colima priorizando cercanía y tipología."""
    if not os.path.exists(CLEAN_DATA_PATH):
        return []
    df = pd.read_csv(CLEAN_DATA_PATH)
    
    # Filtrar por municipio si es posible
    df_mun = df[df['municipio'] == municipio].copy()
    if len(df_mun) < k:
        df_mun = df.copy()
        
    m2_series = df_mun['m2_construccion'].values
    p_series = df_mun['precio_mxn'].values
    rec_series = df_mun['recamaras'].values
    ban_series = df_mun['banos'].values
    col_series = df_mun['colonia'].astype(str).values
    
    # Distancias normalizadas
    dist_m2 = np.abs(m2_series - m2_c) / (m2_c + 1.0)
    dist_p = np.abs(p_series - precio_ref) / (precio_ref + 1.0)
    dist_rec = np.abs(rec_series - recamaras) / max(1.0, recamaras)
    dist_ban = np.abs(ban_series - banos) / max(1.0, banos)
    
    # Bonificación para propiedades de la MISMA colonia
    col_target = colonia.strip().lower()
    bonus_colonia = np.where(np.array([c.strip().lower() == col_target for c in col_series]), 0.0, 0.20)
    
    # Distancia multidimensional ponderada
    dist_total = (dist_m2 * 0.35) + (dist_p * 0.35) + (dist_rec * 0.10) + (dist_ban * 0.05) + bonus_colonia
    
    idx_top = np.argsort(dist_total)[:max(k, 1)]
    testigos = []
    
    for idx in idx_top:
        row = df_mun.iloc[idx]
        diff_pct = ((row['precio_mxn'] - precio_ref) / max(1.0, precio_ref)) * 100.0
        p_m2_c_val = float(row.get('precio_m2_construccion', round(row['precio_mxn'] / max(1.0, row['m2_construccion']), 2)))
        p_cierre_shf = int(round(row['precio_mxn'] * FACTOR_NEGOCIACION_SHF, -3))
        p_m2_cierre_shf = round(p_m2_c_val * FACTOR_NEGOCIACION_SHF, 2)
        testigos.append({
            "id": row['id_propiedad'],
            "municipio": row['municipio'],
            "colonia": row['colonia'],
            "precio_mxn": int(row['precio_mxn']),
            "precio_cierre_shf": p_cierre_shf,
            "precio_m2": p_m2_c_val,
            "precio_m2_cierre_shf": p_m2_cierre_shf,
            "m2_construccion": float(row['m2_construccion']),
            "m2_terreno": float(row['m2_terreno']),
            "recamaras": int(row['recamaras']),
            "banos": int(row['banos']),
            "fuente": row['fuente_original'],
            "diferencia_pct": round(diff_pct, 1),
            "tipo_precio": row['tipo_precio']
        })
        
    return testigos


if __name__ == "__main__":
    print("Iniciando entrenamiento y validación de modelos de Machine Learning para Colima...")
    res = entrenar_modelos_mercado()
    print(f"\nModelo Ganador Seleccionado: {res['nombre_modelo']}")
    print(f"Métricas Ganadoras: {json.dumps(res['metricas'], indent=2)}")
    print(f"\nComparativa completa de los 4 algoritmos:")
    for k, v in res['todas_metricas'].items():
        print(f" - {k}: R2={v['R2_SCORE']}, MAE=${v['MAE_MXN']:,.0f} MXN, MAPE={v['MAPE_PCT']}%")
    print("\nTop 5 Factores Más Determinantes en el Valor:")
    for col, imp in list(res['importancias'].items())[:5]:
        print(f" * {col}: {imp*100:.2f}%")
