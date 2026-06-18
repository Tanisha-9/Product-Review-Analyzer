/* =========================================================
   data.js — Static fallback data + shared utility functions
   Used when backend is offline, for instant UI rendering.
   ========================================================= */

/* ── Product catalog (mirrors backend mock_data.py) ── */
const FALLBACK_PRODUCTS = [
  { id: 'B08L5TNJHG', name: 'AuraSound Pro X Wireless Headphones', category: 'Electronics',  brand: 'AuraSound',    avg_rating: 4.2, total_reviews: 2847, seller: 'TechMart Electronics',  price: 89.99,  positive_pct: 73, icon: '🎧' },
  { id: 'B09K2MNBVR', name: 'NovaBrew Smart Coffee Maker 12-Cup',  category: 'Kitchen',       brand: 'NovaBrew',     avg_rating: 3.8, total_reviews: 1523, seller: 'HomeGoods Direct',       price: 59.99,  positive_pct: 62, icon: '☕' },
  { id: 'B07X4RFPQW', name: 'FitTrack Pro 2.0 Smartwatch',         category: 'Wearables',     brand: 'FitTrack',     avg_rating: 4.0, total_reviews: 5312, seller: 'GadgetWorld',            price: 149.99, positive_pct: 68, icon: '⌚' },
  { id: 'B09PMKRZQT', name: 'CloudComfort Memory Foam Pillow Set', category: 'Bedding',       brand: 'CloudComfort', avg_rating: 4.5, total_reviews: 987,  seller: 'SleepWell Co.',          price: 34.99,  positive_pct: 81, icon: '🛏️' },
  { id: 'B08XMNQVPL', name: 'TurboBlend Pro 2000 High-Speed Blender', category: 'Kitchen',   brand: 'TurboBlend',   avg_rating: 3.5, total_reviews: 2104, seller: 'KitchenPlus',            price: 79.99,  positive_pct: 58, icon: '🥤' },
  { id: 'B09LMKFVZX', name: 'SwiftCharge 100W GaN USB-C Charger',  category: 'Electronics',  brand: 'SwiftCharge',  avg_rating: 4.3, total_reviews: 3678, seller: 'PowerTech Store',         price: 29.99,  positive_pct: 76, icon: '⚡' },
];

const FALLBACK_CLUSTERS = [
  { id:'DC001', label:'Build Quality & Durability',  description:'Products breaking, cracking, or deteriorating prematurely', icon:'🔨', count:847, percentage:24.3, severity:'high',     trend:'increasing', trend_pct:12.4 },
  { id:'DC002', label:'Premature Failure',            description:'Devices stopping working within weeks to months of purchase', icon:'⚡', count:623, percentage:17.9, severity:'critical',  trend:'increasing', trend_pct:8.7  },
  { id:'DC003', label:'Software & Connectivity',      description:'App crashes, Bluetooth disconnects, WiFi pairing issues',   icon:'📡', count:512, percentage:14.7, severity:'medium',    trend:'stable',     trend_pct:1.2  },
  { id:'DC004', label:'Inaccurate Descriptions',      description:"Product doesn't match listing features or specifications",   icon:'📋', count:489, percentage:14.0, severity:'high',     trend:'stable',     trend_pct:0.3  },
  { id:'DC005', label:'Safety Concerns',              description:'Overheating, burning smell, power surges, chemical odors',   icon:'⚠️', count:334, percentage:9.6,  severity:'critical',  trend:'increasing', trend_pct:21.3 },
  { id:'DC006', label:'Poor Customer Support',        description:'Slow response times, unhelpful support, warranty denials',   icon:'🎧', count:268, percentage:7.7,  severity:'medium',    trend:'decreasing', trend_pct:-5.1 },
  { id:'DC007', label:'Noise & Performance Issues',   description:'Excessive noise, underperformance vs advertised specs',      icon:'🔊', count:211, percentage:6.1,  severity:'low',       trend:'stable',     trend_pct:-0.8 },
  { id:'DC008', label:'Sensor Accuracy Problems',     description:'Inaccurate readings from GPS, heart rate, or other sensors', icon:'📊', count:189, percentage:5.4,  severity:'high',     trend:'decreasing', trend_pct:-3.2 },
];

