import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configuración de la página
st.set_page_config(
    page_title="Residuos Peligrosos por Municipio",
    page_icon="☣️",
    layout="wide"
)

# Paleta de colores personalizada
PALETA = {
    "acento": "#CB7087",      # Rosa intenso (barras principales y títulos)
    "medio": "#EDBECA",       # Rosa medio (líneas y bordes)
    "suave": "#FFD6DC",       # Rosa claro (tarjetas y contenedores)
    "fondo": "#FFF1E4",       # Crema cálido (fondo general)
    "texto": "#3D242B"        # Vino oscuro para alto contraste y legibilidad
}

# Inyección de CSS para estilizar el dashboard con la paleta
st.markdown(f"""
<style>
    .stApp {{
        background-color: {PALETA['fondo']};
        color: {PALETA['texto']};
    }}
    [data-testid="stSidebar"] {{
        background-color: {PALETA['suave']};
        border-right: 2px solid {PALETA['medio']};
    }}
    [data-testid="stMetric"] {{
        background-color: {PALETA['suave']};
        border: 1px solid {PALETA['medio']};
        border-left: 5px solid {PALETA['acento']};
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(203, 112, 135, 0.12);
    }}
    [data-testid="stMetricLabel"] {{
        color: {PALETA['texto']} !important;
        font-weight: 600;
    }}
    [data-testid="stMetricValue"] {{
        color: {PALETA['acento']} !important;
    }}
    .descripcion-categoria {{
        background-color: {PALETA['suave']};
        border-left: 4px solid {PALETA['acento']};
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 18px;
        font-size: 0.95rem;
        color: {PALETA['texto']};
    }}
    div[data-baseweb="tab-list"] {{
        gap: 8px;
    }}
    button[data-baseweb="tab"] {{
        background-color: {PALETA['suave']};
        border-radius: 8px 8px 0 0;
        padding: 8px 18px;
        color: {PALETA['texto']};
        font-weight: 600;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        background-color: {PALETA['acento']} !important;
        color: #FFFFFF !important;
    }}
</style>
""", unsafe_allow_html=True)

st.title("☣️ Dashboard de Residuos Peligrosos por Municipio")
st.markdown(
    "Monitoreo estratégico de la generación de residuos peligrosos (**RESPEL**) por municipio y vigencia, "
    "con filtros entrelazados y visualización profesional por estado físico."
)

# 2. Carga y limpieza optimizada de datos
URL_DATOS = "https://raw.githubusercontent.com/monicahenao95261/RESIDUOS-PELIGROSOS/main/Residuos_peligrosos_por_municipio_20261130.csv"

CATEGORIAS = {
    "Sólido / Semisólido": {
        "columna": "Solido/Semisolido (kg)",
        "icono": "🧱",
        "descripcion": (
            "Comprende desechos en estado compacto o pastoso como lodos industriales, tierras contaminadas con hidrocarburos, "
            "envases con trazas químicas, baterías y residuos hospitalarios anatomopatológicos que requieren confinamiento o incineración controlada."
        )
    },
    "Líquido": {
        "columna": "Liquido (kg)",
        "icono": "💧",
        "descripcion": (
            "Incluye aceites dieléctricos y lubricantes usados, solventes halogenados, ácidos, bases fuertes y aguas residuales industriales "
            "con metales pesados que representan un alto riesgo de infiltración en suelos y fuentes hídricas."
        )
    },
    "Gaseoso": {
        "columna": "Gaseoso (kg)",
        "icono": "💨",
        "descripcion": (
            "Agrupa gases comprimidos descartados, vapores tóxicos capturados en procesos químicos, aerosoles industriales y "
            "sustancias refrigerantes agotadoras de la capa de ozono que exigen neutralización hermética."
        )
    }
}

@st.cache_data
def cargar_datos(url):
    df = pd.read_csv(url)
    for info in CATEGORIAS.values():
        col = info["columna"]
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .pipe(pd.to_numeric, errors="coerce")
            .fillna(0.0)
        )
    cols = [info["columna"] for info in CATEGORIAS.values()]
    df["Total (kg)"] = df[cols].sum(axis=1)
    return df

try:
    df = cargar_datos(URL_DATOS)
except Exception as e:
    st.error(f"Error al cargar los datos desde GitHub: {e}")
    st.stop()

# 3. Filtros entrelazados en la barra lateral
st.sidebar.header("🎛️ Filtros Entrelazados")

categorias_sel = st.sidebar.multiselect(
    "1. Categorías de residuo:",
    options=list(CATEGORIAS.keys()),
    default=list(CATEGORIAS.keys())
)

if not categorias_sel:
    st.warning("⚠️ Selecciona al menos una categoría de residuo en la barra lateral.")
    st.stop()

cols_activas = [CATEGORIAS[c]["columna"] for c in categorias_sel]

df_step1 = df[df[cols_activas].sum(axis=1) > 0].copy()
df_step1["Total Seleccionado (kg)"] = df_step1[cols_activas].sum(axis=1)

# Filtro 2: Rango de Vigencia
vigencias_disp = sorted(df_step1["Vigencia"].unique())
vig_min, vig_max = int(min(vigencias_disp)), int(max(vigencias_disp))

if vig_min < vig_max:
    vigencia_sel = st.sidebar.slider(
        "2. Rango de Vigencia (Año):",
        min_value=vig_min,
        max_value=vig_max,
        value=(vig_min, vig_max)
    )
else:
    vigencia_sel = (vig_min, vig_max)
    st.sidebar.info(f"Vigencia única disponible: {vig_min}")

