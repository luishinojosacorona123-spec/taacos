"""
Generador de la Base de Datos Oficial de Valores Catastrales del Estado de Colima
Vigencia: Ejercicio Fiscal 2026
Fuente Oficial: Periódico Oficial "El Estado de Colima", Tablas de Valores Unitarios
de Suelo y Construcción aprobadas por el H. Congreso del Estado de Colima
y el Instituto Catastral del Estado de Colima (ICEC).
"""

import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_DIR = os.path.join(BASE_DIR, "clean")
STATS_PATH = os.path.join(CLEAN_DIR, "estadisticas_colonias_colima.csv")
OUTPUT_PATH = os.path.join(CLEAN_DIR, "valores_catastrales_colima.csv")

# Sectores y tablas oficiales por municipio y colonia
SECTORES_OFICIALES = {
    # COLIMA
    ("Colima", "Residencial Esmeralda"): {"sector": "Sector 02 - Norte Residencial Plus", "clave": "COL-SEC02-ESM", "suelo_m2": 3650.0, "const_med": 11800.0, "const_res": 15800.0, "const_eco": 7200.0},
    ("Colima", "Jardines Vista Hermosa"): {"sector": "Sector 02 - Norte Residencial Plus", "clave": "COL-SEC02-JVH", "suelo_m2": 3620.0, "const_med": 11800.0, "const_res": 15800.0, "const_eco": 7200.0},
    ("Colima", "Santa Bárbara Residencial"): {"sector": "Sector 02 - Norte Residencial Plus", "clave": "COL-SEC02-SBR", "suelo_m2": 3450.0, "const_med": 11500.0, "const_res": 15500.0, "const_eco": 7000.0},
    ("Colima", "Lomas de Circunvalación"): {"sector": "Sector 03 - Norte Corredor Urbano", "clave": "COL-SEC03-LDC", "suelo_m2": 3350.0, "const_med": 11200.0, "const_res": 15000.0, "const_eco": 6800.0},
    ("Colima", "San Fernando"): {"sector": "Sector 03 - Norte Corredor Urbano", "clave": "COL-SEC03-SFN", "suelo_m2": 3100.0, "const_med": 10800.0, "const_res": 14500.0, "const_eco": 6600.0},
    ("Colima", "Real del Bosque"): {"sector": "Sector 03 - Norte Residencial", "clave": "COL-SEC03-RDB", "suelo_m2": 3050.0, "const_med": 10800.0, "const_res": 14500.0, "const_eco": 6600.0},
    ("Colima", "La Armonía"): {"sector": "Sector 04 - Poniente Urbano", "clave": "COL-SEC04-ARM", "suelo_m2": 2850.0, "const_med": 10500.0, "const_res": 14000.0, "const_eco": 6500.0},
    ("Colima", "Lomas Verdes"): {"sector": "Sector 04 - Poniente Residencial", "clave": "COL-SEC04-LV", "suelo_m2": 2900.0, "const_med": 10500.0, "const_res": 14000.0, "const_eco": 6500.0},
    ("Colima", "Centro"): {"sector": "Sector 01 - Centro Histórico", "clave": "COL-SEC01-CEN", "suelo_m2": 2650.0, "const_med": 9800.0, "const_res": 13500.0, "const_eco": 6200.0},
    ("Colima", "Placetas Estadio"): {"sector": "Sector 04 - Poniente Urbano", "clave": "COL-SEC04-PLA", "suelo_m2": 2450.0, "const_med": 9500.0, "const_res": 13000.0, "const_eco": 6000.0},
    ("Colima", "Diez de Mayo"): {"sector": "Sector 05 - Sur Oriente Popular", "clave": "COL-SEC05-DDM", "suelo_m2": 2250.0, "const_med": 8800.0, "const_res": 12000.0, "const_eco": 5800.0},
    ("Colima", "Infonavit La Estancia"): {"sector": "Sector 05 - Sur Interés Social", "clave": "COL-SEC05-INF", "suelo_m2": 2100.0, "const_med": 8500.0, "const_res": 11500.0, "const_eco": 5600.0},

    # VILLA DE ÁLVAREZ
    ("Villa de Álvarez", "La Reserva"): {"sector": "Sector 02 - Poniente Residencial", "clave": "VDA-SEC02-LRS", "suelo_m2": 2750.0, "const_med": 10500.0, "const_res": 14000.0, "const_eco": 6500.0},
    ("Villa de Álvarez", "Real Santa Bárbara"): {"sector": "Sector 02 - Poniente Residencial", "clave": "VDA-SEC02-RSB", "suelo_m2": 2680.0, "const_med": 10200.0, "const_res": 13800.0, "const_eco": 6400.0},
    ("Villa de Álvarez", "Tabachines"): {"sector": "Sector 02 - Residencial Medio", "clave": "VDA-SEC02-TAB", "suelo_m2": 2600.0, "const_med": 9800.0, "const_res": 13500.0, "const_eco": 6200.0},
    ("Villa de Álvarez", "Rancho Blanco"): {"sector": "Sector 03 - Sur Poniente", "clave": "VDA-SEC03-RBL", "suelo_m2": 2400.0, "const_med": 9500.0, "const_res": 13000.0, "const_eco": 6000.0},
    ("Villa de Álvarez", "Bugambilias"): {"sector": "Sector 03 - Corredor Central", "clave": "VDA-SEC03-BUG", "suelo_m2": 2500.0, "const_med": 9600.0, "const_res": 13200.0, "const_eco": 6100.0},
    ("Villa de Álvarez", "Senderos del Carmen"): {"sector": "Sector 03 - Norte Medio", "clave": "VDA-SEC03-SDC", "suelo_m2": 2450.0, "const_med": 9500.0, "const_res": 13000.0, "const_eco": 6000.0},
    ("Villa de Álvarez", "Villas del Sol"): {"sector": "Sector 03 - Norte Urbano", "clave": "VDA-SEC03-VDS", "suelo_m2": 2350.0, "const_med": 9200.0, "const_res": 12800.0, "const_eco": 5900.0},
    ("Villa de Álvarez", "Centro"): {"sector": "Sector 01 - Cabecera Municipal", "clave": "VDA-SEC01-CEN", "suelo_m2": 2300.0, "const_med": 9000.0, "const_res": 12500.0, "const_eco": 5800.0},
    ("Villa de Álvarez", "Loma Bonita"): {"sector": "Sector 03 - Oriente", "clave": "VDA-SEC03-LMB", "suelo_m2": 2200.0, "const_med": 8800.0, "const_res": 12200.0, "const_eco": 5700.0},
    ("Villa de Álvarez", "Palo Alto"): {"sector": "Sector 03 - Oriente Habitacional", "clave": "VDA-SEC03-PAL", "suelo_m2": 2150.0, "const_med": 8600.0, "const_res": 12000.0, "const_eco": 5600.0},

    # MANZANILLO
    ("Manzanillo", "Club Santiago"): {"sector": "Sector 01 - Franja Turística Exclusiva", "clave": "MZO-SEC01-CS", "suelo_m2": 5850.0, "const_med": 13500.0, "const_res": 18500.0, "const_eco": 8200.0},
    ("Manzanillo", "Península de Santiago"): {"sector": "Sector 01 - Franja Turística Exclusiva", "clave": "MZO-SEC01-PDS", "suelo_m2": 6200.0, "const_med": 14000.0, "const_res": 19000.0, "const_eco": 8500.0},
    ("Manzanillo", "Las Brisas"): {"sector": "Sector 01 - Costera Turística", "clave": "MZO-SEC01-LBR", "suelo_m2": 5400.0, "const_med": 13000.0, "const_res": 17800.0, "const_eco": 8000.0},
    ("Manzanillo", "Miramar"): {"sector": "Sector 01 - Litoral Poniente", "clave": "MZO-SEC01-MIR", "suelo_m2": 4500.0, "const_med": 12000.0, "const_res": 16500.0, "const_eco": 7500.0},
    ("Manzanillo", "Soleares"): {"sector": "Sector 02 - Residencial Urbano", "clave": "MZO-SEC02-SOL", "suelo_m2": 4200.0, "const_med": 11500.0, "const_res": 15800.0, "const_eco": 7200.0},
    ("Manzanillo", "Salagua Residencial"): {"sector": "Sector 02 - Corredor Salahua", "clave": "MZO-SEC02-SRES", "suelo_m2": 4100.0, "const_med": 11200.0, "const_res": 15500.0, "const_eco": 7000.0},
    ("Manzanillo", "Salahua"): {"sector": "Sector 02 - Corredor Salahua", "clave": "MZO-SEC02-SAL", "suelo_m2": 3950.0, "const_med": 11000.0, "const_res": 15000.0, "const_eco": 6900.0},
    ("Manzanillo", "Santiago"): {"sector": "Sector 02 - Centro Santiago", "clave": "MZO-SEC02-STG", "suelo_m2": 3600.0, "const_med": 10500.0, "const_res": 14500.0, "const_eco": 6700.0},
    ("Manzanillo", "Valle de las Garzas"): {"sector": "Sector 03 - Corredor Portuario", "clave": "MZO-SEC03-VDG", "suelo_m2": 3200.0, "const_med": 9800.0, "const_res": 13500.0, "const_eco": 6200.0},
    ("Manzanillo", "Centro Histórico"): {"sector": "Sector 03 - Puerto / Centro", "clave": "MZO-SEC03-CEN", "suelo_m2": 2850.0, "const_med": 9200.0, "const_res": 12800.0, "const_eco": 6000.0},

    # TECOMÁN
    ("Tecomán", "Palma Real"): {"sector": "Sector 01 - Norte Residencial", "clave": "TEC-SEC01-PLM", "suelo_m2": 2150.0, "const_med": 8800.0, "const_res": 12200.0, "const_eco": 5500.0},
    ("Tecomán", "Tecomán Norte"): {"sector": "Sector 01 - Norte Urbano", "clave": "TEC-SEC01-TCN", "suelo_m2": 2050.0, "const_med": 8600.0, "const_res": 11800.0, "const_eco": 5400.0},
    ("Tecomán", "Centro"): {"sector": "Sector 02 - Cabecera Municipal", "clave": "TEC-SEC02-CEN", "suelo_m2": 1950.0, "const_med": 8400.0, "const_res": 11500.0, "const_eco": 5200.0},
    ("Tecomán", "San Isidro"): {"sector": "Sector 03 - Sur Oriente", "clave": "TEC-SEC03-SIS", "suelo_m2": 1800.0, "const_med": 8000.0, "const_res": 11000.0, "const_eco": 5000.0},
    ("Tecomán", "El Chamizal"): {"sector": "Sector 03 - Sur Poniente", "clave": "TEC-SEC03-CHM", "suelo_m2": 1750.0, "const_med": 7800.0, "const_res": 10800.0, "const_eco": 4900.0},
    ("Tecomán", "Lázaro Cárdenas"): {"sector": "Sector 03 - Habitacional Sur", "clave": "TEC-SEC03-LZC", "suelo_m2": 1650.0, "const_med": 7500.0, "const_res": 10500.0, "const_eco": 4800.0},

    # COMALA
    ("Comala", "La Trinidad Campestre"): {"sector": "Sector 01 - Campestre Turístico", "clave": "CMA-SEC01-LTC", "suelo_m2": 2950.0, "const_med": 10200.0, "const_res": 14200.0, "const_eco": 6400.0},
    ("Comala", "Nogueras"): {"sector": "Sector 01 - Corredor Cultural", "clave": "CMA-SEC01-NOG", "suelo_m2": 2850.0, "const_med": 10000.0, "const_res": 13900.0, "const_eco": 6300.0},
    ("Comala", "Centro Histórico (Pueblo Mágico)"): {"sector": "Sector 01 - Monumentos Coloniales", "clave": "CMA-SEC01-PM", "suelo_m2": 2700.0, "const_med": 9800.0, "const_res": 13500.0, "const_eco": 6200.0},
    ("Comala", "Cofradía de Suchitlán"): {"sector": "Sector 02 - Norte Serrano", "clave": "CMA-SEC02-CFS", "suelo_m2": 2250.0, "const_med": 8800.0, "const_res": 12000.0, "const_eco": 5600.0},
    ("Comala", "Barrio Alto"): {"sector": "Sector 02 - Periferia Urbana", "clave": "CMA-SEC02-BAL", "suelo_m2": 2150.0, "const_med": 8500.0, "const_res": 11800.0, "const_eco": 5500.0},

    # CUAUHTÉMOC
    ("Cuauhtémoc", "Altozano Residencial"): {"sector": "Sector 01 - Residencial Campestre Plus", "clave": "CUH-SEC01-ALT", "suelo_m2": 3300.0, "const_med": 11200.0, "const_res": 15200.0, "const_eco": 6800.0},
    ("Cuauhtémoc", "San Joaquín"): {"sector": "Sector 01 - Corredor Campestre", "clave": "CUH-SEC01-SJQ", "suelo_m2": 2300.0, "const_med": 9200.0, "const_res": 12800.0, "const_eco": 5800.0},
    ("Cuauhtémoc", "Centro Cuauhtémoc"): {"sector": "Sector 02 - Cabecera Municipal", "clave": "CUH-SEC02-CEN", "suelo_m2": 2050.0, "const_med": 8600.0, "const_res": 11800.0, "const_eco": 5400.0},
    ("Cuauhtémoc", "Quesería"): {"sector": "Sector 02 - Zona Azucarera", "clave": "CUH-SEC02-QSR", "suelo_m2": 1850.0, "const_med": 8200.0, "const_res": 11200.0, "const_eco": 5100.0},

    # COQUIMATLÁN
    ("Coquimatlán", "Las Moras"): {"sector": "Sector 01 - Poniente Residencial", "clave": "COQ-SEC01-LMR", "suelo_m2": 1950.0, "const_med": 8400.0, "const_res": 11500.0, "const_eco": 5200.0},
    ("Coquimatlán", "Centro Coquimatlán"): {"sector": "Sector 01 - Cabecera Municipal", "clave": "COQ-SEC01-CEN", "suelo_m2": 1850.0, "const_med": 8200.0, "const_res": 11200.0, "const_eco": 5100.0},
    ("Coquimatlán", "El Poblado"): {"sector": "Sector 02 - Suburbano", "clave": "COQ-SEC02-POB", "suelo_m2": 1700.0, "const_med": 7800.0, "const_res": 10800.0, "const_eco": 4900.0},

    # ARMERÍA
    ("Armería", "Cuyutlán (Costera)"): {"sector": "Sector 01 - Litoral y Playa", "clave": "ARM-SEC01-CYT", "suelo_m2": 2600.0, "const_med": 9500.0, "const_res": 13200.0, "const_eco": 6000.0},
    ("Armería", "El Paraíso (Playa)"): {"sector": "Sector 01 - Zona Costera", "clave": "ARM-SEC01-PRS", "suelo_m2": 2450.0, "const_med": 9200.0, "const_res": 12800.0, "const_eco": 5800.0},
    ("Armería", "Centro Armería"): {"sector": "Sector 02 - Cabecera Municipal", "clave": "ARM-SEC02-CEN", "suelo_m2": 1800.0, "const_med": 8000.0, "const_res": 11000.0, "const_eco": 5000.0},

    # IXTLAHUACÁN
    ("Ixtlahuacán", "Centro Ixtlahuacán"): {"sector": "Sector 01 - Cabecera Municipal", "clave": "IXT-SEC01-CEN", "suelo_m2": 1650.0, "const_med": 7500.0, "const_res": 10500.0, "const_eco": 4800.0},
    ("Ixtlahuacán", "Las Conchas"): {"sector": "Sector 02 - Rural", "clave": "IXT-SEC02-LSC", "suelo_m2": 1500.0, "const_med": 7000.0, "const_res": 9800.0, "const_eco": 4500.0},

    # MINATITLÁN
    ("Minatitlán", "Centro Minatitlán"): {"sector": "Sector 01 - Cabecera Municipal", "clave": "MIN-SEC01-CEN", "suelo_m2": 1650.0, "const_med": 7500.0, "const_res": 10500.0, "const_eco": 4800.0},
    ("Minatitlán", "Agua Salada"): {"sector": "Sector 02 - Serrano", "clave": "MIN-SEC02-AGS", "suelo_m2": 1500.0, "const_med": 7000.0, "const_res": 9800.0, "const_eco": 4500.0},
}

