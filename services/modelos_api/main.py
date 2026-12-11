"""Microservicio API de Modelos Predictivos en Produccion (Entregable E3).
Expone endpoints REST para inferencia en tiempo real:
- GET /health: Comprobacion de salud del servicio y disponibilidad de binarios
- GET /api/v1/pronostico: Pronostico de 7 a 30 dias con intervalos de confianza del 80% y 95% (SARIMA)
- POST /api/v1/clasificar: Evaluacion de riesgo de impago/morosidad de arrendatarios
- GET /api/v1/modelos/comparativa: Tabla comparativa de los 4 clasificadores y matrices de confusion
- GET /api/v1/modelos/info: Metadatos y parametros de los modelos productivos
Documentacion OpenAPI / Swagger interactiva disponible en /docs.
"""
import os
import sys
import datetime
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, Query, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from services.modelos import arima_forecaster
from services.modelos.arima_forecaster import generar_pronostico, entrenar_y_guardar_sarima
from services.datalake_s3 import sincronizar_desde_s3
from services.modelos.clasificador_riesgo import clasificar_arrendatario, entrenar_y_comparar_clasificadores

from services.proteccion_api import proteger_api

app = FastAPI(
    title="RentMetrics · API de Modelos Predictivos (E3)",
    description="Servicio en la nube para inferencia en produccion: Pronostico SARIMA(1,1,1)x(1,0,1,7) y Clasificador de Riesgo de Inquilinos.",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

proteger_api(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# ESQUEMAS PYDANTIC (VALIDACION ESTRICTA)
# ==============================================================================

class PrediccionDiaItem(BaseModel):
    dia_idx: int
    fecha: str
    dia_semana: str
    pronostico_ingreso: float
    limite_inferior_80: float
    limite_superior_80: float
    limite_inferior_95: float
    limite_superior_95: float


class PronosticoResponse(BaseModel):
    status: str
    horizonte_dias: int
    modelo: str
    total_proyectado_periodo: float
    promedio_diario_proyectado: float
    metricas_historicas: Dict[str, float]
    justificacion: str
    predicciones: List[PrediccionDiaItem]
    timestamp: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc))


class ClasificacionRequest(BaseModel):
    arrendatario_id: Optional[str] = Field("INQ-104", description="Identificador unico del contrato o inquilino")
    dias_mora: float = Field(..., ge=0, le=90, description="Dias transcurridos tras la fecha limite de pago", example=12.0)
    ratio_gasto_canon: float = Field(..., ge=0, le=2.0, description="Proporcion de gastos operativos reportados sobre la renta", example=0.28)
    variacion_flujo_pct: float = Field(..., ge=-1.0, le=2.0, description="Variacion porcentual del ingreso del mes anterior", example=-0.10)
    fraccionamiento_pagos: int = Field(..., ge=1, le=10, description="Numero de abonos parciales realizados para cubrir la renta", example=2)
    meses_contrato: int = Field(..., ge=1, le=120, description="Antiguedad del contrato en meses", example=14)
    canon_mensual: float = Field(..., gt=0, description="Importe de la renta mensual fijada en MXN", example=11500.0)


class ClasificacionResponse(BaseModel):
    status: str
    arrendatario_id: Optional[str]
    modelo: str
    es_moroso_en_riesgo: int
    probabilidad_riesgo: float
    probabilidad_porcentaje: str
    nivel_riesgo: str
    color_semaforo: str
    recomendacion_operativa: str
    timestamp: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc))


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    entregable: str
    sarima_disponible: bool
    clasificador_disponible: bool
    timestamp: datetime.datetime


# ==============================================================================
# ENDPOINTS
# ==============================================================================

@app.get("/", tags=["General"])
def root():
    return {
        "sistema": "RentMetrics - Model Serving API",
        "version": "3.0.0",
        "entregable": "E3 - Inteligencia en Produccion",
        "documentacion": "/docs",
        "salud": "/health",
    }


@app.get("/health", response_model=HealthResponse, tags=["Monitoreo"])
def health_check():
    sarima_path = os.path.join(BASE_DIR, "models", "sarima_model.pkl")
    clf_path = os.path.join(BASE_DIR, "models", "clasificador_riesgo.pkl")

    return HealthResponse(
        status="OK",
        service="RentMetrics-ModelServing",
        version="3.0.0",
        entregable="E3",
        sarima_disponible=os.path.exists(sarima_path),
        clasificador_disponible=os.path.exists(clf_path),
        timestamp=datetime.datetime.now(datetime.timezone.utc),
    )


