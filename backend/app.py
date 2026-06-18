"""
app.py — Flask REST API for Amazon Product Review Sentiment Analyzer
Main backend server. Run with: python app.py

Endpoints:
    GET  /api/status                - Server and model status
    POST /api/analyze               - Analyze a single review text
    GET  /api/products              - List all products (with search)
    GET  /api/product/<id>/reviews  - Get reviews for a product
    GET  /api/dashboard/customer    - Customer dashboard data
    GET  /api/dashboard/employee    - Employee dashboard data
    GET  /api/wordcloud/<sentiment> - Word cloud image (positive/negative)
    GET  /api/clusters              - Problem cluster analysis
    GET  /api/stats                 - Overall platform statistics
    GET  /api/sellers               - Seller risk analysis
    GET  /api/export/negative       - Export negative reviews as CSV
"""

import io
import csv
import sys
import os
import logging
from flask import Flask, jsonify, request, make_response
from flask_cors import CORS

# ─────────────────────────────────────────────────────────────
# PATH SETUP
# ─────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(__file__)
sys.path.insert(0, BASE_DIR)

# ─────────────────────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("SentimentAPI")

# ─────────────────────────────────────────────────────────────
# FLASK APP
# ─────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ─────────────────────────────────────────────────────────────
# LOAD MODULES
# ─────────────────────────────────────────────────────────────
from model.sentiment_model import SentimentModel
from analysis.cluster import ProblemClusterer
from analysis.wordcloud_gen import generate_wordcloud, get_top_keywords
from data.mock_data import (
    PRODUCTS, REVIEWS, DEFECT_CLUSTERS, SELLER_RISK,
    OVERALL_STATS, get_sentiment_trend,
    get_product, get_reviews_for_product,
    get_negative_reviews, get_positive_reviews,
)

# ─────────────────────────────────────────────────────────────
# INITIALIZE MODEL & CLUSTERER (once at startup)
# ─────────────────────────────────────────────────────────────
logger.info("Initializing sentiment model...")
_sentiment_model = SentimentModel()
logger.info(f"Model ready: {_sentiment_model.model_type}")

logger.info("Initializing problem clusterer...")
_clusterer = ProblemClusterer(n_clusters=6)
_neg_texts = [r["text"] for r in get_negative_reviews()]
if _neg_texts:
    _clusterer.fit(_neg_texts)
    logger.info(f"Clusterer fitted on {len(_neg_texts)} negative reviews.")

# ─────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────

def _error(message: str, status: int = 400) -> tuple:
    return jsonify({"error": message, "status": "error"}), status


def _success(data, status: int = 200) -> tuple:
    return jsonify({"data": data, "status": "success"}), status


def _filter_reviews_for_customer(reviews: list, pos_ratio: float = 0.65) -> list:
    """
    For customer view: return a balanced mix of positive and negative reviews.
    pos_ratio: fraction of positive reviews to include (default 65%)
    """
    positive = [r for r in reviews if r["sentiment"] == "positive"]
    negative = [r for r in reviews if r["sentiment"] == "negative"]
    neutral  = [r for r in reviews if r["sentiment"] == "neutral"]

    total = len(reviews)
    if total == 0:
        return []

    n_pos = int(total * pos_ratio)
    n_neg = total - n_pos

    selected_pos = positive[:n_pos]
    selected_neg = negative[:n_neg]
    mixed = selected_pos + selected_neg + neutral

    # Sort by helpful_votes to surface the most useful reviews
    mixed.sort(key=lambda r: r.get("helpful_votes", 0), reverse=True)
    return mixed


def _serialize_review(review: dict, include_defects: bool = False) -> dict:
    """Return a serializable version of a review dict."""
    result = {
        "id": review["id"],
        "product_id": review["product_id"],
        "author": review["author"],
        "rating": review["rating"],
        "title": review["title"],
        "text": review["text"],
        "sentiment": review["sentiment"],
        "confidence": review["confidence"],
        "sentiment_score": review["sentiment_score"],
        "aspects": review.get("aspects", {}),
        "date": review["date"],
        "helpful_votes": review.get("helpful_votes", 0),
        "verified": review.get("verified", False),
    }
    if include_defects:
        result["defect_cluster"] = review.get("defect_cluster")
    return result