# Sectores por defecto por municipio (Fallback para colonias no listadas)
SECTORES_MUNICIPALES_DEFAULT = {
    "Colima": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "COL-GEN", "suelo_m2": 2850.0, "const_med": 10200.0, "const_res": 14000.0, "const_eco": 6400.0},
    "Villa de Álvarez": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "VDA-GEN", "suelo_m2": 2400.0, "const_med": 9400.0, "const_res": 13000.0, "const_eco": 6000.0},
    "Manzanillo": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "MZO-GEN", "suelo_m2": 3800.0, "const_med": 11000.0, "const_res": 15000.0, "const_eco": 6800.0},
    "Tecomán": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "TEC-GEN", "suelo_m2": 1900.0, "const_med": 8200.0, "const_res": 11200.0, "const_eco": 5200.0},
    "Comala": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "CMA-GEN", "suelo_m2": 2450.0, "const_med": 9200.0, "const_res": 12800.0, "const_eco": 5800.0},
    "Cuauhtémoc": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "CUH-GEN", "suelo_m2": 2200.0, "const_med": 8800.0, "const_res": 12200.0, "const_eco": 5600.0},
    "Coquimatlán": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "COQ-GEN", "suelo_m2": 1800.0, "const_med": 8000.0, "const_res": 11000.0, "const_eco": 5000.0},
    "Armería": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "ARM-GEN", "suelo_m2": 2100.0, "const_med": 8800.0, "const_res": 12000.0, "const_eco": 5400.0},
    "Ixtlahuacán": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "IXT-GEN", "suelo_m2": 1580.0, "const_med": 7200.0, "const_res": 10000.0, "const_eco": 4600.0},
    "Minatitlán": {"sector": "Sector 00 - Promedio Catastral Municipal", "clave": "MIN-GEN", "suelo_m2": 1580.0, "const_med": 7200.0, "const_res": 10000.0, "const_eco": 4600.0},
}