df_step2 = df_step1[df_step1["Vigencia"].between(vigencia_sel[0], vigencia_sel[1])]

# Filtro 3: Municipios disponibles
municipios_disp = sorted(df_step2["Municipio"].unique())
municipios_sel = st.sidebar.multiselect(
    "3. Municipio(s) disponibles:",
    options=municipios_disp,
    default=municipios_disp[:6] if len(municipios_disp) >= 6 else municipios_disp
)

if not municipios_sel:
    st.warning("⚠️ Selecciona al menos un municipio en la barra lateral.")
    st.stop()

df_step3 = df_step2[df_step2["Municipio"].isin(municipios_sel)]

# Filtro 4: Rango de volumen en kg
vol_min = float(df_step3["Total Seleccionado (kg)"].min())
vol_max = float(df_step3["Total Seleccionado (kg)"].max())

if vol_min < vol_max:
    vol_sel = st.sidebar.slider(
        "4. Rango de generación por registro (kg):",
        min_value=vol_min,
        max_value=vol_max,
        value=(vol_min, vol_max)
    )
    df_filtrado = df_step3[df_step3["Total Seleccionado (kg)"].between(vol_sel[0], vol_sel[1])]
else:
    df_filtrado = df_step3

# 4. Tarjetas con métricas totales (KPIs)
col1, col2, col3, col4 = st.columns(4)
col1.metric("🧱 Sólido / Semisólido", f"{df_filtrado['Solido/Semisolido (kg)'].sum():,.0f} kg")
col2.metric("💧 Líquido", f"{df_filtrado['Liquido (kg)'].sum():,.0f} kg")
col3.metric("💨 Gaseoso", f"{df_filtrado['Gaseoso (kg)'].sum():,.0f} kg")
col4.metric("📊 Total Filtrado", f"{df_filtrado['Total Seleccionado (kg)'].sum():,.0f} kg")

st.markdown("<br>", unsafe_allow_html=True)

# 5. Función para generar gráficos profesionales con Plotly
def crear_graficos_categoria(df_datos, nombre_cat, col_nombre):
    col_izq, col_der = st.columns([1.2, 1])

    # Gráfico 1: Barras horizontales por municipio
    resumen_muni = (
        df_datos.groupby("Municipio", as_index=False)[col_nombre]
        .sum()
        .sort_values(by=col_nombre, ascending=True)
    )

    fig_bar = px.bar(
        resumen_muni,
        x=col_nombre,
        y="Municipio",
        orientation="h",
        text_auto=".2s",
        title=f"Ranking por Municipio — {nombre_cat} (kg)",
        color=col_nombre,
        color_continuous_scale=[PALETA["suave"], PALETA["medio"], PALETA["acento"]]
    )
    fig_bar.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=PALETA["texto"]),
        coloraxis_showscale=False,
        xaxis_title="Kilogramos (kg)",
        yaxis_title="",
        margin=dict(l=10, r=20, t=45, b=20),
        height=380
    )
    fig_bar.update_traces(
        textposition="outside",
        marker_line_color=PALETA["acento"],
        marker_line_width=1
    )
    fig_bar.update_xaxes(showgrid=True, gridcolor=PALETA["medio"], gridwidth=0.5)

    # Gráfico 2: Tendencia temporal por Vigencia
    resumen_anio = (
        df_datos.groupby("Vigencia", as_index=False)[col_nombre]
        .sum()
        .sort_values(by="Vigencia")
    )

    fig_line = px.area(
        resumen_anio,
        x="Vigencia",
        y=col_nombre,
        markers=True,
        title=f"Evolución Anual — {nombre_cat} (kg)"
    )
    fig_line.update_traces(
        line=dict(color=PALETA["acento"], width=3),
        marker=dict(size=8, color=PALETA["texto"], line=dict(width=2, color=PALETA["acento"])),
        fillcolor="rgba(203, 112, 135, 0.25)"
    )
    fig_line.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=PALETA["texto"]),
        xaxis_title="Vigencia (Año)",
        yaxis_title="Kilogramos (kg)",
        xaxis=dict(dtick=1, showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=PALETA["medio"], gridwidth=0.5),
        margin=dict(l=10, r=20, t=45, b=20),
        height=380
    )

    with col_izq:
        st.plotly_chart(fig_bar, use_container_width=True)
    with col_der:
        st.plotly_chart(fig_line, use_container_width=True)

# 6. Pestañas por cada categoría activa
st.subheader("📑 Análisis Detallado por Categoría")
tabs = st.tabs([f"{CATEGORIAS[cat]['icono']} {cat}" for cat in categorias_sel])

for tab, cat in zip(tabs, categorias_sel):
    with tab:
        info_cat = CATEGORIAS[cat]
        st.markdown(
            f'<div class="descripcion-categoria"><strong>Sobre {cat}:</strong> {info_cat["descripcion"]}</div>',
            unsafe_allow_html=True
        )
        crear_graficos_categoria(df_filtrado, cat, info_cat["columna"])

st.divider()

# 7. Tabla única oculta por defecto
columnas_tabla = ["Vigencia", "Municipio"] + cols_activas + ["Total Seleccionado (kg)"]
df_tabla = df_filtrado[columnas_tabla].sort_values(by=["Vigencia", "Municipio"], ascending=[False, True])

with st.expander("📋 Ver tabla de datos filtrados (clic para desplegar)", expanded=False):
    st.dataframe(df_tabla, use_container_width=True, hide_index=True)