const FALLBACK_SELLERS = [
  { seller:'TechMart Electronics', products:12, avg_rating:3.9, negative_pct:31, defect_reports:423,  risk_score:62, risk_level:'medium',   top_issue:'Software & Connectivity' },
  { seller:'HomeGoods Direct',     products:8,  avg_rating:3.5, negative_pct:44, defect_reports:721,  risk_score:78, risk_level:'high',     top_issue:'Premature Failure'        },
  { seller:'GadgetWorld',          products:23, avg_rating:3.8, negative_pct:38, defect_reports:1203, risk_score:71, risk_level:'high',     top_issue:'Inaccurate Descriptions'  },
  { seller:'SleepWell Co.',        products:5,  avg_rating:4.3, negative_pct:22, defect_reports:167,  risk_score:34, risk_level:'low',      top_issue:'Heat Retention'           },
  { seller:'KitchenPlus',          products:14, avg_rating:3.3, negative_pct:52, defect_reports:892,  risk_score:85, risk_level:'critical', top_issue:'Safety Concerns'          },
  { seller:'PowerTech Store',      products:9,  avg_rating:4.1, negative_pct:29, defect_reports:378,  risk_score:58, risk_level:'medium',   top_issue:'Safety Concerns'          },
];

const FALLBACK_TREND = (() => {
  const months = ['Jun 2023','Jul 2023','Aug 2023','Sep 2023','Oct 2023','Nov 2023','Dec 2023','Jan 2024','Feb 2024','Mar 2024','Apr 2024','May 2024'];
  return months.map((m, i) => ({
    month: m,
    positive: 58 + Math.round(Math.sin(i * 0.5) * 8 + Math.random() * 6),
    negative: 32 - Math.round(Math.sin(i * 0.5) * 6 + Math.random() * 4),
    total_reviews: 800 + Math.round(Math.random() * 700),
  }));
})();

const FALLBACK_REVIEWS = [
  { id:'R001', product_id:'B08L5TNJHG', author:'TechEnthusiast_2023', rating:5, title:"Best headphones I've ever owned!", text:"The AuraSound Pro X completely blew me away. The noise cancellation is on par with headphones costing twice the price. Battery lasts over 30 hours, Bluetooth connects instantly.", sentiment:'positive', confidence:0.97, sentiment_score:0.91, aspects:{sound_quality:'positive',battery:'positive',comfort:'positive'}, date:'2024-03-15', helpful_votes:134, verified:true },
  { id:'R002', product_id:'B08L5TNJHG', author:'AudioPhileJane',       rating:5, title:'Incredible value for the price',     text:"As someone who works in audio production, I'm very picky. These surprised me. The mid-range clarity is exceptional, and the ANC handles open office noise beautifully.", sentiment:'positive', confidence:0.95, sentiment_score:0.87, aspects:{sound_quality:'positive',design:'positive'}, date:'2024-02-28', helpful_votes:89, verified:true },
  { id:'R004', product_id:'B08L5TNJHG', author:'RemoteWorkerMike',     rating:2, title:'Mic quality ruined my work calls',    text:"I bought these primarily for video calls and was very disappointed. The microphone picks up a ton of background noise and my colleagues constantly complained.", sentiment:'negative', confidence:0.92, sentiment_score:-0.71, aspects:{microphone:'negative',call_quality:'negative'}, date:'2024-03-01', helpful_votes:203, verified:true, defect_cluster:'microphone_quality' },
  { id:'R005', product_id:'B08L5TNJHG', author:'GiftBuyer_Sarah',      rating:1, title:'Ear cushions fell apart in 2 months', text:"The ear cushion material started peeling and cracking after just 8 weeks. The fake leather is extremely cheap quality. Customer support took 3 weeks to respond.", sentiment:'negative', confidence:0.96, sentiment_score:-0.85, aspects:{build_quality:'negative',durability:'negative'}, date:'2024-02-14', helpful_votes:312, verified:true, defect_cluster:'build_quality' },
  { id:'R006', product_id:'B08L5TNJHG', author:'StudyBuddy_Priya',     rating:5, title:'Perfect for studying and focus work', text:"These headphones transformed my study sessions. The ANC drowns out my noisy apartment completely. The 30-hour battery means I charge them maybe twice a week.", sentiment:'positive', confidence:0.96, sentiment_score:0.89, aspects:{anc:'positive',battery:'positive'}, date:'2024-03-20', helpful_votes:78, verified:true },
  { id:'R007', product_id:'B08L5TNJHG', author:'FrustratedUser_Tom',   rating:2, title:'App constantly crashes, pairing is a nightmare', text:"The companion app is absolutely broken. Crashes on launch every single time on Android 13. Spent 3 hours trying to pair with my laptop — it would connect for 2 minutes then disconnect.", sentiment:'negative', confidence:0.93, sentiment_score:-0.78, aspects:{software_app:'negative',connectivity:'negative'}, date:'2024-01-25', helpful_votes:445, verified:true, defect_cluster:'software_connectivity' },
];

