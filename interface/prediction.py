import joblib
import pandas as pd
import streamlit as st

from .config import CATEGORICAL_FEATURES, DATA_PATH, FEATURES, MODEL_PATH


@st.cache_resource
def load_model():
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_categories() -> dict[str, list[str]]:
    if not DATA_PATH.exists():
        return {col: [] for col in CATEGORICAL_FEATURES}
    df = pd.read_csv(DATA_PATH)
    return {col: sorted(df[col].dropna().unique().tolist()) for col in CATEGORICAL_FEATURES}


def prediction_tab():
    st.header("Estimation du pourcentage de réussite")
    st.write("Renseignez vos informations quotidiennes pour estimer votre note")

    try:
        model = load_model()
    except Exception as e:
        st.error(f"Impossible de charger le modèle : {e}")
        st.info("Vérifiez que les versions de requirements.txt correspondent à celles utilisées pour entraîner le modèle.")
        return
    if model is None:
        st.error("Modèle introuvable. Exécutez d'abord `python train_model.py`.")
        return

    categories = load_categories()

    with st.form("prediction_form"):
        col1, col2 = st.columns(2)

        with col1:
            age = st.number_input("Âge", min_value=15, max_value=40, value=20)
            genre = st.selectbox("Genre", categories.get("genre", ["Femme", "Homme", "Autre"]))
            heures_etude = st.number_input("Heures d'étude par jour", min_value=0.0, max_value=16.0, value=2.0, step=0.1)
            heures_reseaux = st.number_input("Heures de réseaux sociaux par jour", min_value=0.0, max_value=16.0, value=2.0, step=0.1)
            heures_netflix = st.number_input("Heures de cinema par jour", min_value=0.0, max_value=16.0, value=1.0, step=0.1)
            emploi = st.selectbox("Emploi à temps partiel", categories.get("emploi_a_temps_partiel", ["Non", "Oui"]))
            presence = st.number_input("Pourcentage de présence en cours", min_value=0.0, max_value=100.0, value=80.0, step=0.1)
            sommeil = st.number_input("Heures de sommeil", min_value=3.0, max_value=12.0, value=7.0, step=0.1)

        with col2:
            qualite_alimentation = st.selectbox("Qualité de l'alimentation", categories.get("qualite_alimentation", ["Mauvaise", "Moyenne", "Bonne"]))
            frequence_exercice = st.number_input("Fréquence d'exercice", min_value=0, max_value=10, value=3)
            niveau_etudes = st.selectbox("Niveau d'études parentales", categories.get("niveau_etudes_parentales", ["Aucun", "Lycee", "Licence", "Master"]))
            qualite_internet = st.selectbox("Qualité de l'internet", categories.get("qualite_internet", ["Mauvaise", "Moyenne", "Bonne"]))
            sante_mentale = st.number_input("Note de santé mentale", min_value=0, max_value=10, value=5)
            participation = st.selectbox("Participation extrascolaire", categories.get("participation_extrascolaire", ["Non", "Oui"]))

        submitted = st.form_submit_button("Estimer la réussite")

    if submitted:
        input_data = pd.DataFrame(
            [
                {
                    "age": age,
                    "genre": genre,
                    "heures_etude_par_jour": heures_etude,
                    "heures_reseaux_sociaux": heures_reseaux,
                    "heures_netflix": heures_netflix,
                    "emploi_a_temps_partiel": emploi,
                    "pourcentage_presence": presence,
                    "heures_sommeil": sommeil,
                    "qualite_alimentation": qualite_alimentation,
                    "frequence_exercice": frequence_exercice,
                    "niveau_etudes_parentales": niveau_etudes,
                    "qualite_internet": qualite_internet,
                    "note_sante_mentale": sante_mentale,
                    "participation_extrascolaire": participation,
                }
            ],
            columns=FEATURES,
        )

        prediction = float(model.predict(input_data)[0])
        prediction = max(0.0, min(100.0, prediction))

        st.success(f"Pourcentage de réussite estimé : **{prediction:.1f} %**")
        st.progress(int(prediction))

        if prediction >= 70:
            st.info("Profil plutôt favorable à la réussite.")
        elif prediction >= 50:
            st.warning("Résultats moyens : des ajustements peuvent améliorer la performance.")
        else:
            st.error("Risque élevé d'échec : un accompagnement est recommandé.")
