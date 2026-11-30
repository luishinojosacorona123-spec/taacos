"""
Script para aplicar la arquitectura de portal con dos opciones en taacos.py
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAACOS_PATH = os.path.join(BASE_DIR, 'taacos.py')

with open(TAACOS_PATH, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Buscar línea 711 aprox: '# Carga de datasets'
split_idx = -1
for i, line in enumerate(lines):
    if "# Carga de datasets" in line and i > 600:
        split_idx = i
        break

if split_idx == -1:
    raise Exception("No se encontró '# Carga de datasets'")

print(f"Punto de división encontrado en la línea: {split_idx + 1}")

header_lines = lines[:split_idx]
body_lines = lines[split_idx:]

# Actualizar título en header
header_text = "".join(header_lines)
header_text = header_text.replace(
    "page_title='RentMetrics · Gestión Inteligente de Portafolio y Rentas',",
    "page_title='RentMetrics & ValoraColima · Inteligencia Inmobiliaria y Valuación con IA',"
)

# Indentar body_lines por 4 espacios
indented_body = []
for line in body_lines:
    if line.strip() == "":
        indented_body.append("\n")
    else:
        indented_body.append("    " + line)

# Inyectar botones de navegación en render_rentmetrics_app
rentmetrics_def = """
def render_rentmetrics_app():
    # Barra de navegación superior hacia el portal
    c_top_rm1, c_top_rm2 = st.columns([8, 2])
    with c_top_rm1:
        st.markdown("<p style='font-size:0.9rem; color:#64748b; font-weight:600; margin-top:6px;'>📊 Plataforma Activa: <b>RentMetrics</b> · Portafolio y Flujo de Rentas</p>", unsafe_allow_html=True)
    with c_top_rm2:
        if st.button("← Portal de Inicio", key="btn_top_rm_portal", use_container_width=True):
            st.session_state["current_app"] = "portal"
            st.rerun()

"""

# También inyectar botones en el sidebar de rentmetrics
body_text = "".join(indented_body)
body_text = body_text.replace(
    '    with st.sidebar:\n        st.markdown("### RentMetrics · Panel de Control")',
    """    with st.sidebar:
        c_sb1, c_sb2 = st.columns(2)
        with c_sb1:
            if st.button("← Portal", key="btn_sb_portal", use_container_width=True):
                st.session_state["current_app"] = "portal"
                st.rerun()
        with c_sb2:
            if st.button("🏠 ValoraColima", key="btn_sb_colima", use_container_width=True):
                st.session_state["current_app"] = "colima"
                st.rerun()
        st.markdown("---")
        st.markdown("### RentMetrics · Panel de Control")"""
)

portal_code = """