/* ── Shared Utilities ─────────────────────────────────── */

/** Generate star HTML */
function renderStars(rating) {
  let html = '';
  for (let i = 1; i <= 5; i++) {
    const filled = i <= Math.floor(rating) ? 'filled' : (i - rating < 1 && i - rating > 0 ? 'half' : '');
    html += `<span class="star ${filled}">★</span>`;
  }
  return html;
}

/** Format number with commas */
function fmt(n) {
  return Number(n).toLocaleString();
}

/** Capitalize first letter */
function cap(s) {
  return s ? s.charAt(0).toUpperCase() + s.slice(1) : '';
}

/** Show toast notification */
function showToast(message, type = 'info') {
  const old = document.getElementById('toast-container');
  if (old) old.remove();

  const colors = { info: '#3B82F6', success: '#10B981', error: '#EF4444', warning: '#F59E0B' };
  const icons  = { info: 'ℹ️', success: '✅', error: '❌', warning: '⚠️' };

  const container = document.createElement('div');
  container.id = 'toast-container';
  container.style.cssText = `position:fixed;bottom:1.5rem;right:1.5rem;z-index:9999;
    background:#1a2540;border:1px solid ${colors[type]}44;border-left:3px solid ${colors[type]};
    border-radius:12px;padding:.85rem 1.1rem;display:flex;align-items:center;gap:.6rem;
    font-size:.83rem;color:#f0f4ff;box-shadow:0 8px 32px rgba(0,0,0,.5);
    animation:fadeInUp .3s ease;max-width:320px;`;
  container.innerHTML = `<span>${icons[type]}</span><span>${message}</span>`;
  document.body.appendChild(container);
  setTimeout(() => container.remove(), 3500);
}

/** Show backend offline banner */
function showOfflineBanner() {
  const existing = document.getElementById('offline-banner');
  if (existing) return;

  const banner = document.createElement('div');
  banner.id = 'offline-banner';
  banner.style.cssText = `position:fixed;top:64px;left:0;right:0;z-index:200;
    background:rgba(245,158,11,.12);border-bottom:1px solid rgba(245,158,11,.3);
    padding:.6rem 1.5rem;display:flex;align-items:center;gap:.6rem;
    font-size:.8rem;color:#FCD34D;`;
  banner.innerHTML = `
    ⚠️ <strong>Backend offline</strong> — showing demo data.
    Start the server: <code style="background:rgba(0,0,0,.3);padding:1px 6px;border-radius:4px">cd backend && python app.py</code>
    <button onclick="location.reload()" style="margin-left:auto;background:rgba(245,158,11,.2);
      border:1px solid rgba(245,158,11,.3);color:#FCD34D;padding:.25rem .75rem;border-radius:6px;
      font-size:.75rem;cursor:pointer;">↻ Retry</button>`;
  document.body.appendChild(banner);
  document.querySelector('.app-shell').style.marginTop = '42px';
}

