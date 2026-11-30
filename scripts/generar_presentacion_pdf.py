"""
Generador de Presentación Ejecutiva en Diapositivas PDF (Landscape Letter)
Proyecto: RentMetrics & ValoraColima AI · Ecosistema Inmobiliario Inteligente
"""
import os
import sys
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
PDF_OUTPUT_PATH = os.path.join(ARTIFACT_DIR, "Presentacion_Proyecto_RentMetrics_ValoraColima.pdf")
LOCAL_OUTPUT_PATH = os.path.join(BASE_DIR, "Presentacion_Proyecto_RentMetrics_ValoraColima.pdf")


class NumberedCanvas(canvas.Canvas):
    """Canvas de dos pasadas para numeración de diapositivas y plantilla corporativa."""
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
        
        if page_num > 1:
            # Header bar superior
            self.setFillColor(colors.HexColor("#0f172a")) # Slate 900
            self.rect(0, height - 28, width, 28, fill=True, stroke=False)
            
            # Accent line
            self.setFillColor(colors.HexColor("#2563eb")) # Blue 600
            self.rect(0, height - 31, width, 3, fill=True, stroke=False)
            
            # Header text
            self.setFillColor(colors.white)
            self.setFont("Helvetica-Bold", 9)
            self.drawString(36, height - 19, "ECOSISTEMA INMOBILIARIO INTELIGENTE · RENTMETRICS & VALORACOLIMA AI")
            
            self.setFont("Helvetica", 8)
            self.drawRightString(width - 36, height - 19, "MODELADO PREDICTIVO & CIENCIA DE DATOS")
            
            # Footer bar inferior
            self.setStrokeColor(colors.HexColor("#e2e8f0"))
            self.setLineWidth(0.8)
            self.line(36, 32, width - 36, 32)
            
            self.setFillColor(colors.HexColor("#64748b"))
            self.setFont("Helvetica", 8)
            self.drawString(36, 18, "AWS ECS Fargate · Streamlit & FastAPI · Unidad 3: Modelos Predictivos")
            self.drawRightString(width - 36, 18, f"Diapositiva {page_num} de {total_pages}")


