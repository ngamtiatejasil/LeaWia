from .text_utils import STOPWORDS, normalize_text, split_sentences, word_tokens


def summarize_text(text: str, n_sentences: int = 5) -> list[str]:
    sentences = split_sentences(text)
    if not sentences:
        return []

    word_freq: dict[str, int] = {}
    for sentence in sentences:
        for word in word_tokens(normalize_text(sentence)):
            if len(word) > 3 and word not in STOPWORDS:
                word_freq[word] = word_freq.get(word, 0) + 1

    scored = []
    for idx, sentence in enumerate(sentences):
        words = [w for w in word_tokens(normalize_text(sentence)) if len(w) > 3 and w not in STOPWORDS]
        if not words:
            continue
        score = sum(word_freq.get(w, 0) for w in words) / (len(words) ** 0.5)
        scored.append((score, idx, sentence))

    scored.sort(reverse=True)
    selected = sorted(scored[:n_sentences], key=lambda x: x[1])
    return [s for _, _, s in selected]