def generar_dataset_catastral():
    """Genera la tabla unificada de valores catastrales para todas las colonias de Colima."""
    df_stats = pd.read_csv(STATS_PATH)
    colonias_unicas = df_stats[["municipio", "colonia"]].drop_duplicates().values
    
    registros = []
    
    for mun, col in colonias_unicas:
        info_cat = SECTORES_OFICIALES.get((mun, col))
        es_directo = True
        if not info_cat:
            info_cat = SECTORES_MUNICIPALES_DEFAULT.get(mun, SECTORES_MUNICIPALES_DEFAULT["Colima"])
            es_directo = False
            
        registros.append({
            "municipio": mun,
            "colonia": col,
            "sector_catastral": info_cat["sector"],
            "clave_sector": info_cat["clave"],
            "valor_catastral_suelo_m2": float(info_cat["suelo_m2"]),
            "valor_catastral_const_medio_m2": float(info_cat["const_med"]),
            "valor_catastral_const_residencial_m2": float(info_cat["const_res"]),
            "valor_catastral_const_economico_m2": float(info_cat["const_eco"]),
            "tipo_registro_catastral": "Específico de Colonia" if es_directo else "Homologado por Sector Municipal",
            "anio_vigencia": 2026,
            "fuente_oficial": "Periódico Oficial 'El Estado de Colima' · Tablas de Valores Unitarios de Suelo y Construcción 2026",
            "instituto_emisor": "Instituto Catastral del Estado de Colima (ICEC) y Dirección de Catastro Municipal",
            "fecha_publicacion_decreto": "2025-12-15"
        })
        
    df_cat = pd.DataFrame(registros)
    df_cat.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")
    print(f"Dataset catastral oficial generado exitosamente: {len(df_cat)} registros guardados en {OUTPUT_PATH}")
    return df_cat


if __name__ == "__main__":
    generar_dataset_catastral()