def render_portal_inicio():
    \"\"\"Página principal de bienvenida que permite elegir entre las dos plataformas.\"\"\"
    st.markdown(\"\"\"
    <style>
    .portal-hero {
        background: linear-gradient(135deg, #090d16 0%, #111827 50%, #1e293b 100%);
        padding: 42px 32px;
        border-radius: 16px;
        color: #ffffff;
        text-align: center;
        border: 1px solid #334155;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.25);
        margin-bottom: 28px;
    }
    .portal-pill {
        display: inline-block;
        background: rgba(59, 130, 246, 0.15);
        color: #60a5fa;
        border: 1px solid rgba(96, 165, 250, 0.35);
        padding: 5px 15px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 14px;
    }
    .portal-title {
        font-size: 2.4rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin-bottom: 10px;
        color: #ffffff;
    }
    .portal-subtitle {
        font-size: 1.05rem;
        color: #94a3b8;
        max-width: 820px;
        margin: 0 auto;
        line-height: 1.55;
    }
    .portal-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 28px 24px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        transition: all 0.25s ease;
        height: 100%;
    }
    .portal-card:hover {
        border-color: #3b82f6;
        box-shadow: 0 12px 28px -6px rgba(59, 130, 246, 0.18);
        transform: translateY(-2px);
    }
    .portal-card-tag {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        margin-bottom: 14px;
    }
    .tag-blue { background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe; }
    .tag-emerald { background: #ecfdf5; color: #059669; border: 1px solid #a7f3d0; }
    .feature-item {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.86rem;
        color: #475569;
        margin-bottom: 7px;
    }
    </style>
    \"\"\", unsafe_allow_html=True)
    
    st.markdown(\"\"\"
    <div class="portal-hero">
        <div class="portal-pill">Ecosistema Inmobiliario con Inteligencia Artificial</div>
        <div class="portal-title">Portal Inmobiliario Inteligente</div>
        <div class="portal-subtitle">
            Selecciona la plataforma a la que deseas acceder para gestión de portafolio o valuación inteligente:
        </div>
    </div>
    \"\"\", unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns(2)
    
    with col_p1:
        st.markdown(\"\"\"
        <div class="portal-card">
            <span class="portal-card-tag tag-blue">Econometría & Flujo de Rentas</span>
            <div style="font-size: 2.6rem; margin-bottom: 8px;">📈</div>
            <h2 style="font-size: 1.35rem; font-weight: 800; color: #0f172a; margin-bottom: 8px;">
                1. RentMetrics · Gestión de Portafolio y Flujo de Rentas
            </h2>
            <p style="color: #64748b; font-size: 0.90rem; line-height: 1.5; margin-bottom: 14px;">
                Control cuantitativo de 11 activos inmobiliarios y vehiculares ($1.15M MXN). Modelos predictivos y econométricos avanzados.
            </p>
            <div class="feature-item"><span>✅</span> <b>Flujo de Caja:</b> Gráfica de dona ejecutiva (67.1% utilidad) y absorción de CAPEX.</div>
            <div class="feature-item"><span>✅</span> <b>Series Temporales:</b> Pronósticos SARIMA, estacionalidad semanal y residuos Gaussianos.</div>
            <div class="feature-item"><span>✅</span> <b>Regresión OLS Matricial:</b> Álgebra pura en NumPy vs. Scikit-Learn.</div>
            <div class="feature-item"><span>✅</span> <b>Riesgo Crediticio:</b> Random Forest para detección de morosidad (95% Recall).</div>
            <div class="feature-item"><span>✅</span> <b>Cloud Telemetry:</b> Despliegue en AWS ECS Fargate, ALB y microservicios.</div>
        </div>
        \"\"\", unsafe_allow_html=True)
        st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
        if st.button("🚀 ENTRAR A RENTMETRICS →", key="btn_portal_rentmetrics", type="primary", use_container_width=True):
            st.session_state["current_app"] = "rentmetrics"
            st.rerun()
            
    with col_p2:
        st.markdown(\"\"\"
        <div class="portal-card">
            <span class="portal-card-tag tag-emerald">Valuación IA · Estándar Kavak</span>
            <div style="font-size: 2.6rem; margin-bottom: 8px;">🏠</div>
            <h2 style="font-size: 1.35rem; font-weight: 800; color: #0f172a; margin-bottom: 8px;">
                2. ValoraColima AI · Valuación Inmobiliaria Inteligente
            </h2>
            <p style="color: #64748b; font-size: 0.90rem; line-height: 1.5; margin-bottom: 14px;">
                Plataforma especializada en el estado de Colima inspirada en la experiencia tecnológica de Kavak. Únicamente dos funciones principales:
            </p>
            <div class="feature-item"><span>✅</span> <b>1. Valuar mi Casa:</b> Calculadora en 5 pasos (dimensiones, conservación, amenidades).</div>
            <div class="feature-item"><span>✅</span> <b>2. Mercado Inmobiliario:</b> Estadísticas, precios m² y tendencias en los 10 municipios.</div>
            <div class="feature-item"><span>✅</span> <b>Machine Learning:</b> Extra Trees (R²=0.82), Random Forest y Gradient Boosting.</div>
            <div class="feature-item"><span>✅</span> <b>Dictamen Oficial en PDF:</b> Generación instantánea con certificación digital.</div>
            <div class="feature-item"><span>✅</span> <b>Mapa de Calor:</b> Dispersión georreferenciada sobre +1,000 inmuebles de Colima.</div>
        </div>
        \"\"\", unsafe_allow_html=True)
        st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
        if st.button("🏡 ENTRAR A VALORACOLIMA AI →", key="btn_portal_colima", type="primary", use_container_width=True):
            st.session_state["current_app"] = "colima"
            st.rerun()

    st.markdown("<br/><hr style='margin: 32px 0 16px 0; border: none; border-top: 1px solid #e2e8f0;'/>", unsafe_allow_html=True)
    st.markdown(\"\"\"
    <div style="text-align: center; color: #94a3b8; font-size: 0.82rem;">
        <b>Ecosistema Inmobiliario con Inteligencia Artificial</b> · RentMetrics & ValoraColima<br/>
        Desarrollado para evaluación analítica, econometría financiera y valuación comercial automatizada.
    </div>
    \"\"\", unsafe_allow_html=True)


# ==============================================================================
# ENRUTADOR PRINCIPAL DEL PORTAL INMOBILIARIO
# ==============================================================================
if "current_app" not in st.session_state:
    query_p = st.query_params.get("app", "portal")
    st.session_state["current_app"] = query_p

app_activa = st.session_state.get("current_app", "portal")

if app_activa == "colima":
    from services.colima.app_colima import render_valora_colima
    render_valora_colima()
elif app_activa == "rentmetrics":
    render_rentmetrics_app()
else:
    render_portal_inicio()
"""

new_taacos_content = header_text + rentmetrics_def + body_text + portal_code

with open(TAACOS_PATH, 'w', encoding='utf-8') as f:
    f.write(new_taacos_content)

print(f"taacos.py actualizado exitosamente. Nuevo tamaño: {len(new_taacos_content)} caracteres.")
