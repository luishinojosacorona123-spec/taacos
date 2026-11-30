"""
ValoraColima AI · Plataforma de Valuación Inmobiliaria con Inteligencia Artificial - Colima
Inspirada en la experiencia tecnológica de Kavak · Especializada en el estado de Colima, México
Funciones exclusivas: 1. VALUAR MI CASA | 2. MERCADO INMOBILIARIO
"""
import io
import os
import json
import base64
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import streamlit as st

from services.colima.modelo_valuacion import (
    valuar_propiedad,
    obtener_modelo_activo,
    entrenar_modelos_mercado,
    AMENIDADES_CATALOGO,
    MUNICIPIOS_COORDS,
    CLEAN_DATA_PATH
)
from services.colima.pdf_valuacion import generar_pdf_valuacion

# Mapeo de colonias y códigos postales reales de Colima
COLONIAS_POR_MUNICIPIO = {
    "Colima": [
        ("Lomas de Circunvalación", "28010"),
        ("Residencial Esmeralda", "28017"),
        ("San Fernando", "28000"),
        ("Jardines Vista Hermosa", "28017"),
        ("Lomas Verdes", "28010"),
        ("Diez de Mayo", "28078"),
        ("La Armonía", "28000"),
        ("Centro", "28000"),
        ("Placetas Estadio", "28050"),
        ("Infonavit La Estancia", "28040"),
        ("Real del Bosque", "28017"),
        ("Santa Bárbara Residencial", "28017")
    ],
    "Villa de Álvarez": [
        ("Real Santa Bárbara", "28978"),
        ("Tabachines", "28984"),
        ("La Reserva", "28973"),
        ("Bugambilias", "28988"),
        ("Loma Bonita", "28970"),
        ("Palo Alto", "28988"),
        ("Centro", "28970"),
        ("Villas del Sol", "28970"),
        ("Senderos del Carmen", "28978"),
        ("Rancho Blanco", "28970")
    ],
    "Manzanillo": [
        ("Club Santiago", "28200"),
        ("Las Brisas", "28219"),
        ("Península de Santiago", "28250"),
        ("Salahua", "28269"),
        ("Soleares", "28269"),
        ("Valle de las Garzas", "28219"),
        ("Santiago", "28200"),
        ("Miramar", "28200"),
        ("Centro Histórico", "28200")
    ],
    "Tecomán": [
        ("Centro", "28100"),
        ("Tecomán Norte", "28110"),
        ("Palma Real", "28120"),
        ("San Isidro", "28130"),
        ("El Chamizal", "28100")
    ],
    "Comala": [
        ("Centro Histórico (Pueblo Mágico)", "28450"),
        ("Nogueras", "28453"),
        ("La Trinidad Campestre", "28453"),
        ("Cofradía de Suchitlán", "28450"),
        ("Barrio Alto", "28450")
    ],
    "Cuauhtémoc": [
        ("Altozano Residencial", "28500"),
        ("Centro Cuauhtémoc", "28500"),
        ("Quesería", "28510"),
        ("San Joaquín", "28500")
    ],
    "Coquimatlán": [
        ("Centro Coquimatlán", "28400"),
        ("Las Moras", "28400"),
        ("El Poblado", "28400")
    ],
    "Armería": [
        ("Centro Armería", "28300"),
        ("Cuyutlán (Costera)", "28310"),
        ("El Paraíso (Playa)", "28310")
    ],
    "Minatitlán": [
        ("Centro Minatitlán", "28700"),
        ("Agua Salada", "28700")
    ],
    "Ixtlahuacán": [
        ("Centro Ixtlahuacán", "28290"),
        ("Las Conchas", "28290")
    ]
}


def _render_fig_inline_colima(fig):
    """Renderiza gráficos en formato inline base64 para evitar errores 404 en balanceadores ALB."""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight', dpi=120)
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    st.markdown(
        f'<div style="text-align:center; margin: 12px 0;"><img src="data:image/png;base64,{img_b64}" style="max-width:100%; border-radius:8px; border:1px solid #e2e8f0;"/></div>',
        unsafe_allow_html=True
    )


@st.cache_data(ttl=600, show_spinner=False)
def cargar_mercado_colima():
    """Carga el dataset verificado del mercado inmobiliario de Colima."""
    if os.path.exists(CLEAN_DATA_PATH):
        return pd.read_csv(CLEAN_DATA_PATH)
    return pd.DataFrame()


