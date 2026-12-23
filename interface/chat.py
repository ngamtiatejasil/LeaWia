import streamlit as st

from . import groq_client

SYSTEM_PROMPT = (
    "Tu es LeaWiA, un assistant pédagogique bienveillant. "
    "Tu aides les étudiants à comprendre leurs cours, à réviser "
    "et à améliorer leurs résultats. Réponds en français, "
    "de façon claire et concise."
)


def chat_tab():
    st.header("Assistant IA ")
    st.write("Posez vos questions à l'assistant : cours, révision, conseils d'étude...")

    if not groq_client.is_available():
        st.warning(
            "Clé Groq non configurée. Créez un fichier `.env` à la racine du projet "
            "avec `GROQ_API_KEY=votre_clé` puis relancez l'application."
        )
        return

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []

    for message in st.session_state["chat_messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Votre message..."):
        st.session_state["chat_messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("L'assistant réfléchit..."):
                try:
                    history = st.session_state["chat_messages"][:-1]
                    answer = groq_client.ask_groq(
                        prompt, history=history, system_prompt=SYSTEM_PROMPT
                    )
                except Exception as e:
                    answer = f"Erreur lors de l'appel à Groq : {e}"
            st.markdown(answer)

        st.session_state["chat_messages"].append(
            {"role": "assistant", "content": answer}
        )

    if st.button("Effacer la conversation"):
        st.session_state["chat_messages"] = []
        st.rerun()
