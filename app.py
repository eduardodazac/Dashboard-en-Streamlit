"""
Dashboard Interactivo - Tarea 4: Comunicación de Resultados
Curso: Programación para el análisis de datos (203008069) - UNAD
Estudiante: Eduardo Jesus Daza Canizares | Grupo: 9

Estructura basada en el marco 'Overview first, zoom and filter, then details-on-demand'
(Shneiderman, 1996) y principios de visualización efectiva (Tufte, Few, Knaflic).
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# -----------------------------------------------------------------------------
# 1. Configuración general de la página y paleta de colores consistente (Few)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Rotación de Talento - IBM HR Analytics",
    page_icon="📊",
    layout="wide",
)

# Colores consistentes por categoría en toda la aplicación:
# Azul sobrio para quienes permanecen; naranja para destacar la rotación.
COLOR_PERMANECE = "#4C72B0"
COLOR_SE_FUE = "#E67E22"
PALETA_ROTACION = {
    "Permanece": COLOR_PERMANECE,
    "Se fue": COLOR_SE_FUE,
}

MAPA_EDUCACION = {
    1: "Sin estudios universitarios",
    2: "Técnico / College",
    3: "Pregrado",
    4: "Maestría",
    5: "Doctorado",
}

MAPA_VIAJES = {
    "Non-Travel": "Sin viajes",
    "Travel_Rarely": "Viaja ocasionalmente",
    "Travel_Frequently": "Viaja frecuentemente",
}

MAPA_DEPARTAMENTO = {
    "Sales": "Ventas",
    "Research & Development": "Investigación y Desarrollo",
    "Human Resources": "Recursos Humanos",
}


def aplicar_estilo_limpio(ax: plt.Axes, titulo: str, xlabel: str, ylabel: str) -> None:
    """Aplica proporción datos-tinta (Tufte) y etiquetado completo al gráfico."""
    ax.set_title(titulo, fontsize=12, fontweight="bold", pad=12, loc="left")
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)


def formato_miles(valor: float) -> str:
    """Formatea un número entero con separador de miles usando punto."""
    return f"{valor:,.0f}".replace(",", ".")


# -----------------------------------------------------------------------------
# 2. Carga de datos con caché para evitar lecturas repetidas del CSV
# -----------------------------------------------------------------------------
@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Carga el dataset IBM HR Analytics y agrega columnas legibles en español."""
    datos = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    datos["Estado_Rotacion"] = datos["Attrition"].map(
        {"No": "Permanece", "Yes": "Se fue"}
    )
    datos["Departamento_ES"] = datos["Department"].map(MAPA_DEPARTAMENTO)
    datos["Viajes_ES"] = datos["BusinessTravel"].map(MAPA_VIAJES)
    datos["Educacion_ES"] = datos["Education"].map(MAPA_EDUCACION)
    datos["Horas_Extra_ES"] = datos["OverTime"].map({"No": "No", "Yes": "Sí"})

    # Categorías de edad usadas en la Tarea 3 (ajustadas para cubrir todo el rango 18-60)
    bins = [17, 30, 45, 65]
    etiquetas = ["Joven (18-30)", "Adulto medio (31-45)", "Adulto mayor (46-60)"]
    datos["Grupo_Edad"] = pd.cut(datos["Age"], bins=bins, labels=etiquetas)
    return datos


df = cargar_datos()