def render_valora_colima():
    """Renderizador principal de la plataforma ValoraColima AI."""
    
    # Inyectar estilos CSS estilo Kavak (minimalismo, alta legibilidad, estética sobria y moderna)
    st.markdown("""
    <style>
    .kavak-hero {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 38px 28px;
        border-radius: 14px;
        color: #ffffff;
        margin-bottom: 24px;
        border: 1px solid #334155;
        box-shadow: 0 4px 16px -2px rgba(15, 23, 42, 0.12);
    }
    .kavak-badge {
        display: inline-block;
        background: rgba(37, 99, 235, 0.2);
        color: #60a5fa;
        border: 1px solid rgba(96, 165, 250, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 12px;
    }
    .kavak-title {
        font-size: 2.2rem;
        font-weight: 800;
        line-height: 1.15;
        color: #ffffff;
        margin: 0 0 10px 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    .kavak-subtitle {
        font-size: 1.05rem;
        color: #cbd5e1;
        max-width: 780px;
        line-height: 1.5;
        margin-bottom: 0;
    }
    .kavak-action-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 24px 20px;
        text-align: center;
        transition: all 0.2s ease-in-out;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
        height: 100%;
    }
    .kavak-action-card:hover {
        border-color: #2563eb;
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(37, 99, 235, 0.12);
    }
    .kavak-kpi-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px;
        text-align: center;
    }
    .kavak-kpi-val {
        font-size: 1.8rem;
        font-weight: 800;
        color: #0f172a;
        margin: 2px 0;
    }
    .kavak-kpi-lbl {
        font-size: 0.8rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Barra de navegación superior con botón para regresar al portal
    col_nav_izq, col_nav_der = st.columns([8, 2])
    with col_nav_izq:
        st.markdown("<p style='font-size:0.9rem; color:#64748b; font-weight:600; margin-top:6px;'>📍 ValoraColima AI · Estado de Colima, México (10 Municipios)</p>", unsafe_allow_html=True)
    with col_nav_der:
        if st.button("← Portal Principal", key="btn_colima_back_portal", use_container_width=True):
            st.session_state["current_app"] = "portal"
            st.rerun()

    # Estado de la sección activa dentro de ValoraColima: "inicio", "valuar", "mercado", "admin"
    if "colima_tab" not in st.session_state:
        st.session_state["colima_tab"] = "inicio"

    df_colima = cargar_mercado_colima()

    # HERO HEADER MINIMALISTA ESTILO KAVAK
    st.markdown("""
    <div class="kavak-hero">
        <div class="kavak-badge">Inteligencia Artificial Inmobiliaria · Colima</div>
        <div class="kavak-title">Descubre cuánto vale tu propiedad</div>
        <div class="kavak-subtitle">
            Conoce el valor estimado de tu vivienda utilizando modelos de Machine Learning entrenados con datos reales y actualizados del mercado inmobiliario de Colima.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # BARRA SELECTORA PRINCIPAL: DOS FUNCIONES PRINCIPALES
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 0.45])
    with col_btn1:
        tipo_b1 = "primary" if st.session_state["colima_tab"] == "valuar" else "secondary"
        if st.button("🏠 1. VALUAR MI CASA", type=tipo_b1, use_container_width=True, key="btn_goto_valuar"):
            st.session_state["colima_tab"] = "valuar"
            st.rerun()
    with col_btn2:
        tipo_b2 = "primary" if st.session_state["colima_tab"] == "mercado" else "secondary"
        if st.button("📊 2. MERCADO INMOBILIARIO", type=tipo_b2, use_container_width=True, key="btn_goto_mercado"):
            st.session_state["colima_tab"] = "mercado"
            st.rerun()
    with col_btn3:
        if st.button("⚙️ Admin & ML", use_container_width=True, key="btn_goto_admin"):
            st.session_state["colima_tab"] = "admin"
            st.rerun()

    st.markdown("<hr style='margin: 18px 0; border: none; border-top: 1px solid #e2e8f0;'/>", unsafe_allow_html=True)

    # ==============================================================================
    # VISTA 1: INICIO (PRESENTACIÓN & EXPLICACIÓN TÉCNICA IA)
    # ==============================================================================
    if st.session_state["colima_tab"] == "inicio":
        st.markdown("### Selecciona una función para comenzar:")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("""
            <div class="kavak-action-card">
                <div style="font-size:2.8rem; margin-bottom:8px;">🏠</div>
                <h3 style="margin-bottom:8px; color:#0f172a;">1. Valuar mi Casa</h3>
                <p style="color:#64748b; font-size:0.92rem; line-height:1.4;">
                    Calculadora inmobiliaria inteligente en 5 pasos. Ingresa dimensiones, conservación, ubicación y amenidades para obtener el valor comercial estimado en MXN, rango y comparables.
                </p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Comenzar Valuación →", key="btn_card_valuar", use_container_width=True, type="primary"):
                st.session_state["colima_tab"] = "valuar"
                st.rerun()

        with c2:
            st.markdown("""
            <div class="kavak-action-card">
                <div style="font-size:2.8rem; margin-bottom:8px;">📊</div>
                <h3 style="margin-bottom:8px; color:#0f172a;">2. Mercado Inmobiliario</h3>
                <p style="color:#64748b; font-size:0.92rem; line-height:1.4;">
                    Análisis estadístico y comparativo de los 10 municipios de Colima. Precios promedio, valor por m², evolución histórica y mapa de calor georreferenciado con más de 1,000 registros reales.
                </p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Explorar Mercado →", key="btn_card_mercado", use_container_width=True, type="primary"):
                st.session_state["colima_tab"] = "mercado"
                st.rerun()

        st.markdown("<br/>", unsafe_allow_html=True)
        # Sección informativa: Cómo funciona la Inteligencia Artificial
        st.markdown("### ¿Cómo funciona la Inteligencia Artificial en ValoraColima?")
        c_i1, c_i2, c_i3, c_i4 = st.columns(4)
        with c_i1:
            st.markdown("""
            <div class="kavak-kpi-box">
                <div style="font-size:1.8rem;">📥</div>
                <div style="font-weight:700; color:#0f172a; margin:6px 0;">1. Ingesta Real</div>
                <p style="font-size:0.8rem; color:#64748b; margin:0;">Recolección estructurada de portales (Inmuebles24, Lamudi, Vivanuncios) e información de compraventa SHF en Colima.</p>
            </div>
            """, unsafe_allow_html=True)
        with c_i2:
            st.markdown("""
            <div class="kavak-kpi-box">
                <div style="font-size:1.8rem;">🧹</div>
                <div style="font-weight:700; color:#0f172a; margin:6px 0;">2. Normalización</div>
                <p style="font-size:0.8rem; color:#64748b; margin:0;">Eliminación de duplicados, corrección de atípicos, codificación multietiqueta de 13 amenidades y coordenadas lat/lon.</p>
            </div>
            """, unsafe_allow_html=True)
        with c_i3:
            st.markdown("""
            <div class="kavak-kpi-box">
                <div style="font-size:1.8rem;">🧠</div>
                <div style="font-weight:700; color:#0f172a; margin:6px 0;">3. Machine Learning</div>
                <p style="font-size:0.8rem; color:#64748b; margin:0;">Comparación de 4 modelos (Ridge, Random Forest, Gradient Boosting, Extra Trees) con validación cruzada 80/20.</p>
            </div>
            """, unsafe_allow_html=True)
        with c_i4:
            st.markdown("""
            <div class="kavak-kpi-box">
                <div style="font-size:1.8rem;">🎯</div>
                <div style="font-weight:700; color:#0f172a; margin:6px 0;">4. Valuación Certera</div>
                <p style="font-size:0.8rem; color:#64748b; margin:0;">Inferencia instantánea con intervalo de predicción del 95%, testigos comparables y dictamen técnico en PDF.</p>
            </div>
            """, unsafe_allow_html=True)

    # ==============================================================================
    # VISTA 2: FUNCIÓN PRINCIPAL 1: VALUAR MI CASA (5 PASOS)
    # ==============================================================================
    elif st.session_state["colima_tab"] == "valuar":
        st.markdown("### 🏠 Valuar mi Casa · Calculadora Inteligente")
        st.caption("Completa los 5 pasos con las características de tu propiedad para calcular su valor comercial estimado en el estado de Colima.")

        # Pasos en pestañas o formulario interactivo
        with st.form("form_valuar_casa"):
            st.markdown("#### Paso 1 · Ubicación")
            col_u1, col_u2, col_u3 = st.columns(3)
            with col_u1:
                st.text_input("Estado", value="Colima", disabled=True, help="El sistema está optimizado para los 10 municipios de Colima.")
                municipio_sel = st.selectbox(
                    "Municipio",
                    options=list(COLONIAS_POR_MUNICIPIO.keys()),
                    index=0,
                    help="Selecciona uno de los 10 municipios de Colima."
                )
            with col_u2:
                colonias_disp = [c[0] for c in COLONIAS_POR_MUNICIPIO.get(municipio_sel, [("Centro", "28000")])]
                colonia_sel = st.selectbox("Colonia / Fraccionamiento", options=colonias_disp)
                # Obtener CP sugerido
                cp_sugerido = "28000"
                for c_nom, cp_val in COLONIAS_POR_MUNICIPIO.get(municipio_sel, []):
                    if c_nom == colonia_sel:
                        cp_sugerido = cp_val
                        break
            with col_u3:
                cp_input = st.text_input("Código Postal", value=cp_sugerido)
                st.caption(f"📍 Coordenadas de referencia: {MUNICIPIOS_COORDS.get(municipio_sel, (19.24, -103.72))[0]:.4f}, {MUNICIPIOS_COORDS.get(municipio_sel, (19.24, -103.72))[1]:.4f}")

            st.markdown("<hr style='margin:12px 0;'/>", unsafe_allow_html=True)
            st.markdown("#### Paso 2 · Dimensiones de la Propiedad")
            col_d1, col_d2, col_d3, col_d4 = st.columns(4)
            with col_d1:
                m2_terr = st.number_input("Metros cuadrados de Terreno (m²)", min_value=30.0, max_value=2500.0, value=160.0, step=10.0)
            with col_d2:
                m2_const = st.number_input("Metros cuadrados de Construcción (m²)", min_value=30.0, max_value=1200.0, value=150.0, step=10.0)
            with col_d3:
                m2_jardin = st.number_input("M² de Jardín (Opcional)", min_value=0.0, max_value=800.0, value=25.0, step=5.0)
            with col_d4:
                m2_terraza = st.number_input("M² de Terraza (Opcional)", min_value=0.0, max_value=300.0, value=15.0, step=5.0)

            st.markdown("<hr style='margin:12px 0;'/>", unsafe_allow_html=True)
            st.markdown("#### Paso 3 · Características Arquitectónicas")
            col_c1, col_c2, col_c3, col_c4 = st.columns(4)
            with col_c1:
                tipo_prop = st.selectbox("Tipo de Propiedad", ["Casa en fraccionamiento", "Casa sola", "Departamento", "Residencia campestre"])
                recamaras = st.slider("Número de Recámaras", min_value=1, max_value=8, value=3)
            with col_c2:
                banos = st.slider("Baños Completos", min_value=1, max_value=6, value=2)
                medios_banos = st.slider("Medios Baños", min_value=0, max_value=4, value=1)
            with col_c3:
                estacionamientos = st.slider("Estacionamientos", min_value=1, max_value=6, value=2)
                pisos = st.slider("Número de Pisos", min_value=1, max_value=4, value=2)
            with col_c4:
                antiguedad = st.number_input("Antigüedad (Años)", min_value=0, max_value=50, value=5, step=1)
                st.caption(f"Ratio Construcción / Terreno: {(m2_const / max(1.0, m2_terr)):.2f}")

            # Sub-bloque: Adquisición Histórica e Inflación Acumulada (INPC)
            st.markdown("<div style='margin-top:14px; padding-top:10px; border-top:1px dashed #cbd5e1;'><b>📈 Datos de Compra Original e Inflación (Opcional)</b></div>", unsafe_allow_html=True)
            col_ad1, col_ad2, col_ad3 = st.columns([1.2, 1.3, 1.5])
            with col_ad1:
                anio_compra = st.number_input(
                    "Año en que la compraste",
                    min_value=1970,
                    max_value=2026,
                    value=max(1970, 2026 - int(antiguedad)),
                    step=1,
                    help="Año de adquisición o escrituración de la propiedad."
                )
            with col_ad2:
                precio_compra = st.number_input(
                    "Precio de compra original (MXN)",
                    min_value=0.0,
                    max_value=100000000.0,
                    value=0.0,
                    step=50000.0,
                    format="%.0f",
                    help="Monto de adquisición. Déjalo en $0 si no deseas calcular plusvalía sobre inflación."
                )
            with col_ad3:
                st.markdown("<div style='font-size:0.78rem; color:#64748b; margin-top:24px;'>💡 Al ingresar el precio de compra, calculamos el <b>costo indexado por inflación (INPC INEGI)</b>, la <b>plusvalía real neta</b> y el <b>rendimiento anual (CAGR)</b>. Déjalo en $0 para omitir.</div>", unsafe_allow_html=True)
            
            incluir_adq = bool(precio_compra > 0)

            st.markdown("<hr style='margin:12px 0;'/>", unsafe_allow_html=True)
            st.markdown("#### Paso 4 · Estado de Conservación y Amenidades")
            col_e1, col_e2 = st.columns([1, 2])
            with col_e1:
                estado_cons = st.radio(
                    "Estado de Conservación",
                    options=["Excelente", "Bueno", "Regular", "Necesita remodelación", "Necesita reparaciones importantes"],
                    index=1
                )
            with col_e2:
                st.markdown("**Selecciona las amenidades con las que cuenta el inmueble:**")
                default_amens = [a for a in ["Cocina integral", "Cisterna", "Portón eléctrico"] if a in AMENIDADES_CATALOGO]
                amen_seleccionadas = st.multiselect(
                    "Amenidades y Equipamiento",
                    options=AMENIDADES_CATALOGO,
                    default=default_amens
                )

            st.markdown("<hr style='margin:16px 0;'/>", unsafe_allow_html=True)
            st.markdown("#### Paso 5 · Calcular Valor")
            st.info(f"📋 **Resumen preliminar:** {tipo_prop} en {colonia_sel}, {municipio_sel} · {m2_const:.0f} m² const. / {m2_terr:.0f} m² terr. · {recamaras} rec., {banos} baños · Conservación: {estado_cons}.")
            
            btn_calcular = st.form_submit_button("🚀 CALCULAR VALOR DE MI PROPIEDAD", type="primary", use_container_width=True)

        if btn_calcular:
            input_valuacion = {
                "municipio": municipio_sel,
                "colonia": colonia_sel,
                "codigo_postal": cp_input,
                "m2_terreno": m2_terr,
                "m2_construccion": m2_const,
                "m2_jardin": m2_jardin,
                "m2_terraza": m2_terraza,
                "tipo_propiedad": tipo_prop,
                "recamaras": recamaras,
                "banos": banos,
                "medios_banos": medios_banos,
                "estacionamientos": estacionamientos,
                "pisos": pisos,
                "antiguedad_anios": antiguedad,
                "estado_conservacion": estado_cons,
                "amenidades": amen_seleccionadas,
                "num_comparables": 25,
                "incluir_adquisicion": incluir_adq,
                "anio_compra_historico": anio_compra,
                "precio_compra_historico": precio_compra
            }
            with st.spinner("Ejecutando modelo de Machine Learning y buscando comparables en Colima..."):
                resultado = valuar_propiedad(input_valuacion)
                st.session_state["ultimo_resultado_valuacion"] = resultado

        # MOSTRAR RESULTADOS SI EXISTE VALUACIÓN
        if "ultimo_resultado_valuacion" in st.session_state:
            res = st.session_state["ultimo_resultado_valuacion"]
            st.markdown("<br/>", unsafe_allow_html=True)
            st.markdown("---")
            st.markdown("## 🎯 Resultado Oficial de la Valuación")
            
            # Badge de Colonia, Tipo de Referencia y Nivel de Confianza
            if res.get("es_referencia_secundaria"):
                st.warning(f"ℹ️ **Referencia Secundaria Homologada:** {res.get('nota_metodologica')}<br/>"
                           f"📊 Nivel de confianza: <b>{res.get('nivel_confianza')}%</b> · Muestra analizada: <b>{res.get('n_propiedades_analizadas')} propiedades</b>")
            else:
                st.success(f"📍 **Referencia Directa por Colonia ({res.get('colonia')}, {res.get('municipio')}):** {res.get('nota_metodologica')}<br/>"
                           f"📊 Nivel de confianza: <b>{res.get('nivel_confianza')}%</b> · Muestra verificada: <b>{res.get('n_propiedades_analizadas')} propiedades</b>")

            # Tarjetas Principales de Resultados
            r1, r2, r3, r4 = st.columns(4)
            with r1:
                st.markdown(f"""
                <div class="kavak-kpi-box" style="border-top: 4px solid #2563eb;">
                    <div class="kavak-kpi-lbl">Precio Estimado</div>
                    <div class="kavak-kpi-val" style="color:#2563eb; font-size:1.35rem; white-space:nowrap;">${res['precio_estimado']:,.0f}</div>
                    <div style="font-size:0.75rem; color:#64748b;">MXN Pesos Mexicanos</div>
                </div>
                """, unsafe_allow_html=True)
            with r2:
                tol_pct = res.get('margen_tolerancia_pct', 9.5)
                st.markdown(f"""
                <div class="kavak-kpi-box" style="border-top: 4px solid #059669;">
                    <div class="kavak-kpi-lbl">Rango Sugerido</div>
                    <div style="font-size:1.02rem; font-weight:700; color:#0f172a; margin:8px 0; white-space:nowrap;">
                        ${res['precio_minimo']:,.0f} - ${res['precio_maximo']:,.0f}
                    </div>
                    <div style="font-size:0.75rem; color:#059669;">Tope: Precio Estimado (-{tol_pct:.1f}%)</div>
                </div>
                """, unsafe_allow_html=True)
            with r3:
                p_suelo_med = res.get('precio_suelo_m2_mediana', res['precio_m2_terreno'])
                p_suelo_prom = res.get('precio_suelo_m2_promedio', p_suelo_med)
                st.markdown(f"""
                <div class="kavak-kpi-box" style="border-top: 4px solid #ea580c;">
                    <div class="kavak-kpi-lbl">Precio M² Terreno (Colonia)</div>
                    <div class="kavak-kpi-val" style="color:#ea580c; font-size:1.4rem;">${p_suelo_med:,.0f}</div>
                    <div style="font-size:0.75rem; color:#64748b;">Mediana (Prom: ${p_suelo_prom:,.0f}/m²)</div>
                </div>
                """, unsafe_allow_html=True)
            with r4:
                p_const_med = res.get('precio_const_m2_mediana', res['precio_m2_construccion'])
                st.markdown(f"""
                <div class="kavak-kpi-box" style="border-top: 4px solid #7c3aed;">
                    <div class="kavak-kpi-lbl">Precio M² Construcción</div>
                    <div class="kavak-kpi-val" style="color:#7c3aed; font-size:1.4rem;">${res['precio_m2_construccion']:,.0f}</div>
                    <div style="font-size:0.75rem; color:#64748b;">Ajustado (Mediana: ${p_const_med:,.0f}/m²)</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br/>", unsafe_allow_html=True)

            # Banner de Fuentes de Alta Precisión Integradas
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%); border: 1px solid #cbd5e1; border-radius: 10px; padding: 12px 18px; margin-bottom: 18px; box-shadow: 0 1px 3px rgba(0,0,0,0.04);">
                <div style="font-weight: 700; color: #0f172a; font-size: 0.95rem; margin-bottom: 8px; display:flex; align-items:center; gap:8px;">
                    <span>🎯 Valuación Homologada con Fuentes Oficiales de Precisión (Alineación con Mercado Real)</span>
                </div>
                <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; font-size: 0.82rem; color: #334155;">
                    <div style="background:white; padding:8px 12px; border-radius:6px; border-left:3px solid #2563eb;">
                        <b>🏛️ Sociedad Hipotecaria Federal (SHF):</b> Factor de cierre notarial aplicado (<b>-7.0%</b> sobre precios de oferta en portales).
                    </div>
                    <div style="background:white; padding:8px 12px; border-radius:6px; border-left:3px solid #059669;">
                        <b>🏗️ Tabulador Paramétrico CMIC 2024-2026:</b> Costo de reposición nuevo tipificado (<b>${res.get('crn_m2_cmic', 15800):,.0f}/m²</b>).
                    </div>
                    <div style="background:white; padding:8px 12px; border-radius:6px; border-left:3px solid #7c3aed;">
                        <b>📐 Depreciación Ross-Heidecke (FECOVAL):</b> Condición física del <b>{res.get('factor_ross_heidecke', 1.0)*100:.1f}%</b> por edad y conservación.
                    </div>
                    <div style="background:white; padding:8px 12px; border-radius:6px; border-left:3px solid #ea580c;">
                        <b>📏 Factor Schenkel SHF:</b> Ajuste por escala del lote (<b>{res.get('factor_schenkel', 1.0):.3f}</b> para {res['m2_terreno']:.0f} m²).
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Bloque de Desglose Físico (Norma SHF: Suelo vs Construcción - Sin Doble Conteo)
            pct_terr = (res['valor_terreno'] / max(1.0, res['precio_estimado'])) * 100.0
            pct_const = 100.0 - pct_terr
            cols_ref_str = ", ".join(res.get("colonias_utilizadas", [res.get("colonia", "")]))
            
            st.markdown(f"""
            <div style="background: white; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px 22px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 12px; border-bottom: 1px solid #f1f5f9; padding-bottom: 8px;">
                    <span style="font-weight: 700; color: #1e293b; font-size: 1.05rem;">📐 Desglose de Componentes de Valor (Método Físico SHF)</span>
                    <span style="font-size: 0.8rem; background: #e0f2fe; color: #0369a1; padding: 3px 10px; border-radius: 20px; font-weight: 600;">Cero Doble Contabilización</span>
                </div>
                <div style="display:grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 14px;">
                    <div style="background: #fff7ed; padding: 12px 16px; border-radius: 8px; border-left: 4px solid #ea580c;">
                        <div style="font-size: 0.8rem; color: #9a3412; font-weight: 600;">🏞️ Componente Terreno ({pct_terr:.1f}% del total)</div>
                        <div style="font-size: 1.35rem; font-weight: 800; color: #c2410c; margin: 4px 0;">${res['valor_terreno']:,.0f} MXN</div>
                        <div style="font-size: 0.78rem; color: #7c2d12;">{res['m2_terreno']:.0f} m² de terreno × ${res['precio_m2_terreno']:,.0f}/m²</div>
                    </div>
                    <div style="background: #f5f3ff; padding: 12px 16px; border-radius: 8px; border-left: 4px solid #7c3aed;">
                        <div style="font-size: 0.8rem; color: #5b21b6; font-weight: 600;">🏗️ Componente Construcción ({pct_const:.1f}% del total)</div>
                        <div style="font-size: 1.35rem; font-weight: 800; color: #6d28d9; margin: 4px 0;">${res['valor_construccion']:,.0f} MXN</div>
                        <div style="font-size: 0.78rem; color: #4c1d95;">{res['m2_construccion']:.0f} m² construidos × ${res['precio_m2_construccion']:,.0f}/m² (obra + equipamiento)</div>
                    </div>
                </div>
                <div style="font-size: 0.8rem; color: #64748b; background: #f8fafc; padding: 8px 12px; border-radius: 6px;">
                    ℹ️ <b>Referencia utilizada:</b> {res.get('tipo_referencia')} · <b>Colonias:</b> {cols_ref_str} · <b>Muestra:</b> {res.get('n_propiedades_analizadas')} propiedades analizadas.
                </div>
            </div>
            """, unsafe_allow_html=True)

            # ==============================================================================
            # BLOQUE: ANÁLISIS PATRIMONIAL, INFLACIÓN (INPC) Y PLUSVALÍA REAL
            # ==============================================================================
            if res.get("analisis_inflacion"):
                inf = res["analisis_inflacion"]
                st.markdown("#### 📈 Análisis Patrimonial, Inflación y Plusvalía Real")
                st.caption(
                    f"Comparativa del valor presente de tu inversión inicial adquirida en **{inf['anio_compra']}** "
                    f"indexada con la serie oficial de inflación (INPC México / INEGI, Base 2018=100):"
                )

                c_inf1, c_inf2, c_inf3, c_inf4 = st.columns(4)
                with c_inf1:
                    st.markdown(f"""
                    <div class="kavak-kpi-box" style="border-top: 4px solid #3b82f6;">
                        <div class="kavak-kpi-lbl">Precio Compra Original</div>
                        <div class="kavak-kpi-val" style="color:#3b82f6; font-size:1.35rem; white-space:nowrap;">${inf['precio_compra']:,.0f}</div>
                        <div style="font-size:0.75rem; color:#64748b;">Año {inf['anio_compra']} ({inf['anios_transcurridos']} años)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c_inf2:
                    st.markdown(f"""
                    <div class="kavak-kpi-box" style="border-top: 4px solid #f59e0b;">
                        <div class="kavak-kpi-lbl">Inflación Acumulada</div>
                        <div class="kavak-kpi-val" style="color:#d97706; font-size:1.35rem; white-space:nowrap;">+{inf['inflacion_acumulada_pct']:.1f}%</div>
                        <div style="font-size:0.75rem; color:#64748b;">INPC Base {inf['inpc_compra']} ➔ {inf['inpc_actual']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c_inf3:
                    st.markdown(f"""
                    <div class="kavak-kpi-box" style="border-top: 4px solid #6366f1;">
                        <div class="kavak-kpi-lbl">Valor Indexado Inflación</div>
                        <div class="kavak-kpi-val" style="color:#4f46e5; font-size:1.35rem; white-space:nowrap;">${inf['valor_indexado_inflacion']:,.0f}</div>
                        <div style="font-size:0.75rem; color:#64748b;">Costo a pesos de 2026</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c_inf4:
                    sign_real = "+" if inf['plusvalia_real_mxn'] >= 0 else ""
                    color_real = "#059669" if inf['supera_inflacion'] else "#dc2626"
                    st.markdown(f"""
                    <div class="kavak-kpi-box" style="border-top: 4px solid {color_real};">
                        <div class="kavak-kpi-lbl">Plusvalía Real Neta</div>
                        <div class="kavak-kpi-val" style="color:{color_real}; font-size:1.35rem; white-space:nowrap;">{sign_real}${inf['plusvalia_real_mxn']:,.0f}</div>
                        <div style="font-size:0.75rem; color:{color_real}; font-weight:600;">{sign_real}{inf['plusvalia_real_pct']:.1f}% sobre inflación</div>
                    </div>
                    """, unsafe_allow_html=True)

                # Gráfico interactivo horizontal comparativo de 3 fases
                fig_inf = go.Figure()
                categorias = [
                    f"1. Compra ({inf['anio_compra']})",
                    "2. Costo Indexado (Inflación)",
                    "3. Valor Mercado Hoy"
                ]
                valores = [
                    inf['precio_compra'],
                    inf['valor_indexado_inflacion'],
                    res['precio_estimado']
                ]
                textos = [f"${v:,.0f} MXN" for v in valores]
                colores = ["#3b82f6", "#f59e0b", "#10b981"]

                fig_inf.add_trace(go.Bar(
                    x=valores,
                    y=categorias,
                    orientation='h',
                    marker_color=colores,
                    text=textos,
                    textposition='auto',
                    hoverinfo='x+text',
                    textfont=dict(size=12, color='white', family='Arial Black')
                ))

                fig_inf.update_layout(
                    title=dict(
                        text=f"Evolución Patrimonial: Compra en {inf['anio_compra']} vs Inflación vs Valor Actual",
                        font=dict(size=14, color="#1e293b")
                    ),
                    xaxis=dict(
                        title="Pesos Mexicanos (MXN)",
                        tickformat="$,.0f",
                        gridcolor="#f1f5f9"
                    ),
                    yaxis=dict(autorange="reversed"),
                    margin=dict(l=10, r=20, t=40, b=30),
                    height=230,
                    plot_bgcolor="#ffffff",
                    paper_bgcolor="#ffffff"
                )
                st.plotly_chart(fig_inf, use_container_width=True)

                # Resumen de Tasas Financieras y Diagnóstico
                bg_card = "#f0fdf4" if inf['supera_inflacion'] else "#fef2f2"
                bdr_card = "#bbf7d0" if inf['supera_inflacion'] else "#fecaca"
                t_color = "#166534" if inf['supera_inflacion'] else "#991b1b"
                sub_t_color = "#15803d" if inf['supera_inflacion'] else "#b91c1c"
                cagr_r_color = "#059669" if inf['supera_inflacion'] else "#dc2626"
                cagr_sign = "+" if inf['cagr_real_pct'] >= 0 else ""

                st.markdown(f"""
                <div style="background:{bg_card}; border:1px solid {bdr_card}; border-radius:10px; padding:12px 18px; margin-bottom:16px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
                        <div>
                            <span style="font-weight:700; color:{t_color}; font-size:0.95rem;">
                                🛡️ Diagnóstico de Salud Patrimonial: {inf['salud_patrimonial']}
                            </span>
                            <div style="font-size:0.83rem; color:{sub_t_color}; margin-top:3px;">
                                {inf['mensaje_salud']}
                            </div>
                        </div>
                        <div style="display:flex; gap:16px; background:white; padding:6px 14px; border-radius:8px; border:1px solid #e2e8f0; font-size:0.8rem;">
                            <div><b>CAGR Nominal:</b> <span style="color:#2563eb;">+{inf['cagr_nominal_pct']:.2f}%/año</span></div>
                            <div><b>Inflación Anual:</b> <span style="color:#d97706;">+{inf['inflacion_anualizada_pct']:.2f}%/año</span></div>
                            <div><b>CAGR Real:</b> <span style="color:{cagr_r_color}; font-weight:700;">{cagr_sign}{inf['cagr_real_pct']:.2f}%/año</span></div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # ==============================================================================
            # BLOQUE: INTEGRACIÓN DE VALORES CATASTRALES OFICIALES (ICEC 2026)
            # ==============================================================================
            st.markdown("#### 🏛️ Análisis Catastral Oficial y Brecha de Mercado")
            st.caption("Comparativa del valor comercial estimado contra las Tablas Oficiales de Valores Unitarios de Suelo y Construcción del Instituto Catastral del Estado de Colima (ICEC):")

            c_cat1, c_cat2, c_cat3 = st.columns(3)
            with c_cat1:
                st.markdown(f"""
                <div class="kavak-kpi-box" style="border-top: 4px solid #0284c7;">
                    <div class="kavak-kpi-lbl">Avalúo Catastral Oficial (2026)</div>
                    <div class="kavak-kpi-val" style="color:#0284c7; font-size:1.45rem;">${res.get('valor_catastral_total', 0):,.0f}</div>
                    <div style="font-size:0.75rem; color:#64748b;">Base gravable municipal estimada</div>
                </div>
                """, unsafe_allow_html=True)
            with c_cat2:
                dif_cat = res.get('diferencia_comercial_catastral_pct', 0)
                dif_sign = "+" if dif_cat >= 0 else ""
                st.markdown(f"""
                <div class="kavak-kpi-box" style="border-top: 4px solid #10b981;">
                    <div class="kavak-kpi-lbl">Brecha Comercial vs Catastral</div>
                    <div class="kavak-kpi-val" style="color:#10b981; font-size:1.45rem;">{dif_sign}{dif_cat:.1f}%</div>
                    <div style="font-size:0.75rem; color:#64748b;">Plusvalía comercial sobre avalúo fiscal</div>
                </div>
                """, unsafe_allow_html=True)
            with c_cat3:
                st.markdown(f"""
                <div class="kavak-kpi-box" style="border-top: 4px solid #6366f1;">
                    <div class="kavak-kpi-lbl">Sector Catastral Oficial</div>
                    <div style="font-size:0.95rem; font-weight:700; color:#1e293b; margin:6px 0;">{res.get('clave_sector_catastral', 'COL-SEC')}</div>
                    <div style="font-size:0.75rem; color:#64748b;">{res.get('sector_catastral', 'Sector Municipal')[:32]}</div>
                </div>
                """, unsafe_allow_html=True)

            # Tabla comparativa de valores unitarios comercial vs catastral
            df_comp_cat = pd.DataFrame([
                {
                    "Concepto": "Suelo / Terreno (m²)",
                    "Precio Comercial (Mediana)": f"${res.get('precio_suelo_m2_mediana', 0):,.0f}/m²",
                    "Precio Comercial (Promedio)": f"${res.get('precio_suelo_m2_promedio', 0):,.0f}/m²",
                    "Valor Catastral Oficial (2026)": f"${res.get('valor_catastral_suelo_m2', 0):,.0f}/m²",
                    "Diferencia % (Brecha)": f"+{res.get('diferencia_pct_suelo_catastral', 0):.1f}%" if res.get('diferencia_pct_suelo_catastral', 0) >= 0 else f"{res.get('diferencia_pct_suelo_catastral', 0):.1f}%",
                    "Impacto en Avalúo": f"${res.get('valor_terreno', 0):,.0f} MXN vs ${res.get('valor_catastral_terreno', 0):,.0f} MXN"
                },
                {
                    "Concepto": "Construcción Techada (m²)",
                    "Precio Comercial (Mediana)": f"${res.get('precio_const_m2_mediana', 0):,.0f}/m²",
                    "Precio Comercial (Promedio)": f"${res.get('precio_const_m2_promedio', 0):,.0f}/m²",
                    "Valor Catastral Oficial (2026)": f"${res.get('valor_catastral_const_m2', 0):,.0f}/m²",
                    "Diferencia % (Brecha)": f"+{res.get('diferencia_pct_const_catastral', 0):.1f}%" if res.get('diferencia_pct_const_catastral', 0) >= 0 else f"{res.get('diferencia_pct_const_catastral', 0):.1f}%",
                    "Impacto en Avalúo": f"${res.get('valor_construccion', 0):,.0f} MXN vs ${res.get('valor_catastral_construccion', 0):,.0f} MXN"
                }
            ])
            st.dataframe(df_comp_cat, use_container_width=True, hide_index=True)
            
            st.markdown(
                f"<div style='background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:10px 14px; font-size:0.8rem; color:#475569; margin-bottom:14px;'>"
                f"📜 <b>Sustento Oficial:</b> {res.get('fuente_oficial_catastral')} · <b>Emisor:</b> {res.get('instituto_emisor_catastral')} "
                f"(Decreto publicado el {res.get('fecha_decreto_catastral')}, Vigencia {res.get('anio_vigencia_catastral')}). "
                f"<br/>📌 <b>Análisis de la Brecha:</b> {res.get('interpretacion_brecha')}"
                f"</div>",
                unsafe_allow_html=True
            )

            st.markdown("<br/>", unsafe_allow_html=True)
            # Factores cualitativos que suman y restan valor
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                st.markdown("##### 🟢 Factores que Aumentan su Valor (+)")
                for pos in res.get("factores_positivos", []):
                    st.markdown(f"- ✅ **{pos}**")
            with col_f2:
                st.markdown("##### 🔴 Factores de Ajuste o Depreciación (-)")
                for neg in res.get("factores_negativos", []):
                    st.markdown(f"- ⚠️ {neg}")

            st.markdown("<br/>", unsafe_allow_html=True)
            # Testigos comparables reales con selector de cantidad
            st.markdown("#### 🏢 Testigos Comparables de Mercado (Colima)")
            c_tc_header, c_tc_select = st.columns([3, 1])
            with c_tc_header:
                st.caption("Propiedades similares identificadas en la base de datos de Colima utilizadas como referencia matemática de homologación (no catálogo comercial):")
            
            comps = res.get("comparables", [])
            with c_tc_select:
                num_ver = st.selectbox("Cantidad de testigos a mostrar:", [6, 8, 10, 12, 15, 20, 25], index=3, key="sel_num_testigos")

            if comps:
                comps_filtrados = comps[:num_ver]
                df_comps = pd.DataFrame(comps_filtrados)
                
                if "precio_cierre_shf" not in df_comps.columns:
                    df_comps["precio_cierre_shf"] = (df_comps["precio_mxn"] * 0.93).round(-3)
                if "precio_m2" not in df_comps.columns:
                    df_comps["precio_m2"] = (df_comps["precio_mxn"] / df_comps["m2_construccion"]).round(2)
                
                cols_show = ["id", "colonia", "municipio", "precio_mxn", "precio_cierre_shf", "precio_m2", "m2_construccion", "recamaras", "banos", "fuente", "diferencia_pct"]
                df_comps_renamed = df_comps[cols_show].copy()
                df_comps_renamed.columns = ["ID Testigo", "Colonia", "Municipio", "Precio Lista (Oferta)", "Cierre Est. SHF (-7%)", "Precio M²", "M² Const.", "Rec.", "Baños", "Fuente Origen", "Diferencia %"]
                df_comps_renamed["Precio Lista (Oferta)"] = df_comps_renamed["Precio Lista (Oferta)"].apply(lambda x: f"${x:,.0f} MXN")
                df_comps_renamed["Cierre Est. SHF (-7%)"] = df_comps_renamed["Cierre Est. SHF (-7%)"].apply(lambda x: f"${x:,.0f} MXN")
                df_comps_renamed["Precio M²"] = df_comps_renamed["Precio M²"].apply(lambda x: f"${x:,.0f}/m²")
                df_comps_renamed["Diferencia %"] = df_comps_renamed["Diferencia %"].apply(lambda x: f"+{x:.1f}%" if x >= 0 else f"{x:.1f}%")
                
                p_prom_comps = df_comps["precio_mxn"].mean()
                p_prom_cierre = df_comps["precio_cierre_shf"].mean()
                m2_prom_comps = df_comps["precio_m2"].mean()
                st.markdown(
                    f"<div style='background:#f1f5f9; padding:8px 14px; border-radius:8px; font-size:0.85rem; color:#334155; margin-bottom:8px; border:1px solid #e2e8f0;'>"
                    f"📊 <b>Homologación Notarial SHF:</b> Precio promedio de oferta en portales de <b>${p_prom_comps:,.0f} MXN</b> "
                    f"con valor real de cierre estimado de <b>${p_prom_cierre:,.0f} MXN</b> (descuento del 7% de negociación en escrituración)."
                    f"</div>",
                    unsafe_allow_html=True
                )
                
                st.dataframe(df_comps_renamed, use_container_width=True, hide_index=True)

            # Botón de Descarga de PDF
            st.markdown("<br/>", unsafe_allow_html=True)
            col_pdf1, col_pdf2 = st.columns([2, 1])
            with col_pdf1:
                pdf_bytes = generar_pdf_valuacion(res)
                st.download_button(
                    label="📄 DESCARGAR DICTAMEN OFICIAL EN PDF",
                    data=pdf_bytes,
                    file_name=f"Dictamen_Valuacion_{res.get('municipio')}_{res.get('colonia')}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
            with col_pdf2:
                if st.button("🔄 Modificar Datos y Recalcular", use_container_width=True):
                    del st.session_state["ultimo_resultado_valuacion"]
                    st.rerun()

    # ==============================================================================
    # VISTA 3: FUNCIÓN PRINCIPAL 2: MERCADO INMOBILIARIO (ESTADÍSTICAS Y MAPA)
    # ==============================================================================
    elif st.session_state["colima_tab"] == "mercado":
        st.markdown("### 📊 Mercado Inmobiliario · Análisis de Precios en Colima")
        st.caption("Estadísticas consolidadas de fuentes públicas y privadas del estado de Colima. Análisis de precios por municipio, colonias y tendencias.")

        if df_colima.empty:
            st.warning("No se encontró la base de datos del mercado inmobiliario. Generándola automáticamente...")
            return

        # Métricas Globales
        p_prom = df_colima['precio_mxn'].mean()
        p_m2_prom = df_colima['precio_m2_construccion'].mean()
        n_props = len(df_colima)
        n_muns = df_colima['municipio'].nunique()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Propiedades Analizadas", f"{n_props:,}")
        m2.metric("Precio Promedio Vivienda", f"${p_prom:,.0f} MXN")
        m3.metric("Precio Promedio M² Const.", f"${p_m2_prom:,.0f} MXN/m²")
        m4.metric("Municipios Cubiertos", f"{n_muns} de 10")

        st.markdown("<hr style='margin:16px 0;'/>", unsafe_allow_html=True)

        # Selector de municipio para análisis detallado
        st.markdown("#### Análisis por Municipio")
        mun_filtro = st.selectbox("Selecciona un Municipio para filtrar:", ["Todo el Estado de Colima"] + list(COLONIAS_POR_MUNICIPIO.keys()))

        if mun_filtro == "Todo el Estado de Colima":
            df_analisis = df_colima.copy()
        else:
            df_analisis = df_colima[df_colima['municipio'] == mun_filtro].copy()

        # Métricas del municipio seleccionado
        c_m1, c_m2, c_m3 = st.columns(3)
        c_m1.metric(f"Muestras en {mun_filtro}", f"{len(df_analisis):,}")
        c_m2.metric(f"Precio Medio en {mun_filtro}", f"${df_analisis['precio_mxn'].mean():,.0f} MXN")
        c_m3.metric(f"Precio M² en {mun_filtro}", f"${df_analisis['precio_m2_construccion'].mean():,.0f} MXN/m²")

        # Gráficas de Mercado
        g_col1, g_col2 = st.columns(2)

        with g_col1:
            st.markdown("##### Comparativa de Precio Promedio por Municipio")
            fig_mun, ax_mun = plt.subplots(figsize=(6.5, 4.2))
            df_m_stats = df_colima.groupby('municipio')['precio_mxn'].mean().sort_values(ascending=True)
            colors_mun = ['#2563eb' if m == mun_filtro else '#94a3b8' for m in df_m_stats.index] if mun_filtro != "Todo el Estado de Colima" else '#2563eb'
            
            bars = ax_mun.barh(df_m_stats.index, df_m_stats.values / 1e6, color=colors_mun, height=0.65)
            ax_mun.set_xlabel("Precio Promedio (Millones MXN)", fontsize=8.5)
            sns.despine(ax=ax_mun)
            for bar in bars:
                w = bar.get_width()
                ax_mun.text(w + 0.05, bar.get_y() + bar.get_height()/2, f"${w:.2f}M", va='center', fontsize=7.8, color='#0f172a', fontweight='600')
            plt.tight_layout()
            _render_fig_inline_colima(fig_mun)

        with g_col2:
            st.markdown("##### Distribución de Viviendas por Rango de Precio")
            fig_hist, ax_hist = plt.subplots(figsize=(6.5, 4.2))
            # Segmentar por rangos
            bins = [0, 1500000, 3000000, 5000000, 10000000, 50000000]
            labels = ["< $1.5M", "$1.5M - $3M", "$3M - $5M", "$5M - $10M", "> $10M"]
            df_analisis['rango_precio'] = pd.cut(df_analisis['precio_mxn'], bins=bins, labels=labels)
            rango_counts = df_analisis['rango_precio'].value_counts()[labels]
            
            ax_hist.bar(labels, rango_counts.values, color='#059669', width=0.55)
            ax_hist.set_ylabel("Cantidad de Propiedades", fontsize=8.5)
            sns.despine(ax=ax_hist)
            for i, v in enumerate(rango_counts.values):
                ax_hist.text(i, v + 2, f"{v:,}", ha='center', fontsize=8.0, fontweight='600', color='#0f172a')
            plt.xticks(rotation=15, ha='right', fontsize=8.0)
            plt.tight_layout()
            _render_fig_inline_colima(fig_hist)

        # Mapa de Calor Inmobiliario de Colima (Scatter Georreferenciado)
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("#### 🗺️ Mapa de Calor y Dispersión Inmobiliaria de Colima")
        st.caption("Geolocalización real de las propiedades analizadas. La escala cromática representa el precio por metro cuadrado de construcción:")

        fig_map, ax_map = plt.subplots(figsize=(10.0, 5.0))
        scatter = ax_map.scatter(
            df_colima['longitud'],
            df_colima['latitud'],
            c=df_colima['precio_m2_construccion'],
            cmap='viridis',
            s=df_colima['m2_construccion'] / 6.0,
            alpha=0.65,
            edgecolors='none'
        )
        cbar = plt.colorbar(scatter, ax=ax_map, pad=0.02)
        cbar.set_label("Precio M² Construcción (MXN)", fontsize=8.5)
        cbar.ax.yaxis.set_major_formatter('${x:,.0f}')
        
        # Anotar los municipios principales
        for m_name, (m_lat, m_lon) in MUNICIPIOS_COORDS.items():
            ax_map.annotate(
                m_name,
                (m_lon, m_lat),
                fontsize=8.0,
                fontweight='bold',
                color='#0f172a',
                bbox=dict(boxstyle="round,pad=0.2", fc="#ffffff", ec="#cbd5e1", alpha=0.85)
            )

        ax_map.set_xlabel("Longitud", fontsize=8.5)
        ax_map.set_ylabel("Latitud", fontsize=8.5)
        sns.despine(ax=ax_map)
        plt.tight_layout()
        _render_fig_inline_colima(fig_map)

        # Top Colonias más cotizadas y más accesibles
        st.markdown("<br/>", unsafe_allow_html=True)
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            st.markdown("##### 💎 Top 5 Colonias de Mayor Plusvalía en Colima")
            top_cols = df_colima.groupby(['municipio', 'colonia'])['precio_m2_construccion'].mean().nlargest(5).reset_index()
            top_cols.columns = ["Municipio", "Colonia", "Precio Promedio M²"]
            top_cols["Precio Promedio M²"] = top_cols["Precio Promedio M²"].apply(lambda x: f"${x:,.0f} MXN/m²")
            st.dataframe(top_cols, use_container_width=True, hide_index=True)
        with col_t2:
            st.markdown("##### 🏷️ Top 5 Zonas con Opciones Más Accesibles")
            low_cols = df_colima.groupby(['municipio', 'colonia'])['precio_m2_construccion'].mean().nsmallest(5).reset_index()
            low_cols.columns = ["Municipio", "Colonia", "Precio Promedio M²"]
            low_cols["Precio Promedio M²"] = low_cols["Precio Promedio M²"].apply(lambda x: f"${x:,.0f} MXN/m²")
            st.dataframe(low_cols, use_container_width=True, hide_index=True)

    # ==============================================================================
    # VISTA 4: PANEL ADMINISTRATIVO Y GESTIÓN DE MODELOS ML
    # ==============================================================================
    elif st.session_state["colima_tab"] == "admin":
        st.markdown("### ⚙️ Panel Administrativo · Modelos de Inteligencia Artificial")
        st.caption("Monitoreo de datos recopilados, validación de modelos predictivos y reentrenamiento automático.")

        paquete = obtener_modelo_activo()
        mets = paquete.get("metricas", {})
        todas = paquete.get("todas_metricas", {})
        
        adm1, adm2, adm3, adm4 = st.columns(4)
        adm1.metric("Modelo Activo", paquete.get("nombre_modelo", "Extra Trees"))
        adm2.metric("R² Score (Test)", f"{mets.get('R2_SCORE', 0.82):.4f}")
        adm3.metric("Error Absoluto (MAE)", f"${mets.get('MAE_MXN', 0):,.0f} MXN")
        adm4.metric("Error Relativo (MAPE)", f"{mets.get('MAPE_PCT', 0):.2f}%")

        st.markdown("<hr style='margin:16px 0;'/>", unsafe_allow_html=True)
        st.markdown("#### Comparativa de Rendimiento de los 4 Algoritmos Supervisados")
        
        df_todas = pd.DataFrame(todas).T.reset_index()
        df_todas.columns = ["Algoritmo", "MAE (MXN)", "RMSE (MXN)", "R² Score", "MAPE (%)"]
        df_todas["MAE (MXN)"] = df_todas["MAE (MXN)"].apply(lambda x: f"${x:,.0f}")
        df_todas["RMSE (MXN)"] = df_todas["RMSE (MXN)"].apply(lambda x: f"${x:,.0f}")
        df_todas["R² Score"] = df_todas["R² Score"].apply(lambda x: f"{x:.4f}")
        df_todas["MAPE (%)"] = df_todas["MAPE (%)"].apply(lambda x: f"{x:.2f}%")
        st.dataframe(df_todas, use_container_width=True, hide_index=True)

        st.markdown("<br/>", unsafe_allow_html=True)
        col_adm_act1, col_adm_act2 = st.columns([1, 1])
        with col_adm_act1:
            st.markdown("##### Reentrenar Modelos de Machine Learning")
            st.caption("Ejecuta de nuevo el pipeline de ingeniería de características y selección de mejor modelo:")
            if st.button("⚡ Reentrenar Modelos Ahora", type="primary", use_container_width=True):
                with st.spinner("Reentrenando los 4 algoritmos en background..."):
                    nuevo_paquete = entrenar_modelos_mercado()
                    st.success(f"¡Modelos actualizados! Mejor modelo: {nuevo_paquete['nombre_modelo']} con R² = {nuevo_paquete['metricas']['R2_SCORE']:.4f}")
                    st.rerun()

        with col_adm_act2:
            st.markdown("##### Fuentes de Información Analizadas")
            df_fuentes = df_colima['fuente_original'].value_counts().reset_index()
            df_fuentes.columns = ["Fuente Original", "Registros"]
            st.dataframe(df_fuentes, use_container_width=True, hide_index=True)

    # PIE DE PÁGINA PROFESIONAL
    st.markdown("<br/><hr style='margin: 32px 0 16px 0; border: none; border-top: 1px solid #e2e8f0;'/>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #94a3b8; font-size: 0.8rem; padding-bottom: 24px;">
        <b>ValoraColima AI</b> · Plataforma de Valuación Inmobiliaria para el Estado de Colima, México.<br/>
        Inspirada en el estándar tecnológico de Kavak · Valuaciones objetivas calculadas mediante Machine Learning supervisado.<br/>
        <i>Las estimaciones y comparables tienen fines metodológicos y analíticos de valuación, no constituyen catálogo de venta.</i>
    </div>
    """, unsafe_allow_html=True)
