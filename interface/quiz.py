import re
from difflib import SequenceMatcher

from .text_utils import STOPWORDS, normalize_text, split_sentences, word_tokens


def generate_quiz(text: str, n_questions: int = 5) -> list[dict]:
    sentences = split_sentences(text)
    candidates = []

    word_freq: dict[str, int] = {}
    for sentence in sentences:
        for word in word_tokens(normalize_text(sentence)):
            if len(word) > 4 and word not in STOPWORDS:
                word_freq[word] = word_freq.get(word, 0) + 1

    for idx, sentence in enumerate(sentences):
        tokens = word_tokens(sentence)
        if not (8 <= len(tokens) <= 35):
            continue

        keyword = None
        best_score = -1
        for token in tokens:
            norm = normalize_text(token)
            if len(norm) < 5 or norm in STOPWORDS:
                continue
            score = word_freq.get(norm, 0) * len(norm)
            if score > best_score:
                best_score = score
                keyword = token

        if keyword:
            candidates.append((best_score, idx, sentence, keyword))

    candidates.sort(reverse=True)
    questions = []
    used_keywords = set()

    for _, _, sentence, keyword in candidates:
        if keyword.lower() in used_keywords:
            continue
        used_keywords.add(keyword.lower())

        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        blank_sentence = pattern.sub("_____", sentence, count=1)
        questions.append(
            {
                "question": f"Complétez la phrase : {blank_sentence}",
                "answer": keyword,
                "sentence": sentence,
            }
        )
        if len(questions) >= n_questions:
            break

    return questions


def answers_match(user_answer: str, expected: str) -> bool:
    user_norm = normalize_text(user_answer)
    expected_norm = normalize_text(expected)
    if not user_norm or not expected_norm:
        return False
    if user_norm == expected_norm:
        return True
    if expected_norm in user_norm or user_norm in expected_norm:
        return True
    return SequenceMatcher(None, user_norm, expected_norm).ratio() >= 0.75
