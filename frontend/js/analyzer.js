/* =========================================================
   analyzer.js — Live Review Sentiment Analyzer Logic
   Handles the real-time text analysis widget in both
   Customer and Employee views.
   ========================================================= */

/**
 * analyzeReview(mode)
 * Called when the user clicks "Analyze" in either dashboard.
 * mode: 'customer' | 'employee'
 */
async function analyzeReview(mode) {
  const isEmployee = mode === 'employee';
  const textareaId = isEmployee ? 'emp-textarea'     : 'cust-textarea';
  const btnId      = isEmployee ? 'emp-analyze-btn'  : 'cust-analyze-btn';
  const labelId    = isEmployee ? 'emp-btn-label'    : 'cust-btn-label';
  const spinnerId  = isEmployee ? 'emp-spinner'      : 'cust-spinner';
  const resultId   = isEmployee ? 'emp-result-area'  : 'cust-result-area';

  const textarea = document.getElementById(textareaId);
  const text = textarea?.value?.trim();

  if (!text || text.length < 5) {
    showToast('Please enter at least 5 characters.', 'warning');
    textarea?.focus();
    return;
  }

  /* ── Set loading state ── */
  const btn     = document.getElementById(btnId);
  const label   = document.getElementById(labelId);
  const spinner = document.getElementById(spinnerId);
  if (btn)     btn.disabled = true;
  if (label)   label.textContent = 'Analyzing…';
  if (spinner) spinner.style.display = 'inline-block';

  try {
    let result;
    try {
      const res = await API.analyze(text);
      result = res.data;
    } catch (err) {
      if (err.message === 'BACKEND_OFFLINE') {
        showOfflineBanner();
        result = _localVaderFallback(text);
      } else throw err;
    }

    renderAnalysisResult(resultId, result, text, isEmployee);

  } catch (err) {
    showToast(`Analysis failed: ${err.message}`, 'error');
    console.error('[analyzer]', err);
  } finally {
    if (btn)     btn.disabled = false;
    if (label)   label.textContent = isEmployee ? 'Classify defect' : 'Analyze sentiment';
    if (spinner) spinner.style.display = 'none';
  }
}

/* ─────────────────────────────────────────────
   Render Result Card
   ───────────────────────────────────────────── */