# -----------------------------------------------------------------------------
# 3. Barra lateral (Sidebar) con filtros interactivos
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros de análisis")

    # Filtro categórico múltiple: Departamento
    departamentos_disponibles = sorted(df["Departamento_ES"].unique().tolist())
    departamentos_sel = st.multiselect(
        "Departamento",
        options=departamentos_disponibles,
        default=departamentos_disponibles,
        help="Selecciona uno o más departamentos para enfocar el análisis.",
    )

    # Filtro categórico único (selectbox): Estado de rotación
    rotacion_sel = st.selectbox(
        "Estado de rotación",
        options=["Todos", "Permanece", "Se fue"],
        index=0,
    )

    # Filtro categórico único (selectbox): Horas extra
    horas_extra_sel = st.selectbox(
        "¿Realiza horas extra?",
        options=["Todos", "Sí", "No"],
        index=0,
    )

    # Filtro numérico (slider): Rango de edad
    edad_min, edad_max = int(df["Age"].min()), int(df["Age"].max())
    rango_edad = st.slider(
        "Edad (años)",
        min_value=edad_min,
        max_value=edad_max,
        value=(edad_min, edad_max),
    )

    # Filtro numérico (slider): Rango de ingreso mensual
    ing_min, ing_max = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
    rango_ingreso = st.slider(
        "Ingreso mensual (USD)",
        min_value=ing_min,
        max_value=ing_max,
        value=(ing_min, ing_max),
    )

    st.divider()
    st.caption(
        "Fuente: IBM HR Analytics Employee Attrition & Performance "
        "(1.470 registros simulados, sin valores faltantes)."
    )


# Construcción del DataFrame filtrado (dff) usado en toda la aplicación
mascara = (
    df["Departamento_ES"].isin(departamentos_sel)
    & df["Age"].between(rango_edad[0], rango_edad[1])
    & df["MonthlyIncome"].between(rango_ingreso[0], rango_ingreso[1])
)
if rotacion_sel != "Todos":
    mascara &= df["Estado_Rotacion"] == rotacion_sel
if horas_extra_sel != "Todos":
    mascara &= df["Horas_Extra_ES"] == horas_extra_sel

dff = df[mascara].copy()


# -----------------------------------------------------------------------------
# 4. Vista general: Título, contexto y métricas clave (Overview first)
# -----------------------------------------------------------------------------
st.title("Factores asociados a la rotación de personal en la organización")
st.caption(
    f"Mostrando **{formato_miles(len(dff))}** de **{formato_miles(len(df))}** empleados · "
    f"Departamentos: {', '.join(departamentos_sel) if departamentos_sel else 'Ninguno'} · "
    f"Rotación: {rotacion_sel} · Horas extra: {horas_extra_sel} · "
    f"Edad: {rango_edad[0]}–{rango_edad[1]} años"
)

if dff.empty:
    st.warning(
        "No hay empleados que coincidan con la combinación actual de filtros. "
        "Ajusta los controles en el panel izquierdo para volver a visualizar los datos."
    )
    st.stop()

# Fila de métricas principales calculadas dinámicamente sobre dff
col1, col2, col3, col4 = st.columns(4)
total_filtrado = len(dff)
media_ingreso = dff["MonthlyIncome"].mean()
std_ingreso = dff["MonthlyIncome"].std() if total_filtrado > 1 else 0.0
tasa_rotacion = (dff["Attrition"] == "Yes").mean() * 100

col1.metric("Empleados analizados", formato_miles(total_filtrado))
col2.metric("Ingreso mensual promedio", f"${formato_miles(media_ingreso)} USD")
col3.metric("Desviación estándar salarial", f"${formato_miles(std_ingreso)} USD")
col4.metric("Tasa de rotación", f"{tasa_rotacion:.1f} %")


# -----------------------------------------------------------------------------
# 5. Secciones principales en pestañas (Details-on-demand)
# -----------------------------------------------------------------------------
tab_exp, tab_vis, tab_val, tab_hal = st.tabs(
    [
        "Exploración de datos",
        "Visualizaciones",
        "Validación estadística",
        "Hallazgos",
    ]
)