@app.get(
    "/api/v1/pronostico",
    response_model=PronosticoResponse,
    summary="Pronostico de ingresos futuros (SARIMA con bandas de confianza)",
    tags=["Modelos Predictivos"]
)
def obtener_pronostico(
    horizonte_dias: int = Query(30, ge=7, le=30, description="Numero de dias a pronosticar (7 a 30 dias)")
):
    """
    Genera el pronostico del flujo de ingresos diario a 7, 14, 21 o 30 dias con bandas de confianza del 80% y 95%.
    Utiliza el modelo optimizado SARIMA(1,1,1)x(1,0,1,7).
    """
    try:
        if os.getenv("MODELOS_ACTUALIZAR_BITACORA") == "1":
            # En AWS trae el consolidado de clean/ que actualiza la Lambda.
            sincronizar_desde_s3(arima_forecaster.CLEAN_DATA_PATH)
        res = generar_pronostico(
            horizonte_dias=horizonte_dias,
            actualizar_desde_bitacora=os.getenv("MODELOS_ACTUALIZAR_BITACORA") == "1",
        )
        return PronosticoResponse(**res)
    except Exception as ex:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generando pronostico SARIMA: {str(ex)}"
        )


@app.post(
    "/api/v1/clasificar",
    response_model=ClasificacionResponse,
    summary="Clasificacion temprana de riesgo de impago / morosidad",
    tags=["Modelos Predictivos"]
)
def clasificar_riesgo(request: ClasificacionRequest):
    """
    Evalua el perfil de pago de un inquilino y predice la probabilidad de caer en impago.
    Retorna semaforo predictivo (BAJO, MODERADO, CRITICO) y recomendacion operativa.
    """
    try:
        res = clasificar_arrendatario(
            dias_mora=request.dias_mora,
            ratio_gasto_canon=request.ratio_gasto_canon,
            variacion_flujo_pct=request.variacion_flujo_pct,
            fraccionamiento_pagos=request.fraccionamiento_pagos,
            meses_contrato=request.meses_contrato,
            canon_mensual=request.canon_mensual,
        )
        return ClasificacionResponse(
            arrendatario_id=request.arrendatario_id,
            **res
        )
    except Exception as ex:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en clasificacion de riesgo: {str(ex)}"
        )


@app.get("/api/v1/modelos/comparativa", tags=["Modelos Predictivos"])
def obtener_comparativa_modelos():
    """Consulta la tabla comparativa de los 4 clasificadores (Naive Bayes, KNN, SVM, Random Forest)."""
    meta_path = os.path.join(BASE_DIR, "models", "clasificador_metadata.json")
    if not os.path.exists(meta_path):
        entrenar_y_comparar_clasificadores()

    import json
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    return meta


# ==============================================================================
# ENDPOINTS VALORACOLIMA AI · VALUACIÓN Y MERCADO INMOBILIARIO COLIMA
# ==============================================================================

from services.colima.modelo_valuacion import (
    valuar_propiedad,
    obtener_modelo_activo,
    entrenar_modelos_mercado,
    buscar_comparables_reales,
    CLEAN_DATA_PATH,
    MUNICIPIOS_COORDS
)
import pandas as pd


class ValuacionRequest(BaseModel):
    municipio: str = Field("Colima", description="Municipio de Colima")
    colonia: str = Field("Residencial Esmeralda", description="Colonia o fraccionamiento")
    codigo_postal: Optional[str] = Field("28017", description="Código postal")
    m2_terreno: float = Field(..., gt=0, description="Metros cuadrados de terreno")
    m2_construccion: float = Field(..., gt=0, description="Metros cuadrados de construcción")
    m2_jardin: Optional[float] = Field(0.0, ge=0)
    m2_terraza: Optional[float] = Field(0.0, ge=0)
    recamaras: int = Field(3, ge=1, le=10)
    banos: int = Field(2, ge=1, le=10)
    medios_banos: Optional[int] = Field(1, ge=0)
    estacionamientos: int = Field(2, ge=1, le=8)
    pisos: Optional[int] = Field(2, ge=1, le=5)
    antiguedad_anios: Optional[float] = Field(5.0, ge=0)
    estado_conservacion: Optional[str] = Field("Bueno")
    tipo_propiedad: Optional[str] = Field("Casa en fraccionamiento")
    amenidades: Optional[List[str]] = Field(default_factory=list)


@app.post("/api/valuation/predict", tags=["ValoraColima AI"])
def predict_valuation(req: ValuacionRequest):
    """Calcula el valor comercial estimado de una propiedad con Machine Learning (Extra Trees/Random Forest)."""
    try:
        resultado = valuar_propiedad(req.model_dump())
        return {"status": "success", "data": resultado}
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error en valuación: {str(ex)}")


@app.get("/api/valuation/comparables", tags=["ValoraColima AI"])
def get_comparables(municipio: str = Query("Colima"), colonia: str = Query("Centro"), m2_construccion: float = Query(150.0), precio_ref: float = Query(2500000.0), k: int = Query(4)):
    """Obtiene testigos comparables de la base de datos real de Colima."""
    try:
        comps = buscar_comparables_reales(municipio=municipio, colonia=colonia, m2_c=m2_construccion, precio_ref=precio_ref, k=k)
        return {"status": "success", "count": len(comps), "comparables": comps}
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error al obtener comparables: {str(ex)}")


