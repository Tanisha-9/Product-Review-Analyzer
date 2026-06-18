/* =========================================================
   charts.js — All Chart.js chart initializers and updaters
   ========================================================= */

Chart.defaults.color = '#94A3B8';
Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';
Chart.defaults.font.family = "'Inter', sans-serif";

/* ── Shared chart style helpers ── */
const CHART_COLORS = {
  positive:  '#10B981',
  negative:  '#EF4444',
  neutral:   '#6B7280',
  blue:      '#3B82F6',
  purple:    '#8B5CF6',
  amber:     '#F59E0B',
  cyan:      '#06B6D4',
};

const GRADIENT_POS = (ctx) => {
  const g = ctx.createLinearGradient(0, 0, 0, 220);
  g.addColorStop(0, 'rgba(16,185,129,0.45)');
  g.addColorStop(1, 'rgba(16,185,129,0.02)');
  return g;
};
const GRADIENT_NEG = (ctx) => {
  const g = ctx.createLinearGradient(0, 0, 0, 220);
  g.addColorStop(0, 'rgba(239,68,68,0.45)');
  g.addColorStop(1, 'rgba(239,68,68,0.02)');
  return g;
};

let _donutChart = null;
let _trendChart = null;
let _clusterBarChart = null;
let _negTrendChart = null;

/* ─────────────────────────────────────────────
   1. SENTIMENT DONUT CHART (Customer)
   ───────────────────────────────────────────── */
function renderDonutChart(canvasId, breakdown) {
  const el = document.getElementById(canvasId);
  if (!el) return;
  if (_donutChart) { _donutChart.destroy(); _donutChart = null; }

  const { positive = 73, negative = 19, neutral = 8 } = breakdown || {};

  _donutChart = new Chart(el, {
    type: 'doughnut',
    data: {
      labels: ['Positive', 'Negative', 'Neutral'],
      datasets: [{
        data: [positive, negative, neutral],
        backgroundColor: ['#10B981', '#EF4444', '#4B5578'],
        borderColor: ['#059669', '#DC2626', '#374162'],
        borderWidth: 2,
        hoverOffset: 8,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '68%',
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#1a2540',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: (ctx) => `  ${ctx.label}: ${ctx.parsed}%`,
          },
        },
      },
      animation: { animateScale: true, duration: 900, easing: 'easeOutQuart' },
    },
    plugins: [{
      id: 'centerText',
      afterDraw(chart) {
        const { ctx, chartArea: { width, height, left, top } } = chart;
        ctx.save();
        ctx.font = `800 1.6rem Inter, sans-serif`;
        ctx.fillStyle = '#F0F4FF';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`${positive}%`, left + width / 2, top + height / 2 - 10);
        ctx.font = `500 0.72rem Inter, sans-serif`;
        ctx.fillStyle = '#94A3B8';
        ctx.fillText('Positive', left + width / 2, top + height / 2 + 14);
        ctx.restore();
      },
    }],
  });
}

/* ─────────────────────────────────────────────
   2. SENTIMENT TREND LINE CHART (Customer)
   ───────────────────────────────────────────── */
function renderTrendChart(canvasId, trendData) {
  const el = document.getElementById(canvasId);
  if (!el) return;
  if (_trendChart) { _trendChart.destroy(); _trendChart = null; }

  const data = trendData || FALLBACK_TREND;
  const labels = data.map(d => d.month);
  const posData = data.map(d => d.positive);
  const negData = data.map(d => d.negative);

  _trendChart = new Chart(el, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Positive',
          data: posData,
          borderColor: '#10B981',
          backgroundColor: (ctx) => GRADIENT_POS(ctx.chart.ctx),
          borderWidth: 2.5,
          tension: 0.45,
          fill: true,
          pointRadius: 3,
          pointHoverRadius: 6,
          pointBackgroundColor: '#10B981',
        },
        {
          label: 'Negative',
          data: negData,
          borderColor: '#EF4444',
          backgroundColor: (ctx) => GRADIENT_NEG(ctx.chart.ctx),
          borderWidth: 2,
          tension: 0.45,
          fill: true,
          pointRadius: 3,
          pointHoverRadius: 6,
          pointBackgroundColor: '#EF4444',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      scales: {
        x: {
          grid: { color: 'rgba(255,255,255,0.04)' },
          ticks: { font: { size: 10 }, maxRotation: 40, color: '#64748B' },
        },
        y: {
          min: 0, max: 100,
          grid: { color: 'rgba(255,255,255,0.04)' },
          ticks: { font: { size: 10 }, color: '#64748B', callback: v => `${v}%` },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#1a2540',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: ctx => `  ${ctx.dataset.label}: ${ctx.parsed.y}%`,
          },
        },
      },
      animation: { duration: 1000, easing: 'easeOutCubic' },
    },
  });
}

