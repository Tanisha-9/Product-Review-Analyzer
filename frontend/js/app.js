/* =========================================================
   app.js — Main App Controller
   Handles: mode switching, sidebar, product selection,
   customer dashboard, employee dashboard rendering.
   ========================================================= */

/* ── State ── */
let _state = {
  mode:          'customer',         // 'customer' | 'employee'
  activeProduct: null,               // currently selected product object
  allProducts:   [],
  custData:      null,
  empData:       null,
  allReviews:    [],
  reviewFilter:  'all',              // 'all' | 'positive' | 'negative'
};

/* ─────────────────────────────────────────────
   INIT
   ───────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', async () => {
  await loadProducts();
  await loadCustomerView(_state.activeProduct?.id || '');
});

/* ─────────────────────────────────────────────
   MODE SWITCHING
   ───────────────────────────────────────────── */
function switchMode(mode) {
  _state.mode = mode;

  document.getElementById('view-customer').classList.toggle('hidden', mode !== 'customer');
  document.getElementById('view-employee').classList.toggle('hidden', mode !== 'employee');

  document.getElementById('btn-customer').classList.toggle('active', mode === 'customer');
  document.getElementById('btn-employee').classList.toggle('active', mode === 'employee');

  const badge = document.getElementById('mode-badge');
  if (badge) {
    badge.textContent = mode === 'customer' ? 'Customer' : 'Employee';
    badge.className   = `navbar-badge ${mode === 'customer' ? 'badge-customer' : 'badge-employee'}`;
  }

  // Load data for the newly active view
  const pid = _state.activeProduct?.id || '';
  if (mode === 'employee') {
    loadEmployeeView(pid);
  } else {
    loadCustomerView(pid);
  }
}

/* ─────────────────────────────────────────────
   SIDEBAR — Products
   ───────────────────────────────────────────── */
async function loadProducts() {
  let products;
  try {
    const res = await API.products();
    products = res.data.products;
  } catch {
    showOfflineBanner();
    products = FALLBACK_PRODUCTS;
  }

  _state.allProducts = products.map(p => ({
    ...p,
    icon: _productIcon(p.category),
  }));

  if (_state.allProducts.length) {
    _state.activeProduct = _state.allProducts[0];
  }
  renderSidebar(_state.allProducts);
}

function renderSidebar(products) {
  const list = document.getElementById('product-list');
  if (!list) return;
  list.innerHTML = products.map(p => `
    <div class="product-item ${p.id === _state.activeProduct?.id ? 'active' : ''}"
         id="prod-item-${p.id}"
         onclick="selectProduct('${p.id}')"
         role="listitem"
         aria-label="${p.name}">
      <div class="prod-icon">${p.icon || '📦'}</div>
      <div class="prod-info">
        <div class="prod-name">${p.name}</div>
        <div class="prod-cat">${p.category} · ${p.brand}</div>
      </div>
      <div class="prod-rating">★ ${p.avg_rating}</div>
    </div>`).join('');
}

function filterSidebar(query) {
  const q = query.toLowerCase();
  const filtered = _state.allProducts.filter(p =>
    p.name.toLowerCase().includes(q) ||
    p.brand.toLowerCase().includes(q) ||
    p.category.toLowerCase().includes(q)
  );
  renderSidebar(filtered);
}

async function selectProduct(productId) {
  _state.activeProduct = _state.allProducts.find(p => p.id === productId) || _state.allProducts[0];

  // Update sidebar active state
  document.querySelectorAll('.product-item').forEach(el => el.classList.remove('active'));
  const activeEl = document.getElementById(`prod-item-${productId}`);
  if (activeEl) activeEl.classList.add('active');

  // Reload current view
  if (_state.mode === 'customer') {
    await loadCustomerView(productId);
  } else {
    await loadEmployeeView(productId);
  }
}

/* ─────────────────────────────────────────────
   CUSTOMER DASHBOARD
   ───────────────────────────────────────────── */
async function loadCustomerView(productId) {
  try {
    let data;
    try {
      const res = await API.customerDashboard(productId);
      data = res.data;
    } catch (err) {
      if (err.message === 'BACKEND_OFFLINE') {
        showOfflineBanner();
        data = _buildFallbackCustomerData(productId);
      } else throw err;
    }
    _state.custData = data;
    _renderCustomerDashboard(data);
  } catch (err) {
    console.error('[customer]', err);
    showToast('Could not load customer data.', 'error');
  }
}

