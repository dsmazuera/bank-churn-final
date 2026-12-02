
import os
import json
import pandas as pd
import streamlit as st
import altair as alt

from google.cloud import storage
from google.api_core.exceptions import NotFound
from predict import load_model, predict, FEATURES
from storage import save_prediction

# Configuración del ambiente
ENVIRONMENT = os.getenv("ENVIRONMENT", "dev")
MODEL_VERSION = os.getenv("MODEL_VERSION", "v1")
BUCKET_NAME = "bank-churn-final"

st.set_page_config(
    page_title="Bank Churn Analytics",
    page_icon="🏦",
    layout="wide"
)

# Diseño visual HTML y CSS
st.markdown("""
<style>
    .stApp {
        background-color: #f1f5f9;
        color: #142b46;
    }

    .header {
        background: linear-gradient(120deg, #142b46, #245580);
        padding: 30px;
        border-radius: 15px;
        color: white;
        margin-bottom: 25px;
    }

    .header h1 {
        color: white;
        margin: 0;
    }

    .header p {
        color: #dbeafe;
        margin-top: 8px;
    }

    .environment {
        display: inline-block;
        background-color: #ffffff25;
        padding: 7px 15px;
        border-radius: 8px;
        margin-top: 10px;
    }

    .stButton > button,
    .stFormSubmitButton > button {
        background-color: #245580;
        color: white;
        border-radius: 8px;
        width: 100%;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    .footer {
        text-align: center;
        color: #64748b;
        padding: 25px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

# Encabezado
st.markdown(f"""
<div class="header">
    <h1>Bank Churn Analytics</h1>
    <p>Sistema de predicción de abandono de clientes bancarios</p>
    <div class="environment">
        Ambiente: {ENVIRONMENT.upper()} |
        Modelo: {MODEL_VERSION.upper()} |
        Random Forest
    </div>
</div>
""", unsafe_allow_html=True)

# Cargar modelo ONNX
@st.cache_resource
def get_model():
    return load_model("model.onnx")

session = get_model()

# Secciones de la aplicación
tab1, tab2 = st.tabs([
    "Nueva predicción",
    "Historial de predicciones"
])

# SECCIÓN 1: PREDICCIÓN
with tab1:

    st.subheader("Información del cliente")

    with st.form("prediction_form"):

        col1, col2 = st.columns(2)

        with col1:
            credit_score = st.number_input(
                "Puntaje crediticio", 350, 850, 650
            )

            age = st.number_input(
                "Edad", 18, 100, 40
            )

            tenure = st.slider(
                "Antigüedad en el banco (años)", 0, 10, 5
            )

            balance = st.number_input(
                "Saldo bancario", min_value=0.0,
                value=50000.0
            )

        with col2:
            products = st.selectbox(
                "Número de productos", [1, 2, 3, 4]
            )

            salary = st.number_input(
                "Salario estimado", min_value=0.0,
                value=75000.0
            )

            credit_card = st.checkbox(
                "Tiene tarjeta de crédito", value=True
            )

            active = st.checkbox(
                "Es cliente activo", value=True
            )

        submitted = st.form_submit_button(
            "Realizar predicción"
        )

    if submitted:

        values = [
            credit_score,
            age,
            tenure,
            balance,
            products,
            int(credit_card),
            int(active),
            salary
        ]

        labels, probabilities = predict(session, values)

        prediction = int(labels[0])
        probability = float(probabilities[0])

        st.subheader("Resultado de la predicción")

        col1, col2 = st.columns(2)

        col1.metric(
            "Probabilidad estimada de abandono",
            f"{probability:.2%}"
        )

        col2.metric(
            "Clasificación",
            "Abandono" if prediction == 1 else "Permanencia"
        )

        st.progress(probability)

        if prediction == 1:
            st.warning(
                "El modelo identifica riesgo de abandono."
            )
        else:
            st.success(
                "El modelo predice que el cliente permanecerá."
            )

        # Guardar predicción en Google Cloud
        try:
            data = dict(zip(FEATURES, values))

            save_prediction(
                data, prediction, probability
            )

            st.success("Predicción guardada correctamente.")

        except Exception:
            st.error(
                "No fue posible guardar la predicción."
            )

# SECCIÓN 2: HISTORIAL
with tab2:

    st.subheader("Historial del ambiente " + ENVIRONMENT.upper())

    try:
        client = storage.Client()
        bucket = client.bucket(BUCKET_NAME)

        blob = bucket.blob(
            f"predictions/predicciones_{ENVIRONMENT}.txt"
        )

        content = blob.download_as_text()

        records = [
            json.loads(line)
            for line in content.splitlines()
            if line.strip()
        ]

        history = pd.DataFrame(records)

        if not history.empty:

            total = len(history)
            churn = int(history["prediction"].sum())
            retained = total - churn

            col1, col2, col3 = st.columns(3)

            col1.metric("Total predicciones", total)
            col2.metric("Abandono", churn)
            col3.metric("Permanencia", retained) 
            
            st.markdown("""
                <style>
                [data-testid="stMetric"]:has(
                    [data-testid="stMetricLabel"]
                ) {
                    color: #142B45;
                }

                [data-testid="stColumn"]:nth-child(2)
                [data-testid="stMetric"] p,
                [data-testid="stColumn"]:nth-child(2)
                [data-testid="stMetricValue"] {
                    color: #C83E4D !important;
                }

                [data-testid="stColumn"]:nth-child(3)
                [data-testid="stMetric"] p,
                [data-testid="stColumn"]:nth-child(3)
                [data-testid="stMetricValue"] {
                    color: #16845B !important;
                }
                </style>
            """, unsafe_allow_html=True)


            st.subheader("Distribución de resultados")

            
            chart_df = pd.DataFrame({
                "Resultado": ["Abandono", "Permanencia"],
                "Cantidad": [churn, retained]
            })

            chart = alt.Chart(chart_df).mark_bar(size=100).encode(
                x=alt.X("Resultado:N", title=None,
                        axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Cantidad:Q", title="Predicciones"),
                color=alt.Color(
                    "Resultado:N",
                    scale=alt.Scale(
                        domain=["Abandono", "Permanencia"],
                        range=["#C83E4D", "#16845B"]
                    ),
                    legend=None
                ),
                tooltip=["Resultado", "Cantidad"]
            )

            st.altair_chart(chart.properties(height=350),
                            use_container_width=True)


            # Preparar tabla
            history["Resultado"] = history["prediction"].map({
                0: "Permanencia",
                1: "Abandono"
            })

            history["Probabilidad"] = history["probability"].map(
                lambda x: f"{x:.2%}"
            )

            table = history[[
                "timestamp",
                "environment",
                "model_version",
                "Resultado",
                "Probabilidad"
            ]].copy()

            table.columns = [
                "Fecha y hora (UTC)",
                "Ambiente",
                "Modelo",
                "Resultado",
                "Probabilidad"
            ]

            st.dataframe(
                table.iloc[::-1],
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Descargar historial CSV",
                table.to_csv(index=False),
                file_name=f"historial_{ENVIRONMENT}.csv",
                mime="text/csv"
            )

        else:
            st.info("Todavía no hay predicciones registradas.")

    except NotFound:
        st.info("Todavía no hay predicciones registradas.")

    except Exception:
        st.error("No fue posible consultar el historial.")

# Pie de página
st.markdown("""
<div class="footer">
    Bank Churn Analytics · Proyecto académico MLOps<br>
    GitHub Actions | ONNX | Docker | Google Cloud<br>
    Utilizar únicamente datos de demostración.
</div>
""", unsafe_allow_html=True)