# --- PESTAÑA 1: EXPLORACIÓN DE DATOS ---
with tab_exp:
    st.subheader("Tabla de empleados filtrados")
    columnas_tabla = {
        "EmployeeNumber": "ID Empleado",
        "Age": "Edad (años)",
        "Departamento_ES": "Departamento",
        "JobRole": "Cargo",
        "JobLevel": "Nivel de cargo",
        "MonthlyIncome": "Ingreso mensual (USD)",
        "TotalWorkingYears": "Experiencia total (años)",
        "DistanceFromHome": "Distancia al hogar (km/mi)",
        "Educacion_ES": "Nivel educativo",
        "Horas_Extra_ES": "Horas extra",
        "Estado_Rotacion": "Estado",
    }
    tabla_vista = dff[list(columnas_tabla.keys())].rename(columns=columnas_tabla)
    st.dataframe(tabla_vista, hide_index=True)

    st.subheader("Resumen salarial según estado de rotación")
    resumen_grupo = (
        dff.groupby("Estado_Rotacion", observed=True)["MonthlyIncome"]
        .agg(
            Empleados="count",
            Promedio_USD="mean",
            Mediana_USD="median",
            Desv_Estandar_USD="std",
            Minimo_USD="min",
            Maximo_USD="max",
        )
        .round(0)
        .reset_index()
        .rename(columns={"Estado_Rotacion": "Estado"})
    )
    st.dataframe(resumen_grupo, hide_index=True)

    with st.expander("Detalle técnico: valores atípicos salariales (IQR) y escalas"):
        q1 = dff["MonthlyIncome"].quantile(0.25)
        q3 = dff["MonthlyIncome"].quantile(0.75)
        iqr = q3 - q1
        limite_sup = q3 + 1.5 * iqr
        atipicos = dff[dff["MonthlyIncome"] > limite_sup]
        st.write(
            f"Con la regla del rango intercuartílico (IQR) sobre los datos filtrados, "
            f"el umbral superior es **${formato_miles(limite_sup)} USD** y se identifican "
            f"**{len(atipicos)}** registros con salarios superiores a ese límite "
            f"(principalmente cargos directivos y gerenciales como *Manager* y *Research Director*)."
        )
        st.write(
            "**Escalas ordinales del dataset:** Educación (1 = Sin estudios universitarios, "
            "2 = Técnico/College, 3 = Pregrado, 4 = Maestría, 5 = Doctorado); "
            "Satisfacción y Balance vida-trabajo (1 = Bajo/Malo a 4 = Muy alto/Mejor)."
        )


