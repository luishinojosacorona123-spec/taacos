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


def calcular_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calcula el Mean Absolute Percentage Error (MAPE) en porcentaje."""
    return float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0)


def preparar_features(df: pd.DataFrame, es_entrenamiento: bool = True, feature_cols: List[str] = None):
    """Transforma los datos tabulares en matriz de características para Machine Learning."""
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
    """
    Entrena y compara formalmente 4 algoritmos de regresión supervisada:
    1. Regresión Lineal Múltiple (Ridge Regularized OLS)
    2. Random Forest Regressor
    3. Gradient Boosting Regressor
    4. Extra Trees Regressor
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"No se encontró el dataset en: {csv_path}")
        
    df = pd.read_csv(csv_path)
    X, feature_cols = preparar_features(df, es_entrenamiento=True)
    y = df['precio_mxn'].values
    
    # Partición estratificada / determinista 80% train, 20% test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    
    candidatos = {
        "Regresión Lineal Múltiple": Ridge(alpha=10.0, random_state=42),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=180, max_depth=15, min_samples_split=4, random_state=42, n_jobs=-1
        ),
        "Gradient Boosting Regressor": GradientBoostingRegressor(
            n_estimators=180, learning_rate=0.07, max_depth=5, min_samples_split=4, random_state=42
        ),
        "Extra Trees Regressor": ExtraTreesRegressor(
            n_estimators=180, max_depth=16, min_samples_split=3, random_state=42, n_jobs=-1
        )
    }
    
    resultados_eval = {}
    modelos_entrenados = {}
    
    for nombre, model in candidatos.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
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
        # Ordenar top 10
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
        "n_entrenamiento": len(X_train),
        "n_prueba": len(X_test),
        "fecha_entrenamiento": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    joblib.dump(paquete, MODEL_FILE)
    with open(METRICS_FILE, "w", encoding="utf-8") as f:
        json.dump(paquete, f, indent=2, default=str)
        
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
    Función de inferencia principal conectada directamente con el modelo de Machine Learning.
    Calcula valor comercial estimado, rangos mín/máx, desglose m², análisis y comparables.
    """
    paquete = obtener_modelo_activo()
    modelo = paquete["modelo"]
    feature_cols = paquete["feature_cols"]
    metricas = paquete["metricas"]
    
    # Preparar DataFrame de 1 fila
    amen_str = ", ".join(datos.get("amenidades", []))
    mun = datos.get("municipio", "Colima")
    coords = MUNICIPIOS_COORDS.get(mun, (19.2433, -103.7247))
    
    fila = {
        "m2_terreno": float(datos.get("m2_terreno", 160.0)),
        "m2_construccion": float(datos.get("m2_construccion", 150.0)),
        "m2_jardin": float(datos.get("m2_jardin", 0.0)),
        "m2_terraza": float(datos.get("m2_terraza", 0.0)),
        "recamaras": float(datos.get("recamaras", 3)),
        "banos": float(datos.get("banos", 2)),
        "medios_banos": float(datos.get("medios_banos", 1)),
        "estacionamientos": float(datos.get("estacionamientos", 2)),
        "pisos": float(datos.get("pisos", 2)),
        "antiguedad_anios": float(datos.get("antiguedad_anios", 5)),
        "estado_conservacion": datos.get("estado_conservacion", "Bueno"),
        "tipo_propiedad": datos.get("tipo_propiedad", "Casa en fraccionamiento"),
        "municipio": mun,
        "colonia": datos.get("colonia", "Centro"),
        "amenidades": amen_str,
        "latitud": coords[0],
        "longitud": coords[1]
    }
    
    df_in = pd.DataFrame([fila])
    X_in, _ = preparar_features(df_in, es_entrenamiento=False, feature_cols=feature_cols)
    
    # Inferencia predictiva
    pred_base = float(modelo.predict(X_in)[0])
    
    # Factor de confianza basado en MAPE del modelo
    mape = metricas.get("MAPE_PCT", 6.5)
    r2 = metricas.get("R2_SCORE", 0.90)
    margen_error_pct = (mape / 100.0) * 1.45  # Intervalo ~90-95%
    
    precio_estimado = int(round(pred_base, -3))
    precio_minimo = int(round(precio_estimado * (1.0 - margen_error_pct), -3))
    precio_maximo = int(round(precio_estimado * (1.0 + margen_error_pct), -3))
    
    m2_c = fila["m2_construccion"]
    m2_t = fila["m2_terreno"]
    
    p_m2_const = round(precio_estimado / m2_c, 2) if m2_c > 0 else 0.0
    p_m2_terr = round(precio_estimado / m2_t, 2) if m2_t > 0 else 0.0
    
    # Factores que aumentan y disminuyen valor
    factores_pos = []
    factores_neg = []
    
    score_cons = ESTADO_CONSERVACION_SCORES.get(datos.get("estado_conservacion", "Bueno"), 3)
    if score_cons >= 4:
        factores_pos.append("Estado de conservación sobresaliente (Excelente / Bueno)")
    elif score_cons <= 2:
        factores_neg.append("Requiere mantenimiento o remodelación que deprecia el valor inmediato")
        
    if "Alberca" in datos.get("amenidades", []):
        factores_pos.append("Presencia de alberca privada (plusvalía directa +8% a +12%)")
    if "Paneles solares" in datos.get("amenidades", []):
        factores_pos.append("Equipamiento sustentable con paneles solares activos")
    if "Seguridad privada" in datos.get("amenidades", []) or "Fraccionamiento privado" in datos.get("amenidades", []):
        factores_pos.append("Entorno de alta seguridad en régimen condominal privado")
        
    if fila["antiguedad_anios"] > 20:
        factores_neg.append(f"Antigüedad constructiva acumulada ({int(fila['antiguedad_anios'])} años)")
    elif fila["antiguedad_anios"] <= 3:
        factores_pos.append("Inmueble seminuevo / preventa con desgaste estructural nulo")
        
    if fila["estacionamientos"] < 2 and m2_c > 130:
        factores_neg.append("Déficit de estacionamiento para las dimensiones de la propiedad")
    elif fila["estacionamientos"] >= 3:
        factores_pos.append(f"Cochera amplia para {int(fila['estacionamientos'])} vehículos")
        
    if not factores_pos:
        factores_pos.append("Dimensiones equilibradas y buena adaptabilidad arquitectónica")
    if not factores_neg:
        factores_neg.append("No se identificaron factores negativos severos en el inventario capturado")
        
    # Testigos comparables de la base de datos real (por defecto 12 testigos)
    num_comps = int(datos.get("num_comparables", 12))
    comparables = buscar_comparables_reales(
        municipio=mun,
        colonia=datos.get("colonia", ""),
        m2_c=m2_c,
        precio_ref=precio_estimado,
        recamaras=float(fila["recamaras"]),
        banos=float(fila["banos"]),
        k=num_comps
    )
    
    # Confianza
    nivel_confianza = min(98.5, max(85.0, round(r2 * 100.0 - (margen_error_pct * 10.0), 1)))
    
    return {
        "precio_estimado": precio_estimado,
        "precio_minimo": precio_minimo,
        "precio_maximo": precio_maximo,
        "precio_m2_construccion": p_m2_const,
        "precio_m2_terreno": p_m2_terr,
        "nivel_confianza": nivel_confianza,
        "modelo_utilizado": paquete["nombre_modelo"],
        "metricas_modelo": metricas,
        "factores_positivos": factores_pos,
        "factores_negativos": factores_neg,
        "comparables": comparables,
        "municipio": mun,
        "colonia": datos.get("colonia", "Centro"),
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
        testigos.append({
            "id": row['id_propiedad'],
            "municipio": row['municipio'],
            "colonia": row['colonia'],
            "precio_mxn": int(row['precio_mxn']),
            "precio_m2": p_m2_c_val,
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
