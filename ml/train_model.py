import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "ml", "models")

os.makedirs(MODEL_DIR, exist_ok=True)


DATASETS = {
    "engineering": "indian_engineering_placement_2026.csv",
    "mba": "Placement_Data_Full_Class.csv",
    "bba": "bba_placement.csv",
    "bca": "bca_placement.csv",
    "bcom": "bcom_placement.csv",
    "bsc": "bsc_placement.csv",
    "ba": "ba_placement.csv",
    "mca": "mca_placement.csv"
}


def train_model(stream, filename):

    print(f"\nTraining {stream.upper()} model...")

    file_path = os.path.join(DATA_DIR, filename)

    if not os.path.exists(file_path):
        print("Dataset not found:", filename)
        return

    df = pd.read_csv(file_path)

    # Find target column
    target = next(
        (col for col in ["Placement_Status", "status"]
         if col in df.columns),
        None
    )

    if target is None:
        print("Target column missing!")
        return

    # Remove target and unwanted columns
    remove_columns = [
        target,
        "Student_ID",
        "sl_no",
        "salary",
        "Package_LPA"
    ]

    X = df.drop(
        columns=[c for c in remove_columns if c in df.columns]
    )

    y = df[target]

    # Remove missing target rows
    valid_rows = y.notna()
    X = X[valid_rows]
    y = y[valid_rows]

    if y.nunique() < 2:
        print("Dataset needs at least two target classes.")
        return

    # Identify feature types
    numerical_features = X.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_features = X.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # Numerical preprocessing
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    # Categorical preprocessing
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    transformers = []

    if numerical_features:
        transformers.append(
            ("numeric", numeric_pipeline, numerical_features)
        )

    if categorical_features:
        transformers.append(
            ("categorical", categorical_pipeline,
             categorical_features)
        )

    preprocessing = ColumnTransformer(
        transformers=transformers
    )

    # Random Forest model
    model = Pipeline([
        ("preprocessing", preprocessing),
        ("classifier", RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            class_weight="balanced"
        ))
    ])

    # Train-test split
    stratify_value = (
        y if y.value_counts().min() >= 2 else None
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=stratify_value
    )

    # Train
    model.fit(X_train, y_train)

    # Evaluate
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    # Save model and metadata
    model_path = os.path.join(
        MODEL_DIR,
        f"{stream}_model.pkl"
    )

    joblib.dump({
        "model": model,
        "features": X.columns.tolist(),
        "target": target,
        "stream": stream
    }, model_path)

    print("--------------------------------")
    print(f"STREAM: {stream.upper()}")
    print(f"Total Records: {len(df)}")
    print(f"Accuracy: {accuracy:.2%}")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))
    print("Model saved:", model_path)
    print("--------------------------------")


if __name__ == "__main__":

    for stream, filename in DATASETS.items():
        train_model(stream, filename)

    print("\nAll model training completed!")