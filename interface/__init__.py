import streamlit as st

from .chat import chat_tab
from .prediction import prediction_tab
from .support import support_tab


def main():
    st.set_page_config(page_title="LeaWiA", layout="wide")
    st.title("LeaWiA: Apprendre avec l'IA ")
    st.subheader("Estimation de votre pourcentage de réussite")

    tab1, tab2, tab3 = st.tabs(["Prédiction", "Analyse de support", "Assistant IA"])
    with tab1:
        prediction_tab()
    with tab2:
        support_tab()
    with tab3:
        chat_tab()


if __name__ == "__main__":
    main()
