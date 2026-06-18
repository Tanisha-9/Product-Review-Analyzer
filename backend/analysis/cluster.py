"""
cluster.py — Problem Clustering Engine
Uses KMeans + TF-IDF to group negative reviews into problem categories.
Also provides topic extraction and cluster labeling.
"""

import os
import sys
import logging
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data.preprocess import clean_text

logger = logging.getLogger(__name__)

# Pre-defined topic labels based on keyword matching
TOPIC_KEYWORDS = {
    "Build Quality & Durability": ["broke", "break", "crack", "peel", "flimsy", "cheap", "fell apart", "plastic", "material", "durable"],
    "Battery & Power": ["battery", "charge", "charging", "dies", "drain", "power", "plugged"],
    "Software & Connectivity": ["app", "bluetooth", "wifi", "connect", "disconnect", "crash", "software", "bug", "update"],
    "Performance Issues": ["slow", "lag", "performance", "inaccurate", "wrong", "unreliable", "inconsistent"],
    "Safety Concerns": ["hot", "overheat", "burn", "fire", "smoke", "surge", "chemical", "smell", "toxic"],
    "Shipping & Packaging": ["damaged", "broken box", "missing parts", "wrong item", "shipping", "delivery"],
    "Customer Support": ["support", "service", "refund", "return", "response", "warranty", "ignored"],
    "Value & Pricing": ["expensive", "overpriced", "not worth", "waste of money", "rip off", "cheap"],
    "Design & Comfort": ["uncomfortable", "fit", "size", "design", "ergonomic", "awkward", "heavy"],
    "Accuracy & Sensors": ["inaccurate", "wrong reading", "sensor", "gps", "heart rate", "calibration"],
}


class ProblemClusterer:
    """
    Clusters negative reviews into problem categories using TF-IDF + KMeans.
    Falls back to keyword-based labeling for interpretability.
    """

    def __init__(self, n_clusters: int = 8):
        self.n_clusters = n_clusters
        self._vectorizer = TfidfVectorizer(
            max_features=500,
            ngram_range=(1, 2),
            min_df=1,
            stop_words='english',
        )
        self._kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self._is_fitted = False
        self._cluster_labels = {}

    def fit(self, texts: list[str]) -> "ProblemClusterer":
        """
        Fit the clustering model on negative review texts.

        Args:
            texts: List of negative review text strings

        Returns:
            self
        """
        if len(texts) < self.n_clusters:
            logger.warning(f"Not enough samples ({len(texts)}) for {self.n_clusters} clusters.")
            self.n_clusters = max(2, len(texts) // 2)
            self._kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)

        cleaned = [clean_text(t) for t in texts]
        X = self._vectorizer.fit_transform(cleaned)
        self._kmeans.fit(X)
        self._is_fitted = True

        # Label each cluster
        self._label_clusters(cleaned, X)
        logger.info(f"[Clusterer] Fitted with {self.n_clusters} clusters on {len(texts)} texts.")
        return self

    def _label_clusters(self, texts: list[str], X):
        """Assign human-readable labels to each cluster using top TF-IDF terms."""
        feature_names = self._vectorizer.get_feature_names_out()
        cluster_assignments = self._kmeans.labels_

        for cluster_id in range(self.n_clusters):
            # Get texts in this cluster
            cluster_indices = np.where(cluster_assignments == cluster_id)[0]
            cluster_texts = [texts[i] for i in cluster_indices]
            combined = ' '.join(cluster_texts)

            # Find best matching topic label via keyword overlap
            best_label = "General Complaint"
            best_score = 0
            for label, keywords in TOPIC_KEYWORDS.items():
                score = sum(1 for kw in keywords if kw in combined.lower())
                if score > best_score:
                    best_score = score
                    best_label = label

            # Get top terms from cluster centroid
            centroid = self._kmeans.cluster_centers_[cluster_id]
            top_indices = centroid.argsort()[-5:][::-1]
            top_terms = [feature_names[i] for i in top_indices]

            self._cluster_labels[cluster_id] = {
                "label": best_label,
                "top_terms": top_terms,
                "size": len(cluster_indices),
            }

    def predict(self, texts: list[str]) -> list[int]:
        """Predict cluster assignments for new texts."""
        if not self._is_fitted:
            raise RuntimeError("Clusterer must be fitted before predicting.")
        cleaned = [clean_text(t) for t in texts]
        X = self._vectorizer.transform(cleaned)
        return self._kmeans.predict(X).tolist()

    def get_cluster_summary(self, texts: list[str]) -> list[dict]:
        """
        Get a summary of problem clusters from a set of texts.

        Args:
            texts: List of negative review texts

        Returns:
            List of cluster summary dicts
        """
        if not texts:
            return []

        if not self._is_fitted:
            self.fit(texts)

        total = len(texts)
        summary = []

        for cluster_id, info in self._cluster_labels.items():
            pct = round((info["size"] / total) * 100, 1) if total > 0 else 0
            summary.append({
                "cluster_id": cluster_id,
                "label": info["label"],
                "count": info["size"],
                "percentage": pct,
                "top_terms": info["top_terms"],
            })

        # Sort by count descending
        summary.sort(key=lambda x: x["count"], reverse=True)
        return summary

    @staticmethod
    def keyword_cluster(text: str) -> str:
        """
        Fast keyword-based clustering for a single review.
        Used when ML model isn't fitted.

        Args:
            text: Review text

        Returns:
            Best matching cluster label
        """
        text_lower = text.lower()
        best_label = "General Complaint"
        best_score = 0

        for label, keywords in TOPIC_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > best_score:
                best_score = score
                best_label = label

        return best_label


if __name__ == "__main__":
    negative_texts = [
        "The battery drains so fast. Charges slowly too.",
        "App keeps crashing. Bluetooth disconnects constantly.",
        "Broke after one week. Terrible build quality.",
        "Overheating badly. Gets very hot during use.",
        "Customer support never responded. No refund offered.",
        "GPS is completely inaccurate. Heart rate wrong by 40bpm.",
        "Terrible smell. Chemical odor that won't go away.",
        "Way too expensive for such poor quality.",
    ]

    clusterer = ProblemClusterer(n_clusters=4)
    summary = clusterer.get_cluster_summary(negative_texts)

    print("Problem Clusters:")
    for cluster in summary:
        print(f"  {cluster['label']}: {cluster['count']} reviews ({cluster['percentage']}%)")
        print(f"    Top terms: {', '.join(cluster['top_terms'])}")
