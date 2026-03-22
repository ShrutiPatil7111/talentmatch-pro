/**
 * TalentMatch Pro — Shared JS Utilities
 * API helpers, toast notifications, UI utilities
 */

const API = 'http://localhost:5000/api';

/* ─── API Helper ──────────────────────────────── */
async function apiFetch(path, options = {}) {
  try {
    const res = await fetch(API + path, {
      headers: { 'Content-Type': 'application/json' },
      ...options
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
  } catch (err) {
    showToast(err.message, 'error');
    throw err;
  }
}

const api = {
  get: (path) => apiFetch(path),
  post: (path, body) => apiFetch(path, { method: 'POST', body: JSON.stringify(body) }),
  delete: (path) => apiFetch(path, { method: 'DELETE' }),
};

/* ─── Toast Notifications ─────────────────────── */
function showToast(msg, type = 'info') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    document.body.appendChild(container);
  }

  const icons = { success: '✅', error: '❌', info: 'ℹ️' };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${icons[type]}</span><span>${msg}</span>`;
  container.appendChild(toast);

  setTimeout(() => toast.remove(), 3500);
}

/* ─── Render Tags ────────────────────────────── */
function renderTags(skillsStr) {
  if (!skillsStr) return '—';
  return skillsStr.split(',')
    .map(s => s.trim()).filter(Boolean)
    .map(s => `<span class="tag">${s}</span>`)
    .join('');
}

/* ─── Status Badge ───────────────────────────── */
function statusBadge(status) {
  const map = {
    pending: 'badge-pending',
    fulfilled: 'badge-fulfilled',
    available: 'badge-available',
    allocated: 'badge-allocated',
  };
  return `<span class="badge ${map[status] || ''}">${status}</span>`;
}

/* ─── Match Bar ──────────────────────────────── */
function matchBar(pct) {
  const cls = pct >= 70 ? 'match-high' : pct >= 40 ? 'match-mid' : 'match-low';
  const color = pct >= 70 ? '#22c55e' : pct >= 40 ? '#f59e0b' : '#ef4444';
  return `
    <div class="match-bar-wrap ${cls}">
      <div class="match-bar"><div class="match-bar-fill" style="width:${pct}%;background:${color}"></div></div>
      <span class="match-pct" style="color:${color}">${pct}%</span>
    </div>`;
}

/* ─── Format Date ────────────────────────────── */
function fmtDate(str) {
  if (!str) return '—';
  return new Date(str).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

/* ─── Modal helpers ──────────────────────────── */
function openModal(html) {
  closeModal();
  const overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.id = 'modal-overlay';
  overlay.innerHTML = `<div class="modal">${html}</div>`;
  overlay.addEventListener('click', (e) => { if (e.target === overlay) closeModal(); });
  document.body.appendChild(overlay);
}

function closeModal() {
  const existing = document.getElementById('modal-overlay');
  if (existing) existing.remove();
}

/* ─── Active Nav ─────────────────────────────── */
function setActiveNav() {
  const current = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-link').forEach(link => {
    const href = link.getAttribute('href') || '';
    link.classList.toggle('active', href.includes(current));
  });
}

document.addEventListener('DOMContentLoaded', setActiveNav);
