import os
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")

SUPPORTED_STREAMS = {
    "engineering",
    "mba",
    "ba",
    "bba",
    "bca",
    "bcom",
    "bsc",
    "mca"
}


def predict_placement(stream, student_data):

    if not isinstance(stream, str):
        raise ValueError("Invalid stream.")

    stream = stream.lower().strip()

    if stream not in SUPPORTED_STREAMS:
        raise ValueError("Unsupported stream.")

    model_path = os.path.join(
        MODEL_DIR,
        f"{stream}_model.pkl"
    )

    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Model not found for stream: {stream}"
        )

    if not isinstance(student_data, dict):
        raise ValueError("Student data must be a dictionary.")

    saved_data = joblib.load(model_path)

    model = saved_data["model"]
    features = saved_data["features"]

    missing_features = [
        feature for feature in features
        if feature not in student_data
        or student_data[feature] is None
        or str(student_data[feature]).strip() == ""
    ]

    if missing_features:
        raise ValueError(
            "Missing required fields: "
            + ", ".join(missing_features)
        )

    student_df = pd.DataFrame(
        [{feature: student_data[feature] for feature in features}]
    )

    prediction = model.predict(student_df)[0]

    probabilities = model.predict_proba(student_df)[0]

    confidence = float(max(probabilities) * 100)

    return {
        "stream": stream,
        "prediction": str(prediction),
        "confidence": round(confidence, 2)
    }


def predict(data):

    if not isinstance(data, dict):
        raise ValueError("Invalid prediction data.")

    stream = data.get("stream")

    if not stream:
        raise ValueError("Stream is required.")

    student_data = data.get("student_data")

    if not isinstance(student_data, dict):
        raise ValueError("Student details are required.")

    return predict_placement(stream, student_data)