# ─────────────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────────────

@app.route("/api/status", methods=["GET"])
def api_status():
    """Server health check and model info."""
    return _success({
        "status": "running",
        "model_type": _sentiment_model.model_type,
        "model_loaded": _sentiment_model._model_loaded,
        "total_products": len(PRODUCTS),
        "total_reviews": len(REVIEWS),
        "clusterer_fitted": _clusterer._is_fitted,
    })


@app.route("/api/analyze", methods=["POST"])
def analyze_review():
    """
    Analyze a single review text for sentiment.
    Body: { "text": "review text here" }
    """
    data = request.get_json(silent=True)
    if not data or "text" not in data:
        return _error("Request body must contain 'text' field.")

    text = str(data["text"]).strip()
    if len(text) < 3:
        return _error("Review text too short (minimum 3 characters).")
    if len(text) > 10000:
        return _error("Review text too long (maximum 10,000 characters).")

    prediction = _sentiment_model.predict(text)
    aspects = _sentiment_model.analyze_aspects(text)
    cluster_label = _clusterer.keyword_cluster(text)

    result = {
        **prediction,
        "aspects": aspects,
        "problem_cluster": cluster_label if prediction["label"] == "negative" else None,
        "text_length": len(text),
        "word_count": len(text.split()),
    }

    logger.info(f"[/analyze] '{text[:50]}...' → {prediction['label']} ({prediction['confidence']:.2%})")
    return _success(result)


@app.route("/api/products", methods=["GET"])
def list_products():
    """
    List all products with optional search.
    Query params: ?q=search_term&category=Electronics
    """
    query = request.args.get("q", "").lower().strip()
    category = request.args.get("category", "").strip()

    results = PRODUCTS.copy()

    if query:
        results = [
            p for p in results
            if query in p["name"].lower()
            or query in p["brand"].lower()
            or query in p["category"].lower()
        ]

    if category:
        results = [p for p in results if p["category"].lower() == category.lower()]

    return _success({
        "products": results,
        "total": len(results),
        "categories": list(set(p["category"] for p in PRODUCTS)),
    })


@app.route("/api/product/<product_id>/reviews", methods=["GET"])
def get_product_reviews(product_id: str):
    """
    Get all reviews for a specific product.
    Query params: ?view=customer|employee&sentiment=positive|negative|all
    """
    product = get_product(product_id)
    if not product:
        return _error(f"Product '{product_id}' not found.", 404)

    view = request.args.get("view", "customer")
    sentiment_filter = request.args.get("sentiment", "all")

    reviews = get_reviews_for_product(product_id)

    # Filter by sentiment if requested
    if sentiment_filter != "all":
        reviews = [r for r in reviews if r["sentiment"] == sentiment_filter]

    # Customer view: balanced mix
    if view == "customer":
        reviews = _filter_reviews_for_customer(reviews)
        serialized = [_serialize_review(r, include_defects=False) for r in reviews]
    else:
        # Employee view: all reviews with defect info
        reviews.sort(key=lambda r: r.get("helpful_votes", 0), reverse=True)
        serialized = [_serialize_review(r, include_defects=True) for r in reviews]

    return _success({
        "product": product,
        "reviews": serialized,
        "total": len(serialized),
        "view": view,
    })


