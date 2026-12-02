import os
import json
from datetime import datetime, timezone
from google.cloud import storage
from google.api_core.exceptions import PreconditionFailed, NotFound

BUCKET_NAME = "bank-churn-final"

def save_prediction(data, prediction, probability):

    environment = os.getenv("ENVIRONMENT", "dev")

    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)

    blob = bucket.blob(
        f"predictions/predicciones_{environment}.txt"
    )

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": environment,
        "model_version": os.getenv("MODEL_VERSION", "v1"),
        "input": data,
        "prediction": int(prediction),
        "probability": float(probability)
    }

    line = json.dumps(record) + "\n"

    # Agregar la predicción sin perder registros anteriores
    for _ in range(5):
        try:
            blob.reload()
            generation = blob.generation
            previous = blob.download_as_text(
                if_generation_match=generation
            )
        except NotFound:
            generation = 0
            previous = ""
        except PreconditionFailed:
            continue

        try:
            blob.upload_from_string(
                previous + line,
                content_type="text/plain",
                if_generation_match=generation
            )
            return
        except PreconditionFailed:
            continue

    raise RuntimeError("No se pudo guardar la predicción")