function renderAnalysisResult(containerId, result, text, isEmployee) {
  const container = document.getElementById(containerId);
  if (!container) return;

  const { label, confidence, sentiment_score, scores, aspects, problem_cluster, model_used } = result;
  const conf  = Math.round((confidence || 0) * 100);
  const score = (sentiment_score || 0).toFixed(3);

  const sentEmoji = { positive: '😊', negative: '😞', neutral: '😐' }[label] || '😐';
  const sentColor = sentimentColor(label);

  /* Aspect tags */
  const aspectHtml = aspects && Object.keys(aspects).length
    ? Object.entries(aspects).map(([k, v]) => {
        const c = v === 'positive' ? 'var(--positive)' : v === 'negative' ? 'var(--negative)' : 'var(--text-muted)';
        const icon = v === 'positive' ? '✓' : v === 'negative' ? '✗' : '·';
        return `<span class="pill" style="color:${c}">${icon} ${k.replace(/_/g,' ')}</span>`;
      }).join('')
    : '<span class="text-xs text-muted">No specific aspects detected</span>';

  /* Score bar */
  const barWidth = Math.abs(sentiment_score) * 100;
  const barClass = label === 'positive' ? 'positive' : label === 'negative' ? 'negative' : 'neutral';

  /* Employee-only: defect + escalation info */
  let employeeHtml = '';
  if (isEmployee) {
    const cluster = problem_cluster || _guessCluster(text);
    const priority = conf >= 85 ? 'HIGH' : conf >= 65 ? 'MEDIUM' : 'LOW';
    const priColor = priority === 'HIGH' ? 'var(--critical)' : priority === 'MEDIUM' ? 'var(--warning)' : 'var(--positive)';
    const escalate = label === 'negative' && conf >= 80;
    const hypothesis = _generateHypothesis(text, cluster);

    employeeHtml = `
      <div style="margin-top:1rem;display:grid;grid-template-columns:1fr 1fr;gap:.75rem">
        <div style="background:rgba(255,255,255,.03);border:1px solid var(--border-glass);border-radius:10px;padding:.85rem">
          <div style="font-size:.7rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.4rem">Defect Category</div>
          <div style="font-size:.88rem;font-weight:600">🔍 ${cluster}</div>
        </div>
        <div style="background:rgba(255,255,255,.03);border:1px solid var(--border-glass);border-radius:10px;padding:.85rem">
          <div style="font-size:.7rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.4rem">Priority Level</div>
          <div style="font-size:.88rem;font-weight:700;color:${priColor}">${priority}</div>
        </div>
        <div style="background:rgba(255,255,255,.03);border:1px solid var(--border-glass);border-radius:10px;padding:.85rem">
          <div style="font-size:.7rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.4rem">Escalation Flag</div>
          <div style="font-size:.88rem;font-weight:600;color:${escalate?'var(--critical)':'var(--positive)'}">${escalate?'🚨 Escalate to QA':'✅ Standard review'}</div>
        </div>
        <div style="background:rgba(255,255,255,.03);border:1px solid var(--border-glass);border-radius:10px;padding:.85rem">
          <div style="font-size:.7rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.4rem">Root Cause Hypothesis</div>
          <div style="font-size:.78rem;color:var(--text-secondary)">${hypothesis}</div>
        </div>
      </div>`;
  } else {
    /* Customer-only: purchase verdict */
    const verdict = label === 'positive' ? { icon:'✅', text:'Review is positive — good sign for this product!', color:'var(--positive)' }
                  : label === 'negative' ? { icon:'⚠️', text:'This review highlights a concern. Compare with other reviews before buying.', color:'var(--warning)' }
                  : { icon:'ℹ️', text:'Mixed/neutral review. Read more reviews for a clearer picture.', color:'var(--text-secondary)' };
    employeeHtml = `
      <div style="margin-top:.9rem;padding:.75rem 1rem;background:${verdict.color}11;border:1px solid ${verdict.color}33;border-radius:10px;font-size:.82rem;color:${verdict.color}">
        ${verdict.icon} ${verdict.text}
      </div>`;
  }

  container.innerHTML = `
    <div class="analyzer-result show" style="margin-top:.9rem">
      <!-- Headline row -->
      <div class="result-row">
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:90px;padding:.5rem;
          background:${sentColor}11;border:1px solid ${sentColor}33;border-radius:12px">
          <div style="font-size:2rem">${sentEmoji}</div>
          <div style="font-size:.82rem;font-weight:700;color:${sentColor};margin-top:.2rem">${cap(label)}</div>
        </div>

        <div class="result-details" style="flex:1">
          <div style="display:flex;align-items:center;gap:.75rem;flex-wrap:wrap;margin-bottom:.4rem">
            <div style="font-size:.78rem;color:var(--text-muted)">Confidence</div>
            <div style="font-size:.88rem;font-weight:700;color:${sentColor}">${conf}%</div>
            <span class="pill" style="font-size:.7rem">${confLabel(confidence || 0)}</span>
            <span class="pill" style="font-size:.7rem;color:var(--text-muted)">Model: ${model_used || 'VADER'}</span>
          </div>
          <!-- Score bar -->
          <div style="display:flex;align-items:center;gap:.6rem">
            <div style="font-size:.73rem;color:var(--text-muted);width:40px;text-align:right">${score}</div>
            <div class="score-bar" style="flex:1">
              <div class="score-fill ${barClass}" style="width:${barWidth}%"></div>
            </div>
            <div style="font-size:.73rem;color:var(--text-muted)">score</div>
          </div>
          <!-- Raw scores -->
          <div style="display:flex;gap:.75rem;margin-top:.5rem;font-size:.73rem;color:var(--text-muted)">
            <span>✅ Pos: ${Math.round((scores?.positive||0)*100)}%</span>
            <span>❌ Neg: ${Math.round((scores?.negative||0)*100)}%</span>
            <span>⬜ Neu: ${Math.round((scores?.neutral||0)*100)}%</span>
          </div>
        </div>
      </div>

      <!-- Aspects -->
      <div style="margin-top:.75rem">
        <div style="font-size:.72rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.4rem">Detected Aspects</div>
        <div style="display:flex;flex-wrap:wrap;gap:.35rem">${aspectHtml}</div>
      </div>

      ${employeeHtml}
    </div>`;
}

