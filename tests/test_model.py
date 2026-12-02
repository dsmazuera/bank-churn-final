
import numpy as np
import pandas as pd

from sklearn.metrics import (
    roc_auc_score,
    f1_score,
    recall_score
)

from predict import load_model, predict, FEATURES


# PRUEBA 1: Validar el funcionamiento del modelo
def test_prediction():

    session = load_model("model.onnx")

    customer = [
        650, 40, 5, 50000, 2, 1, 1, 75000
    ]

    labels, probabilities = predict(session, customer)

    assert labels.shape == (1,)
    assert probabilities.shape == (1,)
    assert labels[0] in [0, 1]
    assert np.isfinite(probabilities[0])
    assert 0 <= probabilities[0] <= 1


# PRUEBA 2: Validar el rendimiento del modelo
def test_model_performance():

    session = load_model("model.onnx")

    data = pd.read_csv("test_data.csv")

    X_test = data[FEATURES].to_numpy(dtype=np.float32)
    y_test = data["Exited"].to_numpy()

    labels, probabilities = predict(session, X_test)

    auc = roc_auc_score(y_test, probabilities)
    f1 = f1_score(y_test, labels)
    recall = recall_score(y_test, labels)

    print(f"AUC: {auc:.4f}")
    print(f"F1-Score: {f1:.4f}")
    print(f"Recall: {recall:.4f}")

    assert auc >= 0.83, "AUC inferior al mínimo"
    assert f1 >= 0.58, "F1-Score inferior al mínimo"
    assert recall >= 0.60, "Recall inferior al mínimo"