@app.route("/api/dashboard/customer", methods=["GET"])
def customer_dashboard():
    """Customer-facing dashboard data — balanced, honest review presentation."""
    product_id = request.args.get("product_id")

    if product_id:
        product = get_product(product_id)
        if not product:
            return _error(f"Product '{product_id}' not found.", 404)
        all_reviews = get_reviews_for_product(product_id)
    else:
        # Default: use first product
        product = PRODUCTS[0]
        all_reviews = get_reviews_for_product(PRODUCTS[0]["id"])

    # Balanced review feed for customer
    mixed_reviews = _filter_reviews_for_customer(all_reviews, pos_ratio=0.65)

    # Compute sentiment breakdown
    total = len(all_reviews)
    pos_count = sum(1 for r in all_reviews if r["sentiment"] == "positive")
    neg_count = sum(1 for r in all_reviews if r["sentiment"] == "negative")

    # What customers love (top positive aspects)
    pos_reviews = [r for r in all_reviews if r["sentiment"] == "positive"]
    neg_reviews = [r for r in all_reviews if r["sentiment"] == "negative"]

    love_keywords = get_top_keywords([r["text"] for r in pos_reviews], n=10)
    concern_keywords = get_top_keywords([r["text"] for r in neg_reviews], n=10)

    # Sentiment trend
    trend_data = get_sentiment_trend()

    # Aspect summary
    aspect_summary = _compute_aspect_summary(all_reviews)

    return _success({
        "product": product,
        "review_count": total,
        "rating": product["avg_rating"],
        "sentiment_breakdown": {
            "positive": round((pos_count / total) * 100, 1) if total else 0,
            "negative": round((neg_count / total) * 100, 1) if total else 0,
            "neutral": round(((total - pos_count - neg_count) / total) * 100, 1) if total else 0,
        },
        "mixed_reviews": [_serialize_review(r) for r in mixed_reviews[:8]],
        "customers_love": love_keywords[:6],
        "common_concerns": concern_keywords[:6],
        "sentiment_trend": trend_data,
        "aspect_summary": aspect_summary,
        "products": PRODUCTS,
    })


@app.route("/api/dashboard/employee", methods=["GET"])
def employee_dashboard():
    """Employee-facing dashboard — defect-focused, full problem visibility."""
    product_id = request.args.get("product_id")

    if product_id:
        product = get_product(product_id)
        if not product:
            return _error(f"Product '{product_id}' not found.", 404)
        all_reviews = get_reviews_for_product(product_id)
    else:
        all_reviews = REVIEWS

    neg_reviews = [r for r in all_reviews if r["sentiment"] == "negative"]
    pos_reviews = [r for r in all_reviews if r["sentiment"] == "positive"]

    # Run clustering on negative reviews
    cluster_summary = []
    if neg_reviews:
        neg_texts = [r["text"] for r in neg_reviews]
        if not _clusterer._is_fitted:
            _clusterer.fit(neg_texts)
        cluster_summary = _clusterer.get_cluster_summary(neg_texts)

    # Sentiment trend
    trend_data = get_sentiment_trend()

    # Defect clusters (from mock data for rich detail)
    defect_clusters = DEFECT_CLUSTERS if not product_id else [
        c for c in DEFECT_CLUSTERS
        if product_id in c.get("products_affected", [])
    ]

    # Top negative reviews (highest helpful_votes)
    top_neg = sorted(neg_reviews, key=lambda r: r.get("helpful_votes", 0), reverse=True)

    return _success({
        "product": get_product(product_id) if product_id else None,
        "products": PRODUCTS,
        "overall_stats": OVERALL_STATS,
        "defect_clusters": defect_clusters,
        "ml_clusters": cluster_summary,
        "sentiment_trend": trend_data,
        "top_negative_reviews": [_serialize_review(r, include_defects=True) for r in top_neg[:10]],
        "seller_risk": SELLER_RISK,
        "negative_review_count": len(neg_reviews),
        "critical_defects": len([c for c in defect_clusters if c.get("severity") == "critical"]),
    })


@app.route("/api/wordcloud/<sentiment_type>", methods=["GET"])
def get_wordcloud(sentiment_type: str):
    """
    Generate a word cloud for a given sentiment type.
    sentiment_type: positive | negative | neutral
    Query params: ?product_id=<id>
    """
    if sentiment_type not in ("positive", "negative", "neutral", "all"):
        return _error("sentiment_type must be: positive, negative, neutral, or all")

    product_id = request.args.get("product_id")

    if product_id:
        all_reviews = get_reviews_for_product(product_id)
    else:
        all_reviews = REVIEWS

    if sentiment_type == "all":
        texts = [r["text"] for r in all_reviews]
    else:
        texts = [r["text"] for r in all_reviews if r["sentiment"] == sentiment_type]

    if not texts:
        return _error("No reviews found for the given filter.", 404)

    wc_image = generate_wordcloud(texts, sentiment_type)
    return _success({"image": wc_image, "word_count": len(texts)})