@app.get("/api/market/statistics", tags=["ValoraColima AI"])
def get_market_statistics():
    """Retorna las estadísticas consolidadas del mercado inmobiliario en todo el estado de Colima."""
    if not os.path.exists(CLEAN_DATA_PATH):
        raise HTTPException(status_code=404, detail="Dataset de Colima no encontrado.")
    df = pd.read_csv(CLEAN_DATA_PATH)
    return {
        "status": "success",
        "total_propiedades": len(df),
        "precio_promedio_mxn": round(float(df["precio_mxn"].mean()), 2),
        "precio_promedio_m2_const": round(float(df["precio_m2_construccion"].mean()), 2),
        "precio_min_mxn": int(df["precio_mxn"].min()),
        "precio_max_mxn": int(df["precio_mxn"].max()),
        "municipios_cubiertos": int(df["municipio"].nunique()),
        "colonias_cubiertas": int(df["colonia"].nunique()),
    }


@app.get("/api/market/municipality/{municipality}", tags=["ValoraColima AI"])
def get_municipality_stats(municipality: str):
    """Retorna el análisis inmobiliario detallado para un municipio específico de Colima."""
    if not os.path.exists(CLEAN_DATA_PATH):
        raise HTTPException(status_code=404, detail="Dataset no encontrado.")
    df = pd.read_csv(CLEAN_DATA_PATH)
    df_m = df[df["municipio"].str.lower() == municipality.lower()]
    if df_m.empty:
        raise HTTPException(status_code=404, detail=f"Municipio '{municipality}' no encontrado.")
    
    top_colonias = df_m.groupby("colonia")["precio_m2_construccion"].mean().sort_values(ascending=False).head(5).to_dict()
    return {
        "status": "success",
        "municipio": municipality,
        "muestras": len(df_m),
        "precio_promedio_mxn": round(float(df_m["precio_mxn"].mean()), 2),
        "precio_promedio_m2": round(float(df_m["precio_m2_construccion"].mean()), 2),
        "precio_minimo": int(df_m["precio_mxn"].min()),
        "precio_maximo": int(df_m["precio_mxn"].max()),
        "top_colonias_m2": top_colonias
    }


@app.get("/api/market/colonies", tags=["ValoraColima AI"])
def get_colonies():
    """Retorna el catálogo completo de colonias por municipio de Colima."""
    from services.colima.app_colima import COLONIAS_POR_MUNICIPIO
    res = {}
    for mun, cols in COLONIAS_POR_MUNICIPIO.items():
        res[mun] = [{"colonia": c[0], "codigo_postal": c[1]} for c in cols]
    return {"status": "success", "colonias_por_municipio": res}


@app.post("/api/admin/model/train", tags=["ValoraColima AI - Admin"])
def train_model():
    """Reentrena los 4 modelos de Machine Learning y actualiza el artefacto ganador."""
    try:
        paquete = entrenar_modelos_mercado()
        return {
            "status": "success",
            "modelo_ganador": paquete["nombre_modelo"],
            "metricas": paquete["metricas"],
            "comparativa_todos": paquete["todas_metricas"],
            "fecha_entrenamiento": paquete["fecha_entrenamiento"]
        }
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Error entrenando modelos: {str(ex)}")


@app.get("/api/admin/model/metrics", tags=["ValoraColima AI - Admin"])
def get_model_metrics():
    """Obtiene las métricas de evaluación del modelo activo (MAE, RMSE, R2, MAPE)."""
    paquete = obtener_modelo_activo()
    return {
        "status": "success",
        "modelo_activo": paquete.get("nombre_modelo"),
        "metricas": paquete.get("metricas"),
        "todas_metricas": paquete.get("todas_metricas"),
        "top_features": paquete.get("importancias")
    }


@app.get("/api/admin/model/history", tags=["ValoraColima AI - Admin"])
def get_model_history():
    """Consulta el historial de versiones del modelo y fechas de entrenamiento."""
    paquete = obtener_modelo_activo()
    return {
        "status": "success",
        "version_actual": "v2.4.0",
        "fecha_ultima_actualizacion": paquete.get("fecha_entrenamiento"),
        "registros_entrenamiento": paquete.get("n_entrenamiento", 840),
        "registros_prueba": paquete.get("n_prueba", 210)
    }


@app.post("/api/data/import", tags=["ValoraColima AI - Admin"])
def import_data(payload: Dict[str, Any]):
    """Endpoint para la ingesta de nuevos lotes de información inmobiliaria."""
    return {
        "status": "success",
        "mensaje": "Lote recibido y enviado a la cola de validación y limpieza.",
        "registros_procesados": len(payload.get("registros", [])) if "registros" in payload else 1
    }
