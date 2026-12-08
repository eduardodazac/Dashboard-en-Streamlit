# Análisis de Rotación y Retención de Talento (IBM HR Analytics)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://TU-APP-STREAMLIT.streamlit.app)

> **Dashboard publicado en Streamlit Community Cloud:** [https://TU-APP-STREAMLIT.streamlit.app](https://TU-APP-STREAMLIT.streamlit.app) *(reemplazar con tu URL real después de hacer Deploy en `share.streamlit.io`)*

## Descripción del proyecto

Este proyecto transforma el Análisis Exploratorio de Datos (EDA) realizado en la Tarea 3 sobre rotación de personal en un dashboard web interactivo desarrollado con **Python** y **Streamlit**. El propósito principal es comunicar de forma clara, visual y accesible los factores laborales y salariales asociados a la permanencia o salida de los empleados, pensando en una audiencia no técnica como directivos o líderes de talento humano.

Para el análisis se utilizó el conjunto de datos **IBM HR Analytics Employee Attrition & Performance** (`WA_Fn-UseC_-HR-Employee-Attrition.csv`), compuesto por **1.470 registros** y **35 variables** sin valores faltantes. Este dataset fue elegido porque integra información demográfica, salarial, de satisfacción laboral, experiencia y rotación (`Attrition`), permitiendo explorar brechas de compensación y focos de deserción por departamento, edad y carga de trabajo.

A diferencia de un informe estático, el tablero permite filtrar dinámicamente por departamento, estado de rotación, realización de horas extra, rango de edad e ingreso mensual, recalculando automáticamente los indicadores clave, las visualizaciones y las pruebas estadísticas.

## Captura del dashboard

![Captura del dashboard funcionando](captura_dashboard.png)
*(Nota: antes de entregar, guarda tu captura de pantalla con el nombre `captura_dashboard.png` en este repositorio para que se visualice aquí).*

## Hallazgos principales del EDA

1. **Tasa general de rotación:** De los 1.470 empleados analizados, **237 dejaron la compañía (16,1 %)** frente a 1.233 que permanecieron (83,9 %).
2. **Brecha salarial entre grupos:** Quienes salieron percibían en promedio **$4.787 USD** mensuales frente a **$6.833 USD** de quienes permanecieron (diferencia estadísticamente significativa con prueba *t* de Welch, *p* < 0,001, aunque no implica causalidad directa).
3. **Estructura jerárquica e ingresos:** Existe una asociación muy alta entre el nivel del cargo (`JobLevel`) y el ingreso mensual (`MonthlyIncome`), consistente con las escalas salariales de la organización.
4. **Focos de mayor rotación:** Los colaboradores más jóvenes (18 a 30 años), los niveles iniciales y quienes realizan horas extra presentan una proporción más alta de salidas.

## Instalación y ejecución local

Sigue estos pasos para reproducir el proyecto en tu computador:

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/TU-USUARIO/tarea4-hr-attrition.git
   cd tarea4-hr-attrition
   ```

2. **Crear y activar un entorno virtual (recomendado):**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # En Windows: .venv\Scripts\activate
   ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar el dashboard localmente:**
   ```bash
   streamlit run app.py
   ```
   Luego abre en tu navegador la dirección `http://localhost:8501`.

## Créditos académicos

- **Estudiante:** Eduardo Jesus Daza Canizares
- **Curso:** Programación para el análisis de datos (Código 203008069) — Grupo 9
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** Diciembre de 2026

