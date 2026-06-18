"""
download_dataset.py — Amazon Reviews Dataset Downloader
Downloads the 'amazon_polarity' dataset from Hugging Face and creates
a balanced sample for model training.

Usage:
    python download_dataset.py
    python download_dataset.py --sample 50000   # custom sample size per class
"""

import argparse
import os
import pandas as pd
from pathlib import Path

DATASET_DIR = Path(__file__).parent
OUTPUT_FILE = DATASET_DIR / "amazon_reviews_sample.csv"


def download_and_sample(sample_per_class: int = 50_000) -> pd.DataFrame:
    """
    Download amazon_polarity dataset and create a balanced sample.

    Args:
        sample_per_class: Number of reviews per sentiment class (pos/neg)

    Returns:
        Sampled DataFrame with columns: text, label (0=neg, 1=pos)
    """
    print(f"[INFO] Downloading amazon_polarity dataset from Hugging Face...")
    print(f"[INFO] This may take a few minutes on first run...")

    try:
        from datasets import load_dataset
        dataset = load_dataset("amazon_polarity", trust_remote_code=True)
    except Exception as e:
        print(f"[ERROR] Failed to load dataset: {e}")
        print("[INFO] Creating synthetic training data as fallback...")
        return _create_synthetic_data(sample_per_class)

    print("[INFO] Dataset loaded. Creating balanced sample...")

    train_data = dataset["train"]
    df = pd.DataFrame({"text": train_data["content"], "label": train_data["label"]})

    # Balance: equal positive and negative samples
    pos_df = df[df["label"] == 1].sample(n=min(sample_per_class, len(df[df["label"] == 1])), random_state=42)
    neg_df = df[df["label"] == 0].sample(n=min(sample_per_class, len(df[df["label"] == 0])), random_state=42)

    sampled = pd.concat([pos_df, neg_df]).sample(frac=1, random_state=42).reset_index(drop=True)
    sampled = sampled.dropna(subset=["text"])
    sampled["text"] = sampled["text"].astype(str)

    print(f"[INFO] Sample created: {len(sampled)} reviews ({len(pos_df)} positive, {len(neg_df)} negative)")
    return sampled


def _create_synthetic_data(sample_per_class: int) -> pd.DataFrame:
    """Create synthetic training data as fallback when internet is unavailable."""
    positive_templates = [
        "This product is absolutely amazing. Works perfectly as described.",
        "Excellent quality, fast shipping, highly recommend to everyone.",
        "Best purchase I have ever made. Completely satisfied with this item.",
        "Outstanding product. Does exactly what it promises. Five stars.",
        "Very happy with my purchase. Great value for money. Will buy again.",
        "Perfect product. Exceeded my expectations in every way possible.",
        "Incredible quality and durability. Very pleased with this purchase.",
        "This is a fantastic product. Works great and arrived quickly.",
        "Love this product. It works exactly as advertised and is well built.",
        "Great product at a great price. Customer service was also excellent.",
    ]
    negative_templates = [
        "Terrible product. Broke after one week of use. Very disappointed.",
        "Complete waste of money. Does not work as described in the listing.",
        "Very poor quality. Looks nothing like the pictures shown online.",
        "Stopped working after just a few days. Very frustrated with this purchase.",
        "Awful product. Would not recommend to anyone. Total disappointment.",
        "Defective product arrived. Very poor customer service experience.",
        "This product is garbage. Save your money and buy something else.",
        "Extremely disappointed. The product quality is terrible and cheap.",
        "Do not buy this. It is a scam. The product is completely useless.",
        "Worst purchase I have ever made. Returning this immediately.",
    ]

    pos_texts = positive_templates * (sample_per_class // len(positive_templates) + 1)
    neg_texts = negative_templates * (sample_per_class // len(negative_templates) + 1)

    df = pd.DataFrame({
        "text": pos_texts[:sample_per_class] + neg_texts[:sample_per_class],
        "label": [1] * sample_per_class + [0] * sample_per_class
    })
    return df.sample(frac=1, random_state=42).reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description="Download Amazon Reviews Dataset")
    parser.add_argument("--sample", type=int, default=50000,
                        help="Number of reviews per sentiment class (default: 50000)")
    args = parser.parse_args()

    df = download_and_sample(args.sample)

    print(f"[INFO] Saving dataset to: {OUTPUT_FILE}")
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"[SUCCESS] Dataset saved! Shape: {df.shape}")
    print(f"[INFO] Label distribution:\n{df['label'].value_counts()}")


if __name__ == "__main__":
    main()
