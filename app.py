import sqlite3
from datetime import date, datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="SIGP · Prevención de Riesgos ULS",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

LOGO_ULS_URL = "https://commons.wikimedia.org/wiki/Special:FilePath/Nuevo%20logo%20de%20la%20ULS.png"
DB_PATH = "sigp_uls.db"

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        .stApp {
            background: linear-gradient(180deg, #eef6fc 0%, #f8fafc 45%, #f1f5f9 100%);
        }

        .block-container {
            padding-top: 1.4rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1280px;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #091d36 0%, #0f2e54 55%, #154378 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }
        [data-testid="stSidebar"] .stMarkdown,
        [data-testid="stSidebar"] .stMarkdown p,
        [data-testid="stSidebar"] .stMarkdown h1,
        [data-testid="stSidebar"] .stMarkdown h2,
        [data-testid="stSidebar"] .stMarkdown h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
            color: #f1f5f9 !important;
        }

        [data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
            gap: 6px;
        }
        [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
            background-color: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 10px;
            padding: 9px 12px;
            transition: all 0.2s ease;
            color: #e2e8f0 !important;
            font-weight: 500;
        }
        [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
            background-color: rgba(56, 189, 248, 0.18);
            border-color: rgba(125, 211, 252, 0.45);
        }

        [data-testid="stSidebar"] .stAlert,
        .stAlert {
            background-color: #ffffff !important;
            border: 1px solid #bae6fd !important;
            border-left: 5px solid #0284c7 !important;
            border-radius: 12px !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }
        [data-testid="stSidebar"] .stAlert *,
        .stAlert * {
            color: #0f172a !important;
        }

        .topbar-uls {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: linear-gradient(90deg, #091d36 0%, #0f3460 55%, #0284c7 100%);
            color: #ffffff;
            padding: 12px 20px;
            border-radius: 14px;
            margin-bottom: 16px;
            box-shadow: 0 6px 18px rgba(9, 29, 54, 0.14);
            border-bottom: 3px solid #f59e0b;
            flex-wrap: wrap;
            gap: 12px;
        }
        .topbar-left {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .topbar-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #ffffff;
            letter-spacing: 0.2px;
        }
        .topbar-sub {
            font-size: 0.78rem;
            color: #bae6fd;
        }
        .topbar-right {
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
        }
        .user-pill {
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.28);
            color: #ffffff;
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 0.83rem;
            font-weight: 600;
        }
        .role-pill-ro {
            background: #fef3c7;
            color: #92400e;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
        }
        .role-pill-rw {
            background: #dcfce7;
            color: #166534;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
        }

        .module-hero {
            background: #ffffff;
            border: 1px solid #dbeafe;
            border-left: 6px solid #0284c7;
            padding: 18px 24px;
            border-radius: 14px;
            margin-bottom: 18px;
            box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
        }
        .module-hero-tag {
            display: inline-block;
            background: #e0f2fe;
            color: #0369a1;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            padding: 3px 10px;
            border-radius: 6px;
            margin-bottom: 6px;
        }
        .module-hero h2 {
            color: #091d36;
            margin: 0 0 4px 0;
            font-size: 1.45rem;
            font-weight: 800;
        }
        .module-hero p {
            color: #475569;
            margin: 0;
            font-size: 0.93rem;
        }

        .kpi-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
            height: 100%;
            transition: transform 0.15s ease;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
        }
        .kpi-top-blue { border-top: 4px solid #0284c7; }
        .kpi-top-green { border-top: 4px solid #16a34a; }
        .kpi-top-amber { border-top: 4px solid #f59e0b; }
        .kpi-top-red { border-top: 4px solid #dc2626; }

        .kpi-label {
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.4px;
            color: #64748b;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 800;
            color: #091d36;
            line-height: 1.15;
            margin-bottom: 6px;
        }
        .kpi-sub {
            font-size: 0.82rem;
            color: #475569;
            font-weight: 500;
        }

        .banner-critico {
            background: linear-gradient(90deg, #fef2f2 0%, #fff1f2 100%);
            border: 1px solid #fecaca;
            border-left: 6px solid #dc2626;
            color: #7f1d1d;
            padding: 14px 18px;
            border-radius: 12px;
            margin: 14px 0;
            font-size: 0.92rem;
            box-shadow: 0 2px 6px rgba(220, 38, 38, 0.06);
        }
        .banner-vencido {
            background: linear-gradient(90deg, #fffbeb 0%, #fefce8 100%);
            border: 1px solid #fde68a;
            border-left: 6px solid #d97706;
            color: #78350f;
            padding: 13px 18px;
            border-radius: 12px;
            margin: 10px 0;
            font-size: 0.9rem;
        }
        .banner-ok {
            background: linear-gradient(90deg, #f0fdf4 0%, #ecfeff 100%);
            border: 1px solid #bbf7d0;
            border-left: 6px solid #16a34a;
            color: #14532d;
            padding: 14px 18px;
            border-radius: 12px;
            margin: 14px 0;
            font-size: 0.92rem;
        }

        .login-banner {
            background: linear-gradient(135deg, #091d36 0%, #0f3460 55%, #0284c7 100%);
            color: #ffffff;
            padding: 24px 26px;
            border-radius: 16px 16px 0 0;
            text-align: center;
            border-bottom: 4px solid #f59e0b;
        }
        .login-banner .uni-tag {
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 1.2px;
            text-transform: uppercase;
            color: #fde68a;
            margin-bottom: 4px;
        }
        .login-banner h2 {
            color: #ffffff;
            margin: 0 0 6px 0;
            font-size: 1.5rem;
            font-weight: 800;
        }
        .login-banner p {
            color: #e0f2fe;
            margin: 0;
            font-size: 0.9rem;
        }

        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {
            background: linear-gradient(90deg, #091d36 0%, #0284c7 100%) !important;
            border: none !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
            padding: 0.5rem 1rem !important;
            box-shadow: 0 3px 8px rgba(2, 132, 199, 0.22);
        }
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {
            background: linear-gradient(90deg, #061324 0%, #0369a1 100%) !important;
            color: #ffffff !important;
        }

        .st-key-btn_cerrar_sesion_sidebar button,
        .st-key-btn_salir_esquina button {
            background: linear-gradient(90deg, #dc2626 0%, #b91c1c 100%) !important;
            border: 1px solid #fca5a5 !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
        }
        .st-key-btn_cerrar_sesion_sidebar button:hover,
        .st-key-btn_salir_esquina button:hover {
            background: linear-gradient(90deg, #b91c1c 0%, #991b1b 100%) !important;
            color: #ffffff !important;
        }

        .stDownloadButton > button {
            background-color: #ffffff !important;
            border: 1px solid #0284c7 !important;
            color: #0369a1 !important;
            font-weight: 600 !important;
            border-radius: 10px !important;
        }
        .stDownloadButton > button:hover {
            background-color: #e0f2fe !important;
            color: #091d36 !important;
        }

        [data-testid="stDataFrame"] {
            background-color: #ffffff;
            border-radius: 12px;
            padding: 4px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
        }

        @media (max-width: 768px) {
            .module-hero {
                padding: 14px 16px;
            }
            .module-hero h2 {
                font-size: 1.2rem;
            }
            .kpi-value {
                font-size: 1.5rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def mostrar_logo_uls(ancho=84, centrado=False):
    if centrado:
        _, col_cen, _ = st.columns([1.2, 1, 1.2])
        destino = col_cen
    else:
        destino = st.container()
    with destino:
        try:
            st.image(LOGO_ULS_URL, width=ancho)
        except Exception:
            st.markdown(
                """
                <div style="display:inline-flex;align-items:center;justify-content:center;
                            width:72px;height:72px;border-radius:16px;
                            background:#091d36;border:2px solid #f59e0b;
                            color:#ffffff;font-weight:800;font-size:1.15rem;">
                    ULS
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_kpi(col, titulo, valor, subtitulo, color="blue"):
    clase_borde = f"kpi-top-{color}"
    col.markdown(
        f"""
        <div class="kpi-card {clase_borde}">
            <div class="kpi-label">{titulo}</div>
            <div class="kpi-value">{valor}</div>
            <div class="kpi-sub">{subtitulo}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def color_por_porcentaje(pct):
    if pct >= 90:
        return "green"
    elif pct >= 75:
        return "amber"
    return "red"


def etiqueta_semaforo(valor):
    if valor >= 90:
        return "🟢 Óptimo (>= 90%)"
    elif valor >= 75:
        return "🟡 Atención (75%–89%)"
    return "🔴 Crítico (< 75%)"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def registrar_auditoria(conn, usuario, rol, subsistema, accion, detalle):
    conn.execute(
        """
        INSERT INTO log_auditoria (fecha_hora, usuario, rol, subsistema, accion, detalle)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            usuario,
            rol,
            subsistema,
            accion,
            detalle,
        ),
    )
    conn.commit()


def boton_descarga_csv(df, label, filename, key):
    if df is not None and not df.empty:
        csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label=label,
            data=csv_bytes,
            file_name=filename,
            mime="text/csv",
            key=key,
        )


def formatear_estado_badge(estado):
    mapa = {
        "Cerrada": "🟢 Cerrada",
        "En gestión": "🟡 En gestión",
        "Registrada": "🔵 Registrada",
        "Ejecutada": "🟢 Ejecutada",
        "Pendiente": "🟡 Pendiente",
        "Reprogramada": "🟠 Reprogramada",
        "Conforme": "🟢 Conforme",
        "No conforme": "🔴 No conforme",
        "Pendiente verificación": "🟡 Pendiente verificación",
    }
    return mapa.get(estado, estado)


def formatear_criticidad_badge(crit):
    mapa = {
        "Crítica": "🔴 Crítica",
        "Alta": "🟠 Alta",
        "Media": "🟡 Media",
        "Baja": "🟢 Baja",
    }
    return mapa.get(crit, crit)


def poblar_datos_demo(conn, forzar_reinicio=False):
    cur = conn.cursor()

    unidades = [
        ("CAB-01", "Campus Andrés Bello - Pabellón Central", "Campus Andrés Bello", 420),
        ("CID-02", "Campus Ignacio Domeyko - Laboratorios y Talleres", "Campus Ignacio Domeyko", 380),
        ("CJS-03", "Campus Juan Soldado - Dependencias Operativas", "Campus Juan Soldado", 160),
        ("CLO-04", "Clínica Odontológica - Áreas Clínicas", "Clínica Odontológica", 240),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO unidades_s1 (id_unidad, nombre_unidad, campus, dotacion_ref) VALUES (?, ?, ?, ?)",
        unidades,
    )

    count_med = cur.execute("SELECT COUNT(*) FROM medidas_correctivas").fetchone()[0]
    count_cap = cur.execute("SELECT COUNT(*) FROM capacitaciones").fetchone()[0]
    count_act = cur.execute("SELECT COUNT(*) FROM actividades_preventivas").fetchone()[0]

    if not forzar_reinicio and (count_med > 0 or count_cap > 0 or count_act > 0):
        return

    if forzar_reinicio:
        cur.execute("DELETE FROM alertas_algedonicas")
        cur.execute("DELETE FROM medidas_correctivas")
        cur.execute("DELETE FROM capacitaciones")
        cur.execute("DELETE FROM actividades_preventivas")
        cur.execute("DELETE FROM log_auditoria")

    act_seed = [
        ("ACT-2026-01", "CAB-01", "2026-S1", "Inspección de vías de evacuación y extintores", "2026-04-15", "2026-04-14", "Ejecutada", "Prevención ULS"),
        ("ACT-2026-02", "CID-02", "2026-S1", "Revisión de extracción local en laboratorios", "2026-05-02", "2026-05-04", "Ejecutada", "Prevención ULS"),
        ("ACT-2026-03", "CJS-03", "2026-S1", "Ronda preventiva CPHS en dependencias operativas", "2026-05-20", None, "Reprogramada", "CPHS / Prevención"),
        ("ACT-2026-04", "CLO-04", "2026-S1", "Control de manejo de residuos clínicos y bioseguridad", "2026-05-12", "2026-05-12", "Ejecutada", "Prevención ULS"),
        ("ACT-2026-05", "CAB-01", "2026-S2", "Evaluación de puestos de trabajo administrativos", "2026-09-10", "2026-09-09", "Ejecutada", "Prevención ULS"),
        ("ACT-2026-06", "CID-02", "2026-S2", "Verificación de orden y almacenamiento en talleres", "2026-10-15", None, "Pendiente", "Prevención / Jefatura"),
        ("ACT-2026-07", "CJS-03", "2026-S2", "Simulacro de evacuación preventiva", "2026-11-05", "2026-11-05", "Ejecutada", "Líderes Emergencia"),
        ("ACT-2026-08", "CLO-04", "2026-S2", "Inspección de señalética y equipos de emergencia", "2026-11-20", "2026-11-19", "Ejecutada", "Prevención ULS"),
    ]
    cur.executemany(
        """
        INSERT INTO actividades_preventivas (
            codigo, id_unidad, periodo, actividad, fecha_programada,
            fecha_ejecucion, estado, responsable
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        act_seed,
    )

    medidas_seed = [
        ("MC-2026-01", "CAB-01", "2026-S1", "Escalón de acceso con antideslizante desgastado", "Alta", "Mantención", "2026-05-15", "Cerrada", "Fotografía y acta de reposición antideslizante", "2026-05-10", 0, "Conforme", "Verificado en terreno por Prevención", "2026-05-12"),
        ("MC-2026-02", "CID-02", "2026-S1", "Ventilación localizada insuficiente en sala de ensayos", "Crítica", "Mantención / Jefatura", "2026-05-20", "En gestión", "Cotización aprobada; extracción en instalación", None, 1, "Pendiente verificación", None, None),
        ("MC-2026-03", "CJS-03", "2026-S1", "Señalética de ruta de evacuación parcialmente obstruida", "Media", "Jefatura Local", "2026-05-25", "Cerrada", "Despeje verificado en ronda preventiva", "2026-05-22", 0, "Conforme", "Ruta despejada confirmada", "2026-05-24"),
        ("MC-2026-04", "CLO-04", "2026-S1", "Contenedor de cortopunzantes cercano al límite de llenado", "Alta", "Coordinación Clínica", "2026-05-18", "Cerrada", "Retiro y reemplazo registrado", "2026-05-16", 0, "Conforme", "Contenedor nuevo instalado", "2026-05-17"),
        ("MC-2026-05", "CAB-01", "2026-S1", "Luminaria de pasillo secundario intermitente", "Baja", "Mantención", "2026-06-05", "Cerrada", "Cambio de luminaria completado", "2026-06-01", 0, "Conforme", "Iluminación operativa", "2026-06-03"),
        ("MC-2026-06", "CID-02", "2026-S2", "Falta de baranda de apoyo en desnivel exterior", "Crítica", "Mantención", "2026-08-30", "Registrada", None, None, 1, "Pendiente verificación", None, None),
        ("MC-2026-07", "CJS-03", "2026-S2", "Extintor con etiqueta de inspección próxima a vencer", "Alta", "Prevención / Mantención", "2026-09-10", "En gestión", "Revisión técnica solicitada", None, 0, "Pendiente verificación", None, None),
        ("MC-2026-08", "CLO-04", "2026-S2", "Piso húmedo sin señalización en zona de lavado", "Media", "Jefatura Local", "2026-09-15", "Cerrada", "Señal portátil instalada y protocolo recordado", "2026-09-12", 0, "Conforme", "Señalización presente en inspección", "2026-09-14"),
        ("MC-2026-09", "CAB-01", "2026-S2", "Archivo sobre estante superior sin sujeción anticaída", "Alta", "Mantención", "2026-09-25", "Registrada", None, None, 0, "Pendiente verificación", None, None),
        ("MC-2026-10", "CID-02", "2026-S2", "Derrame menor de insumo no peligroso en taller", "Media", "Encargado Taller", "2026-10-05", "Cerrada", "Limpieza y registro de incidente leve", "2026-10-05", 0, "Conforme", "Área limpia y habilitada", "2026-10-06"),
        ("MC-2026-11", "CJS-03", "2026-S2", "Puerta cortafuego con cierre lento", "Crítica", "Mantención", "2026-10-15", "En gestión", "Ajuste de bisagra hidráulica en curso", None, 1, "Pendiente verificación", None, None),
        ("MC-2026-12", "CLO-04", "2026-S2", "Silla ergonómica con respaldo dañado en recepción", "Baja", "Administración Local", "2026-10-28", "Cerrada", "Reemplazo por mobiliario operativo", "2026-10-24", 0, "Conforme", "Mobiliario en uso", "2026-10-26"),
        ("MC-2026-13", "CAB-01", "2026-S2", "Cableado de extensión temporal en puesto de apoyo", "Media", "Jefatura Local", "2026-12-20", "Registrada", None, None, 0, "Pendiente verificación", None, None),
        ("MC-2026-14", "CID-02", "2026-S2", "Falta de ficha de seguridad visible en bodega de insumos", "Alta", "Encargado Bodega", "2026-11-12", "Cerrada", "Carpeta de hojas de datos habilitada", "2026-11-10", 0, "Conforme", "HDS disponibles en bodega", "2026-11-13"),
        ("MC-2026-15", "CJS-03", "2026-S2", "Desnivel en vereda peatonal interior", "Alta", "Mantención", "2026-12-18", "Registrada", None, None, 0, "Pendiente verificación", None, None),
    ]
    cur.executemany(
        """
        INSERT INTO medidas_correctivas (
            codigo, id_unidad, periodo, hallazgo, criticidad, responsable_area,
            fecha_limite, estado, evidencia_cierre, fecha_cierre, alerta_algedonica,
            estado_verificacion, obs_verificacion, fecha_verificacion
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        medidas_seed,
    )

    cap_seed = [
        ("CAP-2026-01", "CAB-01", "2026-S1", "Uso de extintores y evacuación", 4, 4, 80, 68, 65, 58),
        ("CAP-2026-02", "CID-02", "2026-S1", "Prevención de riesgos en laboratorios y talleres", 5, 4, 90, 70, 68, 56),
        ("CAP-2026-03", "CJS-03", "2026-S1", "Protocolo ante accidentes y primeros auxilios", 3, 2, 45, 30, 28, 22),
        ("CAP-2026-04", "CLO-04", "2026-S1", "Bioseguridad y manejo manual de cargas", 4, 4, 60, 52, 50, 46),
        ("CAP-2026-05", "CAB-01", "2026-S2", "Gestión preventiva DS 44 y líderes de emergencia", 4, 3, 85, 58, 55, 48),
        ("CAP-2026-06", "CID-02", "2026-S2", "Riesgos psicosociales y vigilancia ocupacional", 4, 3, 75, 48, 45, 37),
        ("CAP-2026-07", "CJS-03", "2026-S2", "Simulacro y respuesta a emergencias", 3, 2, 40, 24, 22, 17),
        ("CAP-2026-08", "CLO-04", "2026-S2", "Protocolos clínicos y reporte oportuno", 3, 3, 55, 46, 44, 39),
        ("CAP-2026-09", "CAB-01", "2026-S2", "Ergonomía en oficinas administrativas", 3, 2, 70, 42, 40, 33),
        ("CAP-2026-10", "CID-02", "2026-S2", "Inspección de seguridad con CPHS", 3, 2, 50, 32, 30, 25),
    ]
    cur.executemany(
        """
        INSERT INTO capacitaciones (
            codigo, id_unidad, periodo, tema, programadas, ejecutadas,
            convocados, asistentes, evaluados, aprobados
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        cap_seed,
    )

    alertas_seed = [
        ("2026-05-04 09:15:00", "CID-02", "MC-2026-02", "Crítica", "Ventilación insuficiente en sala de ensayos de alto flujo", "Vicerrectoría / RR.HH. (S5)", "Escalada a S5"),
        ("2026-08-22 11:40:00", "CID-02", "MC-2026-06", "Crítica", "Desnivel/falta de baranda con exposición directa de usuarios", "Vicerrectoría / RR.HH. (S5)", "Escalada a S5"),
        ("2026-10-08 16:05:00", "CJS-03", "MC-2026-11", "Crítica", "Puerta cortafuego con cierre deficiente en sector operativo", "Vicerrectoría / RR.HH. (S5)", "Escalada a S5"),
    ]
    cur.executemany(
        """
        INSERT INTO alertas_algedonicas (
            fecha_hora, id_unidad, origen_id, nivel_riesgo, descripcion, destino_s5, estado_alerta
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        alertas_seed,
    )

    conn.commit()
    accion_log = "REINICIO_DEMO" if forzar_reinicio else "CARGA_INICIAL"
    detalle_log = (
        "Base restaurada a los datos de demostración anonimizados y 3 alertas críticas."
        if forzar_reinicio
        else "Base inicializada con datos de demostración anonimizados y 3 alertas críticas."
    )
    registrar_auditoria(conn, "sistema_demo", "Sistema", "S3*", accion_log, detalle_log)


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS unidades_s1 (
            id_unidad TEXT PRIMARY KEY,
            nombre_unidad TEXT NOT NULL,
            campus TEXT NOT NULL,
            dotacion_ref INTEGER NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS actividades_preventivas (
            id_act INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            id_unidad TEXT NOT NULL,
            periodo TEXT NOT NULL,
            actividad TEXT NOT NULL,
            fecha_programada TEXT NOT NULL,
            fecha_ejecucion TEXT,
            estado TEXT NOT NULL CHECK (estado IN ('Pendiente', 'Ejecutada', 'Reprogramada')),
            responsable TEXT NOT NULL,
            FOREIGN KEY (id_unidad) REFERENCES unidades_s1(id_unidad)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS medidas_correctivas (
            id_medida INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            id_unidad TEXT NOT NULL,
            periodo TEXT NOT NULL,
            hallazgo TEXT NOT NULL,
            criticidad TEXT NOT NULL CHECK (criticidad IN ('Baja', 'Media', 'Alta', 'Crítica')),
            responsable_area TEXT NOT NULL,
            fecha_limite TEXT NOT NULL,
            estado TEXT NOT NULL CHECK (estado IN ('Registrada', 'En gestión', 'Cerrada')),
            evidencia_cierre TEXT,
            fecha_cierre TEXT,
            alerta_algedonica INTEGER NOT NULL DEFAULT 0,
            estado_verificacion TEXT NOT NULL DEFAULT 'Pendiente verificación',
            obs_verificacion TEXT,
            fecha_verificacion TEXT,
            FOREIGN KEY (id_unidad) REFERENCES unidades_s1(id_unidad)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS capacitaciones (
            id_cap INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            id_unidad TEXT NOT NULL,
            periodo TEXT NOT NULL,
            tema TEXT NOT NULL,
            programadas INTEGER NOT NULL,
            ejecutadas INTEGER NOT NULL,
            convocados INTEGER NOT NULL,
            asistentes INTEGER NOT NULL,
            evaluados INTEGER NOT NULL,
            aprobados INTEGER NOT NULL,
            FOREIGN KEY (id_unidad) REFERENCES unidades_s1(id_unidad)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alertas_algedonicas (
            id_alerta INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_hora TEXT NOT NULL,
            id_unidad TEXT NOT NULL,
            origen_id TEXT NOT NULL,
            nivel_riesgo TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            destino_s5 TEXT NOT NULL,
            estado_alerta TEXT NOT NULL DEFAULT 'Escalada a S5',
            FOREIGN KEY (id_unidad) REFERENCES unidades_s1(id_unidad)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS log_auditoria (
            id_log INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_hora TEXT NOT NULL,
            usuario TEXT NOT NULL,
            rol TEXT NOT NULL,
            subsistema TEXT NOT NULL,
            accion TEXT NOT NULL,
            detalle TEXT NOT NULL
        )
        """
    )

    cols_med = [row[1] for row in cur.execute("PRAGMA table_info(medidas_correctivas)").fetchall()]
    if "estado_verificacion" not in cols_med:
        cur.execute("ALTER TABLE medidas_correctivas ADD COLUMN estado_verificacion TEXT NOT NULL DEFAULT 'Pendiente verificación'")
    if "obs_verificacion" not in cols_med:
        cur.execute("ALTER TABLE medidas_correctivas ADD COLUMN obs_verificacion TEXT")
    if "fecha_verificacion" not in cols_med:
        cur.execute("ALTER TABLE medidas_correctivas ADD COLUMN fecha_verificacion TEXT")
    conn.commit()

    poblar_datos_demo(conn, forzar_reinicio=False)
    conn.close()


init_db()

USUARIOS_PRUEBA = {
    "rrhh@uls.cl": {
        "clave": "rrhh123",
        "nombre": "Encargada de Recursos Humanos",
        "rol": "Encargada RR.HH. (Solo lectura y descarga)",
    },
    "prevencion@uls.cl": {
        "clave": "admin123",
        "nombre": "Encargada Prevención de Riesgos",
        "rol": "Encargada Prevención (Edición y control)",
    },
    "jefatura@uls.cl": {
        "clave": "jefatura123",
        "nombre": "Jefatura de Unidad Operativa",
        "rol": "Jefatura Unidad (Edición operativa)",
    },
}

if "sesion" not in st.session_state:
    st.session_state.sesion = None
if "flash_msg" not in st.session_state:
    st.session_state.flash_msg = None


def set_flash(tipo, texto):
    st.session_state.flash_msg = (tipo, texto)


def mostrar_flash():
    if st.session_state.flash_msg:
        tipo, texto = st.session_state.flash_msg
        if tipo == "success":
            st.success(texto)
        elif tipo == "warning":
            st.warning(texto)
        elif tipo == "error":
            st.error(texto)
        else:
            st.info(texto)
        st.session_state.flash_msg = None


def iniciar_sesion_usuario(correo_str):
    user = USUARIOS_PRUEBA[correo_str]
    st.session_state.sesion = {"correo": correo_str, **user}
    conn = get_conn()
    registrar_auditoria(conn, correo_str, user["rol"], "S3*", "LOGIN_EXITOSO", "Inicio de sesión")
    conn.close()
    st.rerun()


def cerrar_sesion_usuario():
    ses = st.session_state.get("sesion")
    if ses:
        conn = get_conn()
        registrar_auditoria(conn, ses["correo"], ses["rol"], "S3*", "LOGOUT", "Cierre de sesión")
        conn.close()
    st.session_state.sesion = None
    st.rerun()


if st.session_state.sesion is None:
    with st.sidebar:
        mostrar_logo_uls(ancho=78, centrado=False)
        st.markdown("### Universidad de La Serena")
        st.caption("SIGP · Departamento de Prevención de Riesgos")
        st.divider()
        st.info("Seleccione un perfil en el panel central o ingrese sus credenciales institucionales de prueba.")

    _, col_centro, _ = st.columns([0.8, 1.6, 0.8])
    with col_centro:
        st.markdown(
            """
            <div class="login-banner">
                <div class="uni-tag">Universidad de La Serena · Chile</div>
                <h2>SIGP · Gestión Preventiva</h2>
                <p>Actividades preventivas, medidas correctivas, capacitaciones, alertas críticas y trazabilidad</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            mostrar_logo_uls(ancho=84, centrado=True)

            st.markdown("##### Acceso rápido por perfil encargado")
            b1, b2, b3 = st.columns(3)
            if b1.button("👩‍💼 Encargada RR.HH.", use_container_width=True, help="Vista ejecutiva y descarga de reportes"):
                iniciar_sesion_usuario("rrhh@uls.cl")
            if b2.button("🦺 Prevención ULS", use_container_width=True, help="Control integral, edición, verificación y auditoría"):
                iniciar_sesion_usuario("prevencion@uls.cl")
            if b3.button("🏛️ Jefatura Unidad", use_container_width=True, help="Registro operativo de actividades, hallazgos y cursos"):
                iniciar_sesion_usuario("jefatura@uls.cl")

            st.divider()
            st.markdown("##### O ingresar con credenciales")
            with st.form("form_login_principal"):
                correo = st.text_input("Correo institucional", value="rrhh@uls.cl")
                clave = st.text_input("Contraseña", type="password", value="rrhh123")
                entrar = st.form_submit_button("Ingresar al sistema", type="primary", use_container_width=True)

            if entrar:
                correo_limpio = correo.strip().lower()
                user = USUARIOS_PRUEBA.get(correo_limpio)
                if user and user["clave"] == clave:
                    iniciar_sesion_usuario(correo_limpio)
                else:
                    conn = get_conn()
                    registrar_auditoria(
                        conn,
                        correo_limpio or "desconocido",
                        "Sin rol",
                        "S3*",
                        "LOGIN_FALLIDO",
                        "Intento de inicio de sesión con credenciales inválidas",
                    )
                    conn.close()
                    st.error("Credenciales inválidas. Verifique el correo y contraseña de prueba.")

            st.caption("Entorno académico · Registros 100% sintéticos y anonimizados.")
    st.stop()

s = st.session_state.sesion
rol_actual = s["rol"]
usuario_actual = s["correo"]
puede_editar = "RR.HH." not in rol_actual
puede_reiniciar_demo = "Encargada Prevención" in rol_actual

with st.sidebar:
    mostrar_logo_uls(ancho=76, centrado=False)
    st.markdown("### Universidad de La Serena")
    st.caption("SIGP · Prevención de Riesgos")
    st.divider()

    opciones_menu = [
        "Panel RR.HH.",
        "Tablero y Alertas",
        "Actividades Preventivas",
        "Medidas Correctivas",
        "Capacitaciones",
        "Auditoría y Trazabilidad",
    ]
    indice_defecto = 0 if "RR.HH." in rol_actual else 1
    menu = st.radio("Navegación", opciones_menu, index=indice_defecto)

    st.divider()
    st.caption(f"Conectado como:\n**{s['nombre']}**")
    if st.button("Cerrar sesión", key="btn_cerrar_sesion_sidebar", use_container_width=True):
        cerrar_sesion_usuario()

col_top_izq, col_top_der = st.columns([4.2, 0.8])
with col_top_izq:
    clase_pill = "role-pill-ro" if not puede_editar else "role-pill-rw"
    texto_permiso = "Solo lectura y descarga" if not puede_editar else "Edición habilitada"
    st.markdown(
        f"""
        <div class="topbar-uls">
            <div class="topbar-left">
                <div>
                    <div class="topbar-title">🛡️ SIGP · Universidad de La Serena</div>
                    <div class="topbar-sub">Sistema de Información para la Gestión Preventiva</div>
                </div>
            </div>
            <div class="topbar-right">
                <span class="{clase_pill}">{texto_permiso}</span>
                <span class="user-pill">👤 {s['nombre']} ({usuario_actual})</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_top_der:
    if st.button("Salir", key="btn_salir_esquina", use_container_width=True):
        cerrar_sesion_usuario()

mostrar_flash()

conn = get_conn()
unidades_df = pd.read_sql("SELECT * FROM unidades_s1", conn)
act_df = pd.read_sql("SELECT * FROM actividades_preventivas ORDER BY id_act DESC", conn)
medidas_df = pd.read_sql("SELECT * FROM medidas_correctivas ORDER BY id_medida DESC", conn)
cap_df = pd.read_sql("SELECT * FROM capacitaciones ORDER BY id_cap DESC", conn)
alertas_df = pd.read_sql("SELECT * FROM alertas_algedonicas ORDER BY id_alerta DESC", conn)
audit_df = pd.read_sql("SELECT * FROM log_auditoria ORDER BY id_log DESC", conn)

hoy_str = date.today().strftime("%Y-%m-%d")

# ==============================================================================
# MÓDULO 1: PANEL RR.HH.
# ==============================================================================
if menu == "Panel RR.HH.":
    st.markdown(
        """
        <div class="module-hero">
            <div class="module-hero-tag">Vista Ejecutiva · Recursos Humanos</div>
            <h2>Panel RR.HH.</h2>
            <p>Monitoreo claro de cobertura de capacitación, aprobación efectiva, medidas abiertas y alertas críticas por campus</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_f1, c_f2 = st.columns(2)
    with c_f1:
        periodo_rrhh = st.selectbox("Período académico", ["Todos los períodos", "2026-S1", "2026-S2"], key="p_rrhh")
    with c_f2:
        campus_lista = ["Todos los campus"] + unidades_df["campus"].tolist()
        campus_rrhh = st.selectbox("Campus o dependencia", campus_lista, key="c_rrhh")

    m_r = medidas_df.merge(unidades_df[["id_unidad", "campus", "nombre_unidad", "dotacion_ref"]], on="id_unidad", how="left")
    c_r = cap_df.merge(unidades_df[["id_unidad", "campus", "nombre_unidad", "dotacion_ref"]], on="id_unidad", how="left")
    a_r = alertas_df.merge(unidades_df[["id_unidad", "campus", "nombre_unidad"]], on="id_unidad", how="left")

    if periodo_rrhh != "Todos los períodos":
        m_r = m_r[m_r["periodo"] == periodo_rrhh]
        c_r = c_r[c_r["periodo"] == periodo_rrhh]

    if campus_rrhh != "Todos los campus":
        m_r = m_r[m_r["campus"] == campus_rrhh]
        c_r = c_r[c_r["campus"] == campus_rrhh]
        a_r = a_r[a_r["campus"] == campus_rrhh]

    conv_total = int(c_r["convocados"].sum()) if not c_r.empty else 0
    asis_total = int(c_r["asistentes"].sum()) if not c_r.empty else 0
    eval_total = int(c_r["evaluados"].sum()) if not c_r.empty else 0
    aprob_total = int(c_r["aprobados"].sum()) if not c_r.empty else 0

    cobertura_pct = (asis_total / conv_total * 100) if conv_total > 0 else 0.0
    aprobacion_pct = (aprob_total / eval_total * 100) if eval_total > 0 else 0.0
    medidas_abiertas = len(m_r[m_r["estado"] != "Cerrada"])
    criticas_pendientes = len(m_r[(m_r["criticidad"] == "Crítica") & (m_r["estado"] != "Cerrada")])
    vencidas_rrhh = len(m_r[(m_r["estado"] != "Cerrada") & (m_r["fecha_limite"] < hoy_str)])

    r1, r2, r3, r4 = st.columns(4)
    render_kpi(r1, "Cobertura Capacitación", f"{cobertura_pct:.1f}%", f"{asis_total} de {conv_total} convocados", color_por_porcentaje(cobertura_pct))
    render_kpi(r2, "Aprobación Efectiva", f"{aprobacion_pct:.1f}%", f"{aprob_total} de {eval_total} evaluados", color_por_porcentaje(aprobacion_pct))
    render_kpi(r3, "Medidas Abiertas", str(medidas_abiertas), f"{vencidas_rrhh} con plazo vencido", "amber" if medidas_abiertas > 0 else "green")
    render_kpi(r4, "Alertas Críticas", str(criticas_pendientes), "Escaladas a dirección", "red" if criticas_pendientes > 0 else "green")

    if criticas_pendientes > 0:
        st.markdown(
            f"""
            <div class="banner-critico">
                🚨 <strong>Atención RR.HH.:</strong> Existen <strong>{criticas_pendientes}</strong> medida(s) de criticidad <strong>Crítica</strong> sin cerrar en el filtro seleccionado.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="banner-ok">
                ✅ <strong>Sin alertas críticas pendientes</strong> en la selección actual.
            </div>
            """,
            unsafe_allow_html=True,
        )

    if vencidas_rrhh > 0:
        st.markdown(
            f"""
            <div class="banner-vencido">
                ⏰ <strong>Plazos vencidos:</strong> Hay <strong>{vencidas_rrhh}</strong> medida(s) abierta(s) cuya fecha límite ya venció (corte: {hoy_str}).
            </div>
            """,
            unsafe_allow_html=True,
        )

    unidades_visibles = [
        u for _, u in unidades_df.iterrows()
        if campus_rrhh == "Todos los campus" or u["campus"] == campus_rrhh
    ]

    st.subheader("Consolidado por Campus y Unidad")
    resumen_filas = []
    for u in unidades_visibles:
        u_id = u["id_unidad"]
        c_u = c_r[c_r["id_unidad"] == u_id]
        m_u = m_r[m_r["id_unidad"] == u_id]

        conv_u = int(c_u["convocados"].sum())
        asis_u = int(c_u["asistentes"].sum())
        eval_u = int(c_u["evaluados"].sum())
        aprob_u = int(c_u["aprobados"].sum())

        cob_u = (asis_u / conv_u * 100) if conv_u > 0 else 0.0
        apr_u = (aprob_u / eval_u * 100) if eval_u > 0 else 0.0
        abiertas_u = int(len(m_u[m_u["estado"] != "Cerrada"]))

        resumen_filas.append(
            {
                "Unidad": f"{u_id} · {u['campus']}",
                "Dotación Ref.": int(u["dotacion_ref"]),
                "Asistencia / Convoc.": f"{asis_u}/{conv_u} ({cob_u:.0f}%)",
                "Aprobación Eval.": f"{aprob_u}/{eval_u} ({apr_u:.0f}%)",
                "Estado Formación": etiqueta_semaforo(cob_u),
                "Medidas Abiertas": abiertas_u,
            }
        )

    resumen_df = pd.DataFrame(resumen_filas)
    st.dataframe(resumen_df, use_container_width=True, hide_index=True)

    if not puede_editar:
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            boton_descarga_csv(resumen_df, "⬇️ Descargar resumen RR.HH. (CSV)", "resumen_rrhh_uls.csv", "dl_res_rrhh")
        with col_d2:
            alertas_rrhh_df = (
                a_r[["fecha_hora", "id_unidad", "campus", "origen_id", "nivel_riesgo", "descripcion", "estado_alerta"]]
                if not a_r.empty
                else pd.DataFrame()
            )
            boton_descarga_csv(alertas_rrhh_df, "⬇️ Descargar alertas críticas (CSV)", "alertas_criticas_rrhh.csv", "dl_al_rrhh")

    st.subheader("Alertas Escaladas a Dirección (Canal Algedónico)")
    if not a_r.empty:
        a_r_show = a_r[["fecha_hora", "id_unidad", "campus", "origen_id", "nivel_riesgo", "descripcion", "estado_alerta"]].copy()
        a_r_show.columns = ["Fecha y Hora", "Unidad", "Campus", "Medida Origen", "Nivel", "Descripción", "Estado"]
        st.dataframe(a_r_show, use_container_width=True, hide_index=True)
    else:
        st.info("No hay alertas registradas para este filtro.")

# ==============================================================================
# MÓDULO 2: TABLERO Y ALERTAS
# ==============================================================================
elif menu == "Tablero y Alertas":
    st.markdown(
        """
        <div class="module-hero">
            <div class="module-hero-tag">Control y Monitoreo · S3 / S5</div>
            <h2>Tablero y Alertas</h2>
            <p>Indicadores operativos calculados en tiempo real con filtros por unidad operativa y período</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        opciones_u = ["Todas las unidades"] + list(unidades_df["id_unidad"] + " - " + unidades_df["nombre_unidad"])
        sel_u = st.selectbox("Unidad operativa", opciones_u)
    with col_f2:
        periodos = ["Todos los períodos"] + sorted(
            list(set(medidas_df["periodo"].tolist() + cap_df["periodo"].tolist() + act_df["periodo"].tolist()))
        )
        sel_p = st.selectbox("Período", periodos)

    m_filt = medidas_df.copy()
    c_filt = cap_df.copy()
    a_filt = alertas_df.copy()
    act_filt = act_df.copy()

    if sel_u != "Todas las unidades":
        uid = sel_u.split(" - ")[0]
        m_filt = m_filt[m_filt["id_unidad"] == uid]
        c_filt = c_filt[c_filt["id_unidad"] == uid]
        a_filt = a_filt[a_filt["id_unidad"] == uid]
        act_filt = act_filt[act_filt["id_unidad"] == uid]

    if sel_p != "Todos los períodos":
        m_filt = m_filt[m_filt["periodo"] == sel_p]
        c_filt = c_filt[c_filt["periodo"] == sel_p]
        act_filt = act_filt[act_filt["periodo"] == sel_p]

    total_act = len(act_filt)
    ejec_act = len(act_filt[act_filt["estado"] == "Ejecutada"])
    kpi_cumpl = (ejec_act / total_act * 100) if total_act > 0 else 0.0

    conv = int(c_filt["convocados"].sum())
    asis = int(c_filt["asistentes"].sum())
    kpi_cob = (asis / conv * 100) if conv > 0 else 0.0

    total_med = len(m_filt)
    cerradas_med = len(m_filt[m_filt["estado"] == "Cerrada"])
    kpi_cierre = (cerradas_med / total_med * 100) if total_med > 0 else 0.0

    eval_sum = int(c_filt["evaluados"].sum())
    aprob_sum = int(c_filt["aprobados"].sum())
    kpi_aprob = (aprob_sum / eval_sum * 100) if eval_sum > 0 else 0.0

    vencidas_filt = len(m_filt[(m_filt["estado"] != "Cerrada") & (m_filt["fecha_limite"] < hoy_str)])

    st.caption("Umbrales referenciales: 🟢 Óptimo >= 90%  |  🟡 Atención 75%–89%  |  🔴 Crítico < 75%")

    k1, k2, k3, k4 = st.columns(4)
    render_kpi(k1, "Cumplimiento Preventivo", f"{kpi_cumpl:.1f}%", f"{ejec_act} de {total_act} actividades", color_por_porcentaje(kpi_cumpl))
    render_kpi(k2, "Cobertura Capacitación", f"{kpi_cob:.1f}%", f"{asis} de {conv} asistentes", color_por_porcentaje(kpi_cob))
    render_kpi(k3, "Cierre Medidas", f"{kpi_cierre:.1f}%", f"{cerradas_med} de {total_med} cerradas", color_por_porcentaje(kpi_cierre))
    render_kpi(k4, "Aprobación Capacitación", f"{kpi_aprob:.1f}%", f"{aprob_sum} de {eval_sum} aprobados", color_por_porcentaje(kpi_aprob))

    if vencidas_filt > 0:
        st.markdown(
            f"""
            <div class="banner-vencido">
                ⏰ <strong>Alerta de plazo vencido:</strong> Existen <strong>{vencidas_filt}</strong> medida(s) abierta(s) con fecha límite vencida (corte: {hoy_str}).
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("🚨 Canal Algedónico (Escalamiento Crítico)")
    criticas_abiertas = m_filt[(m_filt["criticidad"] == "Crítica") & (m_filt["estado"] != "Cerrada")]
    if not criticas_abiertas.empty:
        st.markdown(
            f"""
            <div class="banner-critico">
                🚨 <strong>ALERTA ALGEDÓNICA ACTIVA:</strong> {len(criticas_abiertas)} medida(s) de criticidad <strong>CRÍTICA</strong> sin cerrar. Escalamiento directo a S5.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="banner-ok">
                ✅ <strong>Sin alertas críticas abiertas</strong> en la selección actual.
            </div>
            """,
            unsafe_allow_html=True,
        )

    if not a_filt.empty:
        a_show = a_filt[["fecha_hora", "id_unidad", "origen_id", "nivel_riesgo", "descripcion", "destino_s5", "estado_alerta"]].copy()
        a_show.columns = ["Fecha y Hora", "Unidad", "Origen", "Nivel", "Descripción", "Destino", "Estado"]
        st.dataframe(a_show, use_container_width=True, hide_index=True)
    else:
        st.info("No hay alertas algedónicas en este filtro.")

    if not puede_editar:
        boton_descarga_csv(a_filt, "⬇️ Descargar reporte de alertas (CSV)", "reporte_alertas.csv", "dl_tab_alertas")

    tab_m, tab_c, tab_a = st.tabs(["📋 Medidas correctivas", "🎓 Capacitaciones", "🗓️ Actividades preventivas"])
    with tab_m:
        m_show = m_filt[["codigo", "id_unidad", "periodo", "hallazgo", "criticidad", "responsable_area", "fecha_limite", "estado", "estado_verificacion"]].copy()
        m_show["criticidad"] = m_show["criticidad"].apply(formatear_criticidad_badge)
        m_show["estado"] = m_show["estado"].apply(formatear_estado_badge)
        m_show["estado_verificacion"] = m_show["estado_verificacion"].apply(formatear_estado_badge)
        m_show.columns = ["Código", "Unidad", "Período", "Hallazgo", "Criticidad", "Responsable", "Fecha Límite", "Estado", "Verificación"]
        st.dataframe(m_show, use_container_width=True, hide_index=True)
        if not puede_editar:
            boton_descarga_csv(m_filt, "⬇️ Descargar medidas filtradas (CSV)", "medidas_filtradas.csv", "dl_tab_med")
    with tab_c:
        c_show = c_filt[["codigo", "id_unidad", "periodo", "tema", "programadas", "ejecutadas", "convocados", "asistentes", "evaluados", "aprobados"]].copy()
        c_show.columns = ["Código", "Unidad", "Período", "Tema", "Program.", "Ejecut.", "Convoc.", "Asist.", "Eval.", "Aprob."]
        st.dataframe(c_show, use_container_width=True, hide_index=True)
        if not puede_editar:
            boton_descarga_csv(c_filt, "⬇️ Descargar capacitaciones filtradas (CSV)", "capacitaciones_filtradas.csv", "dl_tab_cap")
    with tab_a:
        act_show = act_filt[["codigo", "id_unidad", "periodo", "actividad", "fecha_programada", "fecha_ejecucion", "estado", "responsable"]].copy()
        act_show["estado"] = act_show["estado"].apply(formatear_estado_badge)
        act_show.columns = ["Código", "Unidad", "Período", "Actividad", "Programada", "Ejecución", "Estado", "Responsable"]
        st.dataframe(act_show, use_container_width=True, hide_index=True)
        if not puede_editar:
            boton_descarga_csv(act_filt, "⬇️ Descargar actividades preventivas (CSV)", "actividades_preventivas.csv", "dl_tab_act")

# ==============================================================================
# MÓDULO 3: ACTIVIDADES PREVENTIVAS (RF01 / HU01 / DFD 1.0)
# ==============================================================================
elif menu == "Actividades Preventivas":
    st.markdown(
        """
        <div class="module-hero">
            <div class="module-hero-tag">Planificación y Seguimiento · RF01 / DFD 1.0</div>
            <h2>Actividades Preventivas</h2>
            <p>Programación, actualización de estado y control de cumplimiento preventivo por unidad operativa</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if puede_editar:
        with st.expander("➕ Programar nueva actividad preventiva", expanded=True):
            with st.form("form_nueva_act"):
                c1, c2, c3 = st.columns(3)
                cod_act = c1.text_input("Código*", placeholder="ACT-2026-09")
                uid_act = c2.selectbox("Unidad operativa*", unidades_df["id_unidad"].tolist(), key="uid_act")
                per_act = c3.selectbox("Período*", ["2026-S1", "2026-S2"], key="per_act")

                desc_act = st.text_input("Descripción de la actividad preventiva*")
                c4, c5 = st.columns(2)
                f_prog = c4.date_input("Fecha programada*", value=date.today())
                resp_act = c5.text_input("Responsable*", value="Prevención ULS")

                guardar_act = st.form_submit_button("Guardar actividad", type="primary")

                if guardar_act:
                    cod_clean = cod_act.strip().upper()
                    if not cod_clean or len(desc_act.strip()) < 6 or not resp_act.strip():
                        st.error("Complete código, descripción (mín. 6 caracteres) y responsable.")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "ERROR_VALIDACION", "Intento de registro de actividad preventiva incompleto")
                    elif cod_clean in act_df["codigo"].str.upper().tolist():
                        st.error("Ya existe una actividad con ese código.")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "CODIGO_DUPLICADO", f"Intento duplicado de actividad {cod_clean}")
                    else:
                        conn.execute(
                            """
                            INSERT INTO actividades_preventivas (
                                codigo, id_unidad, periodo, actividad, fecha_programada, estado, responsable
                            ) VALUES (?, ?, ?, ?, ?, 'Pendiente', ?)
                            """,
                            (
                                cod_clean,
                                uid_act,
                                per_act,
                                desc_act.strip(),
                                f_prog.strftime("%Y-%m-%d"),
                                resp_act.strip(),
                            ),
                        )
                        conn.commit()
                        registrar_auditoria(
                            conn,
                            usuario_actual,
                            rol_actual,
                            "S3*",
                            "CREAR_ACTIVIDAD_PREVENTIVA",
                            f"Actividad {cod_clean} programada en {uid_act}",
                        )
                        set_flash("success", f"Actividad {cod_clean} registrada.")
                        st.rerun()

    act_tabla = act_df[["codigo", "id_unidad", "periodo", "actividad", "fecha_programada", "fecha_ejecucion", "estado", "responsable"]].copy()
    act_tabla["estado"] = act_tabla["estado"].apply(formatear_estado_badge)
    act_tabla.columns = ["Código", "Unidad", "Período", "Actividad", "Programada", "Ejecución", "Estado", "Responsable"]
    st.dataframe(act_tabla, use_container_width=True, hide_index=True)

    if not puede_editar:
        boton_descarga_csv(act_df, "⬇️ Descargar actividades preventivas (CSV)", "actividades_preventivas.csv", "dl_act_solo_lectura")
    elif not act_df.empty:
        st.divider()
        st.subheader("Actualizar estado de actividad preventiva")
        with st.form("form_estado_act"):
            col_a1, col_a2 = st.columns(2)
            cod_act_sel = col_a1.selectbox("Actividad", act_df["codigo"].tolist())
            nuevo_est_act = col_a2.selectbox("Nuevo estado", ["Pendiente", "Ejecutada", "Reprogramada"])
            btn_act = st.form_submit_button("Actualizar actividad", type="primary")

        if btn_act:
            fecha_ej = date.today().strftime("%Y-%m-%d") if nuevo_est_act == "Ejecutada" else None
            conn.execute(
                """
                UPDATE actividades_preventivas
                SET estado = ?, fecha_ejecucion = ?
                WHERE codigo = ?
                """,
                (nuevo_est_act, fecha_ej, cod_act_sel),
            )
            conn.commit()
            registrar_auditoria(
                conn,
                usuario_actual,
                rol_actual,
                "S3*",
                "ACTUALIZAR_ACTIVIDAD",
                f"{cod_act_sel} -> {nuevo_est_act}",
            )
            set_flash("success", f"Actividad {cod_act_sel} actualizada a '{nuevo_est_act}'.")
            st.rerun()

# ==============================================================================
# MÓDULO 4: MEDIDAS CORRECTIVAS + VERIFICACIÓN EN TERRENO (RF02, RF04, RF05)
# ==============================================================================
elif menu == "Medidas Correctivas":
    st.markdown(
        """
        <div class="module-hero">
            <div class="module-hero-tag">Gestión Operativa y Verificación · RF02 / RF04 / RF05</div>
            <h2>Medidas Correctivas</h2>
            <p>Registro, escalamiento de alertas críticas, cierre con evidencia y verificación en terreno de medidas cerradas</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if puede_editar:
        with st.expander("➕ Registrar nueva medida correctiva", expanded=True):
            with st.form("form_nueva_medida", clear_on_submit=False):
                c1, c2, c3 = st.columns(3)
                codigo = c1.text_input("Código*", placeholder="MC-2026-16")
                id_unidad = c2.selectbox("Unidad operativa*", unidades_df["id_unidad"].tolist())
                periodo = c3.selectbox("Período*", ["2026-S1", "2026-S2"])

                hallazgo = st.text_input("Descripción del hallazgo / condición detectada*")
                c4, c5, c6 = st.columns(3)
                criticidad = c4.selectbox("Criticidad*", ["Baja", "Media", "Alta", "Crítica"])
                responsable = c5.text_input("Área responsable*", value="Mantención")
                fecha_limite = c6.date_input("Fecha límite de cierre*", value=date.today())

                enviar = st.form_submit_button("Registrar medida", type="primary")

                if enviar:
                    cod_clean = codigo.strip().upper()
                    errores = []
                    if not cod_clean:
                        errores.append("El código es obligatorio.")
                    elif cod_clean in medidas_df["codigo"].str.upper().tolist():
                        errores.append(f"Ya existe una medida con el código {cod_clean}.")
                    if len(hallazgo.strip()) < 8:
                        errores.append("El hallazgo debe tener al menos 8 caracteres.")
                    if not responsable.strip():
                        errores.append("El responsable es obligatorio.")

                    if errores:
                        for err in errores:
                            st.error(f"Validación fallida: {err}")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "ERROR_VALIDACION", "; ".join(errores))
                    else:
                        alerta_flag = 1 if criticidad == "Crítica" else 0
                        conn.execute(
                            """
                            INSERT INTO medidas_correctivas (
                                codigo, id_unidad, periodo, hallazgo, criticidad,
                                responsable_area, fecha_limite, estado, alerta_algedonica
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Registrada', ?)
                            """,
                            (
                                cod_clean,
                                id_unidad,
                                periodo,
                                hallazgo.strip(),
                                criticidad,
                                responsable.strip(),
                                fecha_limite.strftime("%Y-%m-%d"),
                                alerta_flag,
                            ),
                        )
                        if alerta_flag == 1:
                            conn.execute(
                                """
                                INSERT INTO alertas_algedonicas (
                                    fecha_hora, id_unidad, origen_id, nivel_riesgo, descripcion, destino_s5, estado_alerta
                                ) VALUES (?, ?, ?, 'Crítica', ?, 'Vicerrectoría / RR.HH. (S5)', 'Escalada a S5')
                                """,
                                (
                                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                    id_unidad,
                                    cod_clean,
                                    hallazgo.strip(),
                                ),
                            )
                        conn.commit()
                        registrar_auditoria(
                            conn,
                            usuario_actual,
                            rol_actual,
                            "S3*",
                            "CREAR_MEDIDA",
                            f"Medida {cod_clean} registrada en {id_unidad} (criticidad: {criticidad})",
                        )
                        if alerta_flag == 1:
                            set_flash("warning", f"Medida {cod_clean} registrada. Criticidad CRÍTICA: alerta escalada hacia S5.")
                        else:
                            set_flash("success", f"Medida {cod_clean} registrada correctamente.")
                        st.rerun()

    st.subheader("Listado de medidas correctivas")

    col_busq, col_est_f = st.columns([2, 1])
    with col_busq:
        filtro_texto = st.text_input("Buscar por código, unidad o hallazgo", placeholder="Ej. CID-02, ventilación, MC-2026...")
    with col_est_f:
        filtro_est = st.selectbox("Filtrar por estado", ["Todos", "Registrada", "En gestión", "Cerrada"])

    med_vista = medidas_df.copy()
    if filtro_texto.strip():
        q = filtro_texto.strip().lower()
        med_vista = med_vista[
            med_vista["codigo"].str.lower().str.contains(q)
            | med_vista["id_unidad"].str.lower().str.contains(q)
            | med_vista["hallazgo"].str.lower().str.contains(q)
        ]
    if filtro_est != "Todos":
        med_vista = med_vista[med_vista["estado"] == filtro_est]

    med_tabla = med_vista[["codigo", "id_unidad", "periodo", "hallazgo", "criticidad", "responsable_area", "fecha_limite", "estado", "estado_verificacion", "evidencia_cierre"]].copy()
    med_tabla["criticidad"] = med_tabla["criticidad"].apply(formatear_criticidad_badge)
    med_tabla["estado"] = med_tabla["estado"].apply(formatear_estado_badge)
    med_tabla["estado_verificacion"] = med_tabla["estado_verificacion"].apply(formatear_estado_badge)
    med_tabla.columns = ["Código", "Unidad", "Período", "Hallazgo", "Criticidad", "Responsable", "Fecha Límite", "Estado", "Verificación", "Evidencia"]
    st.dataframe(med_tabla, use_container_width=True, hide_index=True)

    if not puede_editar:
        boton_descarga_csv(med_vista, "⬇️ Descargar tabla de medidas correctivas (CSV)", "medidas_correctivas.csv", "dl_med_solo_lectura")
    elif not medidas_df.empty:
        st.divider()
        col_op1, col_op2 = st.columns(2)

        with col_op1:
            st.subheader("Actualizar estado y cierre")
            with st.form("form_estado_medida"):
                cod_sel = st.selectbox("Medida a actualizar", medidas_df["codigo"].tolist())
                nuevo_estado = st.selectbox("Nuevo estado", ["Registrada", "En gestión", "Cerrada"])
                evidencia = st.text_input("Evidencia de cierre (obligatoria al cerrar, mín. 5 caracteres)")
                btn_estado = st.form_submit_button("Guardar cambio de estado", type="primary")

            if btn_estado:
                if nuevo_estado == "Cerrada" and len(evidencia.strip()) < 5:
                    st.error("Para pasar a 'Cerrada' debe ingresar una evidencia válida (mínimo 5 caracteres).")
                    registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "CIERRE_BLOQUEADO", f"Intento de cerrar {cod_sel} sin evidencia válida")
                else:
                    fecha_c = date.today().strftime("%Y-%m-%d") if nuevo_estado == "Cerrada" else None
                    ev_limpia = evidencia.strip() if evidencia.strip() else None
                    estado_ver_reset = "Pendiente verificación" if nuevo_estado != "Cerrada" else None

                    if estado_ver_reset:
                        conn.execute(
                            """
                            UPDATE medidas_correctivas
                            SET estado = ?, evidencia_cierre = ?, fecha_cierre = ?, estado_verificacion = ?
                            WHERE codigo = ?
                            """,
                            (nuevo_estado, ev_limpia, fecha_c, estado_ver_reset, cod_sel),
                        )
                    else:
                        conn.execute(
                            """
                            UPDATE medidas_correctivas
                            SET estado = ?, evidencia_cierre = ?, fecha_cierre = ?
                            WHERE codigo = ?
                            """,
                            (nuevo_estado, ev_limpia, fecha_c, cod_sel),
                        )

                    if nuevo_estado != "Cerrada":
                        conn.execute(
                            "UPDATE alertas_algedonicas SET estado_alerta = 'Escalada a S5' WHERE origen_id = ?",
                            (cod_sel,),
                        )

                    conn.commit()
                    registrar_auditoria(
                        conn,
                        usuario_actual,
                        rol_actual,
                        "S3*",
                        "ACTUALIZAR_ESTADO_MEDIDA",
                        f"{cod_sel} -> {nuevo_estado}",
                    )
                    set_flash("success", f"Estado de {cod_sel} actualizado a '{nuevo_estado}'.")
                    st.rerun()

        with col_op2:
            st.subheader("Verificación en terreno (RF04)")
            cerradas_df = medidas_df[medidas_df["estado"] == "Cerrada"]
            if not cerradas_df.empty:
                with st.form("form_verificacion_terreno"):
                    cod_ver = st.selectbox("Medida cerrada a verificar", cerradas_df["codigo"].tolist())
                    res_ver = st.selectbox("Resultado de verificación", ["Conforme", "No conforme"])
                    obs_ver = st.text_input("Observación de terreno*", placeholder="Verificado en sitio...")
                    btn_ver = st.form_submit_button("Registrar verificación", type="primary")

                if btn_ver:
                    if len(obs_ver.strip()) < 4:
                        st.error("Ingrese una observación de terreno (mínimo 4 caracteres).")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "ERROR_VALIDACION", f"Observación insuficiente en verificación de {cod_ver}")
                    else:
                        fecha_v = date.today().strftime("%Y-%m-%d")
                        if res_ver == "No conforme":
                            conn.execute(
                                """
                                UPDATE medidas_correctivas
                                SET estado = 'En gestión', estado_verificacion = ?, obs_verificacion = ?, fecha_verificacion = ?
                                WHERE codigo = ?
                                """,
                                (res_ver, obs_ver.strip(), fecha_v, cod_ver),
                            )
                            conn.execute(
                                "UPDATE alertas_algedonicas SET estado_alerta = 'Escalada a S5' WHERE origen_id = ?",
                                (cod_ver,),
                            )
                            flash_tipo = "warning"
                            flash_txt = f"Verificación NO CONFORME en {cod_ver}: medida devuelta a 'En gestión'."
                        else:
                            conn.execute(
                                """
                                UPDATE medidas_correctivas
                                SET estado_verificacion = ?, obs_verificacion = ?, fecha_verificacion = ?
                                WHERE codigo = ?
                                """,
                                (res_ver, obs_ver.strip(), fecha_v, cod_ver),
                            )
                            conn.execute(
                                "UPDATE alertas_algedonicas SET estado_alerta = 'Cerrada / Verificada' WHERE origen_id = ?",
                                (cod_ver,),
                            )
                            flash_tipo = "success"
                            flash_txt = f"Verificación CONFORME registrada para {cod_ver}."

                        conn.commit()
                        registrar_auditoria(
                            conn,
                            usuario_actual,
                            rol_actual,
                            "S3*",
                            "VERIFICACION_TERRENO",
                            f"{cod_ver}: {res_ver} ({obs_ver.strip()})",
                        )
                        set_flash(flash_tipo, flash_txt)
                        st.rerun()
            else:
                st.info("Aún no hay medidas en estado 'Cerrada' para verificar en terreno.")

# ==============================================================================
# MÓDULO 5: CAPACITACIONES (RF03 / HU03)
# ==============================================================================
elif menu == "Capacitaciones":
    st.markdown(
        """
        <div class="module-hero">
            <div class="module-hero-tag">Formación y Aprendizaje · RF03 / HU03</div>
            <h2>Capacitaciones</h2>
            <p>Registro de asistencia y validación de aprendizaje mediante evaluación post-capacitación</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if puede_editar:
        with st.expander("➕ Registrar nueva capacitación", expanded=True):
            with st.form("form_cap"):
                c1, c2, c3 = st.columns(3)
                cod_cap = c1.text_input("Código capacitación*", placeholder="CAP-2026-11")
                uid_cap = c2.selectbox("Unidad*", unidades_df["id_unidad"].tolist())
                per_cap = c3.selectbox("Período*", ["2026-S1", "2026-S2"])
                tema = st.text_input("Tema de capacitación*")

                n1, n2, n3 = st.columns(3)
                programadas = n1.number_input("Actividades programadas", min_value=1, value=2)
                ejecutadas = n2.number_input("Actividades ejecutadas", min_value=0, value=2)
                convocados = n3.number_input("Funcionarios convocados", min_value=1, value=30)

                n4, n5, n6 = st.columns(3)
                asistentes = n4.number_input("Asistentes registrados", min_value=0, value=25)
                evaluados = n5.number_input("Evaluados post-capacitación", min_value=0, value=25)
                aprobados = n6.number_input("Aprobados", min_value=0, value=22)

                guardar_cap = st.form_submit_button("Guardar capacitación", type="primary")

                if guardar_cap:
                    cod_c_clean = cod_cap.strip().upper()
                    if not cod_c_clean or not tema.strip():
                        st.error("Debe completar código y tema.")
                    elif cod_c_clean in cap_df["codigo"].str.upper().tolist():
                        st.error("Ese código de capacitación ya existe.")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "CODIGO_DUPLICADO", f"Capacitación duplicada {cod_c_clean}")
                    elif ejecutadas > programadas:
                        st.error("Las actividades ejecutadas no pueden superar las programadas.")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "ERROR_VALIDACION", f"{cod_c_clean}: ejecutadas > programadas")
                    elif asistentes > convocados:
                        st.error("Los asistentes no pueden superar los convocados.")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "ERROR_VALIDACION", f"{cod_c_clean}: asistentes > convocados")
                    elif aprobados > evaluados or evaluados > asistentes:
                        st.error("Revise la coherencia entre asistentes, evaluados y aprobados.")
                        registrar_auditoria(conn, usuario_actual, rol_actual, "S3*", "ERROR_VALIDACION", f"{cod_c_clean}: incoherencia asistentes/evaluados/aprobados")
                    else:
                        conn.execute(
                            """
                            INSERT INTO capacitaciones (
                                codigo, id_unidad, periodo, tema, programadas, ejecutadas,
                                convocados, asistentes, evaluados, aprobados
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                cod_c_clean,
                                uid_cap,
                                per_cap,
                                tema.strip(),
                                programadas,
                                ejecutadas,
                                convocados,
                                asistentes,
                                evaluados,
                                aprobados,
                            ),
                        )
                        conn.commit()
                        registrar_auditoria(
                            conn,
                            usuario_actual,
                            rol_actual,
                            "S3*",
                            "REGISTRAR_CAPACITACION",
                            f"{cod_c_clean} registrada en {uid_cap} ({aprobados}/{evaluados} aprobados)",
                        )
                        set_flash("success", "Capacitación y evaluación registradas.")
                        st.rerun()

    cap_tabla = cap_df[["codigo", "id_unidad", "periodo", "tema", "programadas", "ejecutadas", "convocados", "asistentes", "evaluados", "aprobados"]].copy()
    cap_tabla.columns = ["Código", "Unidad", "Período", "Tema", "Program.", "Ejecut.", "Convoc.", "Asist.", "Eval.", "Aprob."]
    st.dataframe(cap_tabla, use_container_width=True, hide_index=True)

    if not puede_editar:
        boton_descarga_csv(cap_df, "⬇️ Descargar tabla de capacitaciones (CSV)", "capacitaciones.csv", "dl_cap_solo_lectura")

# ==============================================================================
# MÓDULO 6: AUDITORÍA Y TRAZABILIDAD (S3* / RNF07 / RNF08)
# ==============================================================================
elif menu == "Auditoría y Trazabilidad":
    st.markdown(
        """
        <div class="module-hero">
            <div class="module-hero-tag">Control Independiente y Privacidad · S3*</div>
            <h2>Auditoría y Trazabilidad</h2>
            <p>Bitácora inmutable de acciones, control de datos de demostración y resguardo de privacidad</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_info1, c_info2 = st.columns(2)
    c_info1.info("🔒 **Privacidad y Anonimización:** Se utilizan códigos institucionales y cifras consolidadas sin RUT ni datos sensibles.")
    c_info2.info("🧾 **Trazabilidad S3*:** Cada inicio de sesión, intento inválido, registro, verificación o cambio de estado queda auditado.")

    if puede_reiniciar_demo:
        if st.button("🔄 Restaurar datos de demostración originales"):
            poblar_datos_demo(conn, forzar_reinicio=True)
            set_flash("success", "Datos de demostración restaurados correctamente.")
            st.rerun()

    audit_show = audit_df[["fecha_hora", "usuario", "rol", "subsistema", "accion", "detalle"]].copy()
    audit_show.columns = ["Fecha y Hora", "Usuario", "Rol", "Subsistema", "Acción", "Detalle"]
    st.dataframe(audit_show, use_container_width=True, hide_index=True)

    if not puede_editar:
        boton_descarga_csv(audit_df, "⬇️ Descargar bitácora de auditoría (CSV)", "log_auditoria.csv", "dl_aud_solo_lectura")

conn.close()