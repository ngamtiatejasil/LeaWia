import re
import unicodedata

STOPWORDS = {
    "le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "à", "au", "aux",
    "en", "dans", "sur", "sous", "par", "pour", "avec", "sans", "ce", "cet", "cette",
    "ces", "son", "sa", "ses", "mon", "ma", "mes", "ton", "ta", "tes", "notre", "nos",
    "votre", "vos", "leur", "leurs", "il", "elle", "ils", "elles", "on", "nous", "vous",
    "je", "tu", "me", "te", "se", "ne", "pas", "plus", "moins", "très", "bien", "mal",
    "aussi", "comme", "mais", "donc", "or", "ni", "car", "que", "qui", "quoi", "dont",
    "où", "quand", "comment", "pourquoi", "est", "sont", "était", "étaient", "être",
    "avoir", "avait", "avaient", "fait", "faire", "peut", "peuvent", "doit", "doivent",
    "va", "vont", "aller", "venir", "voir", "savoir", "dire", "dit", "dite", "dits",
}


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?…])\s+|\n+", text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 20]


def word_tokens(sentence: str) -> list[str]:
    return re.findall(r"[a-zA-ZÀ-ÿ']+", sentence)
