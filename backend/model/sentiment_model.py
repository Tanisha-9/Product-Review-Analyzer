"""
sentiment_model.py — Sentiment Inference Engine
Wraps both VADER (always-on fallback) and trained TF-IDF + LR model.
Automatically uses the best available model at runtime.
"""

import os
import sys
import logging
from typing import Union

import joblib
import numpy as np

# VADER — rule-based fallback, always available
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Local preprocessing
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data.preprocess import clean_text

logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_model")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")
CLASSIFIER_PATH = os.path.join(MODEL_DIR, "lr_classifier.pkl")


class SentimentModel:
    """
    Multi-strategy sentiment model.
    Priority: Trained TF-IDF + LR model → VADER fallback.
    """

    def __init__(self):
        self.vader = SentimentIntensityAnalyzer()
        self._vectorizer = None
        self._classifier = None
        self._model_loaded = False
        self._try_load_trained_model()

    def _try_load_trained_model(self):
        """Attempt to load trained TF-IDF + Logistic Regression model."""
        if os.path.exists(VECTORIZER_PATH) and os.path.exists(CLASSIFIER_PATH):
            try:
                self._vectorizer = joblib.load(VECTORIZER_PATH)
                self._classifier = joblib.load(CLASSIFIER_PATH)
                self._model_loaded = True
                logger.info("[SentimentModel] Trained ML model loaded successfully.")
            except Exception as e:
                logger.warning(f"[SentimentModel] Could not load trained model: {e}. Using VADER.")
        else:
            logger.info("[SentimentModel] No trained model found. Using VADER rule-based model.")

    @property
    def model_type(self) -> str:
        return "TF-IDF + Logistic Regression" if self._model_loaded else "VADER (rule-based)"

    def _predict_vader(self, text: str) -> dict:
        """Predict sentiment using VADER."""
        scores = self.vader.polarity_scores(text)
        compound = scores["compound"]

        if compound >= 0.05:
            label = "positive"
            confidence = min(0.5 + compound * 0.5, 0.99)
        elif compound <= -0.05:
            label = "negative"
            confidence = min(0.5 + abs(compound) * 0.5, 0.99)
        else:
            label = "neutral"
            confidence = 0.5 + (0.05 - abs(compound)) * 2

        return {
            "label": label,
            "confidence": round(float(confidence), 4),
            "sentiment_score": round(float(compound), 4),
            "scores": {
                "positive": round(scores["pos"], 4),
                "negative": round(scores["neg"], 4),
                "neutral": round(scores["neu"], 4),
            },
            "model_used": "VADER",
        }

    def _predict_ml(self, text: str) -> dict:
        """Predict sentiment using trained TF-IDF + LR model."""
        cleaned = clean_text(text, remove_stops=True)
        vec = self._vectorizer.transform([cleaned])
        label_int = self._classifier.predict(vec)[0]
        proba = self._classifier.predict_proba(vec)[0]

        label = "positive" if label_int == 1 else "negative"
        confidence = float(max(proba))

        # Compute a sentiment score in [-1, 1] range
        pos_prob = float(proba[1]) if len(proba) > 1 else float(proba[0])
        sentiment_score = (pos_prob - 0.5) * 2  # scale to [-1, 1]

        # Get VADER scores as supplemental aspect info
        vader_raw = self.vader.polarity_scores(text)

        return {
            "label": label,
            "confidence": round(confidence, 4),
            "sentiment_score": round(sentiment_score, 4),
            "scores": {
                "positive": round(float(proba[1]) if len(proba) > 1 else pos_prob, 4),
                "negative": round(float(proba[0]), 4),
                "neutral": round(vader_raw["neu"], 4),
            },
            "model_used": "TF-IDF + Logistic Regression",
        }

    def predict(self, text: str) -> dict:
        """
        Predict sentiment for a single review text.

        Args:
            text: Raw review text (will be cleaned internally)

        Returns:
            dict with keys: label, confidence, sentiment_score, scores, model_used
        """
        if not text or not text.strip():
            return {
                "label": "neutral",
                "confidence": 0.5,
                "sentiment_score": 0.0,
                "scores": {"positive": 0.33, "negative": 0.33, "neutral": 0.34},
                "model_used": self.model_type,
            }

        if self._model_loaded:
            return self._predict_ml(text)
        return self._predict_vader(text)

    def batch_predict(self, texts: list) -> list:
        """
        Predict sentiment for a list of reviews.

        Args:
            texts: List of raw review texts

        Returns:
            List of prediction dicts
        """
        return [self.predict(t) for t in texts]

    def analyze_aspects(self, text: str) -> dict:
        """
        Aspect-level sentiment analysis using keyword matching + VADER.
        Returns sentiment for common product aspects.
        """
        aspect_keywords = {
            "sound_quality": ["sound", "audio", "bass", "treble", "clarity", "noise", "music"],
            "battery": ["battery", "charge", "charging", "power", "last", "life"],
            "build_quality": ["build", "material", "quality", "cheap", "durable", "flimsy", "sturdy"],
            "shipping": ["shipping", "delivery", "arrived", "package", "box", "transit"],
            "customer_support": ["support", "customer service", "refund", "return", "response"],
            "value": ["price", "value", "worth", "expensive", "cheap", "cost", "money"],
            "ease_of_use": ["easy", "simple", "setup", "install", "configure", "complicated"],
        }

        text_lower = text.lower()
        aspect_results = {}

        for aspect, keywords in aspect_keywords.items():
            # Find sentences containing this aspect's keywords
            sentences = text.split('.')
            relevant = [s for s in sentences if any(kw in s.lower() for kw in keywords)]

            if relevant:
                combined = ' '.join(relevant)
                score = self.vader.polarity_scores(combined)["compound"]
                if score >= 0.05:
                    aspect_results[aspect] = "positive"
                elif score <= -0.05:
                    aspect_results[aspect] = "negative"
                else:
                    aspect_results[aspect] = "neutral"

        return aspect_results

    def get_status(self) -> dict:
        """Return current model status information."""
        return {
            "model_loaded": self._model_loaded,
            "model_type": self.model_type,
            "model_path": MODEL_DIR if self._model_loaded else None,
            "vader_available": True,
        }


if __name__ == "__main__":
    model = SentimentModel()
    print(f"Model type: {model.model_type}")

    test_reviews = [
        "This product is absolutely amazing! Best purchase ever.",
        "Terrible quality. Broke after one week. Complete waste of money.",
        "It's okay, nothing special. Does the job I suppose.",
    ]

    for review in test_reviews:
        result = model.predict(review)
        print(f"\nReview: {review[:60]}...")
        print(f"Label: {result['label']} | Confidence: {result['confidence']:.2%} | Score: {result['sentiment_score']:.3f}")
