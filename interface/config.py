from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "datasets" / "student_habits_performance_fr.csv"
MODEL_PATH = BASE_DIR / "model" / "success_model.joblib"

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