function _renderCustomerDashboard(data) {
  const p = data.product || _state.activeProduct || FALLBACK_PRODUCTS[0];
  const bd = data.sentiment_breakdown || { positive: 73, negative: 19, neutral: 8 };

  /* ── Product hero ── */
  _setText('cust-hero-name',  p.name);
  _setText('cust-hero-cat',   p.category);
  _setText('cust-hero-brand', p.brand);
  _setText('cust-hero-price', `$${p.price || ''}`);
  _setHTML('cust-hero-icon',  _productIcon(p.category));
  _setHTML('cust-hero-stars', renderStars(p.avg_rating || 4.0));

  /* ── Verdict ── */
  const posPct = bd.positive || 0;
  const verdictEl = document.getElementById('verdict-title');
  const verdictText = document.getElementById('verdict-text');
  if (verdictEl) {
    if (posPct >= 70) {
      verdictEl.textContent = '✅ Recommended — Strong buyer confidence';
    } else if (posPct >= 50) {
      verdictEl.textContent = '⚠️ Mixed reviews — Check concerns before buying';
    } else {
      verdictEl.textContent = '❌ Caution — Majority of reviewers report issues';
    }
  }
  const loves = (data.customers_love || []).slice(0, 3).map(k => k.word).join(', ') || 'quality, value';
  const concerns = (data.common_concerns || []).slice(0, 2).map(k => k.word).join(', ') || 'durability';
  if (verdictText) verdictText.textContent = `${Math.round(posPct)}% of verified purchasers rate this product positively. Most praised: ${loves}. Minor concerns around ${concerns}.`;

  /* ── KPIs ── */
  _setText('k-rating', (p.avg_rating || 0).toFixed(1));
  _setText('k-pos',    `${Math.round(bd.positive || 0)}%`);
  _setText('k-neg',    `${Math.round(bd.negative || 0)}%`);
  _setText('k-total',  fmt(p.total_reviews || data.review_count || 0));

  /* ── Charts ── */
  renderDonutChart('donut-chart', bd);
  renderTrendChart('trend-chart', data.sentiment_trend);

  /* ── Keywords ── */
  _renderKeywords('love-cloud',    data.customers_love    || [], 'positive');
  _renderKeywords('concern-cloud', data.common_concerns   || [], 'negative');

  /* ── Aspects ── */
  _renderAspects('aspect-grid', data.aspect_summary || {});

  /* ── Reviews ── */
  _state.allReviews = data.mixed_reviews || FALLBACK_REVIEWS;
  filterReviews(_state.reviewFilter);
}

/* ─────────────────────────────────────────────
   EMPLOYEE DASHBOARD
   ───────────────────────────────────────────── */
async function loadEmployeeView(productId) {
  try {
    let data;
    try {
      const res = await API.employeeDashboard(productId);
      data = res.data;
    } catch (err) {
      if (err.message === 'BACKEND_OFFLINE') {
        showOfflineBanner();
        data = _buildFallbackEmployeeData();
      } else throw err;
    }
    _state.empData = data;
    _renderEmployeeDashboard(data);
  } catch (err) {
    console.error('[employee]', err);
    showToast('Could not load employee data.', 'error');
  }
}

function _renderEmployeeDashboard(data) {
  const clusters = data.defect_clusters || FALLBACK_CLUSTERS;

  /* ── Defect cluster cards ── */
  _renderDefectCluster('defect-clusters', clusters);

  /* ── Charts ── */
  renderClusterBarChart('cluster-bar-chart', clusters);
  renderNegTrendChart('neg-trend-chart', data.sentiment_trend);

  /* ── Seller risk ── */
  _renderSellerRisk('seller-risk-list', data.seller_risk || FALLBACK_SELLERS);

  /* ── Top negative reviews table ── */
  _renderNegTable('top-neg-reviews', data.top_negative_reviews || FALLBACK_REVIEWS.filter(r => r.sentiment === 'negative'));
}

/* ─────────────────────────────────────────────
   REVIEW FILTER TABS (Customer)
   ───────────────────────────────────────────── */
function filterReviews(filter) {
  _state.reviewFilter = filter;

  // Update tab buttons
  ['all','pos','neg','neu'].forEach(k => {
    const el = document.getElementById(`tab-${k}`);
    if (el) el.classList.toggle('active', k === (filter === 'positive' ? 'pos' : filter === 'negative' ? 'neg' : filter === 'neutral' ? 'neu' : 'all'));
  });

  let reviews = _state.allReviews || [];
  if (filter === 'positive') reviews = reviews.filter(r => r.sentiment === 'positive');
  if (filter === 'negative') reviews = reviews.filter(r => r.sentiment === 'negative');
  if (filter === 'neutral') reviews = reviews.filter(r => r.sentiment === 'neutral');

  const container = document.getElementById('review-list');
  if (!container) return;

  if (!reviews.length) {
    container.innerHTML = `<div class="loading-overlay"><div class="text-muted text-sm">No ${filter} reviews found for this product.</div></div>`;
    return;
  }

  container.innerHTML = reviews.map(r => renderReviewCard(r, false)).join('');
}

