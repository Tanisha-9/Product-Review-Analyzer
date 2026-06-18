/* =========================================================
   api.js — API Client for Sentiment Analyzer Backend
   Base URL: http://localhost:5000/api
   ========================================================= */

const API_BASE = 'http://localhost:5000/api';

/**
 * Generic fetch wrapper with error handling.
 */
async function apiFetch(path, options = {}) {
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      ...options,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ error: 'Unknown error' }));
      throw new Error(err.error || `HTTP ${res.status}`);
    }
    return await res.json();
  } catch (err) {
    if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
      throw new Error('BACKEND_OFFLINE');
    }
    throw err;
  }
}

/* ── Endpoints ──────────────────────────────────── */

const API = {
  /** Check server status */
  status: () => apiFetch('/status'),

  /** Analyze a review text */
  analyze: (text) => apiFetch('/analyze', {
    method: 'POST',
    body: JSON.stringify({ text }),
  }),

  /** List products (optional search query) */
  products: (query = '', category = '') => {
    const params = new URLSearchParams();
    if (query)    params.set('q', query);
    if (category) params.set('category', category);
    return apiFetch(`/products?${params}`);
  },

  /** Get reviews for a product */
  productReviews: (productId, view = 'customer', sentiment = 'all') =>
    apiFetch(`/product/${productId}/reviews?view=${view}&sentiment=${sentiment}`),

  /** Customer dashboard data */
  customerDashboard: (productId = '') =>
    apiFetch(`/dashboard/customer${productId ? `?product_id=${productId}` : ''}`),

  /** Employee dashboard data */
  employeeDashboard: (productId = '') =>
    apiFetch(`/dashboard/employee${productId ? `?product_id=${productId}` : ''}`),

  /** Word cloud image (returns base64 PNG) */
  wordcloud: (sentimentType, productId = '') =>
    apiFetch(`/wordcloud/${sentimentType}${productId ? `?product_id=${productId}` : ''}`),

  /** Problem clusters */
  clusters: (productId = '') =>
    apiFetch(`/clusters${productId ? `?product_id=${productId}` : ''}`),

  /** Platform stats */
  stats: () => apiFetch('/stats'),

  /** Seller risk data */
  sellers: (riskFilter = 'all') =>
    apiFetch(`/sellers?risk=${riskFilter}`),

  /** Export negative reviews as CSV (triggers download) */
  exportNegative: (productId = '') => {
    const url = `${API_BASE}/export/negative${productId ? `?product_id=${productId}` : ''}`;
    const a = document.createElement('a');
    a.href = url;
    a.download = 'negative_reviews.csv';
    a.click();
  },
};
