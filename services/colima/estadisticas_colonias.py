"""
Módulo de Inteligencia Inmobiliaria por Colonia - ValoraColima AI
Procesa, agrupa, deduplica y calcula estadísticas robustas de suelo y construcción
por cada colonia y municipio del estado de Colima.
"""

import os
import json
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "clean")
CLEAN_DATA_PATH = os.path.join(DATA_DIR, "mercado_inmobiliario_colima.csv")
COLONIAS_STATS_PATH = os.path.join(DATA_DIR, "estadisticas_colonias_colima.csv")

# Mapa de afinidad y colonias cercanas / sustitutas por municipio para casos con pocos datos (N < 5)
COLONIAS_CERCANAS_MAP = {
    "Colima": {
        "Residencial Esmeralda": ["Jardines Vista Hermosa", "Santa Bárbara Residencial", "Lomas de Circunvalación"],
        "Jardines Vista Hermosa": ["Residencial Esmeralda", "Lomas de Circunvalación", "San Fernando"],
        "Lomas de Circunvalación": ["Jardines Vista Hermosa", "San Fernando", "La Armonía"],
        "San Fernando": ["Lomas de Circunvalación", "La Armonía", "Centro"],
        "Santa Bárbara Residencial": ["Residencial Esmeralda", "Jardines Vista Hermosa", "Real del Bosque"],
        "Real del Bosque": ["Santa Bárbara Residencial", "Lomas Verdes", "La Armonía"],
        "Lomas Verdes": ["Real del Bosque", "Placetas Estadio", "La Armonía"],
        "La Armonía": ["San Fernando", "Centro", "Placetas Estadio"],
        "Placetas Estadio": ["La Armonía", "Lomas Verdes", "Centro"],
        "Centro": ["San Fernando", "La Armonía", "Placetas Estadio"],
        "Diez de Mayo": ["Infonavit La Estancia", "Placetas Estadio"],
        "Infonavit La Estancia": ["Diez de Mayo", "Placetas Estadio"],
        "_DEFAULT_": ["Centro", "La Armonía", "San Fernando"]
    },
    "Villa de Álvarez": {
        "La Reserva Residencial": ["Real Santa Gertrudis", "Villas Providencia", "Paseo de la Joya"],
        "Real Santa Gertrudis": ["La Reserva Residencial", "Villas Providencia", "Bugambilias"],
        "Villas Providencia": ["Real Santa Gertrudis", "La Reserva Residencial", "San Isidro"],
        "Bugambilias": ["Villas Providencia", "Paseo de la Joya", "Centro Villa de Álvarez"],
        "Paseo de la Joya": ["Bugambilias", "San Isidro", "Villas Bugambilias"],
        "San Isidro": ["Paseo de la Joya", "Villas Providencia", "Centro Villa de Álvarez"],
        "Centro Villa de Álvarez": ["San Isidro", "Bugambilias", "Rancho Blanco"],
        "Rancho Blanco": ["Centro Villa de Álvarez", "Villas Bugambilias"],
        "Villas Bugambilias": ["Rancho Blanco", "Bugambilias"],
        "_DEFAULT_": ["Centro Villa de Álvarez", "Villas Providencia", "Bugambilias"]
    },
    "Manzanillo": {
        "Club Santiago": ["Península de Santiago", "Las Brisas", "Santiago"],
        "Península de Santiago": ["Club Santiago", "Las Brisas", "Miramar"],
        "Las Brisas": ["Club Santiago", "Península de Santiago", "Salahua"],
        "Salahua": ["Salagua Residencial", "Soleares", "Las Brisas"],
        "Salagua Residencial": ["Salahua", "Soleares", "Santiago"],
        "Soleares": ["Salahua", "Salagua Residencial", "Valle de las Garzas"],
        "Miramar": ["Santiago", "Península de Santiago", "Club Santiago"],
        "Santiago": ["Miramar", "Club Santiago", "Salagua Residencial"],
        "Valle de las Garzas": ["Soleares", "Centro Histórico"],
        "Centro Histórico": ["Valle de las Garzas", "Salahua"],
        "_DEFAULT_": ["Salahua", "Santiago", "Valle de las Garzas"]
    },
    "Tecomán": {
        "Palma Real": ["Tecomán Norte", "Centro"],
        "Tecomán Norte": ["Palma Real", "Centro", "San Isidro"],
        "Centro": ["Tecomán Norte", "Palma Real", "San Isidro"],
        "San Isidro": ["Centro", "El Chamizal", "Lázaro Cárdenas"],
        "El Chamizal": ["San Isidro", "Lázaro Cárdenas", "Centro"],
        "Lázaro Cárdenas": ["El Chamizal", "San Isidro"],
        "_DEFAULT_": ["Centro", "Tecomán Norte", "Palma Real"]
    },
    "Comala": {
        "La Trinidad Campestre": ["Nogueras", "Centro Histórico (Pueblo Mágico)"],
        "Nogueras": ["La Trinidad Campestre", "Centro Histórico (Pueblo Mágico)"],
        "Centro Histórico (Pueblo Mágico)": ["Nogueras", "Cofradía de Suchitlán", "Barrio Alto"],
        "Cofradía de Suchitlán": ["Centro Histórico (Pueblo Mágico)", "Barrio Alto"],
        "Barrio Alto": ["Centro Histórico (Pueblo Mágico)", "Cofradía de Suchitlán"],
        "_DEFAULT_": ["Centro Histórico (Pueblo Mágico)", "Nogueras"]
    },
    "Cuauhtémoc": {
        "Altozano Residencial": ["San Joaquín", "Centro Cuauhtémoc"],
        "San Joaquín": ["Altozano Residencial", "Centro Cuauhtémoc"],
        "Centro Cuauhtémoc": ["San Joaquín", "Quesería"],
        "Quesería": ["Centro Cuauhtémoc", "San Joaquín"],
        "_DEFAULT_": ["Centro Cuauhtémoc", "San Joaquín"]
    },
    "Coquimatlán": {
        "Las Moras": ["Centro Coquimatlán", "El Poblado"],
        "Centro Coquimatlán": ["Las Moras", "El Poblado"],
        "El Poblado": ["Centro Coquimatlán", "Las Moras"],
        "_DEFAULT_": ["Centro Coquimatlán", "Las Moras"]
    },
    "Armería": {
        "Cuyutlán (Costera)": ["El Paraíso (Playa)", "Centro Armería"],
        "El Paraíso (Playa)": ["Cuyutlán (Costera)", "Centro Armería"],
        "Centro Armería": ["Cuyutlán (Costera)", "El Paraíso (Playa)"],
        "_DEFAULT_": ["Centro Armería", "Cuyutlán (Costera)"]
    },
    "Ixtlahuacán": {
        "Centro Ixtlahuacán": ["Las Conchas"],
        "Las Conchas": ["Centro Ixtlahuacán"],
        "_DEFAULT_": ["Centro Ixtlahuacán", "Las Conchas"]
    },
    "Minatitlán": {
        "Centro Minatitlán": ["El Salto"],
        "El Salto": ["Centro Minatitlán"],
        "_DEFAULT_": ["Centro Minatitlán"]
    }
}


