import sqlite3
from datetime import date, datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="SIGP - Prevención de Riesgos ULS",
    page_icon="🛡️",
    layout="wide",
)

# Estilo visual limpio, claro y de alto contraste para lectura rápida
st.markdown(
    """
    <style>
        .main {
            background-color: #f8fafc;
        }
        .bloque-titulo {
            background-color: #ffffff;
            border-left: 5px solid #1e3a8a;
            padding: 16px 20px;
            border-radius: 8px;
            margin-bottom: 18px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        }
        .bloque-titulo h1, .bloque-titulo h2 {
            color: #0f172a;
            margin: 0 0 4px 0;
        }
        .bloque-titulo p {
            color: #475569;
            margin: 0;
            font-size: 0.95rem;
        }
        .alerta-critica {
            background-color: #fef2f2;
            border: 1px solid #fca5a5;
            border-left: 5px solid #dc2626;
            color: #7f1d1d;
            padding: 14px 18px;
            border-radius: 8px;
            margin: 12px 0;
            font-weight: 500;
        }
        .estado-ok {
            background-color: #f0fdf4;
            border: 1px solid #86efac;
            border-left: 5px solid #16a34a;
            color: #14532d;
            padding: 14px 18px;
            border-radius: 8px;
            margin: 12px 0;
            font-weight: 500;
        }
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 14px 16px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

DB_PATH = "sigp_uls.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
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


def etiqueta_semaforo(valor):
    if valor >= 80:
        return "🟢 Óptimo (>= 80%)"
    elif valor >= 60:
        return "🟡 Atención (60%–79%)"
    return "🔴 Crítico (< 60%)"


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

    if count_med == 0 and count_cap == 0:
        medidas_seed = [
            ("MC-2026-01", "CAB-01", "2026-S1", "Escalón de acceso con antideslizante desgastado", "Alta", "Mantención", "2026-05-15", "Cerrada", "Fotografía y acta de reposición antideslizante", "2026-05-10", 0),
            ("MC-2026-02", "CID-02", "2026-S1", "Ventilación localizada insuficiente en sala de ensayos", "Crítica", "Mantención / Jefatura", "2026-05-20", "En gestión", "Cotización aprobada; extracción en instalación", None, 1),
            ("MC-2026-03", "CJS-03", "2026-S1", "Señalética de ruta de evacuación parcialmente obstruida", "Media", "Jefatura Local", "2026-05-25", "Cerrada", "Despeje verificado en ronda preventiva", "2026-05-22", 0),
            ("MC-2026-04", "CLO-04", "2026-S1", "Contenedor de cortopunzantes cercano al límite de llenado", "Alta", "Coordinación Clínica", "2026-05-18", "Cerrada", "Retiro y reemplazo registrado", "2026-05-16", 0),
            ("MC-2026-05", "CAB-01", "2026-S1", "Luminaria de pasillo secundario intermitente", "Baja", "Mantención", "2026-06-05", "Cerrada", "Cambio de luminaria completado", "2026-06-01", 0),
            ("MC-2026-06", "CID-02", "2026-S2", "Falta de baranda de apoyo en desnivel exterior", "Crítica", "Mantención", "2026-08-30", "Registrada", None, None, 1),
            ("MC-2026-07", "CJS-03", "2026-S2", "Extintor con etiqueta de inspección próxima a vencer", "Alta", "Prevención / Mantención", "2026-09-10", "En gestión", "Revisión técnica solicitada", None, 0),
            ("MC-2026-08", "CLO-04", "2026-S2", "Piso húmedo sin señalización en zona de lavado", "Media", "Jefatura Local", "2026-09-15", "Cerrada", "Señal portátil instalada y protocolo recordado", "2026-09-12", 0),
            ("MC-2026-09", "CAB-01", "2026-S2", "Archivo sobre estante superior sin sujeción anticaída", "Alta", "Mantención", "2026-09-25", "Registrada", None, None, 0),
            ("MC-2026-10", "CID-02", "2026-S2", "Derrame menor de insumo no peligroso en taller", "Media", "Encargado Taller", "2026-10-05", "Cerrada", "Limpieza y registro de incidente leve", "2026-10-05", 0),
            ("MC-2026-11", "CJS-03", "2026-S2", "Puerta cortafuego con cierre lento", "Crítica", "Mantención", "2026-10-15", "En gestión", "Ajuste de bisagra hidráulica en curso", None, 1),
            ("MC-2026-12", "CLO-04", "2026-S2", "Silla ergonómica con respaldo dañado en recepción", "Baja", "Administración Local", "2026-10-28", "Cerrada", "Reemplazo por mobiliario operativo", "2026-10-24", 0),
            ("MC-2026-13", "CAB-01", "2026-S2", "Cableado de extensión temporal en puesto de apoyo", "Media", "Jefatura Local", "2026-11-05", "Registrada", None, None, 0),
            ("MC-2026-14", "CID-02", "2026-S2", "Falta de ficha de seguridad visible en bodega de insumos", "Alta", "Encargado Bodega", "2026-11-12", "Cerrada", "Carpeta de hojas de datos habilitada", "2026-11-10", 0),
            ("MC-2026-15", "CJS-03", "2026-S2", "Desnivel en vereda peatonal interior", "Alta", "Mantención", "2026-11-20", "Registrada", None, None, 0),
        ]
        cur.executemany(
            """
            INSERT INTO medidas_correctivas (
                codigo, id_unidad, periodo, hallazgo, criticidad, responsable_area,
                fecha_limite, estado, evidencia_cierre, fecha_cierre, alerta_algedonica
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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

        registrar_auditoria(
            conn,
            "sistema_seed",
            "Sistema",
            "S3*",
            "CARGA_INICIAL",
            "Base inicializada con 25 registros anonimizados y 3 alertas críticas de referencia.",
        )

    conn.commit()
    conn.close()


init_db()

USUARIOS_PRUEBA = {
    "rrhh@uls.cl": {
        "clave": "rrhh123",
        "nombre": "Encargada de Recursos Humanos",
        "rol": "Encargada RR.HH. (Supervisión / S5)",
    },
    "prevencion@uls.cl": {
        "clave": "admin123",
        "nombre": "Encargada Prevención de Riesgos",
        "rol": "Encargada Prevención (S3/S3*)",
    },
    "jefatura@uls.cl": {
        "clave": "jefatura123",
        "nombre": "Jefatura de Unidad Operativa",
        "rol": "Jefatura Unidad (S1)",
    },
}

if "sesion" not in st.session_state:
    st.session_state.sesion = None

with st.sidebar:
    st.markdown("### 🛡️ SIGP · ULS")
    st.caption("Gestión Preventiva · Datos anonimizados")

    if st.session_state.sesion is None:
        st.subheader("Acceso al sistema")
        with st.form("form_login"):
            correo = st.text_input("Correo institucional (prueba)", value="rrhh@uls.cl")
            clave = st.text_input("Contraseña", type="password", value="rrhh123")
            entrar = st.form_submit_button("Ingresar", type="primary", use_container_width=True)
        if entrar:
            user = USUARIOS_PRUEBA.get(correo.strip().lower())
            if user and user["clave"] == clave:
                st.session_state.sesion = {"correo": correo.strip().lower(), **user}
                conn = get_conn()
                registrar_auditoria(conn, correo.strip().lower(), user["rol"], "S3*", "LOGIN_EXITOSO", "Inicio de sesión")
                conn.close()
            else:
                st.error("Credenciales inválidas. Revise los usuarios de prueba.")
        st.info(
            "Cuentas de prueba:\n"
            "- **RR.HH.:** `rrhh@uls.cl` / `rrhh123`\n"
            "- **Prevención:** `prevencion@uls.cl` / `admin123`\n"
            "- **Jefatura S1:** `jefatura@uls.cl` / `jefatura123`"
        )
        st.stop()
    else:
        s = st.session_state.sesion
        st.success(f"**{s['nombre']}**\n\n`{s['rol']}`")
        if st.button("Cerrar sesión", use_container_width=True):
            st.session_state.sesion = None
        st.divider()

        # Por defecto, si entra RR.HH., va directo a su dashboard ejecutivo
        opciones_menu = [
            "Dashboard RR.HH. (Ejecutivo)",
            "Tablero Operativo y Alertas (E2)",
            "Medidas Correctivas - Flujo S1 (E1)",
            "Capacitaciones y Aprendizaje (E1/S3*)",
            "Auditoría S3* y Trazabilidad (D4)",
        ]
        indice_defecto = 0 if "RR.HH." in s["rol"] else 1
        menu = st.radio("Navegación", opciones_menu, index=indice_defecto)

conn = get_conn()
unidades_df = pd.read_sql("SELECT * FROM unidades_s1", conn)
medidas_df = pd.read_sql("SELECT * FROM medidas_correctivas", conn)
cap_df = pd.read_sql("SELECT * FROM capacitaciones", conn)
alertas_df = pd.read_sql("SELECT * FROM alertas_algedonicas ORDER BY id_alerta DESC", conn)
audit_df = pd.read_sql("SELECT * FROM log_auditoria ORDER BY id_log DESC", conn)

rol_actual = st.session_state.sesion["rol"]
usuario_actual = st.session_state.sesion["correo"]

# ==============================================================================
# VISTA EJECUTIVA CLARA PARA ENCARGADA DE RECURSOS HUMANOS
# ==============================================================================
if menu == "Dashboard RR.HH. (Ejecutivo)":
    st.markdown(
        """
        <div class="bloque-titulo">
            <h2>Dashboard Ejecutivo · Encargada de Recursos Humanos</h2>
            <p>Resumen claro de cobertura preventiva, formación del personal, medidas correctivas y alertas críticas</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_f1, c_f2 = st.columns(2)
    with c_f1:
        periodo_rrhh = st.selectbox("Período de análisis", ["Todos los períodos", "2026-S1", "2026-S2"], key="p_rrhh")
    with c_f2:
        campus_lista = ["Todos los campus"] + unidades_df["campus"].tolist()
        campus_rrhh = st.selectbox("Campus / Dependencia", campus_lista, key="c_rrhh")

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

    # Tarjetas principales de lectura rápida para RR.HH.
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Cobertura de Capacitación", f"{cobertura_pct:.1f}%", f"{asis_total} de {conv_total} convocados")
    r2.metric("Aprobación Efectiva", f"{aprobacion_pct:.1f}%", f"{aprob_total} de {eval_total} evaluados")
    r3.metric("Medidas Correctivas Abiertas", str(medidas_abiertas), f"De {len(m_r)} medidas registradas")
    r4.metric("Alertas Críticas Pendientes", str(criticas_pendientes), "Requieren atención directa")

    # Semáforo y aviso ejecutivo claro
    if criticas_pendientes > 0:
        st.markdown(
            f"""
            <div class="alerta-critica">
                ⚠️ <strong>Atención RR.HH.:</strong> Existen <strong>{criticas_pendientes}</strong> medida(s) de criticidad <strong>Crítica</strong> aún sin cerrar en el filtro actual. Revise el detalle de alertas y coordinación con unidades.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="estado-ok">
                ✅ <strong>Sin alertas críticas abiertas:</strong> No hay medidas de criticidad crítica pendientes en el filtro seleccionado.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Resumen claro por campus / unidad para RR.HH.
    st.subheader("Resumen por Campus y Unidad (Lectura para RR.HH.)")
    if not c_r.empty or not m_r.empty:
        resumen_filas = []
        for _, u in unidades_df.iterrows():
            if campus_rrhh != "Todos los campus" and u["campus"] != campus_rrhh:
                continue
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
        st.dataframe(pd.DataFrame(resumen_filas), use_container_width=True, hide_index=True)

    st.subheader("Alertas Escaladas a Dirección / RR.HH. (Canal Algedónico)")
    if not a_r.empty:
        st.dataframe(
            a_r[["fecha_hora", "id_unidad", "campus", "origen_id", "nivel_riesgo", "descripcion", "estado_alerta"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No hay alertas registradas para este filtro.")

# ==============================================================================
# TABLERO OPERATIVO Y ALERTAS (E2)
# ==============================================================================
elif menu == "Tablero Operativo y Alertas (E2)":
    st.markdown(
        """
        <div class="bloque-titulo">
            <h2>Tablero Operativo y Canal Algedónico</h2>
            <p>Indicadores calculados en tiempo real con filtros por unidad operativa (S1) y período</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        opciones_u = ["Todas las unidades (S1)"] + list(unidades_df["id_unidad"] + " - " + unidades_df["nombre_unidad"])
        sel_u = st.selectbox("Unidad operativa (S1)", opciones_u)
    with col_f2:
        periodos = ["Todos los períodos"] + sorted(
            list(set(medidas_df["periodo"].tolist() + cap_df["periodo"].tolist()))
        )
        sel_p = st.selectbox("Período", periodos)

    m_filt = medidas_df.copy()
    c_filt = cap_df.copy()
    a_filt = alertas_df.copy()

    if sel_u != "Todas las unidades (S1)":
        uid = sel_u.split(" - ")[0]
        m_filt = m_filt[m_filt["id_unidad"] == uid]
        c_filt = c_filt[c_filt["id_unidad"] == uid]
        a_filt = a_filt[a_filt["id_unidad"] == uid]

    if sel_p != "Todos los períodos":
        m_filt = m_filt[m_filt["periodo"] == sel_p]
        c_filt = c_filt[c_filt["periodo"] == sel_p]

    prog = int(c_filt["programadas"].sum())
    ejec = int(c_filt["ejecutadas"].sum())
    kpi_cumpl = (ejec / prog * 100) if prog > 0 else 0.0

    conv = int(c_filt["convocados"].sum())
    asis = int(c_filt["asistentes"].sum())
    kpi_cob = (asis / conv * 100) if conv > 0 else 0.0

    total_med = len(m_filt)
    cerradas_med = len(m_filt[m_filt["estado"] == "Cerrada"])
    kpi_cierre = (cerradas_med / total_med * 100) if total_med > 0 else 0.0

    eval_sum = int(c_filt["evaluados"].sum())
    aprob_sum = int(c_filt["aprobados"].sum())
    kpi_aprob = (aprob_sum / eval_sum * 100) if eval_sum > 0 else 0.0

    st.caption("Umbrales: 🟢 Óptimo >= 80% | 🟡 Atención 60%–79% | 🔴 Crítico < 60%")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Cumplimiento Actividades", f"{kpi_cumpl:.1f}%", f"{ejec}/{prog} ejecutadas")
    k2.metric("Cobertura Capacitaciones", f"{kpi_cob:.1f}%", f"{asis}/{conv} asistentes")
    k3.metric("Cierre Medidas Correctivas", f"{kpi_cierre:.1f}%", f"{cerradas_med}/{total_med} cerradas")
    k4.metric("Nivel Aprobación Capacit.", f"{kpi_aprob:.1f}%", f"{aprob_sum}/{eval_sum} aprobados")

    st.subheader("🚨 Canal Algedónico (Escalamiento directo a S5)")
    criticas_abiertas = m_filt[(m_filt["criticidad"] == "Crítica") & (m_filt["estado"] != "Cerrada")]
    if not criticas_abiertas.empty:
        st.markdown(
            f"""
            <div class="alerta-critica">
                <strong>ALERTA ALGEDÓNICA ACTIVA:</strong> {len(criticas_abiertas)} medida(s) de criticidad CRÍTICA sin cerrar. Escalamiento directo a S5 (Vicerrectoría / RR.HH.).
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="estado-ok">
                <strong>Sin alertas críticas abiertas</strong> en la selección actual.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.dataframe(a_filt, use_container_width=True, hide_index=True)

    tab_m, tab_c = st.tabs(["Medidas correctivas", "Capacitaciones"])
    with tab_m:
        st.dataframe(m_filt, use_container_width=True, hide_index=True)
    with tab_c:
        st.dataframe(c_filt, use_container_width=True, hide_index=True)

# ==============================================================================
# MEDIDAS CORRECTIVAS - FLUJO S1 (E1)
# ==============================================================================
elif menu == "Medidas Correctivas - Flujo S1 (E1)":
    st.markdown(
        """
        <div class="bloque-titulo">
            <h2>Flujo S1 · Medidas Correctivas</h2>
            <p>Registro con validación de reglas de negocio, gestión del estado y cierre con evidencia</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    puede_editar = rol_actual in ["Encargada Prevención (S3/S3*)", "Jefatura Unidad (S1)"]

    st.subheader("1. Registrar nueva medida correctiva")
    with st.form("form_nueva_medida", clear_on_submit=False):
        c1, c2, c3 = st.columns(3)
        codigo = c1.text_input("Código*", placeholder="MC-2026-16")
        id_unidad = c2.selectbox("Unidad operativa S1*", unidades_df["id_unidad"].tolist())
        periodo = c3.selectbox("Período*", ["2026-S1", "2026-S2"])

        hallazgo = st.text_input("Descripción del hallazgo / condición detectada*")
        c4, c5 = st.columns(2)
        criticidad = c4.selectbox("Criticidad*", ["Baja", "Media", "Alta", "Crítica"])
        responsable = c5.text_input("Área responsable*", value="Mantención")
        fecha_limite = st.date_input("Fecha límite de cierre*", value=date(2026, 12, 20))

        enviar = st.form_submit_button("Registrar medida", type="primary", disabled=not puede_editar)

        if not puede_editar:
            st.info("Su rol actual es de supervisión/consulta; no tiene permiso para registrar o modificar medidas.")
        elif enviar:
            errores = []
            if not codigo.strip():
                errores.append("El código es obligatorio.")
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
                try:
                    conn.execute(
                        """
                        INSERT INTO medidas_correctivas (
                            codigo, id_unidad, periodo, hallazgo, criticidad,
                            responsable_area, fecha_limite, estado, alerta_algedonica
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Registrada', ?)
                        """,
                        (
                            codigo.strip(),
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
                                fecha_hora, id_unidad, origen_id, nivel_riesgo, descripcion, destino_s5
                            ) VALUES (?, ?, ?, 'Crítica', ?, 'Vicerrectoría / RR.HH. (S5)')
                            """,
                            (
                                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                id_unidad,
                                codigo.strip(),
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
                        f"Medida {codigo.strip()} registrada en {id_unidad} (criticidad: {criticidad})",
                    )
                    st.success(f"Medida {codigo.strip()} registrada correctamente.")
                    if alerta_flag == 1:
                        st.warning("Criticidad CRÍTICA detectada: se escaló alerta algedónica hacia S5.")
                except sqlite3.IntegrityError:
                    st.error("Ya existe una medida con ese código. Ingrese un código único.")

    st.divider()
    st.subheader("2. Seguimiento y cierre de medidas")
    medidas_actual = pd.read_sql("SELECT * FROM medidas_correctivas ORDER BY id_medida DESC", conn)
    st.dataframe(medidas_actual, use_container_width=True, hide_index=True)

    if puede_editar and not medidas_actual.empty:
        with st.form("form_estado_medida"):
            col_e1, col_e2 = st.columns(2)
            cod_sel = col_e1.selectbox("Medida a actualizar", medidas_actual["codigo"].tolist())
            nuevo_estado = col_e2.selectbox("Nuevo estado", ["Registrada", "En gestión", "Cerrada"])
            evidencia = st.text_input("Evidencia de cierre (obligatoria al cerrar, mín. 5 caracteres)")
            btn_estado = st.form_submit_button("Guardar cambio de estado")

        if btn_estado:
            if nuevo_estado == "Cerrada" and len(evidencia.strip()) < 5:
                st.error("Para pasar a 'Cerrada' debe ingresar una evidencia válida (mínimo 5 caracteres).")
            else:
                fecha_c = date.today().strftime("%Y-%m-%d") if nuevo_estado == "Cerrada" else None
                conn.execute(
                    """
                    UPDATE medidas_correctivas
                    SET estado = ?, evidencia_cierre = ?, fecha_cierre = ?
                    WHERE codigo = ?
                    """,
                    (nuevo_estado, evidencia.strip() if evidencia.strip() else None, fecha_c, cod_sel),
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
                st.success(f"Estado de {cod_sel} actualizado a '{nuevo_estado}'.")

# ==============================================================================
# CAPACITACIONES Y APRENDIZAJE (E1 / S3*)
# ==============================================================================
elif menu == "Capacitaciones y Aprendizaje (E1/S3*)":
    st.markdown(
        """
        <div class="bloque-titulo">
            <h2>Capacitaciones y Validación de Aprendizaje</h2>
            <p>Registro de asistencia y resultados de evaluación post-capacitación para control y auditoría (S3*)</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    puede_cap = rol_actual in ["Encargada Prevención (S3/S3*)", "Jefatura Unidad (S1)"]

    with st.form("form_cap"):
        c1, c2, c3 = st.columns(3)
        cod_cap = c1.text_input("Código capacitación*", placeholder="CAP-2026-11")
        uid_cap = c2.selectbox("Unidad S1*", unidades_df["id_unidad"].tolist())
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

        guardar_cap = st.form_submit_button("Guardar capacitación", type="primary", disabled=not puede_cap)

        if not puede_cap:
            st.info("Su rol actual es de consulta; no tiene permiso para registrar capacitaciones.")
        elif guardar_cap:
            if not cod_cap.strip() or not tema.strip():
                st.error("Debe completar código y tema.")
            elif ejecutadas > programadas:
                st.error("Las actividades ejecutadas no pueden superar las programadas.")
            elif asistentes > convocados:
                st.error("Los asistentes no pueden superar los convocados.")
            elif aprobados > evaluados or evaluados > asistentes:
                st.error("Revise la coherencia entre asistentes, evaluados y aprobados.")
            else:
                try:
                    conn.execute(
                        """
                        INSERT INTO capacitaciones (
                            codigo, id_unidad, periodo, tema, programadas, ejecutadas,
                            convocados, asistentes, evaluados, aprobados
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            cod_cap.strip(),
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
                        f"{cod_cap.strip()} registrada en {uid_cap} ({aprobados}/{evaluados} aprobados)",
                    )
                    st.success("Capacitación y evaluación registradas.")
                except sqlite3.IntegrityError:
                    st.error("Ese código de capacitación ya existe.")

    st.dataframe(pd.read_sql("SELECT * FROM capacitaciones ORDER BY id_cap DESC", conn), use_container_width=True, hide_index=True)

# ==============================================================================
# AUDITORÍA S3* Y TRAZABILIDAD DE DATOS (D4)
# ==============================================================================
elif menu == "Auditoría S3* y Trazabilidad (D4)":
    st.markdown(
        """
        <div class="bloque-titulo">
            <h2>Auditoría S3* y Trazabilidad de Datos</h2>
            <p>Bitácora de eventos, control de integridad y resguardo de privacidad (datos anonimizados)</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "- **Anonimización:** Se emplean códigos de unidad y cifras consolidadas sin RUT ni datos sensibles.\n"
        "- **Auditoría S3*:** Cada inicio de sesión, intento inválido, creación o cambio de estado queda registrado."
    )
    st.dataframe(audit_df, use_container_width=True, hide_index=True)

conn.close()
