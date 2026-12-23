import streamlit as st

from . import groq_client
from .document import extract_text_from_file
from .quiz import answers_match, generate_quiz as generate_quiz_local
from .summary import summarize_text as summarize_text_local


def support_tab():
    st.header("Analyse de support et test de compétences")
    st.write("Deposer votre support ici (texte, PDF ou DOCX) Un resume et un QCM sera generes")

    uploaded_file = st.file_uploader("Choisir un fichier", type=["txt", "pdf", "docx"])

    if uploaded_file is not None:
        try:
            text = extract_text_from_file(uploaded_file)
        except Exception as e:
            st.error(f"Erreur lors de la lecture du fichier : {e}")
            return

        st.write(f"Texte extrait : {len(text)} caractères.")

        if st.button("Analyser le document"):
            use_groq = groq_client.is_available()
            if use_groq:
                with st.spinner("Génération du résumé et du QCM via Groq..."):
                    try:
                        summary = groq_client.summarize_document(text, n_sentences=5)
                        quiz = groq_client.generate_quiz(text, n_questions=5)
                    except Exception as e:
                        st.warning(f"Groq indisponible ({e}), repli sur la méthode locale.")
                        use_groq = False
                        summary = summarize_text_local(text, n_sentences=5)
                        quiz = generate_quiz_local(text, n_questions=5)
            else:
                summary = summarize_text_local(text, n_sentences=5)
                quiz = generate_quiz_local(text, n_questions=5)

            if use_groq:
                st.caption("Résumé et QCM générés par Groq (IA).")
            st.session_state["summary"] = summary
            st.session_state["quiz"] = quiz
            st.session_state["answers"] = {}
            for key in list(st.session_state.keys()):
                if key.startswith("answer_") or key in {"score", "corrections"}:
                    del st.session_state[key]

        if "summary" in st.session_state:
            with st.expander("Résumé du document", expanded=True):
                if st.session_state["summary"]:
                    for sentence in st.session_state["summary"]:
                        st.write(f"- {sentence}")
                else:
                    st.write("Impossible de générer un résumé : le texte est trop court ou mal structuré.")

            quiz = st.session_state.get("quiz", [])
            if quiz:
                st.subheader("QCM de compréhension")
                answers = st.session_state.get("answers", {})

                for i, item in enumerate(quiz):
                    st.markdown(f"**Question {i + 1}**")
                    st.write(item["question"])
                    key = f"answer_{i}"
                    answers[key] = st.text_input("Votre réponse", key=key)

                if st.button("Corriger le QCM"):
                    score = 0
                    corrections = []
                    for i, item in enumerate(quiz):
                        user_answer = answers.get(f"answer_{i}", "")
                        correct = answers_match(user_answer, item["answer"])
                        if correct:
                            score += 1
                        corrections.append(
                            {
                                "question": item["question"],
                                "user_answer": user_answer,
                                "expected": item["answer"],
                                "correct": correct,
                            }
                        )

                    st.session_state["score"] = score
                    st.session_state["corrections"] = corrections

                if "score" in st.session_state and "corrections" in st.session_state:
                    total = len(quiz)
                    score = st.session_state["score"]
                    st.success(f"Score : {score}/{total} ({(score / total * 100):.0f} %)")
                    for corr in st.session_state["corrections"]:
                        status = "Bien" if corr["correct"] else "Mal"
                        st.write(f"{status} **Question :** {corr['question']}")
                        st.write(f"   - Votre réponse : {corr['user_answer']}")
                        st.write(f"   - Réponse attendue : {corr['expected']}")
            else:
                st.warning("Aucune question n'a pu être générée à partir de ce document.")
