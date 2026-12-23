"""
Script d'entraînement du modèle de prédiction de réussite étudiante.

Le modèle utilise les habitudes et caractéristiques des étudiants du fichier CSV
pour prédire la note d'examen (pourcentage de réussite).
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "datasets" / "student_habits_performance_fr.csv"
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "success_model.joblib"

TARGET = "note_examen"
ID_COLUMN = "identifiant_etudiant"

CATEGORICAL_FEATURES = [
    "genre",
    "emploi_a_temps_partiel",
    "qualite_alimentation",
    "niveau_etudes_parentales",
    "qualite_internet",
    "participation_extrascolaire",
]

NUMERIC_FEATURES = [
    "age",
    "heures_etude_par_jour",
    "heures_reseaux_sociaux",
    "heures_netflix",
    "pourcentage_presence",
    "heures_sommeil",
    "frequence_exercice",
    "note_sante_mentale",
]

FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Fichier de données introuvable : {DATA_PATH}")
    return pd.read_csv(DATA_PATH)


def build_pipeline() -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL_FEATURES,
            ),
            ("num", "passthrough", NUMERIC_FEATURES),
        ]
    )

    model = RandomForestRegressor(
        n_estimators=300,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1,
    )

    return Pipeline(steps=[("preprocessor", preprocessor), ("model", model)])


def main() -> None:
    df = load_data()

    # Suppression des doublons et des lignes incomplètes
    df = df.dropna().drop_duplicates()

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    rmse = mean_squared_error(y_test, y_pred) ** 0.5
    r2 = r2_score(y_test, y_pred)

    print("=== Évaluation du modèle ===")
    print(f"MAE  : {mae:.3f}")
    print(f"RMSE : {rmse:.3f}")
    print(f"R²   : {r2:.3f}")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Modèle sauvegardé dans : {MODEL_PATH}")


if __name__ == "__main__":
    main()
