"""Client Groq : résumé, quiz et chat via l'API Groq (compatible OpenAI).

La clé API est lue depuis la variable d'environnement GROQ_API_KEY
(fichier .env à la racine du projet). Ne jamais la coder en dur.
"""

import json
import os
import re

from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

_client = None


def is_available() -> bool:
    """True si une clé Groq est configurée."""
    return bool(GROQ_API_KEY)


def get_client():
    """Retourne le client Groq (initialisé une seule fois)."""
    global _client
    if _client is None:
        if not is_available():
            raise RuntimeError(
                "Clé Groq manquante. Créez un fichier .env à la racine avec "
                "GROQ_API_KEY=votre_clé"
            )
        from groq import Groq

        _client = Groq(api_key=GROQ_API_KEY)
    return _client


def chat_completion(messages: list[dict], temperature: float = 0.3,
                    max_tokens: int = 1024) -> str:
    """Appel générique à l'API Groq chat completions."""
    response = get_client().chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content.strip()


def summarize_document(text: str, n_sentences: int = 5) -> list[str]:
    """Résumé du document via Groq. Retourne une liste de phrases."""
    prompt = (
        "Résume le document suivant en français en exactement "
        f"{n_sentences} phrases courtes et claires. "
        "Réponds uniquement avec les phrases du résumé, une par ligne, "
        "sans numérotation ni introduction.\n\n"
        f"DOCUMENT :\n{text[:12000]}"
    )
    result = chat_completion(
        [{"role": "user", "content": prompt}], temperature=0.3, max_tokens=600
    )
    sentences = [s.strip(" -•\t") for s in result.splitlines() if s.strip()]
    return sentences[:n_sentences] if sentences else [result]


def generate_quiz(text: str, n_questions: int = 5) -> list[dict]:
    """Génère un QCM via Groq. Retourne une liste de dicts question/réponse."""
    prompt = (
        "À partir du document suivant, crée un quiz de compréhension en français "
        f"avec exactement {n_questions} questions à réponse courte.\n"
        "Réponds UNIQUEMENT avec un tableau JSON valide de la forme :\n"
        '[{"question": "...", "answer": "..."}, ...]\n'
        "Pas de texte autour, pas de markdown.\n\n"
        f"DOCUMENT :\n{text[:12000]}"
    )
    result = chat_completion(
        [{"role": "user", "content": prompt}], temperature=0.4, max_tokens=1200
    )

    # Extraction robuste du JSON (le modèle peut ajouter du texte ou du ```json)
    match = re.search(r"\[.*\]", result, re.DOTALL)
    if not match:
        return []
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []

    questions = []
    for item in data:
        if isinstance(item, dict) and item.get("question") and item.get("answer"):
            questions.append(
                {
                    "question": str(item["question"]),
                    "answer": str(item["answer"]),
                    "sentence": "",
                }
            )
    return questions[:n_questions]


def ask_groq(question: str, history: list[dict] | None = None,
             system_prompt: str | None = None) -> str:
    """Pose une question à Groq avec historique de conversation.

    history : liste de {"role": "user"|"assistant", "content": str}
    """
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": question})

    return chat_completion(messages, temperature=0.7, max_tokens=1024)