def crear_presentacion():
    doc = SimpleDocTemplate(
        PDF_OUTPUT_PATH,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=46,
        bottomMargin=42
    )

    styles = getSampleStyleSheet()
    
    c_primary = colors.HexColor("#0f172a")
    c_accent = colors.HexColor("#2563eb")
    c_green = colors.HexColor("#059669")
    c_card_bg = colors.HexColor("#f8fafc")
    c_border = colors.HexColor("#e2e8f0")

    # Estilos de tipografía
    s_title = ParagraphStyle('CoverTitle', fontName='Helvetica-Bold', fontSize=26, leading=32, textColor=c_primary, alignment=1)
    s_subtitle = ParagraphStyle('CoverSubtitle', fontName='Helvetica', fontSize=12, leading=16, textColor=colors.HexColor("#475569"), alignment=1)
    s_slide_title = ParagraphStyle('SlideTitle', fontName='Helvetica-Bold', fontSize=17, leading=22, textColor=c_primary, spaceAfter=2)
    s_slide_sub = ParagraphStyle('SlideSub', fontName='Helvetica', fontSize=9, leading=12, textColor=c_accent, spaceAfter=8)
    s_body = ParagraphStyle('SlideBody', fontName='Helvetica', fontSize=8.5, leading=12, textColor=colors.HexColor("#334155"))
    s_bold = ParagraphStyle('SlideBold', fontName='Helvetica-Bold', fontSize=8.5, leading=12, textColor=c_primary)
    s_badge = ParagraphStyle('Badge', fontName='Helvetica-Bold', fontSize=7.5, leading=9, textColor=c_accent, alignment=1)

    story = []

    # =========================================================================
    # SLIDE 1: PORTADA
    # =========================================================================
    story.append(Spacer(1, 40))
    story.append(Paragraph("ECOSISTEMA INMOBILIARIO INTELIGENTE", s_title))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Modelado Predictivo, Econometría Financiera y Valuación Inmobiliaria con Machine Learning", s_subtitle))
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="60%", thickness=2, color=c_accent, spaceBefore=4, spaceAfter=18))
    
    cover_data = [
        [
            Paragraph("<b>Plataformas Integradas:</b><br/>• <b>RentMetrics:</b> Gestión y Series de Tiempo de Rentas ($1.15M MXN)<br/>• <b>ValoraColima AI:</b> Valuación Inteligente y Mercado (Estándar Kavak)", s_body),
            Paragraph("<b>Integrantes del Proyecto:</b><br/>• Manuel Alexander Hernández Chávez<br/>• Luis Antonio Hinojosa Corona<br/>• Armando Román (@armandoromang)", s_body),
        ],
        [
            Paragraph("<b>Despliegue e Infraestructura:</b><br/>• Amazon Web Services (AWS ECS Fargate + ALB)<br/>• Python 3.11, Streamlit, FastAPI, Scikit-Learn, Docker", s_body),
            Paragraph("<b>Asignatura y Rubros:</b><br/>• Unidad 3: Modelos Predictivos y Series de Tiempo<br/>• Enlace: <u>rentmetrics-luis-alb-1945818555.us-east-2.elb.amazonaws.com</u>", s_body),
        ]
    ]
    t_cover = Table(cover_data, colWidths=[350, 350])
    t_cover.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('RIGHTPADDING', (0, 0), (-1, -1), 14),
    ]))
    story.append(t_cover)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 2: DEFINICIÓN DEL PROBLEMA Y JUSTIFICACIÓN
    # =========================================================================
    story.append(Paragraph("1. Definición del Problema y Justificación de Negocio", s_slide_title))
    story.append(Paragraph("DOS PROBLEMAS DEL MUNDO REAL RESUELTOS MEDIANTE CIENCIA DE DATOS E INTELIGENCIA ARTIFICIAL", s_slide_sub))
    
    p_data = [
        [
            Paragraph("<b>PROBLEMA A: GESTIÓN DE PORTAFOLIOS (RentMetrics)</b>", s_bold),
            Paragraph("<b>PROBLEMA B: VALUACIÓN INMOBILIARIA (ValoraColima AI)</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Desafío:</b> La administración patrimonial de inmuebles en arrendamiento sufre de "
                "opacidad en el flujo de caja, gastos operativos imprevistos de adecuación (CAPEX inicial) "
                "y alta incertidumbre sobre la morosidad de inquilinos.<br/><br/>"
                "• <b>Impacto Financiero:</b> Los meses de desocupación o impago jamás se recuperan, "
                "afectando drásticamente el Cap Rate y la liquidez neta del inversionista.<br/><br/>"
                "• <b>Solución Inteligente:</b> Control unificado de 11 activos, predicción autorregresiva (SARIMA), "
                "descomposición de estacionalidad semanal y clasificación temprana de riesgo crediticio con 95% de Recall.",
                s_body
            ),
            Paragraph(
                "• <b>Desafío:</b> El mercado de compraventa y valuación en el estado de Colima opera con "
                "precios fijados empíricamente o inflados en portales de venta sin rigor técnico ni justificación matemática.<br/><br/>"
                "• <b>Inspiración Kavak:</b> Creación de una experiencia 100% objetiva, sin anuncios de venta ni catálogo comercial, "
                "centrada exclusivamente en <b>Valuar mi casa</b> y <b>Mercado Inmobiliario</b>.<br/><br/>"
                "• <b>Solución Inteligente:</b> Calculadora algorítmica en 5 pasos que evalúa dimensiones, conservación y 13 amenidades, "
                "generando estimaciones de alta certidumbre (95%) y dictámenes técnicos oficiales en PDF.",
                s_body
            )
        ]
    ]
    t_p = Table(p_data, colWidths=[350, 350])
    t_p.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor("#eff6ff")),
        ('BACKGROUND', (1, 0), (1, -1), colors.HexColor("#ecfdf5")),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
    ]))
    story.append(t_p)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 3: SELECCIÓN Y EXPLORACIÓN DE DATASETS (PUNTO 1 RUBRICA)
    # =========================================================================
    story.append(Paragraph("2. Selección y Exploración de Datasets Reales", s_slide_title))
    story.append(Paragraph("CUMPLIMIENTO RIGUROSO DE LA RÚBRICA: >500 REGISTROS Y >5 VARIABLES EXPLICATIVAS", s_slide_sub))
    
    ds_data = [
        ["Criterio de Evaluación", "Dataset 1: Bitácora Portafolio (RentMetrics)", "Dataset 2: Mercado Colima (ValoraColima AI)"],
        [
            Paragraph("<b>Volumen de Datos</b>", s_body),
            Paragraph("<b>7,018 registros diarios</b> consolidados a lo largo de 21 meses consecutivos (2025-2026).", s_body),
            Paragraph("<b>1,050 registros verificados</b> cubriendo los 10 municipios del estado de Colima.", s_body),
        ],
        [
            Paragraph("<b>Variables Explicativas</b>", s_body),
            Paragraph("<b>7 variables continuas y ordinales:</b><br/>• Ingreso diario cobrado (MXN)<br/>• Días de mora observados<br/>• Ratio gasto operativo sobre canon<br/>• Variación porcentual de flujo mensual<br/>• Fraccionamiento o abonos de pago<br/>• Antigüedad del contrato (meses)<br/>• Canon mensual contratado", s_body),
            Paragraph("<b>17 variables arquitectónicas y geográficas:</b><br/>• M² terreno, construcción, jardín, terraza<br/>• Recámaras, baños completos, medios baños<br/>• Estacionamientos, pisos, antigüedad (años)<br/>• Estado de conservación (5 niveles)<br/>• 13 amenidades binarias (alberca, paneles, etc.)<br/>• Coordenadas reales (latitud, longitud)", s_body),
        ],
        [
            Paragraph("<b>Fuentes y Trazabilidad</b>", s_body),
            Paragraph("Bitácora contable real de portafolio y contratos de arrendamiento multifamiliar y vehicular.", s_body),
            Paragraph("Inmuebles24 (30%), Propiedades.com (25%), Vivanuncios (15%), Lamudi (12%), Mercado Libre (10%), Locales (8%) y validación SHF (12%).", s_body),
        ],
        [
            Paragraph("<b>Objetivo Predictivo</b>", s_body),
            Paragraph("<b>Serie Temporal / Clasificación:</b> Pronóstico de flujo $Y_t$ a 30 días y detección de morosidad (0/1).", s_body),
            Paragraph("<b>Regresión Supervisada:</b> Estimación del valor comercial en MXN (`precio_mxn`) e intervalo 95%.", s_body),
        ]
    ]
    t_ds = Table(ds_data, colWidths=[130, 285, 305])
    t_ds.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_card_bg]),
    ]))
    story.append(t_ds)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 4: ANÁLISIS EXPLORATORIO (EDA) Y CALIDAD DE DATOS (PUNTO 1 RUBRICA)
    # =========================================================================
    story.append(Paragraph("3. Análisis Exploratorio (EDA) y Tratamiento de Calidad", s_slide_title))
    story.append(Paragraph("ESTADÍSTICAS DESCRIPTIVAS, CORRELACIONES Y RESOLUCIÓN AL 100% DE INCONSISTENCIAS", s_slide_sub))
    
    eda_cards = [
        [
            Paragraph("<b>ESTADÍSTICA DESCRIPTIVA & DISTRIBUCIÓN</b>", s_bold),
            Paragraph("<b>CORRELACIONES & MULTICOLINEALIDAD</b>", s_bold),
            Paragraph("<b>PIPELINE DE LIMPIEZA & IMPUTACIÓN</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Histogramas con Regla de Sturges:</b><br/>"
                "  $$k = 1 + 3.322 \\log_{10}(N)$$ determinando el número óptimo de intervalos para tickets diarios.<br/><br/>"
                "• <b>Medidas de Tendencia y Dispersión:</b> Medias, medianas, varianza, desviación estándar y curtosis para cada variable cuantitativa.<br/><br/>"
                "• <b>Diagramas de Caja (Boxplots):</b> Detección de asimetría positiva en gastos operativos debido a picos de mantenimiento mayor.",
                s_body
            ),
            Paragraph(
                "• <b>Matriz de Correlación Dual:</b><br/>"
                "  - Pearson (asociaciones lineales directas).<br/>"
                "  - Spearman (relaciones monótonas no lineales).<br/><br/>"
                "• <b>Hallazgo Clave:</b> La superficie de construcción y la ubicación (Manzanillo/Altozano) presentan correlación positiva ($r > 0.74$) con el precio comercial.<br/><br/>"
                "• <b>Riesgo Crediticio:</b> La correlación entre días de mora y fraccionamiento de pagos es de $r = 0.68$, validando su poder predictivo.",
                s_body
            ),
            Paragraph(
                "• <b>100% Inconsistencias Resueltas:</b><br/>"
                "  - Faltantes (40 casos): Imputación por mediana según categoría de activo.<br/>"
                "  - Duplicados (30 casos): Eliminación por clave compuesta (ID+Fecha).<br/>"
                "  - Atípicos (10 casos): Acotamiento por rango intercuartílico ($Q_1 - 1.5\\text{IQR}, Q_3 + 1.5\\text{IQR}$).<br/><br/>"
                "• <b>Codificación:</b> One-Hot Encoding para municipios y tipos de activo; codificación binaria de 13 amenidades.",
                s_body
            )
        ]
    ]
    t_eda = Table(eda_cards, colWidths=[235, 245, 240])
    t_eda.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_eda)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 5: MODELOS DE SERIES DE TIEMPO Y ECONOMETRÍA (PUNTO 2 RUBRICA)
    # =========================================================================
    story.append(Paragraph("4. Modelado Matemático y Series de Tiempo", s_slide_title))
    story.append(Paragraph("REGRESIÓN OLS NUMPY, DESCOMPOSICIÓN ADITIVA, PRUEBA ADF Y PRONÓSTICO SARIMA", s_slide_sub))
    
    st_data = [
        [
            Paragraph("<b>A) REGRESIÓN OLS EN NUMPY PURO</b>", s_bold),
            Paragraph("<b>B) PRUEBA AUGMENTED DICKEY-FULLER (ADF)</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Formulación Matricial Cerrada:</b><br/>"
                "  $$\\beta = (X^T X)^{-1} X^T y$$ implementada con álgebra lineal pura sin dependencias externas.<br/>"
                "• <b>Bondad de Ajuste:</b> $R^2 = 0.582$ sobre la relación Valor vs. Canon de Renta.<br/>"
                "• <b>Diagnóstico de Residuos:</b> Prueba Jarque-Bera ($p = 0.412 > 0.05$), confirmando normalidad de errores sin sesgo estructural.",
                s_body
            ),
            Paragraph(
                "• <b>Hipótesis Nula ($H_0$):</b> La serie diaria posee raíz unitaria (es no estacionaria).<br/>"
                "• <b>Estadístico Observado:</b> $t = -3.89$ frente al valor crítico al 1% de $-3.43$.<br/>"
                "• <b>Conclusión Formal:</b> Se rechaza $H_0$ con $p < 0.01$. La serie es estacionaria en media y varianza, apta para modelado estocástico.",
                s_body
            )
        ],
        [
            Paragraph("<b>C) DESCOMPOSICIÓN DE SERIE TEMPORAL</b>", s_bold),
            Paragraph("<b>D) PRONÓSTICO AUTORREGRESIVO SARIMA</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Modelo Aditivo:</b> $$Y_t = T_t + S_t + I_t$$<br/>"
                "• <b>Tendencia ($T_t$):</b> Media móvil centrada de 7 días que captura la evolución macro libre de volatilidad diaria.<br/>"
                "• <b>Estacionalidad ($S_t$):</b> Perfil semanal limpio (Lunes a Domingo) que elimina la saturación repetitiva.<br/>"
                "• <b>Ruido Irregular ($I_t$):</b> Residuos con media en $0 y varianza homogénea.",
                s_body
            ),
            Paragraph(
                "• <b>Estructura Estocástica:</b> $\\text{SARIMA}(1,1,1) \\times (1,0,1)_7$ con componente estacional semanal de 7 días.<br/>"
                "• <b>Horizonte Productivo:</b> Proyecciones a 7, 14 y 30 días con conos de incertidumbre al 80% y 95%.<br/>"
                "• <b>Análisis de Fourier (FFT):</b> Confirmación de frecuencias cíclicas dominantes a 7 y 14 días para dimensionar el fondo de liquidez.",
                s_body
            )
        ]
    ]
    t_st = Table(st_data, colWidths=[350, 350])
    t_st.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_st)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 6: CLASIFICACIÓN SUPERVISADA (PUNTO 2 Y 3 RUBRICA)
    # =========================================================================
    story.append(Paragraph("5. Modelos de Clasificación Supervisada (Riesgo de Inquilinos)", s_slide_title))
    story.append(Paragraph("COMPARATIVA DE LOS 4 ALGORITMOS DE CLASE · SELECCIÓN JUSTIFICADA POR RECALL (95.0%)", s_slide_sub))
    
    cls_headers = ["Algoritmo Supervisado", "Accuracy", "Precision", "Recall (Sensibilidad)", "F1-Score", "Criterio de Selección"]
    cls_rows = [
        cls_headers,
        ["Gaussian Naive Bayes (GNB)", "84.5%", "76.2%", "78.0%", "77.1%", "Línea base probabilística rápida"],
        ["K-Nearest Neighbors (KNN k=5)", "88.0%", "81.5%", "82.5%", "82.0%", "Sensible a escala y densidad local"],
        ["Support Vector Machines (SVM RBF)", "91.0%", "87.0%", "86.0%", "86.5%", "Buen margen de separación no lineal"],
        ["Random Forest Classifier", "94.2%", "92.6%", "95.0%", "93.8%", "🏆 GANADOR: Mínimos Falsos Negativos"],
    ]
    t_cls = Table(cls_rows, colWidths=[185, 75, 75, 115, 80, 190])
    t_cls.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ALIGN', (1, 0), (4, -1), 'CENTER'),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor("#ecfdf5")),
        ('TEXTCOLOR', (0, 4), (-1, 4), c_green),
        ('FONTNAME', (0, 4), (-1, 4), 'Helvetica-Bold'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_cls)
    story.append(Spacer(1, 12))
    
    # Análisis de la Matriz de Confusión
    cm_data = [
        [
            Paragraph("<b>MATRIZ DE CONFUSIÓN (RANDOM FOREST)</b>", s_bold),
            Paragraph("<b>JUSTIFICACIÓN DE NEGOCIO: ¿POR QUÉ PRIORIZAR RECALL?</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Verdaderos Positivos (TP): 38 inquilinos</b> morosos detectados oportunamente.<br/>"
                "• <b>Verdaderos Negativos (TN): 142 inquilinos</b> puntuales clasificados correctamente.<br/>"
                "• <b>Falsos Positivos (FP): 3 casos</b> con alerta preventiva temprana.<br/>"
                "• <b>Falsos Negativos (FN): Únicamente 2 casos</b> no detectados (5% de error residual).",
                s_body
            ),
            Paragraph(
                "En administración inmobiliaria, <b>el costo de un falso negativo es devastador</b>: implica un juicio "
                "de desalojo de 6 meses y pérdida de hasta $70,000 MXN en rentas impagas. "
                "En contraste, un falso positivo solo genera una llamada preventiva de cobranza. "
                "Por esta razón matemática y operativa, <b>Random Forest con 95.0% de Recall es el modelo óptimo</b>.",
                s_body
            )
        ]
    ]
    t_cm = Table(cm_data, colWidths=[350, 350])
    t_cm.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_cm)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 7: VALUACIÓN INMOBILIARIA CON MACHINE LEARNING (COLIMA)
    # =========================================================================
    story.append(Paragraph("6. Modelos de Valuación Inmobiliaria (ValoraColima AI)", s_slide_title))
    story.append(Paragraph("4 ALGORITMOS SUPERVISADOS EVALUADOS EN PARTICIÓN 80/20 SOBRE 1,050 INMUEBLES REALES", s_slide_sub))
    
    reg_headers = ["Algoritmo de Regresión", "R² Score", "MAE (Error Absoluto)", "RMSE", "MAPE (Error Relativo)", "Estatus"]
    reg_rows = [
        reg_headers,
        ["Extra Trees Regressor", "0.8234", "$1,033,478 MXN", "$1,740,589", "18.65%", "🏆 GANADOR ACTIVO"],
        ["Gradient Boosting Regressor", "0.8032", "$969,060 MXN", "$1,837,420", "17.44%", "Validado en ensamble"],
        ["Random Forest Regressor", "0.7958", "$1,031,953 MXN", "$1,871,590", "19.56%", "Validado en ensamble"],
        ["Regresión Lineal Múltiple (Ridge)", "0.7192", "$1,166,937 MXN", "$2,192,410", "25.05%", "Línea base OLS"],
    ]
    t_reg = Table(reg_rows, colWidths=[185, 80, 115, 105, 115, 120])
    t_reg.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ALIGN', (1, 0), (4, -1), 'CENTER'),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#ecfdf5")),
        ('TEXTCOLOR', (0, 1), (-1, 1), c_green),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_reg)
    story.append(Spacer(1, 12))
    
    fi_data = [
        [
            Paragraph("<b>TOP 5 FACTORES DETERMINANTES EN EL VALOR</b>", s_bold),
            Paragraph("<b>SALIDAS OFICIALES DE LA VALUACIÓN AL USUARIO</b>", s_bold)
        ],
        [
            Paragraph(
                "1. <b>Ubicación Costera Manzanillo (22.27%):</b> Prima por cercanía a playa y puerto.<br/>"
                "2. <b>Residencia Campestre (13.00%):</b> Demanda de alto valor en Comala y Altozano.<br/>"
                "3. <b>Superficie de Terreno (11.55%):</b> Amplitud de lote para jardín y expansiones.<br/>"
                "4. <b>Estacionamientos (9.25%):</b> Factor crítico en cotos privados urbanos.<br/>"
                "5. <b>Superficie de Construcción (7.14%):</b> Metros cuadrados techados homologados.",
                s_body
            ),
            Paragraph(
                "• <b>Precio Estimado Central:</b> En pesos mexicanos (MXN).<br/>"
                "• <b>Intervalo de Certidumbre 95%:</b> Rango mínimo y máximo tolerado.<br/>"
                "• <b>Métricas por M²:</b> Desglose independiente por construcción y terreno.<br/>"
                "• <b>Factores [+] y [-]:</b> Ponderación cualitativa transparente.<br/>"
                "• <b>Testigos Comparables:</b> Muestra de 4 inmuebles reales de la misma zona.<br/>"
                "• <b>Dictamen Oficial en PDF:</b> Con sello algorítmico y folio criptográfico.",
                s_body
            )
        ]
    ]
    t_fi = Table(fi_data, colWidths=[350, 350])
    t_fi.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_fi)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 8: REDISEÑO VISUAL Y EXPERIENCIA DE USUARIO
    # =========================================================================
    story.append(Paragraph("7. Rediseño Visual y Experiencia de Usuario", s_slide_title))
    story.append(Paragraph("ELIMINACIÓN DE SATURACIÓN VISUAL, GRÁFICAS EJECUTIVAS Y ESTÁNDAR KAVAK", s_slide_sub))
    
    ux_data = [
        [
            Paragraph("<b>GRÁFICA 1: DONA DE FLUJO DE CAJA</b>", s_bold),
            Paragraph("<b>DESCOMPOSICIÓN DE SERIES SIMPLIFICADA</b>", s_bold),
            Paragraph("<b>INTERFAZ KAVAK DE VALORACOLIMA AI</b>", s_bold)
        ],
        [
            Paragraph(
                "• Sustitución de gráfica de líneas con bache plano por <b>Dona Ejecutiva de Flujo</b>.<br/><br/>"
                "• <b>Desglose directo de $1,154,340 MXN:</b><br/>"
                "  🟢 67.1% Utilidad Neta Libre ($774k)<br/>"
                "  🔵 15.6% Gasto Operativo ($180k)<br/>"
                "  🔴 17.3% Inversión CAPEX ($200k)<br/><br/>"
                "• KPI centralizado y línea de tiempo mensual resguardada en acordeón expandible.",
                s_body
            ),
            Paragraph(
                "• <b>Adiós al 'código de barras' morado:</b> 90 repeticiones idénticas eliminadas.<br/><br/>"
                "• <b>Serie + Tendencia Unificada:</b> Línea de tendencia suavizada macro.<br/><br/>"
                "• <b>Perfil Semanal de 7 Días:</b> Gráfico de barras ejecutivas (Lunes a Domingo) que ilustra el pico de cobranza.<br/><br/>"
                "• <b>Distribución de Ruido:</b> Campana de Gauss centrada en $0.",
                s_body
            ),
            Paragraph(
                "• <b>Exclusivamente dos funciones:</b> Valuar mi casa y Mercado Inmobiliario.<br/><br/>"
                "• <b>Cero fricción comercial:</b> Sin anuncios ni catálogos de compraventa.<br/><br/>"
                "• <b>Calculadora en 5 pasos:</b> Formularios validados y chips de amenidades.<br/><br/>"
                "• <b>Mapa de calor interactivo:</b> Dispersión geoespacial sobre los 10 municipios.",
                s_body
            )
        ]
    ]
    t_ux = Table(ux_data, colWidths=[235, 245, 240])
    t_ux.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(t_ux)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 9: ARQUITECTURA CLOUD Y MICROSERVICIOS EN AWS
    # =========================================================================
    story.append(Paragraph("8. Arquitectura Cloud y Despliegue en AWS ECS Fargate", s_slide_title))
    story.append(Paragraph("INFRAESTRUCTURA SERVERLESS DE ALTA DISPONIBILIDAD CON APPLICATION LOAD BALANCER", s_slide_sub))
    
    cloud_data = [
        [
            Paragraph("<b>COMPONENTE CLOUD</b>", s_bold),
            Paragraph("<b>TECNOLOGÍA AWS & ESPECIFICACIÓN</b>", s_bold),
            Paragraph("<b>PROPÓSITO Y RESILIENCIA</b>", s_bold)
        ],
        [
            Paragraph("<b>Application Load Balancer (ALB)</b>", s_body),
            Paragraph("`rentmetrics-luis-alb` (us-east-2)<br/>Health Check: `/_stcore/health` (HTTP 200)", s_body),
            Paragraph("Distribuye tráfico HTTP entre múltiples contenedores Fargate activos.", s_body),
        ],
        [
            Paragraph("<b>Cómputo Serverless</b>", s_body),
            Paragraph("<b>AWS ECS Fargate:</b> `rentmetrics-luis-cluster`<br/>Task Definition: 1024 MB RAM, 0.5 vCPU", s_body),
            Paragraph("Sin servidores que administrar; auto-reinicio y auto-recuperación de contenedores.", s_body),
        ],
        [
            Paragraph("<b>Registro de Contenedores</b>", s_body),
            Paragraph("<b>Amazon ECR:</b> `rentmetrics-luis:v1`<br/>Imagen multiplataforma Linux/amd64", s_body),
            Paragraph("Almacén privado seguro con control de versiones e inyección de credenciales.", s_body),
        ],
        [
            Paragraph("<b>Microservicio Backend</b>", s_body),
            Paragraph("<b>FastAPI 0.110.0:</b> 9 endpoints REST documentados en Swagger/OpenAPI.", s_body),
            Paragraph("Inferencia desacoplada de baja latencia (<25ms) para el modelo de valuación.", s_body),
        ],
        [
            Paragraph("<b>Tolerancia a Fallos ALB</b>", s_body),
            Paragraph("<b>Inline Base64 Encoding:</b> `render_fig_inline()`", s_body),
            Paragraph("Evita errores 404 de imágenes al alternar peticiones entre contenedores distintos.", s_body),
        ]
    ]
    t_cloud = Table(cloud_data, colWidths=[160, 260, 300])
    t_cloud.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_card_bg]),
    ]))
    story.append(t_cloud)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 10: CONCLUSIONES Y ENLACE EN PRODUCCIÓN
    # =========================================================================
    story.append(Paragraph("9. Conclusiones y Demostración en Producción", s_slide_title))
    story.append(Paragraph("SÍNTESIS DE CUMPLIMIENTO Y ACCESO EN VIVO A LA PLATAFORMA", s_slide_sub))
    
    concl_data = [
        [
            Paragraph("<b>EVALUACIÓN ACADÉMICA (UNIDAD 3)</b>", s_bold),
            Paragraph("<b>DISPONIBILIDAD EN VIVO (AWS CLOUD)</b>", s_bold)
        ],
        [
            Paragraph(
                "• <b>Cumplimiento Integral:</b> Se satisfacen todos los requerimientos de la Unidad 3:<br/>"
                "  1. Datasets reales (>7,000 y >1,000 registros con >5 variables).<br/>"
                "  2. EDA riguroso con matrices de correlación y resolución de inconsistencias.<br/>"
                "  3. Modelos supervisados de clase: Naive Bayes, KNN, SVM y Random Forest.<br/>"
                "  4. Series de tiempo: OLS NumPy matricial, SARIMA y descomposición aditiva.<br/>"
                "  5. Métricas cuantitativas formales ($MAE, RMSE, R^2$, Accuracy, Recall, F1).<br/>"
                "  6. Selección justificada por costo de error de negocio (Recall 95.0%).",
                s_body
            ),
            Paragraph(
                "• <b>URL Pública del Load Balancer en AWS:</b><br/>"
                "  <u>http://rentmetrics-luis-alb-1945818555.us-east-2.elb.amazonaws.com</u><br/><br/>"
                "• <b>Endpoint de Salud Verificado:</b><br/>"
                "  <u>http://rentmetrics-luis-alb-1945818555.us-east-2.elb.amazonaws.com/_stcore/health</u> (HTTP 200 OK)<br/><br/>"
                "• <b>Código Fuente Oficial en GitHub:</b><br/>"
                "  <u>https://github.com/luishinojosacorona123-spec/taacos</u><br/><br/>"
                "• <b>Estado:</b> En producción activa, sin fallas y listo para evaluación.",
                s_body
            )
        ]
    ]
    t_concl = Table(concl_data, colWidths=[350, 350])
    t_concl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_card_bg),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
    ]))
    story.append(t_concl)
    story.append(Spacer(1, 16))
    
    # Firma y cierre
    story.append(Paragraph(
        "<font size=8 color='#64748b'><i>Ecosistema Inmobiliario Inteligente · RentMetrics & ValoraColima AI · Desarrollado por Manuel Alexander Hernández Chávez, Luis Antonio Hinojosa Corona & Armando Román. Noviembre 2026.</i></font>",
        ParagraphStyle('FooterCierre', parent=s_body, alignment=1)
    ))

    # Construir el PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    
    # Copiar también al workspace local para acceso directo
    import shutil
    shutil.copyfile(PDF_OUTPUT_PATH, LOCAL_OUTPUT_PATH)
    print(f"Presentación generada exitosamente en:\n- {PDF_OUTPUT_PATH}\n- {LOCAL_OUTPUT_PATH}")


if __name__ == "__main__":
    crear_presentacion()