/* ─────────────────────────────────────────────
   CSV EXPORT (Employee)
   ───────────────────────────────────────────── */
function exportClusters() {
  const pid = _state.activeProduct?.id || '';
  try {
    API.exportNegative(pid);
    showToast('Downloading negative reviews CSV…', 'success');
  } catch {
    showToast('Export failed. Is the backend running?', 'error');
  }
}

/* ─────────────────────────────────────────────
   RENDER HELPERS
   ───────────────────────────────────────────── */

function _renderKeywords(containerId, keywords, type) {
  const el = document.getElementById(containerId);
  if (!el) return;

  if (!keywords.length) {
    el.innerHTML = '<span class="text-xs text-muted">Loading…</span>';
    return;
  }

  const maxCount = Math.max(...keywords.map(k => k.count || 1));
  el.innerHTML = keywords.map(k => {
    const size = 0.72 + (((k.count || 1) / maxCount) * 0.3);
    return `<span class="keyword-tag ${type}" style="font-size:${size.toFixed(2)}rem">
      ${k.word}
      <span class="keyword-count">${k.count || ''}</span>
    </span>`;
  }).join('');
}

function _renderAspects(containerId, aspectSummary) {
  const el = document.getElementById(containerId);
  if (!el) return;

  const entries = Object.entries(aspectSummary || {});
  if (!entries.length) {
    el.innerHTML = '<div class="text-sm text-muted">No aspect data available.</div>';
    return;
  }

  el.innerHTML = entries.map(([aspect, info]) => {
    const pct  = info.positive_pct || 0;
    const cls  = info.dominant === 'positive' ? 'positive' : 'negative';
    const color = cls === 'positive' ? 'var(--positive)' : 'var(--negative)';
    return `<div class="aspect-row">
      <div class="aspect-name">${aspect.replace(/_/g,' ')}</div>
      <div class="aspect-bar-wrap">
        <div class="aspect-bar-fill ${cls}" style="width:${pct}%"></div>
      </div>
      <div class="aspect-pct" style="color:${color}">${pct}%</div>
    </div>`;
  }).join('');
}

function _renderDefectCluster(containerId, clusters) {
  const el = document.getElementById(containerId);
  if (!el) return;

  el.innerHTML = clusters.map(c => {
    const trendIcon  = c.trend === 'increasing' ? '↑' : c.trend === 'decreasing' ? '↓' : '→';
    const trendClass = c.trend === 'increasing' ? 'up' : c.trend === 'decreasing' ? 'down' : 'flat';
    const trendColor = c.trend === 'increasing' ? 'var(--negative)' : c.trend === 'decreasing' ? 'var(--positive)' : 'var(--text-muted)';
    const barPct = Math.min(c.percentage * 4, 100);

    return `<div class="cluster-card severity-${c.severity}">
      <div class="cluster-icon">${c.icon || '🔍'}</div>
      <div class="cluster-label">${c.label}</div>
      <div class="cluster-desc">${c.description}</div>
      <div class="cluster-stat">${fmt(c.count)} <span>reports</span></div>
      <div class="score-bar cluster-pct-bar">
        <div class="score-fill negative" style="width:${barPct}%"></div>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-top:.5rem">
        <span class="sev-${c.severity}">${cap(c.severity)}</span>
        <span style="font-size:.72rem;font-weight:600;color:${trendColor}">${trendIcon} ${Math.abs(c.trend_pct || 0)}%</span>
      </div>
    </div>`;
  }).join('');
}

function _renderSellerRisk(containerId, sellers) {
  const el = document.getElementById(containerId);
  if (!el) return;

  el.innerHTML = sellers.map(s => {
    const riskColor = { low:'var(--positive)', medium:'var(--warning)', high:'var(--negative)', critical:'var(--critical)' }[s.risk_level] || 'var(--text-muted)';
    return `<div class="defect-freq-bar" style="margin-bottom:.6rem">
      <div class="defect-freq-label" title="${s.seller}">${s.seller}</div>
      <div class="defect-freq-track">
        <div class="defect-freq-fill ${s.risk_level}" style="width:${s.risk_score}%"></div>
      </div>
      <div style="font-size:.73rem;font-weight:700;color:${riskColor};min-width:36px;text-align:right">${s.risk_score}</div>
      <span class="sev-${s.risk_level}" style="margin-left:.5rem">${cap(s.risk_level)}</span>
    </div>`;
  }).join('');
}

