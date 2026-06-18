"""
train.py — Model Training Script
Trains a TF-IDF + Logistic Regression sentiment classifier on Amazon reviews.

Usage:
    python train.py                     # Train with default settings
    python train.py --sample 20000      # Smaller sample for faster training
    python train.py --evaluate          # Train and show evaluation metrics
"""

import argparse
import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score,
    recall_score, confusion_matrix, classification_report
)
from sklearn.pipeline import Pipeline

# Paths
BACKEND_DIR = Path(__file__).parent.parent
DATA_FILE = BACKEND_DIR / "data" / "amazon_reviews_sample.csv"
MODEL_DIR = Path(__file__).parent / "saved_model"
VECTORIZER_PATH = MODEL_DIR / "tfidf_vectorizer.pkl"
CLASSIFIER_PATH = MODEL_DIR / "lr_classifier.pkl"
METRICS_PATH = MODEL_DIR / "training_metrics.json"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

sys.path.append(str(BACKEND_DIR))
from data.preprocess import clean_batch
from data.download_dataset import download_and_sample


def load_or_download_data(sample_per_class: int) -> pd.DataFrame:
    """Load dataset from disk or download if not available."""
    if DATA_FILE.exists():
        logger.info(f"Loading existing dataset from {DATA_FILE}")
        df = pd.read_csv(DATA_FILE)
        # Re-sample if needed
        if len(df) > sample_per_class * 2:
            pos = df[df["label"] == 1].sample(n=sample_per_class, random_state=42)
            neg = df[df["label"] == 0].sample(n=sample_per_class, random_state=42)
            df = pd.concat([pos, neg]).sample(frac=1, random_state=42).reset_index(drop=True)
    else:
        logger.info("Dataset not found. Downloading...")
        df = download_and_sample(sample_per_class)

    logger.info(f"Dataset shape: {df.shape}")
    logger.info(f"Label distribution:\n{df['label'].value_counts()}")
    return df


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean text data."""
    logger.info("Preprocessing text...")
    df = df.dropna(subset=["text"]).copy()
    df["text"] = df["text"].astype(str)
    df["cleaned_text"] = clean_batch(df["text"].tolist(), remove_stops=True, stem=False)
    df = df[df["cleaned_text"].str.len() > 5]
    logger.info(f"Preprocessed {len(df)} reviews.")
    return df


def build_model() -> Pipeline:
    """Build TF-IDF + Logistic Regression pipeline."""
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=50_000,      # Top 50k features
            ngram_range=(1, 2),       # Unigrams and bigrams
            min_df=2,                 # Ignore very rare terms
            max_df=0.95,              # Ignore very common terms
            sublinear_tf=True,        # Log normalization for TF
            analyzer="word",
        )),
        ("clf", LogisticRegression(
            C=1.0,                    # Regularization strength
            max_iter=1000,
            solver="lbfgs",
            multi_class="auto",
            class_weight="balanced",  # Handle class imbalance
            random_state=42,
            n_jobs=-1,
        )),
    ])


def evaluate_model(pipeline, X_test, y_test) -> dict:
    """Compute comprehensive evaluation metrics."""
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "f1_score": round(f1_score(y_test, y_pred, average="weighted"), 4),
        "precision": round(precision_score(y_test, y_pred, average="weighted"), 4),
        "recall": round(recall_score(y_test, y_pred, average="weighted"), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "report": classification_report(y_test, y_pred, target_names=["Negative", "Positive"]),
    }

    logger.info("\n" + "="*60)
    logger.info("MODEL EVALUATION RESULTS")
    logger.info("="*60)
    logger.info(f"Accuracy:  {metrics['accuracy']:.2%}")
    logger.info(f"F1 Score:  {metrics['f1_score']:.2%}")
    logger.info(f"Precision: {metrics['precision']:.2%}")
    logger.info(f"Recall:    {metrics['recall']:.2%}")
    logger.info(f"\nClassification Report:\n{metrics['report']}")

    return metrics


def save_model(pipeline, metrics: dict):
    """Save the trained model components and metrics."""
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # Extract components from pipeline
    vectorizer = pipeline.named_steps["tfidf"]
    classifier = pipeline.named_steps["clf"]

    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(classifier, CLASSIFIER_PATH)

    # Save metrics with timestamp
    metrics["trained_at"] = datetime.now().isoformat()
    metrics["model_type"] = "TF-IDF + Logistic Regression"
    metrics.pop("report", None)  # Remove non-serializable string

    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)

    logger.info(f"\n[SUCCESS] Model saved to {MODEL_DIR}/")
    logger.info(f"  - Vectorizer: {VECTORIZER_PATH.name}")
    logger.info(f"  - Classifier: {CLASSIFIER_PATH.name}")
    logger.info(f"  - Metrics:    {METRICS_PATH.name}")


def main():
    parser = argparse.ArgumentParser(description="Train Amazon Review Sentiment Model")
    parser.add_argument("--sample", type=int, default=50000,
                        help="Reviews per class for training (default: 50000)")
    parser.add_argument("--evaluate", action="store_true",
                        help="Show detailed evaluation metrics")
    args = parser.parse_args()

    logger.info("="*60)
    logger.info("AMAZON REVIEW SENTIMENT MODEL TRAINING")
    logger.info("="*60)
    logger.info(f"Sample size per class: {args.sample:,}")

    # 1. Load data
    df = load_or_download_data(args.sample)

    # 2. Preprocess
    df = preprocess_data(df)
    X, y = df["cleaned_text"].values, df["label"].values

    # 3. Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    logger.info(f"Train: {len(X_train):,} | Test: {len(X_test):,}")

    # 4. Build and train model
    logger.info("\nTraining TF-IDF + Logistic Regression model...")
    pipeline = build_model()
    pipeline.fit(X_train, y_train)
    logger.info("Training complete!")

    # 5. Evaluate
    metrics = evaluate_model(pipeline, X_test, y_test)

    # 6. Save
    save_model(pipeline, metrics)

    logger.info("\n[DONE] Training pipeline complete!")
    logger.info("Restart the Flask server to load the new model.")


if __name__ == "__main__":
    main()