/** Update char counter */
function updateCharCount(elId, text) {
  const el = document.getElementById(elId);
  if (el) el.textContent = `${text.length.toLocaleString()} / 10,000`;
}

/** Get sentiment color */
function sentimentColor(label) {
  return { positive: 'var(--positive)', negative: 'var(--negative)', neutral: 'var(--text-muted)' }[label] || 'var(--text-muted)';
}

/** Get confidence label */
function confLabel(conf) {
  if (conf >= 0.85) return 'High confidence';
  if (conf >= 0.65) return 'Moderate confidence';
  return 'Low confidence';
}

/** Render a single review card */
function renderReviewCard(r, showDefect = false) {
  const initials = (r.author || 'U').slice(0, 2).toUpperCase();
  const gradients = ['linear-gradient(135deg,#3B82F6,#8B5CF6)','linear-gradient(135deg,#10B981,#3B82F6)','linear-gradient(135deg,#F59E0B,#EF4444)','linear-gradient(135deg,#8B5CF6,#EC4899)','linear-gradient(135deg,#06B6D4,#3B82F6)'];
  const grad = gradients[r.id.charCodeAt(r.id.length - 1) % gradients.length];

  const stars = renderStars(r.rating);
  const sentClass = r.sentiment || 'neutral';
  const badgeClass = `badge-${sentClass}`;
  const sentEmoji = { positive: '😊', negative: '😞', neutral: '😐' }[sentClass] || '😐';

  const aspects = r.aspects ? Object.entries(r.aspects).slice(0, 4).map(([k, v]) =>
    `<span class="pill" style="color:${v==='positive'?'var(--positive)':v==='negative'?'var(--negative)':'var(--text-muted)'}">
      ${v==='positive'?'✓':v==='negative'?'✗':'·'} ${k.replace(/_/g,' ')}
    </span>`
  ).join('') : '';

  const defectBadge = (showDefect && r.defect_cluster)
    ? `<span class="badge badge-warning">🔍 ${r.defect_cluster.replace(/_/g,' ')}</span>` : '';

  return `
    <div class="review-card ${sentClass}" style="animation-delay:${Math.random()*0.3}s">
      <div class="review-top">
        <div class="review-author">
          <div class="review-avatar" style="background:${grad}">${initials}</div>
          <div class="review-meta">
            <div class="review-name">${r.author || 'Anonymous'}</div>
            <div class="review-date">${r.date || ''} ${r.verified ? '· <span class="badge badge-verified" style="font-size:.65rem">✓ Verified</span>' : ''}</div>
          </div>
        </div>
        <div class="review-badges">
          ${defectBadge}
          <span class="badge ${badgeClass}">${sentEmoji} ${cap(r.sentiment || 'neutral')}</span>
          <span class="stars">${stars}</span>
        </div>
      </div>
      <div class="review-title">${r.title || ''}</div>
      <div class="review-text">${r.text || ''}</div>
      ${aspects ? `<div class="aspect-tags">${aspects}</div>` : ''}
      <div class="review-footer">
        <span class="review-helpful text-xs text-muted">👍 ${fmt(r.helpful_votes || 0)} people found this helpful</span>
        <span class="review-conf text-xs" style="color:${sentimentColor(r.sentiment)}">
          ${Math.round((r.confidence || 0) * 100)}% confidence · score ${(r.sentiment_score || 0).toFixed(2)}
        </span>
      </div>
    </div>`;
}