function _renderNegTable(containerId, reviews) {
  const el = document.getElementById(containerId);
  if (!el) return;

  if (!reviews.length) {
    el.innerHTML = '<div class="text-sm text-muted" style="padding:1rem">No negative reviews found.</div>';
    return;
  }

  el.innerHTML = `
    <div style="overflow-x:auto">
    <table class="data-table">
      <thead>
        <tr>
          <th>Reviewer</th>
          <th>⭐</th>
          <th>Title</th>
          <th>Review excerpt</th>
          <th>Confidence</th>
          <th>Defect type</th>
          <th>Helpful votes</th>
          <th>Date</th>
        </tr>
      </thead>
      <tbody>
        ${reviews.map(r => `
          <tr class="neg-review-row">
            <td><strong>${r.author || 'Anonymous'}</strong></td>
            <td><span style="color:var(--warning)">★</span> ${r.rating || '?'}</td>
            <td style="max-width:160px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:500">${r.title || ''}</td>
            <td class="td-text">${(r.text || '').slice(0, 80)}…</td>
            <td><span style="color:var(--negative);font-weight:600">${Math.round((r.confidence || 0) * 100)}%</span></td>
            <td>${r.defect_cluster ? `<span class="badge badge-warning">${r.defect_cluster.replace(/_/g,' ')}</span>` : '<span class="text-muted">—</span>'}</td>
            <td>${fmt(r.helpful_votes || 0)}</td>
            <td class="text-muted">${r.date || ''}</td>
          </tr>`).join('')}
      </tbody>
    </table>
    </div>`;
}

/* ─────────────────────────────────────────────
   FALLBACK DATA BUILDERS (offline mode)
   ───────────────────────────────────────────── */
function _buildFallbackCustomerData(productId) {
  const p = FALLBACK_PRODUCTS.find(x => x.id === productId) || FALLBACK_PRODUCTS[0];
  const reviews = FALLBACK_REVIEWS.filter(r => r.product_id === p.id);
  const posReviews = reviews.filter(r => r.sentiment === 'positive');
  const negReviews = reviews.filter(r => r.sentiment === 'negative');

  return {
    product: p,
    review_count: reviews.length,
    rating: p.avg_rating,
    sentiment_breakdown: {
      positive: p.positive_pct,
      negative: Math.round((100 - p.positive_pct) * 0.8),
      neutral:  Math.round((100 - p.positive_pct) * 0.2),
    },
    mixed_reviews: FALLBACK_REVIEWS,
    customers_love:   [{ word:'sound quality',count:89 },{ word:'battery life',count:76 },{ word:'comfort',count:68 },{ word:'value',count:54 },{ word:'noise cancellation',count:45 }],
    common_concerns:  [{ word:'microphone',count:34 },{ word:'durability',count:28 },{ word:'app',count:19 },{ word:'connectivity',count:15 }],
    sentiment_trend:  FALLBACK_TREND,
    aspect_summary: {
      sound_quality:   { positive_pct:84, dominant:'positive', total_mentions:12 },
      battery:         { positive_pct:79, dominant:'positive', total_mentions:9  },
      comfort:         { positive_pct:75, dominant:'positive', total_mentions:8  },
      build_quality:   { positive_pct:42, dominant:'negative', total_mentions:7  },
      customer_support:{ positive_pct:28, dominant:'negative', total_mentions:5  },
    },
  };
}

function _buildFallbackEmployeeData() {
  return {
    overall_stats:        { total_reviews:16451, positive_pct:69.2, negative_pct:24.8, critical_defect_reports:334, at_risk_sellers:2 },
    defect_clusters:      FALLBACK_CLUSTERS,
    sentiment_trend:      FALLBACK_TREND,
    top_negative_reviews: FALLBACK_REVIEWS.filter(r => r.sentiment === 'negative'),
    seller_risk:          FALLBACK_SELLERS,
    negative_review_count:12,
    critical_defects:     2,
  };
}

/* ─────────────────────────────────────────────
   MICRO UTILITIES
   ───────────────────────────────────────────── */
function _setText(id, text) {
  const el = document.getElementById(id);
  if (el) el.textContent = text;
}
function _setHTML(id, html) {
  const el = document.getElementById(id);
  if (el) el.innerHTML = html;
}
function _productIcon(category) {
  const icons = { electronics:'🎧', wearables:'⌚', kitchen:'☕', bedding:'🛏️', appliances:'🏠', sports:'🏃', clothing:'👕', books:'📚', toys:'🧸' };
  return icons[(category || '').toLowerCase()] || '📦';
}