/* ─────────────────────────────────────────────
   3. DEFECT CLUSTER BAR CHART (Employee)
   ───────────────────────────────────────────── */
function renderClusterBarChart(canvasId, clusters) {
  const el = document.getElementById(canvasId);
  if (!el) return;
  if (_clusterBarChart) { _clusterBarChart.destroy(); _clusterBarChart = null; }

  const data = (clusters || FALLBACK_CLUSTERS).slice(0, 7);

  const severityColors = {
    critical: '#FF4D4F',
    high:     '#EF4444',
    medium:   '#F59E0B',
    low:      '#10B981',
  };

  _clusterBarChart = new Chart(el, {
    type: 'bar',
    data: {
      labels: data.map(c => c.label.length > 18 ? c.label.slice(0, 18) + '…' : c.label),
      datasets: [{
        label: 'Reports',
        data: data.map(c => c.count),
        backgroundColor: data.map(c => (severityColors[c.severity] || '#6B7280') + '99'),
        borderColor:     data.map(c => severityColors[c.severity] || '#6B7280'),
        borderWidth: 1.5,
        borderRadius: 6,
        borderSkipped: false,
        hoverBackgroundColor: data.map(c => severityColors[c.severity] || '#6B7280'),
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: 'y',
      scales: {
        x: {
          grid: { color: 'rgba(255,255,255,0.04)' },
          ticks: { font: { size: 10 }, color: '#64748B' },
        },
        y: {
          grid: { display: false },
          ticks: { font: { size: 10 }, color: '#94A3B8' },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#1a2540',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          padding: 12,
          callbacks: {
            title: (items) => data[items[0].dataIndex]?.label || '',
            label: (ctx) => `  Reports: ${ctx.parsed.x.toLocaleString()}  (${data[ctx.dataIndex]?.percentage || 0}%)`,
            afterLabel: (ctx) => `  Severity: ${data[ctx.dataIndex]?.severity || 'N/A'}`,
          },
        },
      },
      animation: { duration: 900, easing: 'easeOutQuart' },
    },
  });
}

/* ─────────────────────────────────────────────
   4. NEGATIVE TREND LINE CHART (Employee)
   ───────────────────────────────────────────── */
function renderNegTrendChart(canvasId, trendData) {
  const el = document.getElementById(canvasId);
  if (!el) return;
  if (_negTrendChart) { _negTrendChart.destroy(); _negTrendChart = null; }

  const data = trendData || FALLBACK_TREND;
  const labels = data.map(d => d.month);
  const negData = data.map(d => d.negative);
  const totalData = data.map(d => d.total_reviews);

  _negTrendChart = new Chart(el, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Negative %',
          data: negData,
          borderColor: '#EF4444',
          backgroundColor: (ctx) => GRADIENT_NEG(ctx.chart.ctx),
          borderWidth: 2.5,
          tension: 0.4,
          fill: true,
          yAxisID: 'y',
          pointRadius: 4,
          pointHoverRadius: 7,
          pointBackgroundColor: '#EF4444',
          pointBorderColor: '#1a2540',
          pointBorderWidth: 2,
        },
        {
          label: 'Total Reviews',
          data: totalData,
          borderColor: '#3B82F6',
          borderWidth: 1.5,
          borderDash: [4, 4],
          tension: 0.4,
          fill: false,
          yAxisID: 'y1',
          pointRadius: 2,
          pointHoverRadius: 5,
          pointBackgroundColor: '#3B82F6',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      scales: {
        x: {
          grid: { color: 'rgba(255,255,255,0.04)' },
          ticks: { font: { size: 10 }, maxRotation: 40, color: '#64748B' },
        },
        y: {
          type: 'linear', position: 'left',
          min: 0, max: 60,
          grid: { color: 'rgba(255,255,255,0.04)' },
          ticks: { font: { size: 10 }, color: '#EF4444', callback: v => `${v}%` },
        },
        y1: {
          type: 'linear', position: 'right',
          grid: { display: false },
          ticks: { font: { size: 10 }, color: '#3B82F6' },
        },
      },
      plugins: {
        legend: {
          display: true,
          position: 'top',
          align: 'end',
          labels: { boxWidth: 12, font: { size: 11 }, padding: 16, usePointStyle: true },
        },
        tooltip: {
          backgroundColor: '#1a2540',
          borderColor: 'rgba(255,255,255,0.1)',
          borderWidth: 1,
          padding: 12,
        },
      },
      animation: { duration: 1000, easing: 'easeOutCubic' },
    },
  });
}