@app.route("/api/clusters", methods=["GET"])
def get_clusters():
    """Get problem cluster analysis for negative reviews."""
    product_id = request.args.get("product_id")

    if product_id:
        all_reviews = get_reviews_for_product(product_id)
        neg_reviews = [r for r in all_reviews if r["sentiment"] == "negative"]
    else:
        neg_reviews = get_negative_reviews()

    neg_texts = [r["text"] for r in neg_reviews]
    cluster_summary = _clusterer.get_cluster_summary(neg_texts)

    return _success({
        "ml_clusters": cluster_summary,
        "predefined_clusters": DEFECT_CLUSTERS,
        "total_negative_reviews": len(neg_reviews),
    })


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Return overall platform statistics."""
    trend = get_sentiment_trend()
    return _success({
        **OVERALL_STATS,
        "sentiment_trend": trend,
        "products": PRODUCTS,
    })


@app.route("/api/sellers", methods=["GET"])
def get_sellers():
    """Return seller risk analysis data."""
    risk_filter = request.args.get("risk", "all")

    sellers = SELLER_RISK.copy()
    if risk_filter != "all":
        sellers = [s for s in sellers if s["risk_level"] == risk_filter]

    sellers_sorted = sorted(sellers, key=lambda s: s["risk_score"], reverse=True)
    return _success({"sellers": sellers_sorted, "total": len(sellers_sorted)})


@app.route("/api/export/negative", methods=["GET"])
def export_negative_reviews():
    """Export all negative reviews as a CSV file."""
    product_id = request.args.get("product_id")

    if product_id:
        neg_reviews = [
            r for r in get_reviews_for_product(product_id)
            if r["sentiment"] == "negative"
        ]
    else:
        neg_reviews = get_negative_reviews()

    # Generate CSV
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "id", "product_id", "author", "rating", "title", "text",
        "sentiment", "confidence", "sentiment_score", "date",
        "helpful_votes", "defect_cluster"
    ])
    writer.writeheader()
    for r in neg_reviews:
        writer.writerow({
            "id": r["id"],
            "product_id": r["product_id"],
            "author": r["author"],
            "rating": r["rating"],
            "title": r["title"],
            "text": r["text"],
            "sentiment": r["sentiment"],
            "confidence": r["confidence"],
            "sentiment_score": r["sentiment_score"],
            "date": r["date"],
            "helpful_votes": r.get("helpful_votes", 0),
            "defect_cluster": r.get("defect_cluster", ""),
        })

    output.seek(0)
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=negative_reviews.csv"
    response.headers["Content-Type"] = "text/csv"
    return response


# ─────────────────────────────────────────────────────────────
# INTERNAL HELPERS
# ─────────────────────────────────────────────────────────────

def _compute_aspect_summary(reviews: list) -> dict:
    """Aggregate aspect sentiments across all reviews."""
    aspect_counts = {}
    for review in reviews:
        for aspect, sentiment_val in review.get("aspects", {}).items():
            if aspect not in aspect_counts:
                aspect_counts[aspect] = {"positive": 0, "negative": 0, "neutral": 0}
            if sentiment_val in aspect_counts[aspect]:
                aspect_counts[aspect][sentiment_val] += 1

    summary = {}
    for aspect, counts in aspect_counts.items():
        total = sum(counts.values())
        if total > 0:
            summary[aspect] = {
                "positive_pct": round((counts["positive"] / total) * 100, 1),
                "negative_pct": round((counts["negative"] / total) * 100, 1),
                "dominant": "positive" if counts["positive"] >= counts["negative"] else "negative",
                "total_mentions": total,
            }
    return summary


# ─────────────────────────────────────────────────────────────
# RUN SERVER
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("AMAZON PRODUCT REVIEW SENTIMENT ANALYZER — API SERVER")
    logger.info("=" * 60)
    logger.info(f"Sentiment Model: {_sentiment_model.model_type}")
    logger.info("Server starting on http://localhost:5000")
    logger.info("Frontend: Open frontend/index.html in your browser")
    logger.info("=" * 60)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,   # Set True for development
        threaded=True,
    )
