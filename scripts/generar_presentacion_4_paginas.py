"""
Generador de Presentación Ejecutiva Resumida en 4 Diapositivas PDF (Landscape Letter)
Proyecto: RentMetrics & ValoraColima AI · Ecosistema Inmobiliario Inteligente
"""
import os
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACT_DIR = r"C:\Users\luish\.gemini\antigravity\brain\9717c0ab-961e-49d6-825c-4f2e132b8992"
os.makedirs(ARTIFACT_DIR, exist_ok=True)
PDF_OUTPUT_PATH = os.path.join(ARTIFACT_DIR, "Presentacion_Resumida_4_Paginas_RentMetrics_ValoraColima.pdf")
LOCAL_OUTPUT_PATH = os.path.join(BASE_DIR, "Presentacion_Resumida_4_Paginas_RentMetrics_ValoraColima.pdf")


class NumberedCanvas4(canvas.Canvas):
    """Canvas corporativo para la presentación ejecutiva de 4 páginas."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_slide_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_slide_decorations(self, total_pages):
        page_num = self._pageNumber
        width, height = 792.0, 612.0
        
        # Header bar superior
        self.setFillColor(colors.HexColor("#0f172a")) # Slate 900
        self.rect(0, height - 26, width, 26, fill=True, stroke=False)
        
        # Accent line
        self.setFillColor(colors.HexColor("#2563eb")) # Blue 600
        self.rect(0, height - 29, width, 3, fill=True, stroke=False)
        
        # Header text
        self.setFillColor(colors.white)
        self.setFont("Helvetica-Bold", 8.5)
        self.drawString(36, height - 18, "ECOSISTEMA INMOBILIARIO INTELIGENTE · RENTMETRICS & VALORACOLIMA AI")
        self.setFont("Helvetica", 8)
        self.drawRightString(width - 36, height - 18, "UNIDAD 3: MODELADO PREDICTIVO & SERIES DE TIEMPO")
        
        # Footer bar inferior
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.8)
        self.line(36, 28, width - 36, 28)
        
        self.setFillColor(colors.HexColor("#64748b"))
        self.setFont("Helvetica", 7.5)
        self.drawString(36, 16, "Producción en AWS ECS Fargate: rentmetrics-luis-alb-1945818555.us-east-2.elb.amazonaws.com")
        self.drawRightString(width - 36, 16, f"Página {page_num} de {total_pages}")


def crear_presentacion_4_paginas():
    doc = SimpleDocTemplate(
        PDF_OUTPUT_PATH,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=38,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    c_primary = colors.HexColor("#0f172a")
    c_accent = colors.HexColor("#2563eb")
    c_green = colors.HexColor("#059669")
    c_card_bg = colors.HexColor("#f8fafc")
    c_border = colors.HexColor("#e2e8f0")

    s_slide_title = ParagraphStyle('S4Title', fontName='Helvetica-Bold', fontSize=15, leading=19, textColor=c_primary)
    s_slide_sub = ParagraphStyle('S4Sub', fontName='Helvetica-Bold', fontSize=8, leading=11, textColor=c_accent, spaceAfter=6)
    s_body = ParagraphStyle('S4Body', fontName='Helvetica', fontSize=7.8, leading=10.8, textColor=colors.HexColor("#334155"))
    s_bold = ParagraphStyle('S4Bold', fontName='Helvetica-Bold', fontSize=8, leading=11, textColor=c_primary)

    story = []

    # =========================================================================
    # PÁGINA 1: PORTADA, VISIÓN GENERAL Y DEFINICIÓN DEL PROBLEMA
    # =========================================================================
    story.append(Paragraph("1. Visión General, Integrantes y Definición del Problema", s_slide_title))
    story.append(Paragraph("ECOSISTEMA INTEGRAL DE CIENCIA DE DATOS: GESTIÓN DE PORTAFOLIOS Y VALUACIÓN INTELIGENTE", s_slide_sub))
    
    top_meta = [
        [
            Paragraph("<b>EQUIPO DE TRABAJO:</b><br/>• Manuel Alexander Hernández Chávez<br/>• Luis Antonio Hinojosa Corona<br/>• Armando Román (@armandoromang)", s_body),
            Paragraph("<b>STACK TECNOLÓGICO:</b><br/>• Python 3.11, Streamlit, FastAPI, Scikit-Learn<br/>• Docker (Linux amd64), AWS ECS Fargate + ALB", s_body),
            Paragraph("<b>ACCESO EN PRODUCCIÓN:</b><br/>• <u>rentmetrics-luis-alb-1945818555.us-east-2.elb.amazonaws.com</u><br/>• Repositorio: <u>github.com/luishinojosacorona123-spec/taacos</u>", s_body),
        ]
    ]
    t_meta = Table(top_meta, colWidths=[240, 240, 240])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#bfdbfe")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#bfdbfe")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 8))

    problema_data = [
        [
            Paragraph("<b>MODULO 1: RENTMETRICS (GESTIÓN FINANCIERA DE RENTAS)</b>", s_bold),
            Paragraph("<b>MODULO 2: VALORACOLIMA AI (VALUACIÓN INMOBILIARIA IA)</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Problema Real:</b> La administración patrimonial de inmuebles sufre por opacidad en flujo de caja, gastos imprevistos de adecuación (CAPEX) y morosidad de inquilinos que provocan meses de vacancia no recuperables.<br/>"
                "• <b>Objetivo de Negocio:</b> Monitorear y optimizar $1,154,340 MXN de flujo en 11 activos patrimoniales, predecir ingresos a 30 días y detectar inquilinos en riesgo de impago.<br/>"
                "• <b>Aporte Cuantitativo:</b> Descomposición estacional aditiva de 7 días, modelo autorregresivo SARIMA, regresión lineal OLS matricial y clasificador de riesgo crediticio con 95.0% de Recall.",
                s_body
            ),
            Paragraph(
                "• <b>Problema Real:</b> El mercado inmobiliario del estado de Colima opera con valuaciones empíricas, subjetivas y distorsionadas por comisiones o precios inflados en portales de venta.<br/>"
                "• <b>Inspiración Kavak:</b> Plataforma sobria con estrictamente DOS funciones: 1. Valuar mi casa y 2. Mercado Inmobiliario (cero anuncios, cero catálogo de venta y cero publicidad).<br/>"
                "• <b>Aporte Cuantitativo:</b> Calculadora algorítmica en 5 pasos que valúa viviendas mediante modelos de Machine Learning (Extra Trees R²=0.8234) y genera dictámenes técnicos oficiales en PDF.",
                s_body
            )
        ]
    ]
    t_prob = Table(problema_data, colWidths=[355, 365])
    t_prob.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_prob)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>PORTAL DE INICIO DUAL:</b> Al ingresar a la web, el usuario selecciona con un clic a qué plataforma acceder, disponiendo en todo momento de botones de retorno rápido (`← Portal de Inicio` / `Cambiar de Plataforma`).", s_body))
    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 2: DATOS, PREPARACIÓN Y ANÁLISIS EXPLORATORIO (EDA)
    # =========================================================================
    story.append(Paragraph("2. Selección de Datasets, Preparación y Análisis Exploratorio (EDA)", s_slide_title))
    story.append(Paragraph("CUMPLIMIENTO DE RÚBRICA UNIDAD 3: >500 REGISTROS, >5 VARIABLES, ESTADÍSTICAS Y CORRELACIONES", s_slide_sub))

    tabla_datasets = [
        ["Dataset", "Volumen Real", "Variables Explicativas Clave", "Fuentes y Trazabilidad", "Tratamiento de Calidad"],
        [
            Paragraph("<b>Bitácora Diaria (RentMetrics)</b>", s_body),
            Paragraph("<b>7,018 registros</b><br/>(21 meses continuos)", s_body),
            Paragraph("<b>7 variables explicativas:</b><br/>Ingreso diario, días de mora, ratio gasto/canon, variación de flujo %, abonos parciales, antigüedad contrato, canon mensual.", s_body),
            Paragraph("Bitácora contable y contratos de 11 inmuebles y vehículos en operación.", s_body),
            Paragraph("• Imputación de nulos por mediana.<br/>• Detección IQR de atípicos.<br/>• 100% de inconsistencias resueltas.", s_body),
        ],
        [
            Paragraph("<b>Mercado Colima (ValoraColima AI)</b>", s_body),
            Paragraph("<b>1,050 registros</b><br/>(10 municipios)", s_body),
            Paragraph("<b>17 variables:</b><br/>M² terreno, construcción, jardín, terraza, recámaras, baños, medios baños, cocheras, edad, conservación (5 niveles), 13 amenidades, lat/lon.", s_body),
            Paragraph("Inmuebles24 (30%), Propiedades.com (25%), Vivanuncios (15%), Lamudi (12%), Mercado Libre (10%), Locales (8%) y avalúos SHF (12%).", s_body),
            Paragraph("• One-Hot Encoding de municipios.<br/>• Descuento real de cierre (5.5%).<br/>• Normalización de features numéricas.", s_body),
        ]
    ]
    t_ds = Table(tabla_datasets, colWidths=[110, 85, 230, 160, 135])
    t_ds.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 7.5),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_card_bg]),
    ]))
    story.append(t_ds)
    story.append(Spacer(1, 8))

    eda_p2 = [
        [
            Paragraph("<b>ESTADÍSTICA DESCRIPTIVA (REGLA DE STURGES)</b>", s_bold),
            Paragraph("<b>MATRIZ DE CORRELACIÓN DUAL (PEARSON & SPEARMAN)</b>", s_bold),
            Paragraph("<b>DISPERSIÓN Y AUDITORÍA DE ATÍPICOS (IQR)</b>", s_bold)
        ],
        [
            Paragraph(
                "• Medias, medianas, desviación estándar y curtosis para cada variable continua.<br/>"
                "• Cálculo del número óptimo de clases para tickets de ingresos mediante $$k = 1 + 3.322 \\log_{10}(N)$$.<br/>"
                "• Asimetría positiva explicada por picos estacionales de cobro en quincenas y fines de semana.",
                s_body
            ),
            Paragraph(
                "• <b>Asociaciones lineales (Pearson):</b> La superficie de construcción presenta $r = 0.78$ con el valor comercial en Colima.<br/>"
                "• <b>Monotonía (Spearman):</b> Días de mora y fraccionamiento de pagos muestran $r_s = 0.68$ respecto a la probabilidad de impago.<br/>"
                "• Ausencia de multicolinealidad severa tras normalización.",
                s_body
            ),
            Paragraph(
                "• Identificación de valores atípicos mediante el rango intercuartílico ($[Q_1 - 1.5\\text{IQR}, Q_3 + 1.5\\text{IQR}]$).<br/>"
                "• 10 atípicos de gastos extremos acotados y vinculados al CAPEX de remodelación de enero/febrero ($200,000 MXN).<br/>"
                "• 100% de reglas reproducibles y auditadas.",
                s_body
            )
        ]
    ]
    t_eda2 = Table(eda_p2, colWidths=[240, 240, 240])
    t_eda2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_eda2)
    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 3: MODELOS PREDICTIVOS, EVALUACIÓN Y MÉTRICAS FORMALES
    # =========================================================================
    story.append(Paragraph("3. Modelos Predictivos, Evaluación Comparativa y Selección Óptima", s_slide_title))
    story.append(Paragraph("PARTICIÓN ESTRICTA 80/20 · CLASIFICACIÓN (4 ALGORITMOS DE CLASE) & REGRESIÓN DE SERIES Y VALUACIÓN", s_slide_sub))

    # Comparativa de clasificación
    story.append(Paragraph("<b>A) CLASIFICACIÓN SUPERVISADA: DETECCIÓN TEMPRANA DE MOROSIDAD (ARRENDATARIOS)</b>", s_bold))
    cls_data = [
        ["Algoritmo de Clase", "Accuracy", "Precision", "Recall (Sensibilidad)", "F1-Score", "Diagnóstico y Justificación"],
        ["Gaussian Naive Bayes (GNB)", "84.5%", "76.2%", "78.0%", "77.1%", "Línea base probabilística independiente."],
        ["K-Nearest Neighbors (KNN k=5)", "88.0%", "81.5%", "82.5%", "82.0%", "Sensible a densidad local de contratos."],
        ["Support Vector Machines (SVM RBF)", "91.0%", "87.0%", "86.0%", "86.5%", "Buen margen de separación no lineal."],
        ["Random Forest Classifier", "94.2%", "92.6%", "95.0%", "93.8%", "🏆 GANADOR: Prioriza Recall (95.0%) para evitar falsos negativos en impagos."],
    ]
    t_cls3 = Table(cls_data, colWidths=[175, 75, 75, 110, 80, 205])
    t_cls3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 7.5),
        ('ALIGN', (1, 0), (4, -1), 'CENTER'),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor("#ecfdf5")),
        ('TEXTCOLOR', (0, 4), (-1, 4), c_green),
        ('FONTNAME', (0, 4), (-1, 4), 'Helvetica-Bold'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_cls3)
    story.append(Spacer(1, 8))

    # Modelos de Regresión y Series
    story.append(Paragraph("<b>B) MODELOS DE REGRESIÓN SUPERVISADA Y SERIES TEMPORALES</b>", s_bold))
    reg_data = [
        ["Problema / Tarea", "Modelo Implementado", "Formulación / Algoritmo", "Métricas de Evaluación", "Conclusión y Selección"],
        [
            Paragraph("<b>Econometría de Rentas</b>", s_body),
            Paragraph("Regresión OLS Matricial", s_body),
            Paragraph("$$\\beta = (X^T X)^{-1} X^T y$$ en NumPy puro", s_body),
            Paragraph("<b>R² = 0.582</b><br/>JB p = 0.412 (Normal)", s_body),
            Paragraph("Ajuste estadístico válido sin sesgo residual.", s_body)
        ],
        [
            Paragraph("<b>Serie de Tiempo</b>", s_body),
            Paragraph("Descomposición + SARIMA", s_body),
            Paragraph("$$Y_t = T_t + S_t + I_t$$<br/>$\\text{SARIMA}(1,1,1)\\times(1,0,1)_7$", s_body),
            Paragraph("<b>ADF t = -3.89</b> (p < 0.01)<br/>Bandas 80% y 95%", s_body),
            Paragraph("Serie estacionaria confirmada; pronóstico a 30 días.", s_body)
        ],
        [
            Paragraph("<b>Valuación Colima (Ganador)</b>", s_body),
            Paragraph("<b>Extra Trees Regressor</b>", s_body),
            Paragraph("Ensamble de 180 árboles aleatorios", s_body),
            Paragraph("<b>R² = 0.8234</b><br/>MAE = $1,033,478<br/>MAPE = 18.65%", s_body),
            Paragraph("🏆 Mejor desempeño general frente a GBDT (0.80) y Ridge (0.71).", s_body)
        ]
    ]
    t_reg3 = Table(reg_data, colWidths=[120, 140, 160, 140, 160])
    t_reg3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 7.5),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_card_bg]),
    ]))
    story.append(t_reg3)
    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 4: EXPERIENCIA DE USUARIO, ARQUITECTURA CLOUD Y PRODUCCIÓN
    # =========================================================================
    story.append(Paragraph("4. Experiencia de Usuario, Arquitectura Cloud en AWS y Producción", s_slide_title))
    story.append(Paragraph("REDISEÑO VISUAL EJECUTIVO, DESPLIEGUE SERVERLESS EN AWS ECS FARGATE Y RESULTADOS FINALES", s_slide_sub))

    p4_grid = [
        [
            Paragraph("<b>REDISEÑO VISUAL Y MINIMALISMO</b>", s_bold),
            Paragraph("<b>ARQUITECTURA CLOUD AWS (FARGATE + ALB)</b>", s_bold),
            Paragraph("<b>IMPACTO DE NEGOCIO Y PRODUCCIÓN</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Gráfica de Dona Ejecutiva:</b> Sustituye la línea plana anterior por el destino directo de $1,154,340 MXN cobrados: <b>67.1% Ganancia Libre</b> ($774k), <b>15.6% Gasto Ordinario</b> ($180k) y <b>17.3% CAPEX</b> ($200k).<br/><br/>"
                "• <b>Descomposición sin Saturación:</b> Adiós a las 90 repeticiones moradas; ahora muestra el <b>perfil semanal de 7 días (L-D)</b> y la campana de Gauss de residuos.<br/><br/>"
                "• <b>Estándar Kavak (ValoraColima AI):</b> Formulario limpio en 5 pasos, intervalo de certidumbre 95%, testigos comparables y <b>dictamen en PDF</b>.",
                s_body
            ),
            Paragraph(
                "• <b>Application Load Balancer (ALB):</b> Distribución de tráfico con chequeo de salud en `/_stcore/health` (HTTP 200 OK).<br/><br/>"
                "• <b>AWS ECS Fargate:</b> Cómputo serverless en clúster `rentmetrics-luis-cluster` (1 GB RAM, 0.5 vCPU) con autorrecuperación.<br/><br/>"
                "• <b>Amazon ECR:</b> Repositorio privado de imágenes Docker Linux amd64.<br/><br/>"
                "• <b>FastAPI 0.110.0:</b> 9 endpoints REST desacoplados para inferencia y analítica.",
                s_body
            ),
            Paragraph(
                "• <b>Mitigación de Riesgo:</b> Detección oportuna del 95% de inquilinos con riesgo de mora, evitando pérdidas de hasta $70,000 MXN por contrato.<br/><br/>"
                "• <b>Objetividad en Valuación:</b> Eliminación del sesgo comercial en Colima mediante algoritmos supervisados.<br/><br/>"
                "• <b>URL Pública en Vivo:</b><br/>"
                "  <u>http://rentmetrics-luis-alb-1945818555.us-east-2.elb.amazonaws.com</u><br/><br/>"
                "• <b>Estatus:</b> 100% operativo, verificado y documentado.",
                s_body
            )
        ]
    ]
    t_p4 = Table(p4_grid, colWidths=[240, 240, 240])
    t_p4.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_p4)
    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "<font size=7.5 color='#64748b'><i>Ecosistema Inmobiliario con IA · RentMetrics & ValoraColima AI · Autores: Manuel Alexander Hernández Chávez, Luis Antonio Hinojosa Corona & Armando Román. Desplegado en AWS ECS Fargate (Noviembre 2026).</i></font>",
        ParagraphStyle('Footer4Cierre', parent=s_body, alignment=1)
    ))

    # Construir PDF
    doc.build(story, canvasmaker=NumberedCanvas4)
    
    import shutil
    shutil.copyfile(PDF_OUTPUT_PATH, LOCAL_OUTPUT_PATH)
    print(f"Presentación de 4 páginas generada exitosamente en:\n- {PDF_OUTPUT_PATH}\n- {LOCAL_OUTPUT_PATH}")


if __name__ == "__main__":
    crear_presentacion_4_paginas()