# --- PESTAÑA 2: VISUALIZACIONES ---
with tab_vis:
    st.subheader("Comportamiento de la plantilla e ingresos según rotación")

    fila1_izq, fila1_der = st.columns(2)

    # Gráfico 1: Barras agrupadas por Departamento y Estado de rotación
    with fila1_izq:
        fig1, ax1 = plt.subplots(figsize=(6.5, 4.2))
        orden_depto = (
            dff["Departamento_ES"].value_counts().index.tolist()
        )
        sns.countplot(
            data=dff,
            x="Departamento_ES",
            hue="Estado_Rotacion",
            order=orden_depto,
            palette=PALETA_ROTACION,
            ax=ax1,
        )
        aplicar_estilo_limpio(
            ax1,
            "Cantidad de empleados por departamento y rotación",
            "Departamento",
            "Número de empleados",
        )
        ax1.legend(title="Estado", frameon=False)
        for contenedor in ax1.containers:
            ax1.bar_label(contenedor, fmt="%.0f", padding=2, fontsize=8)
        plt.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)
        st.caption(
            "Cómo leerlo: compara el volumen de personas que permanecen (azul) frente "
            "a quienes salieron (naranja) dentro de cada área."
        )

    # Gráfico 2: Boxplot de ingreso mensual por estado de rotación
    with fila1_der:
        fig2, ax2 = plt.subplots(figsize=(6.5, 4.2))
        orden_estado = [e for e in ["Permanece", "Se fue"] if e in dff["Estado_Rotacion"].unique()]
        sns.boxplot(
            data=dff,
            x="Estado_Rotacion",
            y="MonthlyIncome",
            hue="Estado_Rotacion",
            order=orden_estado,
            palette=PALETA_ROTACION,
            legend=False,
            ax=ax2,
        )
        aplicar_estilo_limpio(
            ax2,
            "Distribución del ingreso mensual según rotación",
            "Estado del empleado",
            "Ingreso mensual (USD)",
        )
        ax2.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)
        st.caption(
            "Cómo leerlo: la línea central de cada caja es el ingreso mediano; los puntos "
            "superiores corresponden a salarios directivos más altos."
        )

    fila2_izq, fila2_der = st.columns(2)

    # Gráfico 3: Dispersión Años totales de trabajo vs. Ingreso mensual
    with fila2_izq:
        fig3, ax3 = plt.subplots(figsize=(6.5, 4.2))
        sns.scatterplot(
            data=dff,
            x="TotalWorkingYears",
            y="MonthlyIncome",
            hue="Estado_Rotacion",
            palette=PALETA_ROTACION,
            alpha=0.65,
            s=38,
            ax=ax3,
        )
        aplicar_estilo_limpio(
            ax3,
            "Años totales de experiencia frente al ingreso mensual",
            "Experiencia laboral total (años)",
            "Ingreso mensual (USD)",
        )
        ax3.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
        ax3.legend(title="Estado", frameon=False)
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)
        st.caption(
            "Cómo leerlo: quienes acumulan más años de trayectoria tienden a percibir "
            "ingresos mensuales más altos, aunque con dispersión por cargo."
        )

    # Gráfico 4: Barras horizontales de salario promedio por cargo y rotación
    with fila2_der:
        fig4, ax4 = plt.subplots(figsize=(6.5, 4.2))
        orden_roles = (
            dff.groupby("JobRole")["MonthlyIncome"]
            .mean()
            .sort_values(ascending=False)
            .index.tolist()
        )
        sns.barplot(
            data=dff,
            y="JobRole",
            x="MonthlyIncome",
            hue="Estado_Rotacion",
            order=orden_roles,
            palette=PALETA_ROTACION,
            errorbar=None,
            ax=ax4,
        )
        aplicar_estilo_limpio(
            ax4,
            "Ingreso mensual promedio por cargo y rotación",
            "Ingreso mensual promedio (USD)",
            "Cargo",
        )
        ax4.grid(axis="x", linestyle="--", alpha=0.3)
        ax4.grid(axis="y", visible=False)
        ax4.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
        ax4.legend(title="Estado", frameon=False, loc="lower right")
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close(fig4)
        st.caption(
            "Cómo leerlo: muestra el salario promedio de cada cargo ordenado de mayor a "
            "menor para comparar si existen brechas dentro del mismo rol."
        )