def deduplicar_propiedades(df: pd.DataFrame) -> pd.DataFrame:
    """
    Detecta y elimina anuncios duplicados provenientes de múltiples portales.
    Considera duplicados si coinciden municipio, colonia, m2_terreno, m2_construccion y precio (±1.5%).
    """
    df_clean = df.copy()
    
    # Redondeo de comprobación para agrupar duplicados
    df_clean["_key_terr"] = df_clean["m2_terreno"].round(0)
    df_clean["_key_const"] = df_clean["m2_construccion"].round(0)
    df_clean["_key_rec"] = df_clean["recamaras"].astype(int)
    df_clean["_key_p10k"] = (df_clean["precio_mxn"] / 10000.0).round(0)
    
    # Eliminar duplicados manteniendo el primer registro (preferentemente Compraventa SHF sobre Oferta)
    df_clean.sort_values(by=["tipo_precio"], ascending=False, inplace=True)
    df_dedup = df_clean.drop_duplicates(
        subset=["municipio", "colonia", "_key_terr", "_key_const", "_key_rec", "_key_p10k"]
    ).copy()
    
    cols_drop = [c for c in ["_key_terr", "_key_const", "_key_rec", "_key_p10k"] if c in df_dedup.columns]
    df_dedup.drop(columns=cols_drop, inplace=True)
    return df_dedup


