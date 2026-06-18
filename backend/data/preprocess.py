"""
preprocess.py — Text Preprocessing Pipeline
Cleans raw Amazon review text for ML model input.
"""

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

# Download required NLTK resources on first import
def _ensure_nltk_data():
    for resource in ['stopwords', 'punkt']:
        try:
            nltk.data.find(f'tokenizers/{resource}' if resource == 'punkt' else f'corpora/{resource}')
        except LookupError:
            nltk.download(resource, quiet=True)

_ensure_nltk_data()

_stop_words = set(stopwords.words('english'))
# Keep sentiment-useful words even though they're "stop words"
_keep_words = {'not', 'no', 'never', 'very', 'too', 'so', 'but', 'however'}
_stop_words -= _keep_words

_stemmer = PorterStemmer()


def remove_html_tags(text: str) -> str:
    """Strip HTML tags from review text."""
    return re.sub(r'<[^>]+>', ' ', text)


def remove_urls(text: str) -> str:
    """Remove URLs."""
    return re.sub(r'http\S+|www\S+', ' ', text)


def expand_contractions(text: str) -> str:
    """Expand common English contractions."""
    contractions = {
        "won't": "will not", "can't": "cannot", "n't": " not",
        "'re": " are", "'s": " is", "'d": " would",
        "'ll": " will", "'ve": " have", "'m": " am"
    }
    for pattern, replacement in contractions.items():
        text = text.replace(pattern, replacement)
    return text


def clean_text(text: str, remove_stops: bool = True, stem: bool = False) -> str:
    """
    Full cleaning pipeline for review text.

    Args:
        text: Raw review text
        remove_stops: Whether to remove stop words
        stem: Whether to apply Porter stemming

    Returns:
        Cleaned text string
    """
    if not isinstance(text, str) or not text.strip():
        return ""

    text = text.lower()
    text = remove_html_tags(text)
    text = remove_urls(text)
    text = expand_contractions(text)

    # Remove special characters but keep spaces and apostrophes
    text = re.sub(r"[^a-zA-Z\s']", ' ', text)

    # Tokenize
    tokens = text.split()

    # Remove stop words (optional)
    if remove_stops:
        tokens = [t for t in tokens if t not in _stop_words and len(t) > 1]

    # Stem (optional)
    if stem:
        tokens = [_stemmer.stem(t) for t in tokens]

    return ' '.join(tokens)


def clean_batch(texts: list, remove_stops: bool = True, stem: bool = False) -> list:
    """Clean a batch of review texts."""
    return [clean_text(t, remove_stops, stem) for t in texts]


if __name__ == "__main__":
    sample = "This product is <b>absolutely amazing</b>! Won't go back to my old headphones. https://example.com"
    print("Original:", sample)
    print("Cleaned: ", clean_text(sample))
