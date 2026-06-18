"""
wordcloud_gen.py — Word Cloud Generator
Generates word cloud images from review text and returns them as
base64-encoded PNG strings for the frontend.
"""

import io
import base64
import logging
from collections import Counter

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server use
import matplotlib.pyplot as plt
from wordcloud import WordCloud, STOPWORDS

logger = logging.getLogger(__name__)

# Custom stopwords on top of defaults
CUSTOM_STOPWORDS = STOPWORDS.union({
    "product", "item", "amazon", "buy", "purchased", "one", "use",
    "using", "used", "also", "even", "got", "get", "would", "will",
    "really", "just", "like", "bought", "ordered", "came", "came",
    "review", "star", "stars", "much", "many", "well", "thing",
})

# Color palettes for word clouds
POSITIVE_COLORMAP = "GnBu"       # Green-blue for positive
NEGATIVE_COLORMAP = "OrRd"       # Orange-red for negative
NEUTRAL_COLORMAP  = "PuBu"       # Purple-blue for neutral


def generate_wordcloud(
    texts: list[str],
    sentiment_type: str = "positive",
    width: int = 800,
    height: int = 400,
    max_words: int = 80,
    background_color: str = "#0A0F1E",
) -> str:
    """
    Generate a word cloud image from a list of review texts.

    Args:
        texts: List of review text strings
        sentiment_type: "positive", "negative", or "neutral" (affects color scheme)
        width: Image width in pixels
        height: Image height in pixels
        max_words: Maximum number of words to display
        background_color: Background color (hex or color name)

    Returns:
        Base64-encoded PNG image string (data:image/png;base64,...)
    """
    if not texts:
        return _generate_empty_wordcloud(width, height, background_color)

    # Combine all texts
    combined_text = ' '.join(str(t) for t in texts if t)

    if not combined_text.strip():
        return _generate_empty_wordcloud(width, height, background_color)

    # Select colormap
    colormap_map = {
        "positive": POSITIVE_COLORMAP,
        "negative": NEGATIVE_COLORMAP,
        "neutral":  NEUTRAL_COLORMAP,
    }
    colormap = colormap_map.get(sentiment_type, POSITIVE_COLORMAP)

    try:
        wc = WordCloud(
            width=width,
            height=height,
            background_color=background_color,
            max_words=max_words,
            stopwords=CUSTOM_STOPWORDS,
            colormap=colormap,
            prefer_horizontal=0.8,
            min_font_size=10,
            max_font_size=80,
            collocations=True,
            regexp=r"[a-zA-Z']+",
        ).generate(combined_text)

        return _wc_to_base64(wc)

    except Exception as e:
        logger.error(f"[WordCloud] Error generating word cloud: {e}")
        return _generate_empty_wordcloud(width, height, background_color)


def get_top_keywords(texts: list[str], n: int = 20) -> list[dict]:
    """
    Extract top N keywords from a list of texts.

    Args:
        texts: List of text strings
        n: Number of top keywords to return

    Returns:
        List of dicts with 'word' and 'count' keys
    """
    combined = ' '.join(str(t) for t in texts if t).lower()
    words = [
        w for w in combined.split()
        if w not in CUSTOM_STOPWORDS and len(w) > 2 and w.isalpha()
    ]
    counter = Counter(words)
    return [{"word": w, "count": c} for w, c in counter.most_common(n)]


def _wc_to_base64(wc: WordCloud) -> str:
    """Convert a WordCloud object to a base64-encoded PNG string."""
    buffer = io.BytesIO()
    wc.to_image().save(buffer, format='PNG')
    buffer.seek(0)
    b64 = base64.b64encode(buffer.read()).decode('utf-8')
    return f"data:image/png;base64,{b64}"


def _generate_empty_wordcloud(width: int, height: int, bg_color: str) -> str:
    """Generate a placeholder image when no text is available."""
    fig, ax = plt.subplots(figsize=(width/100, height/100))
    ax.set_facecolor(bg_color)
    fig.patch.set_facecolor(bg_color)
    ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
            transform=ax.transAxes, color='#4B5563', fontsize=16)
    ax.axis('off')

    buffer = io.BytesIO()
    plt.savefig(buffer, format='PNG', bbox_inches='tight', facecolor=bg_color)
    plt.close(fig)
    buffer.seek(0)
    b64 = base64.b64encode(buffer.read()).decode('utf-8')
    return f"data:image/png;base64,{b64}"


if __name__ == "__main__":
    sample_texts = [
        "Great sound quality! Amazing noise cancellation. Battery lasts forever.",
        "Excellent build quality. Very comfortable to wear. Worth every penny.",
        "Terrible microphone quality. Bluetooth keeps disconnecting. App crashes constantly.",
    ]
    result = generate_wordcloud(sample_texts[:2], "positive")
    print(f"Generated positive word cloud: {result[:60]}...")

    result2 = generate_wordcloud(sample_texts[2:], "negative")
    print(f"Generated negative word cloud: {result2[:60]}...")