/* ─────────────────────────────────────────────
   Local VADER-approximation fallback (offline)
   Uses simple keyword scoring — not a real model
   ───────────────────────────────────────────── */
function _localVaderFallback(text) {
  const posWords = ['great','amazing','excellent','perfect','love','best','fantastic','wonderful','awesome','good','happy','satisfied','recommend','quality','fast','easy','clear','beautiful','outstanding','superb'];
  const negWords = ['terrible','awful','horrible','bad','worst','hate','broken','disappointed','waste','poor','cheap','useless','defective','damaged','stopped','failed','problem','issue','wrong','slow','loud','leaking'];

  const lower = text.toLowerCase();
  let posScore = posWords.filter(w => lower.includes(w)).length;
  let negScore = negWords.filter(w => lower.includes(w)).length;

  let label, confidence, sentiment_score;
  if (posScore > negScore) {
    label = 'positive';
    confidence = Math.min(0.55 + posScore * 0.05, 0.92);
    sentiment_score = Math.min(0.3 + posScore * 0.08, 0.9);
  } else if (negScore > posScore) {
    label = 'negative';
    confidence = Math.min(0.55 + negScore * 0.05, 0.92);
    sentiment_score = -Math.min(0.3 + negScore * 0.08, 0.9);
  } else {
    label = 'neutral';
    confidence = 0.52;
    sentiment_score = 0;
  }

  return {
    label, confidence, sentiment_score,
    scores: {
      positive: label === 'positive' ? confidence : 1 - confidence,
      negative: label === 'negative' ? confidence : 1 - confidence,
      neutral: 0.1,
    },
    aspects: {},
    problem_cluster: label === 'negative' ? 'General Complaint' : null,
    model_used: 'Local keyword fallback',
  };
}

/** Guess defect cluster from keywords */
function _guessCluster(text) {
  const t = text.toLowerCase();
  if (/battery|charg|power|drain/.test(t))          return 'Battery & Power';
  if (/app|software|bluetooth|wifi|connect/.test(t)) return 'Software & Connectivity';
  if (/break|crack|peel|cheap|flimsy|broke/.test(t)) return 'Build Quality & Durability';
  if (/hot|burn|fire|smoke|overheat|chemical/.test(t))return 'Safety Concerns';
  if (/support|refund|return|warranty/.test(t))       return 'Poor Customer Support';
  if (/inaccurate|wrong|sensor|gps/.test(t))          return 'Sensor Accuracy';
  if (/stop|dead|won.*turn|fail/.test(t))             return 'Premature Failure';
  if (/loud|noise/.test(t))                           return 'Noise Issues';
  return 'General Complaint';
}

/** Generate root cause hypothesis */
function _generateHypothesis(text, cluster) {
  const hypotheses = {
    'Battery & Power':              'Possible substandard battery cell or charging circuit. Recommend batch testing.',
    'Software & Connectivity':      'Firmware bug or Bluetooth stack incompatibility. Push OTA update.',
    'Build Quality & Durability':   'Material supplier or manufacturing process variance. Inspect QC line.',
    'Safety Concerns':              '⚠️ URGENT: Thermal runaway or component failure risk. Halt sales pending investigation.',
    'Poor Customer Support':        'Support SLA breach. Escalate to customer success team.',
    'Sensor Accuracy':              'Sensor calibration drift or firmware rounding error. Recalibrate test batch.',
    'Premature Failure':            'MTBF below spec. Review component sourcing and stress testing.',
    'Noise Issues':                 'Vibration dampening insufficient. Consider motor mount redesign.',
    'General Complaint':            'Multi-factor issue. Requires manual review of full complaint history.',
  };
  return hypotheses[cluster] || 'Requires investigation. File ticket with engineering team.';
}