# --- PESTAÑA 3: VALIDACIÓN ESTADÍSTICA ---
with tab_val:
    st.subheader("Comparación salarial entre quienes permanecen y quienes salen")

    permanecen = dff[dff["Attrition"] == "No"]["MonthlyIncome"]
    salen = dff[dff["Attrition"] == "Yes"]["MonthlyIncome"]

    if len(permanecen) >= 2 and len(salen) >= 2:
        t_stat, p_val = stats.ttest_ind(permanecen, salen, equal_var=False)
        dif_medias = permanecen.mean() - salen.mean()
        relacion_texto = "mayor" if dif_medias >= 0 else "menor"

        if p_val < 0.05:
            st.success(
                f"En la selección actual, quienes permanecieron ganan en promedio "
                f"**${formato_miles(abs(dif_medias))} USD** {relacion_texto} al mes "
                f"que quienes dejaron la empresa. Esta diferencia es demasiado grande "
                f"para atribuirse solo al azar."
            )
        else:
            st.info(
                f"Con los filtros actuales, la diferencia promedio observada "
                f"(${formato_miles(abs(dif_medias))} USD) no es lo bastante clara "
                f"como para afirmar que exista una diferencia real entre ambos grupos."
            )

        with st.expander("Detalle técnico de la prueba t de Welch"):
            st.markdown(
                f"""
- **Hipótesis nula ($H_0$):** El ingreso mensual promedio de quienes permanecen es igual al de quienes dejan la empresa.
- **Hipótesis alternativa ($H_1$):** Existe una diferencia en el ingreso mensual promedio entre ambos grupos.
- **Grupo Permanece:** $n = {len(permanecen)}$, media = **\\${formato_miles(permanecen.mean())} USD**
- **Grupo Se fue:** $n = {len(salen)}$, media = **\\${formato_miles(salen.mean())} USD**
- **Diferencia de medias:** **\\${formato_miles(dif_medias)} USD**
- **Prueba t de Welch (`scipy.stats.ttest_ind`, `equal_var=False`):** $t = {t_stat:.4f}$, $p = {p_val:.4e}$
- **Decisión ($\\alpha = 0.05$):** {'Se rechaza $H_0$' if p_val < 0.05 else 'No se rechaza $H_0$'}. *Nota: una diferencia estadística entre grupos no demuestra por sí sola que el salario sea la única causa de la rotación.*
"""
            )
    else:
        st.info(
            "Para ejecutar la comparación estadística entre grupos se necesitan al menos "
            "2 empleados en **Permanece** y 2 en **Se fue**. Ajusta el filtro de rotación "
            "a **Todos** en la barra lateral."
        )
        with st.expander("Resultado de referencia sobre el dataset completo (1.470 empleados)"):
            st.write(
                "En el análisis completo de la Tarea 3: quienes permanecieron (n = 1.233) "
                "tuvieron un ingreso promedio de $6.833 USD frente a $4.787 USD de quienes "
                "salieron (n = 237), con t = 7,4826 y p = 4,43e-13."
            )

    st.divider()
    st.subheader("Vínculo entre nivel de cargo e ingreso mensual")
    if dff["JobLevel"].nunique() > 1 and dff["MonthlyIncome"].nunique() > 1:
        corr_nivel_ing = dff["JobLevel"].corr(dff["MonthlyIncome"])
        st.info(
            "A medida que aumenta el nivel jerárquico del cargo dentro de la empresa, "
            "el ingreso mensual tiende a incrementarse de forma muy marcada y consistente, "
            "reflejando la estructura de bandas salariales de la organización."
        )
        with st.expander("Detalle técnico de la asociación nivel–ingreso"):
            st.write(
                f"Coeficiente de correlación de Pearson sobre los datos filtrados: "
                f"**r = {corr_nivel_ing:.4f}** (en el dataset completo: r = 0,9503). "
                "La correlación indica asociación lineal por políticas salariales, no "
                "una relación causal automática."
            )
    else:
        st.caption(
            "Se requiere más de un nivel de cargo en los filtros actuales para calcular "
            "la asociación con el ingreso mensual."
        )