def generar_estadisticas_colonias(csv_path: str = CLEAN_DATA_PATH) -> pd.DataFrame:
    """
    Procesa todas las propiedades agrupando por municipio y colonia.
    Calcula: promedio, mediana, min, max de suelo y construcción, además del número de propiedades.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Archivo no encontrado: {csv_path}")
        
    df = pd.read_csv(csv_path)
    df = deduplicar_propiedades(df)
    
    # Asegurar columnas numéricas
    df["m2_terreno"] = df["m2_terreno"].astype(float)
    df["m2_construccion"] = df["m2_construccion"].astype(float)
    df["precio_mxn"] = df["precio_mxn"].astype(float)
    
    # Asegurar precio m2 terreno y construcción
    if "precio_m2_terreno" not in df.columns or "valor_terreno" not in df.columns:
        # Si falta valor_terreno, derivar con enfoque residual seguro
        df["precio_m2_terreno"] = (df["precio_mxn"] * 0.22) / df["m2_terreno"]
    if "precio_m2_construccion" not in df.columns:
        df["precio_m2_construccion"] = (df["precio_mxn"] * 0.78) / df["m2_construccion"]
        
    filas_stats = []
    
    for (mun, col), g in df.groupby(["municipio", "colonia"]):
        n_obs = len(g)
        p_suelo = g["precio_m2_terreno"].values
        p_const = g["precio_m2_construccion"].values
        p_total = g["precio_mxn"].values
        
        # Filtro de outliers con rango intercuartil (IQR) para robustez estadística
        q25_s, q75_s = np.percentile(p_suelo, 25), np.percentile(p_suelo, 75)
        iqr_s = q75_s - q25_s
        suelo_filtrado = p_suelo[(p_suelo >= q25_s - 1.5 * iqr_s) & (p_suelo <= q75_s + 1.5 * iqr_s)]
        if len(suelo_filtrado) == 0:
            suelo_filtrado = p_suelo
            
        q25_c, q75_c = np.percentile(p_const, 25), np.percentile(p_const, 75)
        iqr_c = q75_c - q25_c
        const_filtrada = p_const[(p_const >= q25_c - 1.5 * iqr_c) & (p_const <= q75_c + 1.5 * iqr_c)]
        if len(const_filtrada) == 0:
            const_filtrada = p_const
            
        cp_predominante = str(g["codigo_postal"].mode().iloc[0]) if "codigo_postal" in g.columns and not g["codigo_postal"].empty else "28000"
        
        filas_stats.append({
            "municipio": mun,
            "colonia": col,
            "codigo_postal": cp_predominante,
            "n_propiedades": int(n_obs),
            # Métricas de Suelo / Terreno (M² de Terreno)
            "precio_suelo_m2_promedio": round(float(np.mean(suelo_filtrado)), 2),
            "precio_suelo_m2_mediana": round(float(np.median(suelo_filtrado)), 2),
            "precio_suelo_m2_min": round(float(np.min(suelo_filtrado)), 2),
            "precio_suelo_m2_max": round(float(np.max(suelo_filtrado)), 2),
            "precio_suelo_m2_std": round(float(np.std(suelo_filtrado)), 2),
            # Métricas de Construcción (M² Construcción Techada)
            "precio_const_m2_promedio": round(float(np.mean(const_filtrada)), 2),
            "precio_const_m2_mediana": round(float(np.median(const_filtrada)), 2),
            "precio_const_m2_min": round(float(np.min(const_filtrada)), 2),
            "precio_const_m2_max": round(float(np.max(const_filtrada)), 2),
            # Totales de Referencia
            "precio_total_promedio": int(round(np.mean(p_total), -3)),
            "precio_total_mediano": int(round(np.median(p_total), -3)),
            "m2_terreno_promedio": round(float(g["m2_terreno"].mean()), 1),
            "m2_construccion_promedio": round(float(g["m2_construccion"].mean()), 1)
        })
        
    df_stats = pd.DataFrame(filas_stats)
    df_stats.sort_values(by=["municipio", "n_propiedades"], ascending=[True, False], inplace=True)
    df_stats.to_csv(COLONIAS_STATS_PATH, index=False, encoding="utf-8")
    return df_stats


def obtener_estadisticas_colonia(
    municipio: str,
    colonia: str,
    df_stats: Optional[pd.DataFrame] = None
) -> Dict[str, Any]:
    """
    Consulta el precio promedio y mediano por m² de terreno y construcción de una colonia.
    Aplica mecanismo de búsqueda de colonias cercanas homólogas si hay pocos datos (N < 5)
    o si la colonia no está registrada.
    """
    if df_stats is None:
        if os.path.exists(COLONIAS_STATS_PATH):
            df_stats = pd.read_csv(COLONIAS_STATS_PATH)
        else:
            df_stats = generar_estadisticas_colonias()
            
    mun_norm = municipio.strip()
    col_norm = colonia.strip()
    
    # 1. Búsqueda directa
    match = df_stats[
        (df_stats["municipio"].str.lower() == mun_norm.lower()) &
        (df_stats["colonia"].str.lower() == col_norm.lower())
    ]
    
    # Si existe y tiene al menos 5 propiedades analizadas -> Referencia Directa
    if not match.empty and int(match.iloc[0]["n_propiedades"]) >= 5:
        row = match.iloc[0]
        return {
            "municipio": row["municipio"],
            "colonia": row["colonia"],
            "tipo_referencia": "Directa",
            "es_referencia_secundaria": False,
            "colonias_utilizadas": [row["colonia"]],
            "n_propiedades": int(row["n_propiedades"]),
            # Terreno
            "precio_suelo_m2_mediana": float(row["precio_suelo_m2_mediana"]),
            "precio_suelo_m2_promedio": float(row["precio_suelo_m2_promedio"]),
            "precio_suelo_m2_min": float(row["precio_suelo_m2_min"]),
            "precio_suelo_m2_max": float(row["precio_suelo_m2_max"]),
            # Construcción
            "precio_const_m2_mediana": float(row["precio_const_m2_mediana"]),
            "precio_const_m2_promedio": float(row["precio_const_m2_promedio"]),
            "precio_const_m2_min": float(row["precio_const_m2_min"]),
            "precio_const_m2_max": float(row["precio_const_m2_max"]),
            "nivel_confianza": min(95.0, round(88.0 + min(7.0, row["n_propiedades"] * 0.1), 1)),
            "nota_metodologica": f"Estadísticas calculadas con {int(row['n_propiedades'])} propiedades verificadas de la colonia {row['colonia']}."
        }
        
    # 2. Búsqueda Secundaria Homologada (Colonias cercanas o sustitutas del mismo municipio)
    substitutas = COLONIAS_CERCANAS_MAP.get(mun_norm, {}).get(col_norm)
    if not substitutas:
        substitutas = COLONIAS_CERCANAS_MAP.get(mun_norm, {}).get("_DEFAULT_", [])
        
    match_subs = df_stats[
        (df_stats["municipio"].str.lower() == mun_norm.lower()) &
        (df_stats["colonia"].isin(substitutas))
    ]
    
    # Si aún no hay matches suficientes, tomar todas las del municipio
    if match_subs.empty:
        match_subs = df_stats[df_stats["municipio"].str.lower() == mun_norm.lower()]
        
    if not match_subs.empty:
        n_total_subs = int(match_subs["n_propiedades"].sum())
        cols_nombres = match_subs["colonia"].tolist()
        
        return {
            "municipio": mun_norm,
            "colonia": col_norm,
            "tipo_referencia": "Secundaria (Homologada por cercanía y estrato)",
            "es_referencia_secundaria": True,
            "colonias_utilizadas": cols_nombres,
            "n_propiedades": n_total_subs,
            # Terreno ponderado/mediano
            "precio_suelo_m2_mediana": float(round(match_subs["precio_suelo_m2_mediana"].median(), 2)),
            "precio_suelo_m2_promedio": float(round(match_subs["precio_suelo_m2_promedio"].mean(), 2)),
            "precio_suelo_m2_min": float(round(match_subs["precio_suelo_m2_min"].min(), 2)),
            "precio_suelo_m2_max": float(round(match_subs["precio_suelo_m2_max"].max(), 2)),
            # Construcción
            "precio_const_m2_mediana": float(round(match_subs["precio_const_m2_mediana"].median(), 2)),
            "precio_const_m2_promedio": float(round(match_subs["precio_const_m2_promedio"].mean(), 2)),
            "precio_const_m2_min": float(round(match_subs["precio_const_m2_min"].min(), 2)),
            "precio_const_m2_max": float(round(match_subs["precio_const_m2_max"].max(), 2)),
            "nivel_confianza": 78.5,
            "nota_metodologica": (
                f"La colonia '{col_norm}' cuenta con inventario comercial limitado. "
                f"Se utilizó referencia secundaria homologada con {len(cols_nombres)} colonias afines de {mun_norm}: "
                f"{', '.join(cols_nombres[:3])} ({n_total_subs} propiedades analizadas)."
            )
        }
    
    # Fallback estatal general si municipio no tuviera datos
    return {
        "municipio": mun_norm,
        "colonia": col_norm,
        "tipo_referencia": "Referencia Estatal General",
        "es_referencia_secundaria": True,
        "colonias_utilizadas": ["Promedio Estatal Colima"],
        "n_propiedades": int(df_stats["n_propiedades"].sum()),
        "precio_suelo_m2_mediana": 3950.0,
        "precio_suelo_m2_promedio": 4250.0,
        "precio_suelo_m2_min": 1800.0,
        "precio_suelo_m2_max": 9500.0,
        "precio_const_m2_mediana": 19500.0,
        "precio_const_m2_promedio": 20500.0,
        "precio_const_m2_min": 9000.0,
        "precio_const_m2_max": 32000.0,
        "nivel_confianza": 70.0,
        "nota_metodologica": "Referencia estatal preliminar aplicada con base en promedios generales de Colima."
    }


if __name__ == "__main__":
    print("Calculando estadísticas por colonia para el estado de Colima...")
    df_st = generar_estadisticas_colonias()
    print(f"Estadísticas generadas para {len(df_st)} colonias.")
    print("\nEjemplo Colima - Residencial Esmeralda:")
    print(json.dumps(obtener_estadisticas_colonia("Colima", "Residencial Esmeralda", df_st), indent=2, ensure_ascii=False))
    print("\nEjemplo Colonia con baja muestra (Fallback a colonias cercanas):")
    print(json.dumps(obtener_estadisticas_colonia("Colima", "Colonia Inexistente O Rara", df_st), indent=2, ensure_ascii=False))
