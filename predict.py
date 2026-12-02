import numpy as np
import onnxruntime as ort

# Variables de entrada en el orden del entrenamiento
FEATURES = [
    "CreditScore",
    "Age",
    "Tenure",
    "Balance",
    "NumOfProducts",
    "HasCrCard",
    "IsActiveMember",
    "EstimatedSalary"
]

# Cargar el modelo ONNX
def load_model(model_path="model.onnx"):
    return ort.InferenceSession(
        model_path,
        providers=["CPUExecutionProvider"]
    )

# Realizar predicciones
def predict(session, data):
    inputs = np.asarray(data, dtype=np.float32)
    inputs = inputs.reshape(-1, len(FEATURES))

    input_name = session.get_inputs()[0].name

    labels, probabilities = session.run(
        None,
        {input_name: inputs}
    )

    return labels, probabilities[:, 1]