# --- PESTAÑA 4: HALLAZGOS (Componente 2: Narrativa para audiencia no técnica) ---
with tab_hal:
    st.caption(
        f"Síntesis ejecutiva basada en el conjunto completo de {formato_miles(len(df))} "
        "empleados de IBM HR Analytics, redactada para directivos y áreas de talento humano."
    )

    col_texto, col_graficos = st.columns([3, 2], gap="large")

    with col_texto:
        st.markdown(
            """
#### ¿Qué analicé?
Revisé la información laboral y salarial de **1.470 empleados** de una organización simulada (conjunto IBM HR Analytics), considerando 35 características como su edad, área de trabajo, cargo, nivel jerárquico, años de experiencia, horas extra, salario mensual y si permanecieron o dejaron la empresa.

#### ¿Qué encontré?
Del total analizado, **237 personas dejaron la compañía** (aproximadamente 16 de cada 100 empleados). Quienes salieron ganaban en promedio **\\$4.787 USD** al mes, mientras que quienes permanecieron percibían **\\$6.833 USD**; esta brecha supera los \\$2.000 USD mensuales y es demasiado grande para ser casualidad. También se observa que los empleados con cargos de mayor jerarquía tienden a recibir salarios considerablemente más altos, lo cual refleja la escala salarial interna de la empresa. Adicionalmente, la rotación se concentra con mayor fuerza en colaboradores jóvenes (menores de 30 años), en niveles iniciales y en quienes reportan horas extra.

#### ¿Qué significa?
Analizar un salario promedio general sin separar por cargo, experiencia o condición de salida oculta focos críticos de fuga de talento. Aunque los datos muestran que menores ingresos y menor antigüedad se asocian con una mayor proporción de salidas, esto no significa que el sueldo sea la única causa de renuncia: el tipo de rol, la carga de horas extra y las oportunidades de crecimiento también acompañan estas decisiones.

#### ¿Qué se recomendaría?
1. **Revisar la competitividad salarial** de los cargos iniciales y operativos, donde la brecha frente a quienes permanecen es más visible.
2. **Monitorear las tasas de salida por departamento, grupo de edad y carga de horas extra** de forma periódica, en lugar de mirar únicamente promedios globales.
3. **Diseñar planes de desarrollo y retención temprana** para el talento menor de 30 años y combinar el análisis salarial con encuestas de clima laboral antes de ajustar presupuestos.
"""
        )

    with col_graficos:
        # Visualización 1 de Hallazgos: Ingreso promedio por estado (lenguaje no técnico)
        fig_h1, ax_h1 = plt.subplots(figsize=(5.5, 3.6))
        promedios_estado = (
            df.groupby("Estado_Rotacion")["MonthlyIncome"]
            .mean()
            .reindex(["Permanece", "Se fue"])
        )
        barras1 = ax_h1.bar(
            promedios_estado.index,
            promedios_estado.values,
            color=[COLOR_PERMANECE, COLOR_SE_FUE],
            width=0.52,
        )
        aplicar_estilo_limpio(
            ax_h1,
            "Ingreso mensual promedio según permanencia",
            "Estado del empleado",
            "Ingreso mensual promedio (USD)",
        )
        ax_h1.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
        ax_h1.set_ylim(0, promedios_estado.max() * 1.18)
        for barra in barras1:
            altura = barra.get_height()
            ax_h1.text(
                barra.get_x() + barra.get_width() / 2,
                altura + 150,
                f"${formato_miles(altura)}",
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold",
            )
        plt.tight_layout()
        st.pyplot(fig_h1)
        plt.close(fig_h1)
        st.caption(
            "Quienes dejaron la empresa ganaban en promedio cerca de $2.046 USD menos al mes."
        )

        # Visualización 2 de Hallazgos: Tasa de rotación (%) por grupo de edad
        fig_h2, ax_h2 = plt.subplots(figsize=(5.5, 3.6))
        tasa_edad = (
            df.groupby("Grupo_Edad", observed=True)["Attrition"]
            .apply(lambda s: (s == "Yes").mean() * 100)
        )
        colores_edad = [
            COLOR_SE_FUE if v == tasa_edad.max() else "#95A5A6"
            for v in tasa_edad.values
        ]
        barras2 = ax_h2.bar(
            tasa_edad.index.astype(str),
            tasa_edad.values,
            color=colores_edad,
            width=0.55,
        )
        aplicar_estilo_limpio(
            ax_h2,
            "Porcentaje de empleados que salieron según grupo de edad",
            "Grupo de edad",
            "Porcentaje de salida (%)",
        )
        ax_h2.set_ylim(0, tasa_edad.max() * 1.22)
        for barra in barras2:
            altura = barra.get_height()
            ax_h2.text(
                barra.get_x() + barra.get_width() / 2,
                altura + 0.6,
                f"{altura:.1f} %",
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold",
            )
        plt.tight_layout()
        st.pyplot(fig_h2)
        plt.close(fig_h2)
        st.caption(
            "Uno de cada cuatro colaboradores entre 18 y 30 años dejó la organización."
        )
