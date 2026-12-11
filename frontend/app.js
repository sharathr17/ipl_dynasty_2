/* IPL Franchise Dynasty Simulator 2: Production Frontend Client */
'use strict';

const state = {
  token: localStorage.getItem('ipl2_token') || null,
  user: null,
  catalog: null,
  dynasties: [],
  dynasty: null,
  activeTab: 'AUCTION', // AUCTION | SQUADS | TOURNAMENT | MATCH | STATS | OFFSEASON
  activeMatchId: null,
  scorecardInn: 1,
  authMode: 'LOGIN', // LOGIN | REGISTER
  squadFilterTeam: 'USER',
  squadFilterRole: 'ALL',
  squadSearch: '',
  squadSort: 'ovr',
  autoBidTimer: null,
  lotClockSeconds: 12,
  lotClockKey: null,
  lotClockTimer: null,
  lotClockPaused: false,
  liveFloorActive: true,
  liveFloorTimer: null,
  onlyMyMatches: true,
  soundEnabled: localStorage.getItem('ipl2_sound') !== 'off',
  audioCtx: null,
  watchOverTimer: null,
  xiDraftIds: [],
  newDynastyTeam: 'MI',
  lastPointer: { x: 0, y: 0 },
  prevNums: {},
  activeController: null,
  peakFlash: '',
  stadiumPov: 'BROADCAST', // BROADCAST | BATSMAN | BOWLER
};

// Origin awareness: capture pointer coordinates
if (typeof window !== 'undefined') {
  window.addEventListener('pointerdown', (e) => {
    state.lastPointer = { x: e.clientX, y: e.clientY };
  }, { passive: true });
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && state.activeController) {
      state.activeController.abort();
      state.activeController = null;
      showToast('Action cancelled.', 'info');
    }
  });
}

// =========================================================================
// UTILITIES & API CLIENT
// =========================================================================

function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}


// ---- Web Audio Synthesizer (Zero External Assets, Works Offline & Mobile) ----
function getAudioCtx() {
  if (!state.soundEnabled || typeof window === 'undefined') return null;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return null;
  if (!state.audioCtx) state.audioCtx = new AC();
  if (state.audioCtx.state === 'suspended') state.audioCtx.resume().catch(() => {});
  return state.audioCtx;
}

function triggerHaptic(kind) {
  try {
    if (typeof navigator !== 'undefined' && navigator.vibrate) {
      if (kind === 'six' || kind === 'wicket') navigator.vibrate([35, 25, 55]);
      else if (kind === 'four' || kind === 'hammer') navigator.vibrate(35);
      else if (kind === 'bid' || kind === 'bat') navigator.vibrate(18);
    }
  } catch (_) {}
}

function playSound(kind) {
  triggerHaptic(kind);
  try {
    const ctx = getAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime;
    const tone = (freq, start, dur, type = 'sine', gainVal = 0.14, endFreq = null) => {
      const osc = ctx.createOscillator();
      const g = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, start);
      if (endFreq) osc.frequency.exponentialRampToValueAtTime(Math.max(20, endFreq), start + dur);
      g.gain.setValueAtTime(0.001, start);
      g.gain.linearRampToValueAtTime(gainVal, start + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, start + dur);
      osc.connect(g);
      g.connect(ctx.destination);
      osc.start(start);
      osc.stop(start + dur + 0.02);
    };
    const noiseBurst = (start, dur, filterFreq = 900, gainVal = 0.12) => {
      const bufSize = Math.max(1, Math.floor(ctx.sampleRate * dur));
      const buf = ctx.createBuffer(1, bufSize, ctx.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < bufSize; i++) data[i] = Math.random() * 2 - 1;
      const src = ctx.createBufferSource();
      src.buffer = buf;
      const filt = ctx.createBiquadFilter();
      filt.type = 'bandpass';
      filt.frequency.setValueAtTime(filterFreq, start);
      const g = ctx.createGain();
      g.gain.setValueAtTime(gainVal, start);
      g.gain.exponentialRampToValueAtTime(0.0001, start + dur);
      src.connect(filt);
      filt.connect(g);
      g.connect(ctx.destination);
      src.start(start);
    };

    if (kind === 'bid') {
      tone(520, now, 0.07, 'triangle', 0.15, 760);
      tone(780, now + 0.05, 0.09, 'sine', 0.11);
    } else if (kind === 'tick') {
      tone(980, now, 0.04, 'square', 0.05, 620);
    } else if (kind === 'urgent_tick') {
      tone(1240, now, 0.05, 'square', 0.08, 840);
    } else if (kind === 'hammer') {
      tone(190, now, 0.11, 'triangle', 0.25, 75);
      tone(170, now + 0.13, 0.14, 'triangle', 0.28, 65);
      tone(523.25, now + 0.24, 0.18, 'sine', 0.12);
      tone(659.25, now + 0.30, 0.22, 'sine', 0.12);
    } else if (kind === 'bat') {
      noiseBurst(now, 0.05, 1600, 0.16);
      tone(240, now, 0.05, 'triangle', 0.12, 110);
    } else if (kind === 'four') {
      noiseBurst(now, 0.07, 1900, 0.22);
      noiseBurst(now + 0.08, 0.45, 700, 0.12);
      tone(523.25, now + 0.06, 0.14, 'triangle', 0.13);
      tone(659.25, now + 0.14, 0.2, 'triangle', 0.13);
    } else if (kind === 'six') {
      noiseBurst(now, 0.08, 2200, 0.28);
      noiseBurst(now + 0.07, 0.7, 850, 0.18);
      tone(523.25, now + 0.05, 0.12, 'triangle', 0.15);
      tone(659.25, now + 0.13, 0.14, 'triangle', 0.15);
      tone(783.99, now + 0.21, 0.28, 'triangle', 0.17);
      tone(1046.5, now + 0.30, 0.32, 'sine', 0.14);
    } else if (kind === 'wicket') {
      noiseBurst(now, 0.14, 2400, 0.26);
      tone(440, now + 0.04, 0.16, 'sawtooth', 0.12, 190);
      tone(220, now + 0.18, 0.28, 'sawtooth', 0.11, 95);
    }
  } catch (_) {}
}

function fmtMoney(lakhs) {
  const v = Number(lakhs || 0);
  if (v >= 100) return `₹${(v / 100).toFixed(2)} Cr`;
  return `₹${v} L`;
}

function fmtOvers(balls) {
  const b = Number(balls || 0);
  return `${Math.floor(b / 6)}.${b % 6}`;
}

function attachFlingToToast(el) {
  let startX = 0;
  let startTime = 0;
  let dx = 0;
  let dragging = false;
  el.addEventListener('pointerdown', (e) => {
    dragging = true;
    startX = e.clientX;
    startTime = performance.now();
    el.setPointerCapture?.(e.pointerId);
    el.style.transition = 'none';
  });
  el.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    dx = e.clientX - startX;
    el.style.transform = `translateX(${dx}px)`;
    el.style.opacity = String(Math.max(0.2, 1 - Math.abs(dx) / 180));
  });
  el.addEventListener('pointerup', () => {
    if (!dragging) return;
    dragging = false;
    const dt = Math.max(1, performance.now() - startTime);
    const velocity = Math.abs(dx) / dt;
    el.style.transition = 'transform 180ms ease, opacity 180ms ease';
    if (velocity > 0.35 || Math.abs(dx) > 65) {
      const dir = dx >= 0 ? 1 : -1;
      el.style.transform = `translateX(${dir * 320}px)`;
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 180);
    } else {
      el.style.transform = 'translateX(0)';
      el.style.opacity = '1';
    }
  });
}

function showToast(msg, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const el = document.createElement('div');
  const colors = {
    info: 'bg-slate-800 border-blue-500/60 text-slate-100',
    success: 'bg-emerald-950/90 border-emerald-500/60 text-emerald-100',
    error: 'bg-rose-950/90 border-rose-500/60 text-rose-100',
  };
  el.className = `pointer-events-auto border px-4 py-3 rounded-lg shadow-subtle text-sm font-medium origin-aware ${colors[type] || colors.info}`;
  el.style.cursor = 'grab';
  el.textContent = msg;
  attachFlingToToast(el);
  container.appendChild(el);
  setTimeout(() => {
    if (!el.isConnected) return;
    el.style.transition = 'opacity 250ms ease';
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 250);
  }, 3800);
}

function setLoading(active) {
  const el = document.getElementById('global-loading');
  if (!el) return;
  if (active) {
    el.classList.remove('hidden');
    el.classList.add('flex');
  } else {
    el.classList.add('hidden');
    el.classList.remove('flex');
  }
}

async function api(path, options = {}, silent = false) {
  if (!silent) setLoading(true);
  try {
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    if (state.token) headers.Authorization = `Bearer ${state.token}`;
    const res = await fetch(path, { ...options, headers });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      if (res.status === 401) {
        if (path === '/api/auth/me') {
          logout(false);
        } else if (silent) {
          stopTimers();
        }
      }
      throw new Error(data.detail || `Request failed (${res.status})`);
    }
    return data;
  } finally {
    if (!silent) setLoading(false);
  }
}

function stopTimers() {
  if (state.autoBidTimer) {
    clearInterval(state.autoBidTimer);
    state.autoBidTimer = null;
  }
  if (state.lotClockTimer) {
    clearInterval(state.lotClockTimer);
    state.lotClockTimer = null;
  }
  if (state.liveFloorTimer) {
    clearInterval(state.liveFloorTimer);
    state.liveFloorTimer = null;
  }
  if (state.watchOverTimer) {
    clearInterval(state.watchOverTimer);
    state.watchOverTimer = null;
  }
}

function logout(notify = true) {
  stopTimers();
  state.token = null;
  state.user = null;
  state.dynasty = null;
  state.dynasties = [];
  localStorage.removeItem('ipl2_token');
  if (notify) showToast('Signed out.', 'info');
  render();
}


// =========================================================================
// MOTION & INTERACTION ENGINE
// =========================================================================

function animateRollingNumbers() {
  document.querySelectorAll('[data-roll-key]').forEach((el) => {
    const key = el.getAttribute('data-roll-key');
    const target = Number(el.getAttribute('data-roll-val') || 0);
    const kind = el.getAttribute('data-roll-kind') || 'int';
    const prev = state.prevNums[key];
    state.prevNums[key] = target;
    if (prev === undefined || prev === target) return;
    const start = performance.now();
    const duration = 300;
    const step = (now) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      const cur = Math.round(prev + (target - prev) * eased);
      el.textContent = kind === 'money' ? fmtMoney(cur) : String(cur);
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
}

function flyToTarget(fromEl, targetSelector, label) {
  if (!fromEl) return;
  const dest = document.querySelector(targetSelector);
  if (!dest) return;
  const r1 = fromEl.getBoundingClientRect();
  const r2 = dest.getBoundingClientRect();
  const badge = document.createElement('div');
  badge.className = 'fly-badge';
  badge.textContent = label;
  badge.style.left = `${r1.left + r1.width / 2}px`;
  badge.style.top = `${r1.top + r1.height / 2}px`;
  document.body.appendChild(badge);
  requestAnimationFrame(() => {
    const dx = r2.left + r2.width / 2 - (r1.left + r1.width / 2);
    const dy = r2.top + r2.height / 2 - (r1.top + r1.height / 2);
    badge.style.transform = `translate(${dx}px, ${dy}px) scale(0.75)`;
    badge.style.opacity = '0.2';
  });
  setTimeout(() => badge.remove(), 430);
}

function attachRubberBanding() {
  document.querySelectorAll('.rubber-scroll').forEach((el) => {
    let pullY = 0;
    let startY = 0;
    let pulling = false;
    el.addEventListener('pointerdown', (e) => {
      startY = e.clientY;
      pulling = true;
    });
    el.addEventListener('pointermove', (e) => {
      if (!pulling) return;
      const dy = e.clientY - startY;
      const atTop = el.scrollTop <= 0 && dy > 0;
      const atBottom = el.scrollTop + el.clientHeight >= el.scrollHeight - 1 && dy < 0;
      if (atTop || atBottom) {
        pullY = Math.max(-18, Math.min(18, dy * 0.22));
        el.style.transform = `translateY(${pullY}px)`;
      }
    });
    const release = () => {
      if (!pulling) return;
      pulling = false;
      el.style.transform = 'translateY(0)';
    };
    el.addEventListener('pointerup', release);
    el.addEventListener('pointercancel', release);
  });
}

async function morphButtonAction(btn, workingLabel, asyncFn, onDone) {
  if (state.activeController) {
    state.activeController.abort();
    state.activeController = null;
    if (btn) btn.classList.remove('btn-morph-loading');
    showToast('Cancelled.', 'info');
    return;
  }
  const origText = btn ? btn.textContent : '';
  const controller = new AbortController();
  state.activeController = controller;
  if (btn) {
    btn.classList.add('btn-morph-loading');
    btn.textContent = `${workingLabel} (Tap to cancel)`;
  }
  try {
    const res = await asyncFn(controller.signal);
    if (onDone) onDone(res);
  } catch (err) {
    if (err.name !== 'AbortError') showToast(err.message, 'error');
  } finally {
    if (state.activeController === controller) state.activeController = null;
    if (btn && btn.isConnected) {
      btn.classList.remove('btn-morph-loading');
      btn.textContent = origText;
    }
  }
}

function transitionRender(updateFn) {
  if (typeof document !== 'undefined' && typeof document.startViewTransition === 'function') {
    document.startViewTransition(() => {
      updateFn();
    });
  } else {
    updateFn();
  }
}

// =========================================================================
// FRANCHISE SVG CRESTS
// =========================================================================

function franchiseCrest(teamId, size = 36) {
  const f = state.catalog?.franchises?.[teamId];
  if (!f) return '';
  const bg = f.color || '#2563eb';
  const accent = f.accent || '#facc15';
  const short = escapeHtml(f.short || teamId);
  return `
    <svg width="${size}" height="${size}" viewBox="0 0 64 64" class="shrink-0" aria-label="${short} crest">
      <path d="M32 4 L56 14 V34 C56 47 44 56 32 60 C20 56 8 47 8 34 V14 Z"
            fill="${bg}" stroke="${accent}" stroke-width="3"/>
      <text x="32" y="38" text-anchor="middle" fill="#ffffff" font-family="system-ui, sans-serif" font-weight="800" font-size="16" letter-spacing="0.5">${short}</text>
    </svg>
  `;
}


function playerAvatarSvg(player, teamId, size = 34) {
  if (!player) return '';
  const f = state.catalog?.franchises?.[teamId || player.team];
  const jersey = f?.color || '#334155';
  const accent = f?.accent || '#94a3b8';
  const idNum = Number(player.id || 1);
  const nameStr = String(player.name || 'Player');
  let hash = idNum * 31;
  for (let i = 0; i < nameStr.length; i++) hash = (hash * 33 + nameStr.charCodeAt(i)) >>> 0;

  const c = String(player.country || 'India').toLowerCase();
  const isAusEngNzSa = /australia|england|new zealand|south africa/.test(c);
  const isWi = /west indies/.test(c);
  const skins = isWi
    ? ['#8d5524', '#704214', '#a5693d', '#6b3e1b']
    : isAusEngNzSa
    ? ['#ffdbac', '#f1c27d', '#f5cfa0', '#e0ac69']
    : ['#d89c6a', '#c68642', '#e0ac69', '#b87339'];
  const skinShadows = isWi
    ? ['#6f4119', '#56310d', '#86522c', '#4f2c12']
    : isAusEngNzSa
    ? ['#e4b783', '#d4a360', '#d8ae7c', '#c38c4e']
    : ['#bc804f', '#a66b2e', '#c28b4d', '#985925'];

  const sIdx = hash % skins.length;
  const skin = skins[sIdx];
  const skinShadow = skinShadows[sIdx];

  const hairs = isAusEngNzSa
    ? ['#2e221b', '#4a3728', '#7c5836', '#1e293b']
    : ['#141820', '#1f1916', '#2b211b', '#0f172a'];
  const hair = hairs[(hash >> 3) % hairs.length];

  const hairStyle = (hash >> 5) % 4;   // 0: fade/quiff, 1: side-part, 2: textured/curly, 3: team cap
  const beardStyle = (hash >> 7) % 4;  // 0: clean, 1: light stubble, 2: full beard, 3: goatee/mustache
  const uid = `av_${idNum}_${hash % 997}`;
  const nameEsc = escapeHtml(nameStr);
  const role = String(player.role || 'BAT').toUpperCase();
  const isBowler = role === 'BOWL';
  const isSpinBowler = isBowler && /spin|jadeja|rashid|narine|kuldeep|chahal|axar|ashwin|varun|bishnoi|zampa|hasaranga|santner|noor|suyash/i.test(nameStr);
  const hasBowlerBand = isBowler && (hash % 3 === 1);
  const hasSportShades = isBowler && (hash % 4 === 2);

  let hairSvg = '';
  if (hairStyle === 3) {
    hairSvg = `
      <path d="M19 25 C19 13, 45 13, 45 25 L43 27 L21 27 Z" fill="${jersey}"/>
      <path d="M18 24.5 Q32 20.5 46 24.5 L44 27.5 Q32 24.5 20 27.5 Z" fill="${accent}"/>
      <circle cx="32" cy="18.5" r="2.2" fill="${accent}" opacity="0.9"/>
    `;
  } else if (hairStyle === 2) {
    hairSvg = `
      <path d="M19 28 C17 18, 22 12, 32 12 C42 12, 47 18, 45 28 C43 22, 39 19, 32 19 C25 19, 21 22, 19 28 Z" fill="${hair}"/>
      <circle cx="24" cy="17" r="3" fill="${hair}"/><circle cx="32" cy="15.5" r="3.5" fill="${hair}"/><circle cx="40" cy="17" r="3" fill="${hair}"/>
    `;
  } else if (hairStyle === 1) {
    hairSvg = `
      <path d="M20 28 C19 17, 25 13, 33 13 C41 13, 45 18, 44 28 C42 22, 38 19, 31 20 C25 21, 22 23, 20 28 Z" fill="${hair}"/>
      <path d="M25 15.5 Q33 13.5 41 17.5" fill="none" stroke="#ffffff" stroke-width="0.6" opacity="0.22"/>
    `;
  } else {
    hairSvg = `
      <path d="M20 28 C19.5 18, 24 12.5, 32 12.5 C40 12.5, 44.5 18, 44 28 C42.5 21.5, 38 19, 32 19 C26 19, 21.5 21.5, 20 28 Z" fill="${hair}"/>
    `;
  }

  let beardSvg = '';
  if (beardStyle === 2) {
    beardSvg = `<path d="M21.5 31 C21.5 40, 26.5 44.5, 32 44.5 C37.5 44.5, 42.5 40, 42.5 31 C40.5 36.5, 36.5 38.5, 32 38.5 C27.5 38.5, 23.5 36.5, 21.5 31 Z" fill="${hair}" opacity="0.88"/>`;
  } else if (beardStyle === 1) {
    beardSvg = `<path d="M22 32 C22.5 39, 27 43.2, 32 43.2 C37 43.2, 41.5 39, 42 32 C39.5 37, 36 39, 32 39 C28 39, 24.5 37, 22 32 Z" fill="${hair}" opacity="0.32"/>`;
  } else if (beardStyle === 3) {
    beardSvg = `
      <path d="M27.5 35.5 Q32 33.8 36.5 35.5" fill="none" stroke="${hair}" stroke-width="1.5" stroke-linecap="round" opacity="0.85"/>
      <path d="M28.5 40.5 Q32 43.5 35.5 40.5" fill="none" stroke="${hair}" stroke-width="2" stroke-linecap="round" opacity="0.85"/>
    `;
  }

  return `
    <svg width="${size}" height="${size}" viewBox="0 0 64 64" class="shrink-0 rounded-md border border-slate-700/80 bg-surface-950" aria-label="${nameEsc} portrait">
      <defs>
        <radialGradient id="${uid}_bg" cx="50%" cy="38%" r="65%">
          <stop offset="0%" stop-color="${jersey}" stop-opacity="0.35"/>
          <stop offset="100%" stop-color="#0c0f14" stop-opacity="1"/>
        </radialGradient>
        <linearGradient id="${uid}_skin" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="${skin}"/>
          <stop offset="100%" stop-color="${skinShadow}"/>
        </linearGradient>
      </defs>
      <defs>
        <radialGradient id="${uid}_ball" cx="35%" cy="30%" r="68%">
          <stop offset="0%" stop-color="#f87171"/>
          <stop offset="45%" stop-color="#dc2626"/>
          <stop offset="100%" stop-color="#7f1d1d"/>
        </radialGradient>
      </defs>
      <rect x="0" y="0" width="64" height="64" fill="url(#${uid}_bg)"/>
      ${isBowler ? (isSpinBowler
        ? `<circle cx="51" cy="51" r="11.5" fill="none" stroke="${accent}" stroke-width="1" stroke-dasharray="3 2.5" opacity="0.45"/>`
        : `<g opacity="0.35" stroke="${accent}" stroke-width="1.4" stroke-linecap="round"><line x1="6" y1="14" x2="18" y2="14"/><line x1="4" y1="20" x2="14" y2="20"/><line x1="48" y1="14" x2="60" y2="14"/></g>`) : ''}
      <!-- Shoulders & Team Jersey -->
      <path d="M8 64 C9 49, 18 45, 32 45 C46 45, 55 49, 56 64 Z" fill="${jersey}"/>
      <path d="M13 64 L19 47 L23 47 L18 64 Z" fill="${accent}" opacity="0.75"/>
      <path d="M51 64 L45 47 L41 47 L46 64 Z" fill="${accent}" opacity="0.75"/>
      <!-- Neck & Collar -->
      <path d="M27 39 L27 48 C27 51, 37 51, 37 48 L37 39 Z" fill="${skinShadow}"/>
      <path d="M24 45 L32 53 L40 45" fill="none" stroke="${accent}" stroke-width="2.2" stroke-linejoin="round"/>
      <!-- Ears -->
      <ellipse cx="20.5" cy="30" rx="2.2" ry="3.8" fill="${skinShadow}"/>
      <ellipse cx="43.5" cy="30" rx="2.2" ry="3.8" fill="${skinShadow}"/>
      <!-- Sculpted Head -->
      <path d="M21 25 C21 17, 43 17, 43 25 L43 32 C43 39, 37.5 43.5, 32 43.5 C26.5 43.5, 21 39, 21 32 Z" fill="url(#${uid}_skin)"/>
      <!-- Hair / Cap -->
      ${hairSvg}
      ${hasBowlerBand && hairStyle !== 3 ? `<rect x="20.5" y="21.2" width="23" height="3.2" rx="1.2" fill="${jersey}" stroke="${accent}" stroke-width="0.6"/>` : ''}
      <!-- Eyebrows -->
      <path d="M24.2 26.2 Q26.8 24.8 29.2 26" fill="none" stroke="${hair}" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M34.8 26 Q37.2 24.8 39.8 26.2" fill="none" stroke="${hair}" stroke-width="1.4" stroke-linecap="round"/>
      <!-- Eyes / Sport Shades -->
      ${hasSportShades ? `
        <path d="M22.5 27.2 L30.2 27.2 L29.4 31.2 Q26 32.2 23 30.8 Z" fill="#0f172a" stroke="${accent}" stroke-width="0.7"/>
        <path d="M33.8 27.2 L41.5 27.2 L41 30.8 Q38 32.2 34.6 31.2 Z" fill="#0f172a" stroke="${accent}" stroke-width="0.7"/>
        <line x1="30.2" y1="28.2" x2="33.8" y2="28.2" stroke="${accent}" stroke-width="0.9"/>
        <line x1="24" y1="28.3" x2="27.5" y2="29.6" stroke="#ffffff" stroke-width="0.7" opacity="0.45"/>
      ` : `
        <ellipse cx="26.8" cy="28.6" rx="2" ry="1.3" fill="#f8fafc"/>
        <ellipse cx="37.2" cy="28.6" rx="2" ry="1.3" fill="#f8fafc"/>
        <circle cx="26.9" cy="28.6" r="1.05" fill="#1e1b18"/>
        <circle cx="37.3" cy="28.6" r="1.05" fill="#1e1b18"/>
        <circle cx="27.3" cy="28.2" r="0.35" fill="#ffffff"/>
        <circle cx="37.7" cy="28.2" r="0.35" fill="#ffffff"/>
      `}
      <!-- Nose Bridge & Mouth -->
      <path d="M32 28.5 L31.2 33.2 L33 33.6" fill="none" stroke="${skinShadow}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Facial Hair -->
      ${beardSvg}
      <path d="M28.8 37.4 Q32 39.1 35.2 37.4" fill="none" stroke="#7c2d12" stroke-width="1.2" stroke-linecap="round" opacity="0.75"/>
      ${isBowler ? `
        <!-- Bowler's 3D Stitched Leather Cricket Ball -->
        <circle cx="51" cy="51" r="8.2" fill="#0f172a" opacity="0.65"/>
        <circle cx="51" cy="51" r="7.2" fill="url(#${uid}_ball)" stroke="#fecaca" stroke-width="0.6"/>
        <path d="M46.5 46.2 Q51 51 55.5 55.8" fill="none" stroke="#fef2f2" stroke-width="1.1" stroke-dasharray="1.5 1.2" stroke-linecap="round"/>
        <path d="M47.8 45.2 Q52.2 49.8 56.5 54.5" fill="none" stroke="#fef2f2" stroke-width="0.8" stroke-dasharray="1.5 1.2" stroke-linecap="round" opacity="0.8"/>
      ` : role === 'WK' ? `
        <!-- Wicketkeeper Glove Badge -->
        <circle cx="51" cy="51" r="7.8" fill="#0f172a" opacity="0.65"/>
        <rect x="46.5" y="46" width="9" height="10" rx="2.5" fill="#f8fafc" stroke="${accent}" stroke-width="1"/>
        <line x1="48.5" y1="46" x2="48.5" y2="50" stroke="${jersey}" stroke-width="1.1"/>
        <line x1="51" y1="46" x2="51" y2="50" stroke="${jersey}" stroke-width="1.1"/>
        <line x1="53.5" y1="46" x2="53.5" y2="50" stroke="${jersey}" stroke-width="1.1"/>
      ` : role === 'AR' ? `
        <!-- All-Rounder Bat & Ball Badge -->
        <circle cx="51" cy="51" r="8" fill="#0f172a" opacity="0.65"/>
        <line x1="46" y1="56" x2="55" y2="46" stroke="#f5d08a" stroke-width="3" stroke-linecap="round"/>
        <line x1="46" y1="56" x2="48.5" y2="53.2" stroke="#1e293b" stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="54.5" cy="54" r="3.2" fill="url(#${uid}_ball)" stroke="#fecaca" stroke-width="0.5"/>
      ` : `
        <!-- Batter Willow Bat Badge -->
        <circle cx="51" cy="51" r="7.8" fill="#0f172a" opacity="0.65"/>
        <line x1="46.5" y1="55.5" x2="55.5" y2="46.5" stroke="#f5d08a" stroke-width="3.2" stroke-linecap="round"/>
        <line x1="46.5" y1="55.5" x2="49" y2="53" stroke="#1e293b" stroke-width="2" stroke-linecap="round"/>
      `}
    </svg>
  `;
}

// =========================================================================
// BOOTSTRAP
// =========================================================================

async function bootstrap() {
  try {
    state.catalog = await api('/api/catalog', {}, true);
    if (state.token) {
      const me = await api('/api/auth/me', {}, true);
      state.user = me.user;
      await loadDynasties();
    }
  } catch (err) {
    state.token = null;
    localStorage.removeItem('ipl2_token');
  }
  render();
}

async function loadDynasties() {
  const res = await api('/api/dynasties', {}, true);
  state.dynasties = res.dynasties || [];
}

async function openDynasty(dynastyId) {
  stopTimers();
  const res = await api(`/api/dynasties/${dynastyId}`);
  state.dynasty = res.dynasty;
  state.activeTab = state.dynasty.phase;
  state.activeMatchId = null;
  state.xiDraftIds = [];
  syncAutoBidLoop();
  render();
}

function applyDynastyPayload(res) {
  if (res.dynasty) {
    state.dynasty = res.dynasty;
    if (state.activeMatchId) {
      const m = state.dynasty.matches.find((x) => x.id === state.activeMatchId);
      if (m && m.liveState && m.liveState.xiDone && state.xiDraftIds.length === 0) {
        state.xiDraftIds = [...(m.liveState.userXIIds || [])];
      }
    }
  }
  if (res.message) showToast(res.message, 'success');
  syncAutoBidLoop();
  render();
}

function syncAutoBidLoop() {
  const d = state.dynasty;
  const shouldRun = d && d.phase === 'AUCTION' && d.auction && d.auction.autoBidActive && !d.auction.finished;
  if (shouldRun && !state.autoBidTimer) {
    state.autoBidTimer = setInterval(async () => {
      try {
        if (!state.dynasty || state.dynasty.phase !== 'AUCTION' || !state.dynasty.auction.autoBidActive || state.dynasty.auction.finished) {
          stopTimers();
          return;
        }
        const res = await api(`/api/dynasties/${state.dynasty.id}/auction/ai-tick`, { method: 'POST' }, true);
        state.dynasty = res.dynasty;
        if (state.dynasty.auction.finished) stopTimers();
        render();
      } catch (_) {
        stopTimers();
      }
    }, 950);
  } else if (!shouldRun && state.autoBidTimer) {
    clearInterval(state.autoBidTimer);
    state.autoBidTimer = null;
  }
  syncLotClock();
}

function getAuctionCallout(sec) {
  if (state.lotClockPaused) return 'FLOOR PAUSED';
  if (sec <= 0) return 'GAVEL DOWN!';
  if (sec <= 2) return 'GOING TWICE!';
  if (sec <= 5) return 'GOING ONCE!';
  return 'BIDDING OPEN';
}

function updateLotClockDom() {
  const valEl = document.getElementById('auc-shot-clock-val');
  const barEl = document.getElementById('auc-shot-clock-bar');
  const callEl = document.getElementById('auc-gavel-callout');
  if (valEl) {
    valEl.textContent = state.lotClockPaused ? `${state.lotClockSeconds}s (Paused)` : `${state.lotClockSeconds}s`;
    valEl.className = 'text-xs font-mono font-bold ' + (
      state.lotClockSeconds <= 2 ? 'text-rose-400' : state.lotClockSeconds <= 5 ? 'text-amber-300' : 'text-emerald-400'
    );
  }
  if (callEl) {
    callEl.textContent = getAuctionCallout(state.lotClockSeconds);
    callEl.className = 'px-2 py-0.5 text-[10px] font-mono font-bold rounded border ' + (
      state.lotClockSeconds <= 2
        ? 'bg-rose-950/90 border-rose-500/60 text-rose-300'
        : state.lotClockSeconds <= 5
        ? 'bg-amber-950/30 border-amber-500/40 text-amber-300'
        : 'bg-emerald-500/15 border-emerald-500/40 text-emerald-300'
    );
  }
  if (barEl) {
    const pct = Math.max(0, Math.min(100, Math.round((state.lotClockSeconds / 12) * 100)));
    barEl.style.width = `${pct}%`;
    barEl.style.backgroundColor = state.lotClockSeconds <= 2 ? '#f43f5e' : state.lotClockSeconds <= 5 ? '#f59e0b' : '#10b981';
  }
}

function syncLotClock() {
  const d = state.dynasty;
  const active = d && d.phase === 'AUCTION' && d.auction && !d.auction.finished && state.activeTab === 'AUCTION';
  if (!active) {
    if (state.lotClockTimer) {
      clearInterval(state.lotClockTimer);
      state.lotClockTimer = null;
    }
    return;
  }
  const auc = d.auction;
  const key = `${auc.currentLotPlayerId}:${auc.currentBid}:${auc.highBidder || ''}`;
  if (key !== state.lotClockKey) {
    state.lotClockKey = key;
    state.lotClockSeconds = 12;
  }
  updateLotClockDom();
  if (!state.lotClockTimer) {
    state.lotClockTimer = setInterval(async () => {
      const cur = state.dynasty;
      if (!cur || cur.phase !== 'AUCTION' || !cur.auction || cur.auction.finished || state.activeTab !== 'AUCTION') {
        clearInterval(state.lotClockTimer);
        state.lotClockTimer = null;
        return;
      }
      if (state.lotClockPaused) return;
      state.lotClockSeconds = Math.max(0, state.lotClockSeconds - 1);
      if (state.lotClockSeconds > 0 && state.lotClockSeconds <= 2) playSound('urgent_tick');
      else if (state.lotClockSeconds > 2 && state.lotClockSeconds <= 5) playSound('tick');
      updateLotClockDom();
      if (state.lotClockSeconds === 0) {
        state.lotClockPaused = true;
        try {
          const res = await api(`/api/dynasties/${cur.id}/auction/hammer`, { method: 'POST' }, true);
          state.lotClockPaused = false;
          state.lotClockKey = null;
          applyDynastyPayload(res);
        } catch (_) {
          state.lotClockPaused = false;
        }
      }
    }, 1000);
  }
  if (state.liveFloorActive && !state.liveFloorTimer) {
    state.liveFloorTimer = setInterval(async () => {
      const cur = state.dynasty;
      if (!cur || cur.phase !== 'AUCTION' || !cur.auction || cur.auction.finished || state.activeTab !== 'AUCTION') {
        clearInterval(state.liveFloorTimer);
        state.liveFloorTimer = null;
        return;
      }
      if (state.lotClockPaused || !state.liveFloorActive) return;
      if (state.lotClockSeconds <= 1 || state.lotClockSeconds >= 11) return;
      try {
        const res = await api(`/api/dynasties/${cur.id}/auction/ai-tick`, { method: 'POST' }, true);
        if (res && res.dynasty) {
          applyDynastyPayload(res);
        }
      } catch (_) {}
    }, 1800);
  } else if (!state.liveFloorActive && state.liveFloorTimer) {
    clearInterval(state.liveFloorTimer);
    state.liveFloorTimer = null;
  }
}

// =========================================================================
// MAIN RENDERER
// =========================================================================

function render() {
  const root = document.getElementById('app-root');
  if (!root) return;
  if (state.lastPointer.x || state.lastPointer.y) {
    root.style.setProperty('--origin-x', `${state.lastPointer.x}px`);
    root.style.setProperty('--origin-y', `${state.lastPointer.y}px`);
  }
  if (!state.user) {
    root.innerHTML = renderAuthView();
    bindAuthEvents();
    return;
  }
  if (!state.dynasty) {
    root.innerHTML = renderDynastyHub();
    bindHubEvents();
    return;
  }
  root.innerHTML = renderWorkspace();
  bindWorkspaceEvents();
  animateRollingNumbers();
  attachRubberBanding();
}

// =========================================================================
// AUTH VIEW
// =========================================================================

function renderAuthView() {
  const isReg = state.authMode === 'REGISTER';
  return `
    <div class="min-h-screen flex items-center justify-center px-4 py-10 ">
      <div class="w-full max-w-md panel p-7 shadow-subtle">
        <div class="stadium-hero-banner rounded-lg p-3 mb-5 overflow-hidden">
          <svg viewBox="0 0 320 66" class="w-full h-16 mb-2 rounded" aria-hidden="true">
            <rect x="0" y="0" width="320" height="44" fill="#091326"/>
            <line x1="24" y1="14" x2="24" y2="44" stroke="#475569" stroke-width="2"/>
            <rect x="10" y="6" width="28" height="10" rx="2" fill="#0f172a" stroke="#64748b" stroke-width="0.8"/>
            <circle cx="16" cy="11" r="1.5" fill="#fef9c3"/><circle cx="22" cy="11" r="1.5" fill="#fef9c3"/><circle cx="28" cy="11" r="1.5" fill="#fef9c3"/><circle cx="34" cy="11" r="1.5" fill="#fef9c3"/>
            <line x1="296" y1="14" x2="296" y2="44" stroke="#475569" stroke-width="2"/>
            <rect x="282" y="6" width="28" height="10" rx="2" fill="#0f172a" stroke="#64748b" stroke-width="0.8"/>
            <circle cx="288" cy="11" r="1.5" fill="#fef9c3"/><circle cx="294" cy="11" r="1.5" fill="#fef9c3"/><circle cx="300" cy="11" r="1.5" fill="#fef9c3"/><circle cx="306" cy="11" r="1.5" fill="#fef9c3"/>
            <rect x="76" y="4" width="168" height="36" rx="3" fill="#062e17" stroke="#94a3b8" stroke-width="1"/>
            <text x="160" y="19" text-anchor="middle" fill="#facc15" font-size="10" font-weight="900" font-family="monospace" letter-spacing="1.2">IPL DYNASTY 2</text>
            <text x="160" y="33" text-anchor="middle" fill="#86efac" font-size="7.5" font-weight="700" font-family="monospace">FLOODLIT STADIUM EDITION</text>
            <ellipse cx="160" cy="68" rx="154" ry="26" fill="#15803d" stroke="#f8fafc" stroke-width="1.5"/>
            <polygon points="148,46 172,46 178,66 142,66" fill="#d8b589" stroke="#a68153" stroke-width="0.8"/>
          </svg>
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-lg bg-blue-600 flex items-center justify-center font-extrabold text-white text-sm shrink-0">IPL</div>
            <div>
              <h2 class="text-lg font-bold tracking-tight text-white">Manager Sign-In</h2>
              <p class="text-[11px] text-slate-300">Multi-Season Franchise &amp; Auction Strategy</p>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-1 p-1 rounded-lg bg-surface-950 border border-slate-800 mb-5">
          <button type="button" id="tab-login" class="py-2 text-sm font-medium rounded-md ${!isReg ? 'bg-blue-600 text-white' : 'text-slate-400 hover:text-white'}">Sign In</button>
          <button type="button" id="tab-register" class="py-2 text-sm font-medium rounded-md ${isReg ? 'bg-blue-600 text-white' : 'text-slate-400 hover:text-white'}">Create Account</button>
        </div>

        <form id="auth-form" class="space-y-4">
          ${isReg ? `
            <div>
              <label class="block text-xs font-medium text-slate-300 mb-1">Manager Username</label>
              <input id="auth-username" type="text" required minlength="3" maxlength="32" placeholder="e.g. CoachVikram"
                class="w-full px-3 py-2 rounded-lg bg-surface-950 border border-slate-700 text-sm text-white focus:outline-none focus:border-blue-500" />
            </div>
          ` : ''}
          <div>
            <label class="block text-xs font-medium text-slate-300 mb-1">${isReg ? 'Email Address' : 'Email or Username'}</label>
            <input id="auth-email" type="${isReg ? 'email' : 'text'}" required placeholder="${isReg ? 'manager@example.com' : 'email or username'}"
              class="w-full px-3 py-2 rounded-lg bg-surface-950 border border-slate-700 text-sm text-white focus:outline-none focus:border-blue-500" />
          </div>
          <div>
            <label class="block text-xs font-medium text-slate-300 mb-1">Password</label>
            <input id="auth-password" type="password" required minlength="6" placeholder="Minimum 6 characters"
              class="w-full px-3 py-2 rounded-lg bg-surface-950 border border-slate-700 text-sm text-white focus:outline-none focus:border-blue-500" />
          </div>
          <button type="submit" class="w-full py-2.5 btn-primary text-sm">${isReg ? 'Create Manager Account' : 'Sign In to War Room'}</button>
        </form>

        <div class="my-5 flex items-center gap-3">
          <div class="h-px flex-1 bg-slate-800"></div>
          <span class="text-xs text-slate-500 uppercase tracking-wider">or</span>
          <div class="h-px flex-1 bg-slate-800"></div>
        </div>

        <button type="button" id="btn-guest" class="w-full py-2.5 btn-secondary text-sm flex items-center justify-center gap-2">
          <span>Quick Play as Guest Manager</span>
        </button>
      </div>
    </div>
  `;
}

function bindAuthEvents() {
  document.getElementById('tab-login')?.addEventListener('click', () => {
    state.authMode = 'LOGIN';
    render();
  });
  document.getElementById('tab-register')?.addEventListener('click', () => {
    state.authMode = 'REGISTER';
    render();
  });
  document.getElementById('auth-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('auth-email').value.trim();
    const password = document.getElementById('auth-password').value;
    try {
      let res;
      if (state.authMode === 'REGISTER') {
        const username = document.getElementById('auth-username').value.trim();
        res = await api('/api/auth/register', {
          method: 'POST',
          body: JSON.stringify({ username, email, password }),
        });
      } else {
        res = await api('/api/auth/login', {
          method: 'POST',
          body: JSON.stringify({ email, password }),
        });
      }
      state.token = res.token;
      state.user = res.user;
      localStorage.setItem('ipl2_token', res.token);
      await loadDynasties();
      showToast(`Welcome, ${res.user.username}!`, 'success');
      render();
    } catch (err) {
      showToast(err.message, 'error');
    }
  });
  document.getElementById('btn-guest')?.addEventListener('click', async () => {
    try {
      const res = await api('/api/auth/guest', { method: 'POST' });
      state.token = res.token;
      state.user = res.user;
      localStorage.setItem('ipl2_token', res.token);
      await loadDynasties();
      showToast(`Signed in as ${res.user.username}`, 'success');
      render();
    } catch (err) {
      showToast(err.message, 'error');
    }
  });
}

// =========================================================================
// DYNASTY HUB
// =========================================================================

function renderDynastyHub() {
  const franchises = state.catalog?.franchises || {};
  const teamIds = state.catalog?.teamIds || [];
  return `
    <header class="border-b border-slate-800 bg-surface-900/90  sticky top-0 z-20">
      <div class="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center font-bold text-white text-sm">IPL</div>
          <span class="font-bold text-white tracking-tight">IPL Dynasty Simulator 2</span>
        </div>
        <div class="flex items-center gap-3">
          <span class="text-xs text-slate-400 hidden sm:inline">Manager: <strong class="text-slate-200">${escapeHtml(state.user.username)}</strong></span>
          <button id="btn-logout" class="btn-secondary px-3 py-1.5 text-xs">Sign Out</button>
        </div>
      </div>
    </header>

    <main class="max-w-6xl mx-auto w-full px-4 py-8 grid grid-cols-1 lg:grid-cols-12 gap-6">
      <section class="lg:col-span-7 panel p-5 sm:p-6">
        <div class="stadium-led-bar rounded-lg px-3 py-2 mb-4 flex items-center justify-between gap-2">
          <span class="text-[11px] font-mono font-bold text-amber-300 tracking-wider uppercase">Stadium Control · Franchise Draft</span>
          <span class="text-[10px] font-mono text-emerald-300">₹150 Cr · 200 Players</span>
        </div>
        <h2 class="text-lg font-bold text-white mb-1">Start a New Franchise Dynasty</h2>
        <p class="text-xs text-slate-400 mb-5">Select your IPL franchise, enter the ₹150 Cr Mega Auction with 200 real players, and build a multi-season dynasty.</p>

        <form id="create-dynasty-form" class="space-y-5">
          <div>
            <label class="block text-xs font-medium text-slate-300 mb-1.5">Dynasty Name</label>
            <input id="dynasty-name" type="text" required minlength="2" maxlength="60" value="My IPL Dynasty"
              class="w-full px-3 py-2 rounded-lg bg-surface-950 border border-slate-700 text-sm text-white focus:outline-none focus:border-blue-500" />
          </div>

          <div>
            <label class="block text-xs font-medium text-slate-300 mb-2">Choose Franchise</label>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              ${teamIds.map((tid) => {
                const f = franchises[tid];
                const selected = state.newDynastyTeam === tid;
                return `
                  <button type="button" data-pick-team="${tid}"
                    class="text-left p-3 rounded-lg border transition-all flex items-center gap-3 ${selected ? 'bg-blue-600/15 border-blue-500 ring-1 ring-blue-500/40' : 'bg-surface-950 border-slate-800 hover:border-slate-600'}">
                    ${franchiseCrest(tid, 40)}
                    <div class="min-w-0">
                      <div class="text-sm font-semibold text-white truncate">${escapeHtml(f.name)}</div>
                      <div class="text-[11px] text-slate-400 truncate">${escapeHtml(f.ground.name)}</div>
                      <div class="text-[11px] text-slate-500 font-mono">Avg 1st: ${f.ground.avg1st} · Pace ${f.ground.pace}/Spin ${f.ground.spin}</div>
                    </div>
                  </button>
                `;
              }).join('')}
            </div>
          </div>

          <button type="submit" class="w-full py-2.5 btn-primary text-sm">Launch Franchise &amp; Enter Auction</button>
        </form>
      </section>

      <section class="lg:col-span-5 panel p-6 flex flex-col">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-lg font-bold text-white">Saved Dynasties</h2>
          <span class="text-xs font-mono text-slate-400">${state.dynasties.length} saved</span>
        </div>

        ${state.dynasties.length === 0 ? `
          <div class="flex-1 flex flex-col items-center justify-center text-center py-10 px-4 border border-dashed border-slate-800 rounded-lg">
            <p class="text-sm font-medium text-slate-300">No dynasties yet</p>
            <p class="text-xs text-slate-500 mt-1">Create your first franchise on the left to begin.</p>
          </div>
        ` : `
          <div class="space-y-3 overflow-y-auto max-h-[480px] pr-1">
            ${state.dynasties.map((d) => `
              <div class="panel-inner p-3.5 flex items-center justify-between gap-3">
                <div class="flex items-center gap-3 min-w-0">
                  ${franchiseCrest(d.user_team_id, 36)}
                  <div class="min-w-0">
                    <div class="text-sm font-semibold text-white truncate">${escapeHtml(d.name)}</div>
                    <div class="text-xs text-slate-400 font-mono">Season ${d.season} · ${escapeHtml(d.phase)}</div>
                  </div>
                </div>
                <div class="flex items-center gap-2 shrink-0">
                  <button type="button" data-open-dynasty="${d.id}" class="btn-primary px-3 py-1.5 text-xs">Resume</button>
                  <button type="button" data-del-dynasty="${d.id}" class="btn-secondary px-2.5 py-1.5 text-xs text-rose-300 hover:border-rose-500/60" title="Delete Dynasty">Del</button>
                </div>
              </div>
            `).join('')}
          </div>
        `}
      </section>
    </main>
  `;
}

function bindHubEvents() {
  document.getElementById('btn-logout')?.addEventListener('click', () => logout(true));
  document.querySelectorAll('[data-pick-team]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.newDynastyTeam = btn.getAttribute('data-pick-team');
      render();
    });
  });
  document.getElementById('create-dynasty-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('dynasty-name').value.trim();
    try {
      const res = await api('/api/dynasties', {
        method: 'POST',
        body: JSON.stringify({ name, user_team_id: state.newDynastyTeam }),
      });
      await loadDynasties();
      applyDynastyPayload(res);
      state.activeTab = 'AUCTION';
      render();
    } catch (err) {
      showToast(err.message, 'error');
    }
  });
  document.querySelectorAll('[data-open-dynasty]').forEach((btn) => {
    btn.addEventListener('click', () => openDynasty(Number(btn.getAttribute('data-open-dynasty'))).catch((e) => showToast(e.message, 'error')));
  });
  document.querySelectorAll('[data-del-dynasty]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const id = Number(btn.getAttribute('data-del-dynasty'));
      if (!confirm('Delete this dynasty permanently?')) return;
      try {
        await api(`/api/dynasties/${id}`, { method: 'DELETE' });
        await loadDynasties();
        showToast('Dynasty deleted.', 'info');
        render();
      } catch (err) {
        showToast(err.message, 'error');
      }
    });
  });
}

// =========================================================================
// WORKSPACE SHELL
// =========================================================================

function renderWorkspace() {
  const d = state.dynasty;
  const uid = d.userTeamId;
  const team = d.teams[uid];
  const squad = d.players.filter((p) => p.team === uid);
  const osCount = squad.filter((p) => p.overseas).length;

  const tabs = [
    { id: 'AUCTION', label: 'Auction Room', short: 'Auction', icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m14 13-7.5 7.5c-.83.83-2.17.83-3 0 0 0 0 0 0 0a2.12 2.12 0 0 1 0-3L11 10"/><path d="m16 16 6-6"/><path d="m8 8 6-6"/><path d="m9 7 8 8"/><path d="m21 11-8-8"/></svg>' },
    { id: 'SQUADS', label: 'Squads & Scouting', short: 'Squads', icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>' },
    { id: 'TOURNAMENT', label: 'Tournament & Fixtures', short: 'Fixtures', icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4"/><path d="M8 2v4"/><path d="M3 10h18"/></svg>' },
    { id: 'MATCH', label: 'Live Match Center', short: 'Match', icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polygon points="10 8 16 12 10 16 10 8"/></svg>' },
    { id: 'STATS', label: 'Caps & Hall of Fame', short: 'Stats', icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>' },
    { id: 'OFFSEASON', label: 'Off-Season Hub', short: 'Off-Season', icon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/></svg>' },
  ];

  return `
    <header class="border-b border-slate-800 bg-surface-900/95 sticky top-0 z-30" style="border-top: 2px solid ${state.catalog?.franchises?.[uid]?.color || '#2563eb'};">
      <div class="max-w-7xl mx-auto px-3 sm:px-4 py-2 sm:py-2.5 flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-2.5 min-w-0 flex-1">
          <div class="shared-crest shrink-0">${franchiseCrest(uid, 32)}</div>
          <div class="min-w-0">
            <div class="flex items-center gap-1.5 flex-wrap">
              <span class="font-bold text-white text-sm sm:text-base shared-title truncate">${escapeHtml(d.name)}</span>
              <span class="px-1.5 py-0.5 text-[10px] font-mono rounded bg-blue-600/20 text-blue-300 border border-blue-500/30">v3 · S${d.season} · ${escapeHtml(d.phase)}</span>
            </div>
            <div class="text-[11px] sm:text-xs text-slate-400 font-mono flex flex-wrap gap-x-2.5">
              <span>Purse: <strong id="hud-purse" class="text-emerald-400" data-roll-key="hud-purse" data-roll-val="${team.purse}" data-roll-kind="money">${fmtMoney(team.purse)}</strong></span>
              <span class="hidden sm:inline">Treasury: <strong class="text-amber-400">${fmtMoney(team.treasury)}</strong></span>
              <span id="hud-squad-count">Squad: <strong class="text-white" data-roll-key="hud-sq" data-roll-val="${squad.length}" data-roll-kind="int">${squad.length}</strong>/22 (OS ${osCount}/8)</span>
            </div>
          </div>
        </div>

        <div class="flex items-center gap-1.5 shrink-0">
          <button type="button" id="btn-sound-toggle" class="btn-secondary px-2.5 sm:px-3 py-1.5 text-xs ${state.soundEnabled ? 'text-emerald-300 border-emerald-500/40' : 'text-slate-400'}" aria-label="Toggle Sound">${state.soundEnabled ? '🔊' : '🔇'}<span class="hidden sm:inline ml-1">${state.soundEnabled ? 'ON' : 'OFF'}</span></button>
          <button id="btn-switch-dynasty" class="btn-secondary px-2.5 sm:px-3 py-1.5 text-xs">Switch</button>
          <button id="btn-logout" class="btn-secondary px-2.5 sm:px-3 py-1.5 text-xs">Exit</button>
        </div>
      </div>

      <div class="hidden lg:flex max-w-7xl mx-auto px-4 pb-2 items-center gap-1 overflow-x-auto">
        ${tabs.map((t) => `
          <button type="button" data-tab="${t.id}" class="tab-btn ${state.activeTab === t.id ? 'active' : ''}">${t.label}</button>
        `).join('')}
      </div>
    </header>

    <main class="max-w-7xl mx-auto w-full px-3 sm:px-4 py-4 sm:py-6 pb-24 lg:pb-6 flex-1">
      ${state.activeTab === 'AUCTION' ? renderAuctionTab() : ''}
      ${state.activeTab === 'SQUADS' ? renderSquadsTab() : ''}
      ${state.activeTab === 'TOURNAMENT' ? renderTournamentTab() : ''}
      ${state.activeTab === 'MATCH' ? renderMatchCenterTab() : ''}
      ${state.activeTab === 'STATS' ? renderStatsTab() : ''}
      ${state.activeTab === 'OFFSEASON' ? renderOffseasonTab() : ''}
    </main>

    <nav class="mobile-bottom-nav" aria-label="Mobile Navigation">
      ${tabs.map((t) => `
        <button type="button" data-tab="${t.id}" class="mobile-nav-item ${state.activeTab === t.id ? 'active' : ''}">
          ${t.icon}
          <span>${t.short}</span>
        </button>
      `).join('')}
    </nav>
  `;
}

function bindWorkspaceEvents() {
  document.getElementById('btn-logout')?.addEventListener('click', () => logout(true));
  document.getElementById('btn-sound-toggle')?.addEventListener('click', () => {
    state.soundEnabled = !state.soundEnabled;
    localStorage.setItem('ipl2_sound', state.soundEnabled ? 'on' : 'off');
    if (state.soundEnabled) playSound('bid');
    render();
  });
  document.getElementById('btn-switch-dynasty')?.addEventListener('click', async () => {
    stopTimers();
    state.dynasty = null;
    await loadDynasties();
    render();
  });
  document.querySelectorAll('[data-tab]').forEach((btn) => {
    btn.addEventListener('click', () => {
      transitionRender(() => {
        state.activeTab = btn.getAttribute('data-tab');
        render();
      });
    });
  });

  if (state.activeTab === 'AUCTION') bindAuctionEvents();
  if (state.activeTab === 'SQUADS') bindSquadsEvents();
  if (state.activeTab === 'TOURNAMENT') bindTournamentEvents();
  if (state.activeTab === 'MATCH') bindMatchCenterEvents();
  if (state.activeTab === 'OFFSEASON') bindOffseasonEvents();
}

// =========================================================================
// TAB 1: AUCTION ROOM
// =========================================================================

function renderAuctionTab() {
  const d = state.dynasty;
  if (d.phase !== 'AUCTION') {
    return `
      <div class="panel p-8 text-center max-w-xl mx-auto">
        <h2 class="text-lg font-bold text-white mb-2">Auction Completed for Season ${d.season}</h2>
        <p class="text-sm text-slate-400 mb-5">All franchises are locked in. Head to the Tournament tab to simulate matches or manage your squad.</p>
        <button type="button" id="go-tournament" class="btn-primary px-5 py-2.5 text-sm">Go to Tournament</button>
      </div>
    `;
  }

  const auc = d.auction;
  const p = d.players.find((x) => x.id === auc.currentLotPlayerId);
  const wr = d.warRoom;
  const teamIds = state.catalog.teamIds;

  if (auc.finished || !p) {
    return `
      <div class="panel p-8 text-center max-w-xl mx-auto">
        <h2 class="text-xl font-bold text-white mb-2">Auction Floor Closed!</h2>
        <p class="text-sm text-slate-400 mb-6">Any franchise with fewer than 11 players will automatically receive emergency loan cover before Match 1.</p>
        <button type="button" id="btn-finish-auction" class="btn-primary px-6 py-2.5 text-sm">Proceed to Tournament Setup</button>
      </div>
    `;
  }

  const highest = auc.highBidder ? state.catalog.franchises[auc.highBidder] : null;
  const isUserWinning = auc.highBidder === d.userTeamId;

  return `
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 sm:gap-6">
      <!-- Lot Card & Controls -->
      <div class="lg:col-span-7 space-y-4 sm:space-y-5">
        <div class="panel p-3.5 sm:p-6">
          <div class="flex items-center justify-between text-xs text-slate-400 font-mono mb-4">
            <span>${escapeHtml(p.set)} · Lot ${auc.idx + 1} / ${auc.queue.length}</span>
            <span>Base: <strong class="text-slate-200">${fmtMoney(p.basePrice)}</strong></span>
          </div>

          <div class="flex flex-wrap items-start justify-between gap-4 mb-6">
            <div>
              <div class="flex items-center gap-2 mb-1">
                <span class="px-2 py-0.5 text-xs font-bold rounded bg-blue-600/20 text-blue-300 border border-blue-500/30">${escapeHtml(p.role)}</span>
                <span class="px-2 py-0.5 text-xs font-mono rounded bg-slate-800 text-slate-300">${p.overseas ? 'OVERSEAS · ' + escapeHtml(p.country) : 'INDIA'}</span>
              </div>
              <div class="flex items-center gap-3 mt-1">${playerAvatarSvg(p, auc.highBidder, 44)}<h2 class="text-2xl font-extrabold text-white tracking-tight">${escapeHtml(p.name)}</h2></div>
              <div class="text-xs text-slate-400 mt-1 font-mono">
                Career: ${p.career.m}M · ${p.career.r}R @ SR ${p.career.sr} · ${p.career.w}W @ Econ ${p.career.econ}
              </div>
            </div>

            <div class="flex items-center gap-3">
              <div class="panel-inner px-3.5 py-2 text-center">
                <div class="text-[10px] text-slate-400 uppercase">OVR</div>
                <div class="text-xl font-extrabold font-mono text-white">${p.ovr}</div>
              </div>
              <div class="panel-inner px-3.5 py-2 text-center">
                <div class="text-[10px] text-slate-400 uppercase">BAT</div>
                <div class="text-xl font-bold font-mono text-sky-400">${p.bat}</div>
              </div>
              <div class="panel-inner px-3.5 py-2 text-center">
                <div class="text-[10px] text-slate-400 uppercase">BOWL</div>
                <div class="text-xl font-bold font-mono text-emerald-400">${p.bowl}</div>
              </div>
            </div>
          </div>

          <div class="panel-inner p-4 flex flex-wrap items-center justify-between gap-4 mb-5">
            <div>
              <div class="text-xs text-slate-400 uppercase tracking-wider">Current Bid</div>
              <div class="text-3xl font-extrabold font-mono text-emerald-400" data-roll-key="auc-bid" data-roll-val="${auc.currentBid}" data-roll-kind="money">${fmtMoney(auc.currentBid)}</div>
            </div>
            <div class="text-right">
              <div class="text-xs text-slate-400 uppercase tracking-wider mb-1">Highest Bidder</div>
              ${highest ? `
                <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full border ${isUserWinning ? 'bg-emerald-500/15 border-emerald-500/40 text-emerald-300' : 'bg-slate-800 border-slate-700 text-white'}">
                  ${franchiseCrest(highest.id, 22)}
                  <span class="text-sm font-bold">${escapeHtml(highest.short)}${isUserWinning ? ' (YOU)' : ''}</span>
                </div>
              ` : `<span class="text-sm text-slate-400 font-medium">Opening Bid Pending</span>`}
            </div>
            <div class="w-full pt-3 mt-1 border-t border-slate-800/80 space-y-2.5">
              <div class="flex items-center justify-between">
                <div class="flex items-center gap-2">
                  <span class="text-[11px] font-mono uppercase tracking-wider text-slate-400">Auction Floor</span>
                  <span id="auc-gavel-callout" class="px-2 py-0.5 text-[10px] font-mono font-bold rounded border ${state.lotClockSeconds <= 2 ? 'bg-rose-950/90 border-rose-500/60 text-rose-300' : state.lotClockSeconds <= 5 ? 'bg-amber-950/30 border-amber-500/40 text-amber-300' : 'bg-emerald-500/15 border-emerald-500/40 text-emerald-300'}">${getAuctionCallout(state.lotClockSeconds)}</span>
                </div>
                <div class="flex items-center gap-2">
                  <span id="auc-shot-clock-val" class="text-xs font-mono font-bold ${state.lotClockSeconds <= 2 ? 'text-rose-400' : state.lotClockSeconds <= 5 ? 'text-amber-300' : 'text-emerald-400'}">${state.lotClockPaused ? `${state.lotClockSeconds}s (Paused)` : `${state.lotClockSeconds}s`}</span>
                  <button type="button" id="btn-clock-toggle" class="px-2 py-0.5 text-[10px] font-mono rounded border border-slate-700 text-slate-300 hover:border-slate-500">${state.lotClockPaused ? 'Resume' : 'Pause'}</button>
                </div>
              </div>
              <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                <div id="auc-shot-clock-bar" class="h-full transition-all" style="width:${Math.max(0, Math.min(100, Math.round((state.lotClockSeconds / 12) * 100)))}%;background-color:${state.lotClockSeconds <= 2 ? '#f43f5e' : state.lotClockSeconds <= 5 ? '#f59e0b' : '#10b981'}"></div>
              </div>
              <div class="grid grid-cols-3 sm:grid-cols-6 gap-1.5 pt-1">
                ${teamIds.map((tid) => {
                  const isHigh = auc.highBidder === tid;
                  const isPassed = (auc.passedTeams || []).includes(tid);
                  const cls = isHigh
                    ? 'bg-emerald-500/15 border-emerald-500/60 text-emerald-300'
                    : isPassed
                    ? 'bg-surface-950 border-slate-800 text-slate-500 opacity-50'
                    : 'bg-surface-950 border-slate-700 text-slate-300';
                  const tag = isHigh ? 'PADDLE UP' : isPassed ? 'OUT' : 'READY';
                  return `<div class="px-2 py-1.5 rounded border text-center ${cls}">
                    <div class="flex items-center justify-center gap-1">${franchiseCrest(tid, 16)}<span class="text-[11px] font-bold">${tid}</span></div>
                    <div class="text-[9px] font-mono mt-0.5">${tag}</div>
                  </div>`;
                }).join('')}
              </div>
            </div>
          </div>

          <div class="grid grid-cols-2 sm:grid-cols-3 gap-2.5 mb-4">
            <button type="button" id="btn-bid-inc" class="btn-primary py-2.5 px-3 text-sm" ${isUserWinning ? 'disabled' : ''}>
              ${auc.highBidder ? 'Bid Next Increment' : `Open @ ${fmtMoney(p.basePrice)}`}
            </button>
            <button type="button" id="btn-bid-50" class="btn-secondary py-2.5 px-3 text-sm" ${isUserWinning ? 'disabled' : ''}>+₹50 L Jump</button>
            <button type="button" id="btn-bid-100" class="btn-secondary py-2.5 px-3 text-sm" ${isUserWinning ? 'disabled' : ''}>+₹1.00 Cr Jump</button>
            <button type="button" id="btn-ai-tick" class="btn-secondary py-2.5 px-3 text-sm">AI Bid Step</button>
            <button type="button" id="btn-autobid" class="btn-secondary py-2.5 px-3 text-sm ${auc.autoBidActive ? '!border-amber-500 !text-amber-300' : ''}">
              Auto-Run: ${auc.autoBidActive ? 'ON' : 'OFF'}
            </button>
            <button type="button" id="btn-hammer" class="btn-secondary von-restorff-cta py-2.5 px-3 text-sm">Hammer Lot</button>
          </div>

          <div class="flex items-center justify-between pt-3 border-t border-slate-800">
            <span class="text-xs text-slate-400">${d.players.filter((x) => x.status === 'UNSOLD').length} unsold in queue</span>
            <button type="button" id="btn-quick-draft" class="btn-secondary px-4 py-2 text-xs">Quick-Draft Remaining Auction</button>
          </div>
        </div>

        <!-- Franchise Purse Strip -->
        <div class="panel p-4">
          <div class="text-xs font-semibold text-slate-300 uppercase tracking-wider mb-3">Franchise Purses &amp; Squad Counts</div>
          <div class="snap-carousel">
            ${teamIds.map((tid) => {
              const sqCount = d.players.filter((x) => x.team === tid).length;
              const purse = d.teams[tid].purse;
              return `
                <div class="panel-inner snap-card stagger-item p-2.5 flex items-center gap-2.5 ${tid === d.userTeamId ? 'border-blue-500/60' : ''}">
                  ${franchiseCrest(tid, 28)}
                  <div class="min-w-0">
                    <div class="text-xs font-bold text-white">${tid}${tid === d.userTeamId ? ' (You)' : ''}</div>
                    <div class="text-[11px] font-mono text-emerald-400">${fmtMoney(purse)}</div>
                    <div class="text-[10px] text-slate-400 font-mono">${sqCount}/22 players</div>
                  </div>
                </div>
              `;
            }).join('')}
          </div>
        </div>
      </div>

      <!-- War Room & Feed -->
      <div class="lg:col-span-5 space-y-5">
        ${wr ? `
          <div class="panel p-5">
            <div class="flex items-center justify-between mb-3">
              <h3 class="text-sm font-bold text-white uppercase tracking-wider">War Room Valuation</h3>
              <span class="px-2 py-0.5 text-xs font-mono rounded bg-blue-600/20 text-blue-300">Fit ${wr.importance}/100</span>
            </div>
            <div class="grid grid-cols-2 gap-2.5 mb-4 text-xs font-mono">
              <div class="panel-inner p-2.5">
                <div class="text-slate-400">Fair Value</div>
                <div class="text-sm font-bold text-white">${fmtMoney(wr.fair)}</div>
              </div>
              <div class="panel-inner p-2.5">
                <div class="text-slate-400">Coach Max</div>
                <div class="text-sm font-bold text-amber-400">${fmtMoney(wr.coachMax)}</div>
              </div>
              <div class="panel-inner p-2.5">
                <div class="text-slate-400">Expected</div>
                <div class="text-sm font-bold text-sky-400">${fmtMoney(wr.expectedPrice)}</div>
              </div>
              <div class="panel-inner p-2.5">
                <div class="text-slate-400">Hard Cap</div>
                <div class="text-sm font-bold text-rose-400">${fmtMoney(wr.hardLimit)}</div>
              </div>
            </div>
            <div class="space-y-2 text-xs text-slate-300">
              <p><strong class="text-white">Head Coach:</strong> ${escapeHtml(wr.reasons.head)}</p>
              <p><strong class="text-white">Bowling Coach:</strong> ${escapeHtml(wr.reasons.bowl)}</p>
              <p><strong class="text-white">Chief Scout:</strong> ${escapeHtml(wr.reasons.scout)}</p>
              <p><strong class="text-white">Cap Manager:</strong> ${escapeHtml(wr.reasons.mgr)}</p>
            </div>
          </div>
        ` : ''}

        <div class="panel p-5">
          <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-3">Auction Ticker</h3>
          <div class="space-y-2 max-h-60 overflow-y-auto rubber-scroll text-xs font-mono text-slate-300">
            ${(auc.log || []).length === 0 ? '<p class="text-slate-500">Waiting for opening bid...</p>' : auc.log.map((l) => `<div class="py-1 border-b border-slate-800/70">${escapeHtml(l)}</div>`).join('')}
          </div>
        </div>
      </div>
    </div>
  `;
}

function bindAuctionEvents() {
  const id = state.dynasty.id;
  document.getElementById('go-tournament')?.addEventListener('click', () => {
    state.activeTab = 'TOURNAMENT';
    render();
  });
  document.getElementById('btn-finish-auction')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/auction/finish`, { method: 'POST' }).then((r) => {
      applyDynastyPayload(r);
      state.activeTab = 'TOURNAMENT';
      render();
    }).catch((e) => showToast(e.message, 'error'));
  });
  document.getElementById('btn-bid-inc')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/auction/bid`, { method: 'POST', body: JSON.stringify({ jump_lakhs: 0 }) }).then((r) => { playSound('bid'); applyDynastyPayload(r); }).catch((e) => showToast(e.message, 'error'));
  });
  document.getElementById('btn-bid-50')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/auction/bid`, { method: 'POST', body: JSON.stringify({ jump_lakhs: 50 }) }).then((r) => { playSound('bid'); applyDynastyPayload(r); }).catch((e) => showToast(e.message, 'error'));
  });
  document.getElementById('btn-bid-100')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/auction/bid`, { method: 'POST', body: JSON.stringify({ jump_lakhs: 100 }) }).then((r) => { playSound('bid'); applyDynastyPayload(r); }).catch((e) => showToast(e.message, 'error'));
  });
  document.getElementById('btn-ai-tick')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/auction/ai-tick`, { method: 'POST' }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
  });
  document.getElementById('btn-autobid')?.addEventListener('click', () => {
    const next = !state.dynasty.auction.autoBidActive;
    api(`/api/dynasties/${id}/auction/autobid`, { method: 'POST', body: JSON.stringify({ active: next }) }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
  });
  document.getElementById('btn-clock-toggle')?.addEventListener('click', () => {
    state.lotClockPaused = !state.lotClockPaused;
    render();
  });
  syncLotClock();
  document.getElementById('btn-hammer')?.addEventListener('click', (ev) => {
    flyToTarget(ev.currentTarget, '#hud-squad-count', 'Hammered');
    api(`/api/dynasties/${id}/auction/hammer`, { method: 'POST' }).then((r) => { playSound('hammer'); applyDynastyPayload(r); }).catch((e) => showToast(e.message, 'error'));
  });
  document.getElementById('btn-quick-draft')?.addEventListener('click', (ev) => {
    morphButtonAction(ev.currentTarget, 'Drafting squads', (signal) => api(`/api/dynasties/${id}/auction/quick-draft`, { method: 'POST', signal }, true), applyDynastyPayload);
  });
}

// =========================================================================
// TAB 2: SQUADS & SCOUTING
// =========================================================================

function renderSquadsTab() {
  const d = state.dynasty;
  const teamIds = state.catalog.teamIds;
  const filterTeam = state.squadFilterTeam === 'USER' ? d.userTeamId : state.squadFilterTeam;

  let list = d.players.filter((p) => {
    if (filterTeam === 'FREE') return !p.team;
    if (filterTeam !== 'ALL' && p.team !== filterTeam) return false;
    if (state.squadFilterRole !== 'ALL' && p.role !== state.squadFilterRole) return false;
    if (state.squadSearch && !p.name.toLowerCase().includes(state.squadSearch.toLowerCase())) return false;
    return true;
  });

  list.sort((a, b) => {
    if (state.squadSort === 'price') return b.soldPrice - a.soldPrice;
    if (state.squadSort === 'runs') return b.seasonStats.r - a.seasonStats.r;
    if (state.squadSort === 'wkts') return b.seasonStats.w - a.seasonStats.w;
    return b.ovr - a.ovr;
  });

  const userTreasury = d.teams[d.userTeamId]?.treasury || 0;
  const canTrain = userTreasury >= 100;

  return `
    <div class="panel p-3.5 sm:p-5 space-y-4">
      <div class="panel-inner p-3 flex flex-wrap items-center justify-between gap-2 text-xs">
        <div>
          <span class="font-bold text-white">Training Camp:</span>
          <span class="text-slate-300">Upgrade your squad players (<strong class="text-emerald-400">+2 BAT</strong> or <strong class="text-sky-400">+2 BOWL</strong>, +1 OVR) for <strong class="text-amber-300">₹1.00 Cr</strong> from Treasury.</span>
        </div>
        <span class="font-mono text-amber-300 font-bold">Treasury: ${fmtMoney(userTreasury)}</span>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="flex flex-wrap items-center gap-2">
          <select id="sq-team" class="px-3 py-1.5 rounded-lg bg-surface-950 border border-slate-700 text-xs text-white">
            <option value="USER" ${state.squadFilterTeam === 'USER' ? 'selected' : ''}>My Squad (${d.userTeamId})</option>
            ${teamIds.map((t) => `<option value="${t}" ${state.squadFilterTeam === t ? 'selected' : ''}>${t}</option>`).join('')}
            <option value="FREE" ${state.squadFilterTeam === 'FREE' ? 'selected' : ''}>Free Agents</option>
            <option value="ALL" ${state.squadFilterTeam === 'ALL' ? 'selected' : ''}>All 200 Players</option>
          </select>
          <select id="sq-role" class="px-3 py-1.5 rounded-lg bg-surface-950 border border-slate-700 text-xs text-white">
            <option value="ALL" ${state.squadFilterRole === 'ALL' ? 'selected' : ''}>All Roles</option>
            <option value="BAT" ${state.squadFilterRole === 'BAT' ? 'selected' : ''}>BAT</option>
            <option value="WK" ${state.squadFilterRole === 'WK' ? 'selected' : ''}>WK</option>
            <option value="AR" ${state.squadFilterRole === 'AR' ? 'selected' : ''}>AR</option>
            <option value="BOWL" ${state.squadFilterRole === 'BOWL' ? 'selected' : ''}>BOWL</option>
          </select>
          <select id="sq-sort" class="px-3 py-1.5 rounded-lg bg-surface-950 border border-slate-700 text-xs text-white">
            <option value="ovr" ${state.squadSort === 'ovr' ? 'selected' : ''}>Sort: OVR</option>
            <option value="price" ${state.squadSort === 'price' ? 'selected' : ''}>Sort: Price</option>
            <option value="runs" ${state.squadSort === 'runs' ? 'selected' : ''}>Sort: Season Runs</option>
            <option value="wkts" ${state.squadSort === 'wkts' ? 'selected' : ''}>Sort: Season Wickets</option>
          </select>
        </div>
        <input id="sq-search" type="text" value="${escapeHtml(state.squadSearch)}" placeholder="Search player name..."
          class="px-3 py-1.5 rounded-lg bg-surface-950 border border-slate-700 text-xs text-white w-full sm:w-56" />
      </div>

      <!-- Mobile-First Player Cards -->
      <div class="md:hidden space-y-2.5">
        ${list.length === 0 ? '<p class="py-6 text-center text-xs text-slate-500">No players match your filters.</p>' : list.map((p) => {
          const isMine = p.team === d.userTeamId;
          return `
            <div class="panel-inner p-3 space-y-2.5">
              <div class="flex items-center justify-between gap-2">
                <div class="flex items-center gap-2.5 min-w-0">
                  ${playerAvatarSvg(p, p.team, 36)}
                  <div class="min-w-0">
                    <div class="text-sm font-bold text-white truncate">${escapeHtml(p.name)}</div>
                    <div class="text-[11px] font-mono text-slate-400">${p.team || 'FA'} · <span class="text-blue-300">${p.role}</span>${p.overseas ? ' · <span class="text-amber-300">OS</span>' : ''}</div>
                  </div>
                </div>
                <div class="text-right shrink-0">
                  <div class="text-base font-extrabold font-mono text-white">OVR ${p.ovr}</div>
                  <div class="text-[11px] font-mono text-slate-400">BAT ${p.bat} · BOWL ${p.bowl}</div>
                </div>
              </div>
              <div class="flex items-center justify-between text-[11px] font-mono text-slate-300 pt-2 border-t border-slate-800/70">
                <span>Runs: <strong>${p.seasonStats.r}</strong> · Wkts: <strong>${p.seasonStats.w}</strong></span>
                <span class="text-emerald-400">${p.soldPrice ? fmtMoney(p.soldPrice) : fmtMoney(p.basePrice)}</span>
              </div>
              ${isMine ? `
                <div class="grid grid-cols-2 gap-2 pt-1">
                  <button type="button" data-upgrade-player="${p.id}" data-upgrade-focus="BAT" class="btn-secondary py-2 text-xs text-emerald-300 border-emerald-500/40" ${!canTrain || p.bat >= 99 ? 'disabled' : ''}>+2 BAT (₹1 Cr)</button>
                  <button type="button" data-upgrade-player="${p.id}" data-upgrade-focus="BOWL" class="btn-secondary py-2 text-xs text-blue-300 border-blue-500/40" ${!canTrain || p.bowl >= 99 ? 'disabled' : ''}>+2 BOWL (₹1 Cr)</button>
                </div>
              ` : ''}
            </div>
          `;
        }).join('')}
      </div>

      <!-- Desktop Table -->
      <div class="hidden md:block overflow-x-auto">
        <table class="w-full text-left border-collapse text-xs">
          <thead>
            <tr class="border-b border-slate-800 text-slate-400 uppercase font-mono">
              <th class="py-2.5 px-2">Player</th>
              <th class="py-2.5 px-2">Team</th>
              <th class="py-2.5 px-2">Role</th>
              <th class="py-2.5 px-2">OVR</th>
              <th class="py-2.5 px-2">BAT/BOWL</th>
              <th class="py-2.5 px-2">Price</th>
              <th class="py-2.5 px-2">Runs / Wkts</th>
              <th class="py-2.5 px-2 text-right">Train (₹1 Cr)</th>
            </tr>
          </thead>
          <tbody>
            ${list.length === 0 ? `<tr><td colspan="8" class="py-8 text-center text-slate-500">No players match your filters.</td></tr>` : list.map((p) => {
              const isMine = p.team === d.userTeamId;
              return `
              <tr class="border-b border-slate-800/60 hover:bg-surface-850/60">
                <td class="py-2.5 px-2 font-medium text-white"><div class="flex items-center gap-2">${playerAvatarSvg(p, p.team, 24)}<span>${escapeHtml(p.name)}</span>
                  ${p.overseas ? '<span class="ml-1 text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-amber-300">OS</span>' : ''}
                  ${p.isLoanCover ? '<span class="ml-1 text-[10px] px-1.5 py-0.5 rounded bg-amber-950/30 text-amber-300">LOAN</span>' : ''}</div></td>
                <td class="py-2.5 px-2 font-mono text-slate-300">${p.team || 'FA'}</td>
                <td class="py-2.5 px-2 font-mono text-blue-300">${p.role}</td>
                <td class="py-2.5 px-2 font-mono font-bold text-white">${p.ovr}</td>
                <td class="py-2.5 px-2 font-mono text-slate-300">${p.bat} / ${p.bowl}</td>
                <td class="py-2.5 px-2 font-mono text-emerald-400">${p.soldPrice ? fmtMoney(p.soldPrice) : fmtMoney(p.basePrice) + ' (Base)'}</td>
                <td class="py-2.5 px-2 font-mono text-slate-200">${p.seasonStats.r}R · ${p.seasonStats.w}W</td>
                <td class="py-2.5 px-2 text-right">
                  ${isMine ? `
                    <div class="inline-flex gap-1">
                      <button type="button" data-upgrade-player="${p.id}" data-upgrade-focus="BAT" class="px-2 py-1 rounded border border-emerald-500/40 bg-emerald-500/15 text-emerald-300 font-mono text-[11px]" ${!canTrain || p.bat >= 99 ? 'disabled' : ''}>+2 BAT</button>
                      <button type="button" data-upgrade-player="${p.id}" data-upgrade-focus="BOWL" class="px-2 py-1 rounded border border-blue-500/40 bg-blue-600/20 text-blue-300 font-mono text-[11px]" ${!canTrain || p.bowl >= 99 ? 'disabled' : ''}>+2 BOWL</button>
                    </div>
                  ` : '<span class="text-slate-500">—</span>'}
                </td>
              </tr>`;
            }).join('')}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

function bindSquadsEvents() {
  document.getElementById('sq-team')?.addEventListener('change', (e) => {
    state.squadFilterTeam = e.target.value;
    render();
  });
  document.getElementById('sq-role')?.addEventListener('change', (e) => {
    state.squadFilterRole = e.target.value;
    render();
  });
  document.getElementById('sq-sort')?.addEventListener('change', (e) => {
    state.squadSort = e.target.value;
    render();
  });
  document.getElementById('sq-search')?.addEventListener('input', (e) => {
    state.squadSearch = e.target.value;
    render();
  });
  document.querySelectorAll('[data-upgrade-player]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const pid = Number(btn.getAttribute('data-upgrade-player'));
      const focus = btn.getAttribute('data-upgrade-focus') || 'BAT';
      try {
        const res = await api(`/api/dynasties/${state.dynasty.id}/players/${pid}/upgrade`, {
          method: 'POST',
          body: JSON.stringify({ focus }),
        });
        state.dynasty = res.dynasty;
        playSound('hammer');
        showToast(res.message || 'Player upgraded!', 'success');
        render();
      } catch (e) {
        showToast(e.message, 'error');
      }
    });
  });
}

// =========================================================================
// TAB 3: TOURNAMENT & FIXTURES
// =========================================================================

function renderTournamentTab() {
  const d = state.dynasty;
  if (d.phase === 'AUCTION') {
    return `
      <div class="panel p-8 text-center max-w-xl mx-auto">
        <h2 class="text-lg font-bold text-white mb-2">Complete the Auction First</h2>
        <p class="text-sm text-slate-400 mb-5">Finish or Quick-Draft the auction in the Auction Room before starting Season ${d.season}.</p>
        <button type="button" id="go-auction" class="btn-primary px-5 py-2.5 text-sm">Return to Auction Room</button>
      </div>
    `;
  }

  const t = d.tournament;
  if (!t.started) {
    return `
      <div class="panel p-8 max-w-xl mx-auto text-center">
        <h2 class="text-xl font-bold text-white mb-2">Season ${d.season} Schedule Format</h2>
        <p class="text-sm text-slate-400 mb-6">Choose your league structure. Top 4 teams qualify for IPL Playoffs (Q1, Eliminator, Q2, Final).</p>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <button type="button" data-init-fmt="SINGLE" class="panel-inner p-5 text-left hover:border-blue-500 transition">
            <div class="text-base font-bold text-white">Single Round-Robin</div>
            <div class="text-xs text-slate-400 mt-1">15 League Matches + 4 Playoffs. Fast-paced season.</div>
          </button>
          <button type="button" data-init-fmt="DOUBLE" class="panel-inner p-5 text-left hover:border-blue-500 transition">
            <div class="text-base font-bold text-white">Double Round-Robin</div>
            <div class="text-xs text-slate-400 mt-1">30 Home &amp; Away Matches + 4 Playoffs. Full IPL grind.</div>
          </button>
        </div>
      </div>
    `;
  }

  const standings = Object.values(t.standings || {}).sort((a, b) => (b.pts - a.pts) || (b.nrr - a.nrr));
  const hasPending = d.matches.some((m) => !m.done);

  return `
    <div class="space-y-6">
      ${t.champion ? `
        <div class="panel p-5 border-amber-500/40 bg-amber-950/20 flex flex-wrap items-center justify-between gap-4">
          <div class="flex items-center gap-3">
            ${franchiseCrest(t.champion, 44)}
            <div>
              <div class="text-xs font-mono text-amber-300 uppercase">Season ${d.season} Champion</div>
              <div class="text-xl font-extrabold text-white">${escapeHtml(state.catalog.franchises[t.champion].name)}</div>
              <div class="text-xs text-slate-300">Runner-Up: ${escapeHtml(t.runnerUp || 'N/A')} · Orange Cap: ${escapeHtml(typeof t.orangeCap === 'object' && t.orangeCap ? `${t.orangeCap.name} (${t.orangeCap.r}R)` : (t.orangeCap || 'N/A'))} · Purple Cap: ${escapeHtml(typeof t.purpleCap === 'object' && t.purpleCap ? `${t.purpleCap.name} (${t.purpleCap.w}W)` : (t.purpleCap || 'N/A'))}</div>
            </div>
          </div>
          ${d.phase === 'TOURNAMENT' ? `<button type="button" id="btn-enter-offseason" class="btn-primary px-5 py-2.5 text-sm">Enter Off-Season Hub</button>` : ''}
        </div>
      ` : ''}

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div class="lg:col-span-5 panel p-5">
          <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-3">Points Table</h3>
          <div class="overflow-x-auto">
            <table class="w-full text-xs text-left">
              <thead>
                <tr class="border-b border-slate-800 text-slate-400 font-mono">
                  <th class="py-2">#</th>
                  <th class="py-2">Team</th>
                  <th class="py-2">P</th>
                  <th class="py-2">W</th>
                  <th class="py-2">L</th>
                  <th class="py-2">PTS</th>
                  <th class="py-2">NRR</th>
                </tr>
              </thead>
              <tbody>
                ${standings.map((s, idx) => `
                  <tr class="border-b border-slate-800/60 ${idx < 4 ? 'bg-emerald-950/10' : ''}">
                    <td class="py-2.5 font-mono text-slate-400">${idx + 1}</td>
                    <td class="py-2.5 font-bold text-white flex items-center gap-2">
                      ${franchiseCrest(s.id, 20)}
                      <span>${s.id}${s.id === d.userTeamId ? ' (You)' : ''}</span>
                    </td>
                    <td class="py-2.5 font-mono">${s.p}</td>
                    <td class="py-2.5 font-mono text-emerald-400">${s.w}</td>
                    <td class="py-2.5 font-mono text-rose-400">${s.l}</td>
                    <td class="py-2.5 font-mono font-bold text-white">${s.pts}</td>
                    <td class="py-2.5 font-mono text-slate-300">${s.nrr >= 0 ? '+' : ''}${Number(s.nrr).toFixed(3)}</td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
          <p class="text-[11px] text-slate-500 mt-3">Top 4 qualify for Playoffs (Q1, Eliminator, Q2, Final).</p>
        </div>

        <div class="lg:col-span-7 panel p-5">
          <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
            <h3 class="text-sm font-bold text-white uppercase tracking-wider">Season ${d.season} Fixtures</h3>
            <div class="flex flex-wrap items-center gap-2">
              <button type="button" id="btn-toggle-my-matches" class="btn-secondary px-3 py-1.5 text-xs ${state.onlyMyMatches ? 'text-blue-300 border-blue-500/40' : ''}">${state.onlyMyMatches ? `My Matches (${d.userTeamId})` : 'All Matches'}</button>
              ${d.matches.some((x) => !x.done && (x.home === d.userTeamId || x.away === d.userTeamId)) ? `<button type="button" id="btn-play-my-next" class="btn-primary px-3 py-1.5 text-xs">Play My Next Match</button>` : ''}
              ${d.matches.some((x) => !x.done && x.home !== d.userTeamId && x.away !== d.userTeamId) ? `<button type="button" id="btn-sim-ai-only" class="btn-secondary px-3 py-1.5 text-xs">Sim AI Matches</button>` : ''}
              ${hasPending ? `<button type="button" id="btn-sim-all" class="btn-secondary px-3 py-1.5 text-xs">Sim All</button>` : ''}
            </div>
          </div>
          <div class="space-y-2.5 max-h-[520px] overflow-y-auto pr-1">
            ${(state.onlyMyMatches ? d.matches.filter((m) => m.home === d.userTeamId || m.away === d.userTeamId) : d.matches).map((m) => `
              <div class="panel-inner p-3 flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div class="text-[11px] font-mono text-slate-400">#${m.matchNum} · ${escapeHtml(m.stage)} · ${escapeHtml(m.venue.name)}</div>
                  <div class="text-sm font-bold text-white flex items-center gap-2 mt-0.5">
                    ${franchiseCrest(m.home, 22)} <span>${m.home}</span>
                    <span class="text-slate-500 text-xs">vs</span>
                    ${franchiseCrest(m.away, 22)} <span>${m.away}</span>
                  </div>
                  ${m.done && m.result ? `<div class="text-xs text-emerald-400 mt-1">${escapeHtml(m.result.summary)}</div>` : ''}
                </div>
                <div class="flex items-center gap-2">
                  ${m.done ? `
                    <button type="button" data-open-match="${m.id}" class="btn-secondary px-3 py-1.5 text-xs">Scorecard</button>
                  ` : `
                    <button type="button" data-open-match="${m.id}" class="btn-primary px-3 py-1.5 text-xs">Play Live</button>
                    <button type="button" data-qsim-match="${m.id}" class="btn-secondary px-3 py-1.5 text-xs">Quick Sim</button>
                  `}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    </div>
  `;
}

function bindTournamentEvents() {
  const id = state.dynasty.id;
  document.getElementById('go-auction')?.addEventListener('click', () => {
    state.activeTab = 'AUCTION';
    render();
  });
  document.querySelectorAll('[data-init-fmt]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/tournament/init`, {
        method: 'POST',
        body: JSON.stringify({ format: btn.getAttribute('data-init-fmt') }),
      }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.getElementById('btn-toggle-my-matches')?.addEventListener('click', () => {
    state.onlyMyMatches = !state.onlyMyMatches;
    render();
  });
  document.getElementById('btn-play-my-next')?.addEventListener('click', () => {
    const nextMine = state.dynasty.matches.find((x) => !x.done && (x.home === state.dynasty.userTeamId || x.away === state.dynasty.userTeamId));
    if (nextMine) {
      state.activeMatchId = nextMine.id;
      state.activeTab = 'MATCH';
      render();
    }
  });
  document.getElementById('btn-sim-ai-only')?.addEventListener('click', async (ev) => {
    await morphButtonAction(ev.currentTarget, 'Simulating AI matches', async () => {
      const uid = state.dynasty.userTeamId;
      const aiPending = state.dynasty.matches.filter((x) => !x.done && x.home !== uid && x.away !== uid);
      for (const fm of aiPending) {
        await api(`/api/dynasties/${id}/matches/${fm.id}/quick-sim`, { method: 'POST' }, true);
      }
      return await api(`/api/dynasties/${id}`, {}, true);
    }, applyDynastyPayload);
  });
  document.getElementById('btn-sim-all')?.addEventListener('click', (ev) => {
    morphButtonAction(ev.currentTarget, 'Simulating season', (signal) => api(`/api/dynasties/${id}/matches/sim-all`, { method: 'POST', signal }, true), applyDynastyPayload);
  });
  document.getElementById('btn-enter-offseason')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/enter-offseason`, { method: 'POST' }).then((r) => {
      applyDynastyPayload(r);
      state.activeTab = 'OFFSEASON';
      render();
    }).catch((e) => showToast(e.message, 'error'));
  });
  document.querySelectorAll('[data-qsim-match]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const mid = Number(btn.getAttribute('data-qsim-match'));
      api(`/api/dynasties/${id}/matches/${mid}/quick-sim`, { method: 'POST' }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.querySelectorAll('[data-open-match]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const mid = Number(btn.getAttribute('data-open-match'));
      const m = state.dynasty.matches.find((x) => x.id === mid);
      state.activeMatchId = mid;
      state.activeTab = 'MATCH';
      if (m && !m.done && !m.liveState) {
        try {
          const res = await api(`/api/dynasties/${id}/matches/${mid}/start`, { method: 'POST' });
          state.xiDraftIds = [...(res.liveMatch.userXIIds || [])];
          applyDynastyPayload(res);
          return;
        } catch (err) {
          showToast(err.message, 'error');
        }
      } else if (m && m.liveState) {
        state.xiDraftIds = [...(m.liveState.userXIIds || [])];
      }
      render();
    });
  });
}

// =========================================================================
// TAB 4: LIVE MATCH CENTER
// =========================================================================

function renderMatchCenterTab() {
  const d = state.dynasty;
  if (d.phase === 'AUCTION' || !d.tournament.started) {
    return `
      <div class="panel p-8 text-center max-w-xl mx-auto">
        <h2 class="text-lg font-bold text-white mb-2">No Active Match</h2>
        <p class="text-sm text-slate-400 mb-5">Initialize the Season ${d.season} schedule in the Tournament tab and select a fixture to play live.</p>
        <button type="button" id="go-tourney-from-mc" class="btn-primary px-5 py-2.5 text-sm">Open Fixtures</button>
      </div>
    `;
  }

  const uid = d.userTeamId;
  let m =
    d.matches.find((x) => x.id === state.activeMatchId && (x.home === uid || x.away === uid || x.liveState)) ||
    d.matches.find((x) => !x.done && (x.home === uid || x.away === uid)) ||
    d.matches.find((x) => !x.done) ||
    d.matches.find((x) => x.home === uid || x.away === uid) ||
    d.matches[0];
  if (!m) return '<div class="panel p-6 text-slate-400">No matches scheduled.</div>';
  state.activeMatchId = m.id;

  if (!m.liveState && !m.done) {
    const isUserInMatch = m.home === uid || m.away === uid;
    return `
      <div class="panel p-8 text-center max-w-xl mx-auto">
        <div class="text-xs font-mono text-slate-400 mb-2">#${m.matchNum} · ${escapeHtml(m.stage)} · ${escapeHtml(m.venue.name)}</div>
        <h2 class="text-xl font-bold text-white mb-5">${m.home} vs ${m.away}</h2>
        <div class="flex flex-wrap items-center justify-center gap-3">
          <button type="button" id="btn-start-live" class="btn-primary px-6 py-2.5 text-sm">${isUserInMatch ? 'Play My Match Live' : 'Watch Match Broadcast'}</button>
          ${!isUserInMatch ? `<button type="button" id="btn-sim-ai-only" class="btn-secondary px-5 py-2.5 text-sm">Sim AI Matches</button>` : ''}
        </div>
      </div>
    `;
  }

  const lm = m.liveState;
  const pMap = Object.fromEntries(d.players.map((p) => [p.id, p]));

  // Step 1: Playing XI Picker
  if (!lm.xiDone) {
    const squad = d.players.filter((p) => p.team === uid).sort((a, b) => b.ovr - a.ovr);
    if (state.xiDraftIds.length === 0) state.xiDraftIds = [...(lm.userXIIds || [])];
    const osSelected = state.xiDraftIds.filter((pid) => pMap[pid]?.overseas).length;
    return `
      <div class="panel p-6 max-w-4xl mx-auto">
        <div class="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <h2 class="text-lg font-bold text-white">Select Playing XI (${uid})</h2>
            <p class="text-xs text-slate-400">Pick 11 players (max 4 overseas). Selected: <strong class="text-white">${state.xiDraftIds.length}/11</strong> · Overseas: <strong class="${osSelected > 4 ? 'text-rose-400' : 'text-emerald-400'}">${osSelected}/4</strong></p>
          </div>
          <button type="button" id="btn-confirm-xi" class="btn-primary px-5 py-2 text-sm" ${state.xiDraftIds.length !== 11 || osSelected > 4 ? 'disabled' : ''}>Confirm Playing XI</button>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
          ${squad.map((p) => {
            const checked = state.xiDraftIds.includes(p.id);
            return `
              <button type="button" data-toggle-xi="${p.id}"
                class="text-left p-3 rounded-lg border transition flex items-center justify-between ${checked ? 'bg-blue-600/20 border-blue-500' : 'bg-surface-950 border-slate-800 hover:border-slate-600'}">
                <div>
                  <div class="text-sm font-semibold text-white">${escapeHtml(p.name)}</div>
                  <div class="text-[11px] font-mono text-slate-400">${p.role} · BAT ${p.bat} / BOWL ${p.bowl} ${p.overseas ? '· OS' : ''}</div>
                </div>
                <span class="text-sm font-mono font-bold text-white">${p.ovr}</span>
              </button>
            `;
          }).join('')}
        </div>
      </div>
    `;
  }

  // Step 2: Coin Toss
  if (!lm.tossDone) {
    return `
      <div class="panel p-8 max-w-lg mx-auto text-center">
        <div class="text-xs font-mono text-slate-400 mb-2">${escapeHtml(lm.venue.name)} · Avg 1st Inn: ${lm.venue.avg1st} · Chase Win: ${lm.venue.chaseWin}%</div>
        <h2 class="text-xl font-bold text-white mb-5">Match Coin Toss</h2>
        ${lm.awaitingUserChoice ? `
          <p class="text-sm text-emerald-400 font-medium mb-4">${uid} won the toss! Choose to Bat or Bowl first:</p>
          <div class="flex justify-center gap-3">
            <button type="button" data-toss-dec="BAT" class="btn-primary px-6 py-2.5 text-sm">Bat First</button>
            <button type="button" data-toss-dec="BOWL" class="btn-secondary px-6 py-2.5 text-sm">Bowl First</button>
          </div>
        ` : `
          <p class="text-sm text-slate-400 mb-4">Call Heads or Tails:</p>
          <div class="flex justify-center gap-3">
            <button type="button" data-toss-call="HEADS" class="btn-primary px-6 py-2.5 text-sm">Call HEADS</button>
            <button type="button" data-toss-call="TAILS" class="btn-secondary px-6 py-2.5 text-sm">Call TAILS</button>
          </div>
        `}
      </div>
    `;
  }

  // Live or Completed Match View
  const curInn = lm.innings === 1 ? lm.inn1 : lm.inn2;
  const batTeam = lm.innings === 1 ? lm.batFirst : lm.bowlFirst;
  const bowlTeam = lm.innings === 1 ? lm.bowlFirst : lm.batFirst;
  const target = lm.innings === 2 ? lm.inn1.runs + 1 : null;
  const need = target ? Math.max(0, target - curInn.runs) : null;
  const ballsRem = Math.max(0, 120 - curInn.balls);

  const striker = pMap[curInn.strikerId];
  const nonStriker = pMap[curInn.nonStrikerId];
  const bowler = pMap[curInn.currentBowlerId];
  const strikerStat = curInn.batters[String(curInn.strikerId)] || { r: 0, b: 0, fours: 0, sixes: 0 };
  const nonStrikerStat = curInn.batters[String(curInn.nonStrikerId)] || { r: 0, b: 0, fours: 0, sixes: 0 };
  const bowlerStat = curInn.bowlers[String(curInn.currentBowlerId)] || { balls: 0, r: 0, w: 0 };

  const scInn = state.scorecardInn === 2 ? lm.inn2 : lm.inn1;
  const scBatTeam = state.scorecardInn === 2 ? lm.bowlFirst : lm.batFirst;

  const isUserBat = uid === batTeam;
  const isUserBowl = uid === bowlTeam;
  const roleLabel = isUserBat ? 'YOU ARE BATTING' : isUserBowl ? 'YOU ARE BOWLING' : 'WATCHING LIVE';
  const primaryBtnLabel = isUserBat ? 'Play Shot (+1 Ball)' : isUserBowl ? 'Bowl Delivery (+1 Ball)' : 'Next Ball (+1 Ball)';
  const crr = curInn.balls > 0 ? ((curInn.runs * 6) / curInn.balls).toFixed(2) : '0.00';
  const strikerSr = strikerStat.b > 0 ? ((strikerStat.r * 100) / strikerStat.b).toFixed(1) : '0.0';
  const bowlerEcon = bowlerStat.balls > 0 ? ((bowlerStat.r * 6) / bowlerStat.balls).toFixed(2) : '0.00';

  return `
    <div class="space-y-5">
      <!-- 3-Column Live Stadium Broadcast: Left (Match Score) | Center (Animated Stadium + Action Buttons) | Right (Batter & Bowler) -->
      <div id="match-scoreboard" class="grid grid-cols-1 lg:grid-cols-12 gap-4 sm:gap-5 ${state.peakFlash === 'MATCH' ? 'exaggerate-pop' : ''}">
        <!-- LEFT: Match / Test Score & Recent Balls -->
        <div class="order-1 lg:order-1 lg:col-span-3 panel p-3 sm:p-5 flex flex-col justify-between gap-2.5 sm:gap-4">
          <div class="space-y-2 sm:space-y-3">
            <div class="flex items-center justify-between gap-2">
              <div class="flex items-center gap-2 min-w-0">
                ${franchiseCrest(batTeam, 28)}
                <div class="min-w-0">
                  <div class="text-[10px] sm:text-[11px] font-mono text-slate-400 truncate">${escapeHtml(lm.stage)} · ${escapeHtml(lm.venue.name)}</div>
                  <div class="text-[11px] sm:text-xs font-bold text-blue-300">${roleLabel}</div>
                </div>
              </div>
              <div class="lg:hidden text-right shrink-0">
                <div class="text-xl font-extrabold font-mono text-white" data-roll-key="mc-runs-mob" data-roll-val="${curInn.runs}" data-roll-kind="int">${batTeam} ${curInn.runs}/${curInn.wkts}</div>
                <div class="text-[10px] font-mono text-slate-300">${fmtOvers(curInn.balls)}/20 · CRR ${crr}</div>
              </div>
            </div>

            <div class="hidden lg:block panel-inner p-3.5">
              <div class="text-xs text-slate-400 font-mono uppercase">Team Score (${batTeam})</div>
              <div class="text-3xl font-extrabold font-mono text-white mt-0.5" data-roll-key="mc-runs" data-roll-val="${curInn.runs}" data-roll-kind="int">
                ${batTeam} ${curInn.runs}/${curInn.wkts}
              </div>
              <div class="text-xs font-mono text-slate-300 mt-1">
                Overs: <strong>${fmtOvers(curInn.balls)}</strong> / 20 · CRR: <strong>${crr}</strong>
              </div>
              ${target ? `<div class="text-xs font-mono text-amber-300 mt-1.5">Target ${target} · Need ${need} off ${ballsRem}b (RRR ${ballsRem > 0 ? ((need * 6) / ballsRem).toFixed(2) : '0.00'})</div>` : ''}
            </div>

            ${target ? `<div class="lg:hidden text-[11px] font-mono text-amber-300">Target ${target} · Need ${need} off ${ballsRem}b (RRR ${ballsRem > 0 ? ((need * 6) / ballsRem).toFixed(2) : '0.00'})</div>` : ''}

            ${lm.innings === 2 ? `
              <div class="panel-inner px-2.5 py-1.5 sm:p-2.5 text-[11px] sm:text-xs font-mono text-slate-300 flex justify-between">
                <span>1st Inn (${lm.batFirst})</span>
                <strong>${lm.inn1.runs}/${lm.inn1.wkts} (${fmtOvers(lm.inn1.balls)})</strong>
              </div>
            ` : ''}
          </div>

          <div class="flex items-center justify-between lg:block gap-2">
            <div class="text-[10px] sm:text-[11px] font-mono text-slate-400 uppercase lg:mb-2 shrink-0">Balls</div>
            <div class="flex flex-wrap gap-1 sm:gap-1.5 justify-end lg:justify-start">
              ${(curInn.recentBalls || []).length === 0
                ? '<span class="text-xs text-slate-500">Ready for 1st ball</span>'
                : curInn.recentBalls.slice(-8).map((b) => {
                    const cls = b === '6'
                      ? 'bg-amber-950/30 border-amber-500/40 text-amber-300'
                      : b === '4'
                      ? 'bg-blue-600/20 border-blue-500/40 text-blue-300'
                      : b === 'W'
                      ? 'bg-rose-950/90 border-rose-500/60 text-rose-300'
                      : 'bg-surface-950 border-slate-700 text-slate-300';
                    return `<span class="px-1.5 sm:px-2 py-0.5 text-[11px] sm:text-xs font-mono font-bold rounded border ${cls}">${escapeHtml(b === '0' ? '.' : b)}</span>`;
                  }).join('')}
            </div>
          </div>
        </div>

        <!-- CENTER: Animated Cricket Stadium + Action Buttons in the Middle -->
        <div class="order-2 lg:order-2 lg:col-span-6 panel p-3 sm:p-4 flex flex-col justify-between gap-3 sm:gap-4">
          ${renderCricketStadiumSvg(lm, curInn, batTeam, bowlTeam, uid)}

          ${lm.done ? `
            <div class="panel-inner p-4 text-center space-y-1">
              <div class="text-base font-bold text-emerald-400">${escapeHtml(lm.resultText)}</div>
              ${lm.potm ? `<div class="text-xs text-amber-300 font-mono">Player of the Match: ${escapeHtml(typeof lm.potm === 'object' && lm.potm ? `${lm.potm.name} (${lm.potm.team}) · ${lm.potm.summary}` : (lm.potm || ''))}</div>` : ''}
            </div>
          ` : `
            <div class="space-y-2.5">
              <div class="flex flex-col sm:flex-row sm:flex-wrap gap-2 justify-center">
                <button type="button" data-sim-mode="BALL" class="btn-primary von-restorff-cta w-full sm:w-auto px-5 py-3 text-sm">${primaryBtnLabel}</button>
                <div class="grid grid-cols-2 sm:flex gap-2">
                  <button type="button" data-sim-mode="OVER" class="btn-secondary px-3 py-2 text-xs">+1 Over</button>
                  <button type="button" id="btn-watch-over" class="btn-secondary px-3 py-2 text-xs">${state.watchOverTimer ? 'Stop Watch' : 'Watch Over'}</button>
                  <button type="button" data-sim-mode="INNINGS" class="btn-secondary px-3 py-2 text-xs">Sim Innings</button>
                  <button type="button" data-sim-mode="MATCH" class="btn-secondary px-3 py-2 text-xs">Sim Match</button>
                </div>
              </div>
              <div class="flex flex-wrap items-center justify-center gap-1.5 text-[11px] font-mono">
                ${isUserBat ? `
                  <span class="text-slate-400 mr-1 hidden sm:inline">Shot Intent:</span>
                  ${[['LOCKDOWN','Defend'],['BALANCED','Timed'],['BLITZ','Lofted']].map(([val, lbl]) =>
                    `<button type="button" data-quick-tempo="${val}" class="flex-1 sm:flex-initial px-2.5 py-2 sm:py-1 rounded border ${lm.tempo === val ? 'bg-blue-600 border-blue-500 text-white font-bold' : 'bg-surface-950 border-slate-700 text-slate-300 hover:border-slate-500'}">${lbl}</button>`
                  ).join('')}
                ` : `
                  <span class="text-slate-400 mr-1 hidden sm:inline">Field &amp; Plan:</span>
                  ${[['STANDARD','Ring'],['ATTACKING','Slips Attack'],['YORKER_LOCK','Deep Yorkers']].map(([val, lbl]) =>
                    `<button type="button" data-quick-bowl="${val}" class="flex-1 sm:flex-initial px-2.5 py-2 sm:py-1 rounded border ${lm.bowlTactic === val ? 'bg-amber-600 border-amber-500 text-white font-bold' : 'bg-surface-950 border-slate-700 text-slate-300 hover:border-slate-500'}">${lbl}</button>`
                  ).join('')}
                `}
              </div>
              <div class="flex flex-wrap items-center justify-center gap-1.5 text-[10px] font-mono">
                ${isUserBat ? `
                  <span class="text-slate-400 mr-1 hidden sm:inline">Target Zone:</span>
                  ${[['AUTO','Auto'],['OFF','Off Side'],['STRAIGHT','Straight'],['LEG','Leg Side']].map(([val, lbl]) =>
                    `<button type="button" data-aim-zone="${val}" class="flex-1 sm:flex-initial px-2 py-1.5 sm:py-0.5 rounded border ${(lm.aimZone || 'AUTO') === val ? 'bg-emerald-500/15 border-emerald-500/60 text-emerald-300 font-bold' : 'bg-surface-950 border-slate-800 text-slate-400 hover:border-slate-600'}">${lbl}</button>`
                  ).join('')}
                ` : `
                  <span class="text-slate-400 mr-1 hidden sm:inline">Pitch Length:</span>
                  ${[['AUTO','Auto'],['YORKER','Yorker'],['GOOD','Good'],['SHORT','Bouncer']].map(([val, lbl]) =>
                    `<button type="button" data-aim-zone="${val}" class="flex-1 sm:flex-initial px-2 py-1.5 sm:py-0.5 rounded border ${(lm.aimZone || 'AUTO') === val ? 'bg-emerald-500/15 border-emerald-500/60 text-emerald-300 font-bold' : 'bg-surface-950 border-slate-800 text-slate-400 hover:border-slate-600'}">${lbl}</button>`
                  ).join('')}
                `}
              </div>
              ${lm.awaitingBatter ? renderBatterPicker(curInn, pMap) : ''}
              ${lm.awaitingBowler ? renderBowlerPicker(curInn, pMap) : ''}
            </div>
          `}
        </div>

        <!-- RIGHT: Batsman & Bowler Scores + Tactics -->
        <div class="order-3 lg:order-3 lg:col-span-3 panel p-3.5 sm:p-5 flex flex-col justify-between gap-3 text-xs">
          <div class="space-y-3">
            <div class="panel-inner p-3.5 space-y-1.5">
              <div class="flex items-center justify-between">
                <span class="text-[11px] text-slate-400 uppercase font-mono">Batsman on Strike</span>
                ${(() => {
                  const bBalls = strikerStat.b || 0;
                  const eye = bBalls >= 19 ? ['Locked In', 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40']
                    : bBalls >= 7 ? ['Settled', 'bg-blue-600/20 text-blue-300 border-blue-500/30']
                    : ['New', 'bg-slate-800 text-slate-300 border-slate-700'];
                  return `<span class="px-1.5 py-0.5 text-[10px] font-mono rounded border ${eye[1]}">${eye[0]}</span>`;
                })()}
              </div>
              <div class="flex items-center gap-2.5">
                ${striker ? playerAvatarSvg(striker, batTeam, 34) : ''}
                <div class="text-sm font-bold text-white">${striker ? escapeHtml(striker.name) : 'N/A'}</div>
              </div>
              <div class="text-xl font-extrabold font-mono text-emerald-400">${strikerStat.r} <span class="text-xs text-slate-400 font-normal">(${strikerStat.b} balls)</span></div>
              <div class="text-[11px] font-mono text-slate-400">4s: ${strikerStat.fours ?? strikerStat.f4 ?? 0} · 6s: ${strikerStat.sixes ?? strikerStat.f6 ?? 0} · SR: ${strikerSr}</div>
              <div class="pt-2 mt-2 border-t border-slate-800 text-slate-300 flex justify-between">
                <span>Non-Striker: ${nonStriker ? escapeHtml(nonStriker.name) : 'N/A'}</span>
                <span class="font-mono font-bold">${nonStrikerStat.r}(${nonStrikerStat.b})</span>
              </div>
            </div>

            <div class="panel-inner p-3.5 space-y-1">
              <div class="text-[11px] text-slate-400 uppercase font-mono">Bowler (${bowlTeam})</div>
              <div class="flex items-center gap-2.5">
                ${bowler ? playerAvatarSvg(bowler, bowlTeam, 34) : ''}
                <div class="text-sm font-bold text-white">${bowler ? escapeHtml(bowler.name) : 'N/A'}</div>
              </div>
              <div class="text-lg font-extrabold font-mono text-amber-300">${fmtOvers(bowlerStat.balls)} - ${bowlerStat.r} - ${bowlerStat.w}</div>
              <div class="text-[11px] font-mono text-slate-400 flex items-center justify-between">
                <span>Economy: ${bowlerEcon}</span>
                ${(() => {
                  const stam = Math.max(62, 100 - Math.floor((bowlerStat.balls || 0) * 1.4));
                  const sCol = stam >= 85 ? 'text-emerald-400' : stam >= 72 ? 'text-amber-300' : 'text-rose-400';
                  return `<span class="${sCol}">Stamina ${stam}%</span>`;
                })()}
              </div>
            </div>
          </div>

          ${!lm.done ? `
            <div class="panel-inner p-3 space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-slate-400">Bat Tempo:</span>
                <select id="sel-tempo" class="bg-surface-950 border border-slate-700 rounded px-2 py-1 text-white">
                  <option value="BALANCED" ${lm.tempo === 'BALANCED' ? 'selected' : ''}>Balanced</option>
                  <option value="BLITZ" ${lm.tempo === 'BLITZ' ? 'selected' : ''}>Blitz (Attack)</option>
                  <option value="LOCKDOWN" ${lm.tempo === 'LOCKDOWN' ? 'selected' : ''}>Lockdown (Safe)</option>
                </select>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-slate-400">Bowl Plan:</span>
                <select id="sel-bowl-tactic" class="bg-surface-950 border border-slate-700 rounded px-2 py-1 text-white">
                  <option value="STANDARD" ${lm.bowlTactic === 'STANDARD' ? 'selected' : ''}>Standard</option>
                  <option value="ATTACKING" ${lm.bowlTactic === 'ATTACKING' ? 'selected' : ''}>Wicket Hunt</option>
                  <option value="YORKER_LOCK" ${lm.bowlTactic === 'YORKER_LOCK' ? 'selected' : ''}>Yorker Lock</option>
                </select>
              </div>
            </div>
          ` : ''}
        </div>
      </div>

      <!-- Charts Row -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div class="panel p-4">
          <div class="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">Worm Chart</div>
          ${renderWormSvg(lm.inn1.worm, lm.inn2.worm)}
        </div>
        <div class="panel p-4">
          <div class="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">Manhattan (Runs/Over)</div>
          ${renderManhattanSvg(curInn.overRuns, curInn.overWkts)}
        </div>
        <div class="panel p-4">
          <div class="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">Wagon Wheel</div>
          ${renderWagonWheelSvg(curInn.shots)}
        </div>
      </div>

      <!-- Commentary & Scorecard -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div class="lg:col-span-5 panel p-4">
          <div class="text-xs font-bold text-slate-300 uppercase tracking-wider mb-3">Ball-by-Ball Commentary</div>
          <div class="space-y-2 max-h-80 overflow-y-auto rubber-scroll text-xs font-mono">
            ${(lm.commentary || []).length === 0 ? '<p class="text-slate-500">Match ready for first delivery.</p>' : lm.commentary.slice(0, 60).map((c) => {
              const txt = typeof c === 'string' ? c : (c && c.text) || '';
              const out = typeof c === 'object' && c && c.outcome ? String(c.outcome) : '';
              const badgeCls = out === '6'
                ? 'bg-amber-950/30 border-amber-500/40 text-amber-300'
                : out === '4'
                ? 'bg-blue-600/20 border-blue-500/40 text-blue-300'
                : out === 'W'
                ? 'bg-rose-950/90 border-rose-500/60 text-rose-300'
                : 'bg-surface-950 border-slate-700 text-slate-400';
              return `<div class="py-1.5 border-b border-slate-800/60 text-slate-300 flex items-start gap-2">${out ? `<span class="px-1.5 py-0.5 text-[10px] font-bold rounded border shrink-0 ${badgeCls}">${escapeHtml(out === '0' ? '.' : out)}</span>` : ''}<span>${escapeHtml(txt)}</span></div>`;
            }).join('')}
          </div>
        </div>

        <div class="lg:col-span-7 panel p-4">
          <div class="flex items-center justify-between mb-3">
            <div class="text-xs font-bold text-slate-300 uppercase tracking-wider">Scorecard (${scBatTeam})</div>
            <div class="flex gap-1.5">
              <button type="button" data-sc-inn="1" class="px-2.5 py-1 text-xs rounded ${state.scorecardInn === 1 ? 'bg-blue-600 text-white' : 'bg-surface-950 text-slate-400'}">1st Inn</button>
              <button type="button" data-sc-inn="2" class="px-2.5 py-1 text-xs rounded ${state.scorecardInn === 2 ? 'bg-blue-600 text-white' : 'bg-surface-950 text-slate-400'}">2nd Inn</button>
            </div>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full text-xs text-left">
              <thead>
                <tr class="border-b border-slate-800 text-slate-400 font-mono">
                  <th class="py-1.5">Batter</th>
                  <th class="py-1.5">R</th>
                  <th class="py-1.5">B</th>
                  <th class="py-1.5">4s</th>
                  <th class="py-1.5">6s</th>
                  <th class="py-1.5">SR</th>
                </tr>
              </thead>
              <tbody>
                ${(scInn.batXIIds || []).map((pid) => {
                  const pl = pMap[pid];
                  const st = scInn.batters[String(pid)];
                  if (!pl || !st) return '';
                  const sr = st.b > 0 ? ((st.r * 100) / st.b).toFixed(1) : '0.0';
                  return `
                    <tr class="border-b border-slate-800/50">
                      <td class="py-1.5 font-medium text-white">${escapeHtml(pl.name)}${st.out ? ` <span class="text-rose-400 text-[10px]">(${escapeHtml(st.dismissal || 'out')})</span>` : ' <span class="text-emerald-400">*</span>'}</td>
                      <td class="py-1.5 font-mono font-bold text-white">${st.r}</td>
                      <td class="py-1.5 font-mono text-slate-300">${st.b}</td>
                      <td class="py-1.5 font-mono text-slate-300">${st.fours ?? st.f4 ?? 0}</td>
                      <td class="py-1.5 font-mono text-slate-300">${st.sixes ?? st.f6 ?? 0}</td>
                      <td class="py-1.5 font-mono text-slate-300">${sr}</td>
                    </tr>
                  `;
                }).join('')}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  `;
}


function renderCricketStadiumSvg(lm, curInn, batTeam, bowlTeam, uid) {
  const recent = curInn.recentBalls || [];
  const lastBall = recent.length > 0 ? recent[recent.length - 1] : null;
  const shots = curInn.shots || [];
  const lastShot = shots.length > 0 ? shots[shots.length - 1] : null;

  let outcomeLabel = 'READY TO BOWL';
  let outcomeCls = 'bg-slate-800/90 border-slate-700 text-slate-200';
  let animClasses = '';
  const isCaught = lastBall === 'W' && (!lbNow?.dismissal || /caught|c & b/i.test(lbNow.dismissal));
  const isFielded = lastBall !== null && lastBall !== '4' && lastBall !== '6' && (lastBall === '1' || lastBall === '2' || lastBall === '3' || lbNow?.fieldSaved || isCaught);

  let hitX = '0px';
  let hitY = '134px';
  let endX = '0px';
  let endY = '134px';
  let hitScale = '1';
  let trajEndX = 210;
  let trajEndY = 160;
  let trajColor = 'transparent';

  if (lastBall !== null) {
    animClasses = 'anim-bowl anim-bat anim-ball';
    const ang = lastShot && Number.isFinite(lastShot.ang) ? lastShot.ang : 0.7;
    if (lastBall === '6') {
      outcomeLabel = 'SIX! MAXIMUM';
      outcomeCls = 'bg-amber-950/60 border-amber-400/60 text-amber-300 shadow-[0_0_12px_rgba(251,191,36,0.25)]';
      trajEndX = Math.max(20, Math.min(400, Math.round(210 + Math.cos(ang) * 165)));
      trajEndY = Math.max(76, Math.min(256, Math.round(168 + Math.sin(ang) * 90)));
      hitX = `${trajEndX - 204}px`;
      hitY = `${trajEndY - 78}px`;
      endX = hitX;
      endY = hitY;
      trajColor = '#fbbf24';
      hitScale = '1.3';
    } else if (lastBall === '4') {
      outcomeLabel = 'FOUR! BOUNDARY';
      outcomeCls = 'bg-sky-950/60 border-sky-400/60 text-sky-300 shadow-[0_0_12px_rgba(56,189,248,0.2)]';
      trajEndX = Math.max(26, Math.min(394, Math.round(210 + Math.cos(ang) * 145)));
      trajEndY = Math.max(82, Math.min(250, Math.round(168 + Math.sin(ang) * 78)));
      hitX = `${trajEndX - 204}px`;
      hitY = `${trajEndY - 78}px`;
      endX = hitX;
      endY = hitY;
      trajColor = '#38bdf8';
      hitScale = '1.12';
    } else if (lastBall === 'W') {
      outcomeLabel = isCaught ? 'CAUGHT! OUT!' : 'OUT! WICKET!';
      outcomeCls = 'bg-rose-950/90 border-rose-400/70 text-rose-200 shadow-[0_0_14px_rgba(244,63,94,0.3)]';
      animClasses += ' anim-wicket';
      if (isCaught) {
        trajEndX = Math.max(60, Math.min(360, Math.round(210 + Math.cos(ang) * 95)));
        trajEndY = Math.max(96, Math.min(224, Math.round(166 + Math.sin(ang) * 52)));
        hitX = `${trajEndX - 204}px`;
        hitY = `${trajEndY - 78}px`;
        endX = hitX;
        endY = hitY;
      } else {
        trajEndX = 210;
        trajEndY = 216;
        hitX = '6px';
        hitY = '138px';
        endX = hitX;
        endY = hitY;
      }
      trajColor = '#f43f5e';
    } else if (lastBall === '0') {
      outcomeLabel = lbNow?.fieldSaved ? 'SAVED! DOT BALL' : 'DOT BALL';
      outcomeCls = 'bg-slate-800/90 border-slate-600 text-slate-300';
      trajEndX = lbNow?.fieldSaved ? Math.max(70, Math.min(350, Math.round(210 + Math.cos(ang) * 85))) : 210;
      trajEndY = lbNow?.fieldSaved ? Math.max(104, Math.min(218, Math.round(166 + Math.sin(ang) * 45))) : 228;
      hitX = `${trajEndX - 204}px`;
      hitY = `${trajEndY - 78}px`;
      endX = lbNow?.fieldSaved ? '6px' : hitX;
      endY = lbNow?.fieldSaved ? '152px' : hitY;
      trajColor = '#94a3b8';
    } else {
      outcomeLabel = `${lastBall} RUN${lastBall === '1' ? '' : 'S'}`;
      outcomeCls = 'bg-emerald-950/60 border-emerald-400/50 text-emerald-300';
      trajEndX = Math.max(62, Math.min(358, Math.round(210 + Math.cos(ang) * 88)));
      trajEndY = Math.max(98, Math.min(222, Math.round(166 + Math.sin(ang) * 48)));
      hitX = `${trajEndX - 204}px`;
      hitY = `${trajEndY - 78}px`;
      // Fielder intercepts & throws ball back to keeper
      endX = '6px';
      endY = '152px';
      trajColor = '#34d399';
    }
  }

  const batColor = state.catalog?.franchises?.[batTeam]?.color || '#2563eb';
  const batAccent = state.catalog?.franchises?.[batTeam]?.accent || '#93c5fd';
  let bowlColor = state.catalog?.franchises?.[bowlTeam]?.color || '#d97706';
  let bowlAccent = state.catalog?.franchises?.[bowlTeam]?.accent || '#fde047';
  const hexToRgb = (h) => {
    const m = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(h || '');
    return m ? [parseInt(m[1], 16), parseInt(m[2], 16), parseInt(m[3], 16)] : [0, 0, 0];
  };
  const [r1, g1, b1] = hexToRgb(batColor);
  const [r2, g2, b2] = hexToRgb(bowlColor);
  if (Math.hypot(r1 - r2, g1 - g2, b1 - b2) < 120) {
    const awayAlt = (r1 > 160 && b1 < 120) ? ['#0284c7', '#7dd3fc'] : ['#eab308', '#fef08a'];
    bowlColor = awayAlt[0];
    bowlAccent = awayAlt[1];
  }

  const pov = state.stadiumPov || 'BROADCAST';
  const tactic = lm.bowlTactic || 'STANDARD';

  // 9 Fielders (+ 1 Bowler + 1 Wicketkeeper = 11 fielding-side players), all uniform 1.0x size
  const fielders = tactic === 'ATTACKING'
    ? [[236,226],[256,214],[152,192],[146,144],[272,192],[276,144],[116,120],[304,120],[96,176]]
    : tactic === 'YORKER_LOCK'
    ? [[74,204],[346,204],[46,154],[374,154],[106,104],[314,104],[144,168],[276,168],[210,76]]
    : [[132,196],[288,196],[104,146],[316,146],[138,112],[282,112],[54,174],[366,174],[76,118]];

  let chaserIdx = 0;
  let bestDist = Infinity;
  fielders.forEach(([fx, fy], idx) => {
    const dist = Math.hypot(fx - trajEndX, fy - trajEndY);
    if (dist < bestDist) { bestDist = dist; chaserIdx = idx; }
  });
  const chaseFactor = isFielded ? 0.92 : 0.45;
  const chaseDx = Math.max(-44, Math.min(44, Math.round((trajEndX - fielders[chaserIdx][0]) * chaseFactor)));
  const chaseDy = Math.max(-36, Math.min(36, Math.round((trajEndY - fielders[chaserIdx][1]) * chaseFactor)));

  // Uniform-size (22u tall) athletic fielder sprite with 2-tone kit & contact shadow
  const drawFielder = (fx, fy, isChaser = false) => {
    const dir = fx < 210 ? 1 : -1;
    return `
      <g transform="translate(${fx},${fy}) scale(${dir},1)">
        <g ${isChaser ? 'id="stadium-chaser"' : ''}>
          <ellipse cx="0" cy="10.4" rx="8.2" ry="2.4" fill="#022c22" opacity="0.52"/>
          <polyline points="-2.2,2.5 -5,6.5 -3.8,9.8" fill="none" stroke="#f1f5f9" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
          <polyline points="2.2,2.5 5,6.5 6,9.8" fill="none" stroke="#f1f5f9" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
          <ellipse cx="-3.8" cy="10.2" rx="2.4" ry="1.1" fill="#0f172a" stroke="#cbd5e1" stroke-width="0.4"/>
          <ellipse cx="6.2" cy="10.2" rx="2.4" ry="1.1" fill="#0f172a" stroke="#cbd5e1" stroke-width="0.4"/>
          <path d="M-4.4,-5.2 L4.4,-5.2 L5,3 L-4.8,3 Z" fill="${bowlColor}" stroke="#0f172a" stroke-width="0.75"/>
          <line x1="-4" y1="-1" x2="4.5" y2="-1" stroke="${bowlAccent}" stroke-width="1.35" opacity="0.92"/>
          <polyline points="3,-3.2 7.2,-0.6 9.6,1.2" fill="none" stroke="#e5b27a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <polyline points="-1,-2.8 3.2,-0.4 5.6,1.4" fill="none" stroke="#e5b27a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="9.8" cy="1.3" r="1.4" fill="#e5b27a"/>
          <circle cx="0.4" cy="-8.8" r="3.6" fill="#e5b27a" stroke="#0f172a" stroke-width="0.7"/>
          <path d="M-3.2,-9.8 Q0.4,-13.5 4,-9.8 Z" fill="${bowlColor}" stroke="#0f172a" stroke-width="0.6"/>
          <line x1="2.4" y1="-9.6" x2="6.2" y2="-9.1" stroke="${bowlColor}" stroke-width="1.7" stroke-linecap="round"/>
        </g>
      </g>
    `;
  };

  // Uniform-size (22u tall) Bowler sprite
  const drawBowler = (bx, by, style) => `
    <g transform="translate(${bx},${by})">
      <g id="stadium-bowler">
        <ellipse cx="0" cy="10.4" rx="8.5" ry="2.4" fill="#78350f" opacity="0.45"/>
        <polyline points="-2.5,2.5 -6,6.5 -7.2,9.8" fill="none" stroke="#f8fafc" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
        <polyline points="2.5,2.5 5.8,6.2 7.4,9.8" fill="none" stroke="#f8fafc" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>
        <ellipse cx="-7.4" cy="10.2" rx="2.4" ry="1.1" fill="#0f172a" stroke="#cbd5e1" stroke-width="0.4"/>
        <ellipse cx="7.6" cy="10.2" rx="2.4" ry="1.1" fill="#0f172a" stroke="#cbd5e1" stroke-width="0.4"/>
        <path d="M-5,-5.2 L5,-5.2 L4.4,3 L-4.4,3 Z" fill="${bowlColor}" stroke="#0f172a" stroke-width="0.75"/>
        <line x1="-4.4" y1="-1.2" x2="4.4" y2="-1.2" stroke="${bowlAccent}" stroke-width="1.4" opacity="0.92"/>
        <polyline points="-4.8,-3.5 -10,-1.5 -12.2,0.8" fill="none" stroke="#e5b27a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <line x1="-10.5" y1="-0.8" x2="-9.5" y2="0.4" stroke="#ffffff" stroke-width="1.4"/>
        <path d="M7,-5 Q14,-11 11,-17" fill="none" stroke="${style === 'SPIN' ? '#38bdf8' : '#facc15'}" stroke-width="1.25" stroke-dasharray="2 1.6" opacity="0.9"/>
        <g id="stadium-bowl-arm">
          <line x1="4.5" y1="-3.5" x2="12" y2="-14" stroke="#e5b27a" stroke-width="2.2" stroke-linecap="round"/>
          <circle cx="12.4" cy="-14.4" r="2.2" fill="#dc2626" stroke="#7f1d1d" stroke-width="0.65"/>
          <line x1="11.2" y1="-15.2" x2="13.6" y2="-13.6" stroke="#fef2f2" stroke-width="0.7"/>
        </g>
        <circle cx="0" cy="-8.8" r="3.6" fill="#e5b27a" stroke="#0f172a" stroke-width="0.7"/>
        <path d="M-3.6,-9.8 Q0,-13.5 3.6,-9.8 Z" fill="${bowlColor}" stroke="#0f172a" stroke-width="0.6"/>
        <line x1="1.8" y1="-9.8" x2="5.6" y2="-9.3" stroke="${bowlColor}" stroke-width="1.6" stroke-linecap="round"/>
      </g>
    </g>
  `;

  // Uniform-size (22u tall) Striker sprite
  const drawStriker = (sx, sy) => `
    <g transform="translate(${sx},${sy})">
      <g id="stadium-batter">
        <ellipse cx="0" cy="10.4" rx="8.5" ry="2.4" fill="#78350f" opacity="0.45"/>
        <polyline points="-2.4,2.5 -5.4,6.4 -4.6,9.8" fill="none" stroke="#f8fafc" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
        <polyline points="2.4,2.5 5.4,6.4 6,9.8" fill="none" stroke="#f8fafc" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
        <line x1="-6.6" y1="5.2" x2="-3.4" y2="5.2" stroke="#64748b" stroke-width="0.9"/>
        <line x1="-6.6" y1="7.6" x2="-3.4" y2="7.6" stroke="#64748b" stroke-width="0.9"/>
        <line x1="3.4" y1="5.2" x2="6.6" y2="5.2" stroke="#64748b" stroke-width="0.9"/>
        <line x1="3.4" y1="7.6" x2="6.6" y2="7.6" stroke="#64748b" stroke-width="0.9"/>
        <ellipse cx="-4.8" cy="10.2" rx="2.3" ry="1.05" fill="#0f172a" stroke="#cbd5e1" stroke-width="0.4"/>
        <ellipse cx="6.2" cy="10.2" rx="2.3" ry="1.05" fill="#0f172a" stroke="#cbd5e1" stroke-width="0.4"/>
        <path d="M-4.6,-5.2 L4.6,-5.2 L5.2,3 L-4.8,3 Z" fill="${batColor}" stroke="#0f172a" stroke-width="0.75"/>
        <line x1="-4.2" y1="-1" x2="4.6" y2="-1" stroke="${batAccent}" stroke-width="1.35" opacity="0.92"/>
        <circle cx="0" cy="-8.8" r="3.7" fill="#e5b27a" stroke="#0f172a" stroke-width="0.7"/>
        <path d="M-3.8,-9.8 Q0,-13.8 4,-9.8 Z" fill="${batColor}" stroke="#0f172a" stroke-width="0.65"/>
        <line x1="2.2" y1="-9.2" x2="6" y2="-8.7" stroke="#e2e8f0" stroke-width="1.3" stroke-linecap="round"/>
        <polyline points="3.5,-3 7.2,-0.5 8.8,1" fill="none" stroke="#f8fafc" stroke-width="2.1" stroke-linecap="round"/>
        <circle cx="8.8" cy="1" r="1.7" fill="#f8fafc" stroke="#0f172a" stroke-width="0.55"/>
        <g id="stadium-bat">
          <!-- Proper Willow Cricket Bat: Dark Grip Handle + Wide Flat Blade + Toe -->
          <line x1="8" y1="0.5" x2="11.2" y2="3.5" stroke="#1e293b" stroke-width="2.2" stroke-linecap="round"/>
          <polygon points="10.2,4.2 12.6,2.2 19.8,8.8 17.0,11.4" fill="#f5d08a" stroke="#92400e" stroke-width="0.7" stroke-linejoin="round"/>
          <line x1="12.8" y1="4.4" x2="17.8" y2="9.2" stroke="${batColor}" stroke-width="1.1" opacity="0.85"/>
          <line x1="17.2" y1="11.2" x2="19.6" y2="8.9" stroke="#92400e" stroke-width="1.3" stroke-linecap="round"/>
        </g>
      </g>
    </g>
  `;

  // Uniform-size (22u tall) Non-Striker sprite
  const drawNonStriker = (nx, ny) => `
    <g transform="translate(${nx},${ny})">
      <ellipse cx="0" cy="10.4" rx="7.5" ry="2.2" fill="#78350f" opacity="0.4"/>
      <polyline points="-2.4,2.5 -4.2,6.4 -3.6,9.8" fill="none" stroke="#f8fafc" stroke-width="3" stroke-linecap="round"/>
      <polyline points="2.4,2.5 4.2,6.4 3.6,9.8" fill="none" stroke="#f8fafc" stroke-width="3" stroke-linecap="round"/>
      <ellipse cx="-3.6" cy="10.2" rx="2.2" ry="1" fill="#0f172a"/>
      <ellipse cx="3.6" cy="10.2" rx="2.2" ry="1" fill="#0f172a"/>
      <path d="M-4.5,-5.2 L4.5,-5.2 L5,3 L-5,3 Z" fill="${batColor}" stroke="#0f172a" stroke-width="0.7"/>
      <line x1="-4" y1="-1" x2="4" y2="-1" stroke="${batAccent}" stroke-width="1.3" opacity="0.9"/>
      <circle cx="0" cy="-8.8" r="3.6" fill="#e5b27a" stroke="#0f172a" stroke-width="0.65"/>
      <path d="M-3.6,-9.8 Q0,-13.5 3.6,-9.8 Z" fill="${batColor}" stroke="#0f172a" stroke-width="0.6"/>
      <line x1="-2.2" y1="-9.2" x2="-5.4" y2="-8.8" stroke="#e2e8f0" stroke-width="1.2" stroke-linecap="round"/>
      <line x1="4.2" y1="-1.5" x2="5.5" y2="1.8" stroke="#1e293b" stroke-width="1.8" stroke-linecap="round"/>
      <polygon points="4.4,1.8 6.8,1.2 9.2,9.2 6.4,9.8" fill="#f5d08a" stroke="#92400e" stroke-width="0.65" stroke-linejoin="round"/>
      <line x1="6.5" y1="9.6" x2="9.1" y2="9.1" stroke="#92400e" stroke-width="1.1" stroke-linecap="round"/>
    </g>
  `;

  // Uniform-size (22u tall) Wicketkeeper sprite
  const drawKeeper = (kx, ky) => `
    <g transform="translate(${kx},${ky})">
      <ellipse cx="0" cy="10.4" rx="9" ry="2.4" fill="#022c22" opacity="0.5"/>
      <polyline points="-3.2,2.8 -6,6.2 -5.2,9.8" fill="none" stroke="#f8fafc" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      <polyline points="3.2,2.8 6,6.2 5.2,9.8" fill="none" stroke="#f8fafc" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="-7" y1="5.2" x2="-4" y2="5.2" stroke="#64748b" stroke-width="0.9"/>
      <line x1="4" y1="5.2" x2="7" y2="5.2" stroke="#64748b" stroke-width="0.9"/>
      <ellipse cx="-5.5" cy="10.2" rx="2.3" ry="1.05" fill="#0f172a"/>
      <ellipse cx="5.5" cy="10.2" rx="2.3" ry="1.05" fill="#0f172a"/>
      <path d="M-4.8,-5 L4.8,-5 L5.6,3 L-5.6,3 Z" fill="${bowlColor}" stroke="#0f172a" stroke-width="0.75"/>
      <line x1="-4.8" y1="-1" x2="4.8" y2="-1" stroke="${bowlAccent}" stroke-width="1.35" opacity="0.92"/>
      <polyline points="-4.8,-3.5 -9,-6 -10,-8.5" fill="none" stroke="#e5b27a" stroke-width="2" stroke-linecap="round"/>
      <polyline points="4.8,-3.5 9,-6 10,-8.5" fill="none" stroke="#e5b27a" stroke-width="2" stroke-linecap="round"/>
      <rect x="-12.5" y="-11.5" width="4.4" height="4.4" rx="1.2" fill="#f8fafc" stroke="${bowlColor}" stroke-width="0.9"/>
      <rect x="8.1" y="-11.5" width="4.4" height="4.4" rx="1.2" fill="#f8fafc" stroke="${bowlColor}" stroke-width="0.9"/>
      <circle cx="0" cy="-8.6" r="3.8" fill="${bowlColor}" stroke="#0f172a" stroke-width="0.8"/>
    </g>
  `;

  // Uniform-size (22u tall) Umpire sprite
  const drawUmpire = (ux, uy) => `
    <g transform="translate(${ux},${uy})">
      <ellipse cx="0" cy="10.4" rx="6.5" ry="2" fill="#78350f" opacity="0.35"/>
      <line x1="-2.2" y1="2.8" x2="-2.6" y2="9.8" stroke="#0f172a" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="2.2" y1="2.8" x2="2.6" y2="9.8" stroke="#0f172a" stroke-width="2.5" stroke-linecap="round"/>
      <rect x="-4.5" y="-5.2" width="9" height="8.5" rx="2" fill="#f8fafc" stroke="#475569" stroke-width="0.7"/>
      <circle cx="0" cy="-8.6" r="3.4" fill="#e5b27a"/>
      <ellipse cx="0" cy="-11" rx="6.5" ry="1.7" fill="#f8fafc" stroke="#64748b" stroke-width="0.6"/>
      <path d="M-3.2,-11 Q0,-14.4 3.2,-11 Z" fill="#f8fafc"/>
    </g>
  `;

  const lbNow = curInn.lastBall || null;

  const drawCrowdStand = (yTop = 36, yBot = 64) => {
    const palette = [batColor, bowlColor, '#facc15', '#38bdf8', '#f8fafc', '#fb7185', '#a78bfa', '#34d399'];
    let dots = '';
    if (pov === 'BROADCAST') {
      const rings = [
        { rx: 205, ry: 101, r: 1.9, op: 0.96, step: 0.036 },
        { rx: 214, ry: 109, r: 1.85, op: 0.88, step: 0.034 },
        { rx: 223, ry: 117, r: 1.75, op: 0.78, step: 0.032 },
        { rx: 232, ry: 125, r: 1.65, op: 0.68, step: 0.031 },
      ];
      rings.forEach((ring, rIdx) => {
        for (let a = 0; a < Math.PI * 2; a += ring.step) {
          const x = 210 + Math.cos(a) * ring.rx;
          const y = 172 + Math.sin(a) * ring.ry;
          if (x < 3 || x > 417 || y < 38 || y > 275) continue;
          if (x > 110 && x < 310 && y < 65) continue;
          const idx = Math.abs(Math.round(x * 7 + y * 3 + rIdx * 13)) % palette.length;
          const c = palette[idx];
          const wave = ((Math.round(x) + rIdx) % 5 === 0)
            ? `<line x1="${(x - 1.5).toFixed(1)}" y1="${(y + 1.3).toFixed(1)}" x2="${(x - 2.4).toFixed(1)}" y2="${(y - 1.5).toFixed(1)}" stroke="${c}" stroke-width="0.95" stroke-linecap="round"/>`
            : '';
          dots += `<g opacity="${ring.op}"><rect x="${(x - 1.8).toFixed(1)}" y="${(y + 1.0).toFixed(1)}" width="3.6" height="3.2" rx="0.9" fill="${c}"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${ring.r}" fill="#e5b27a"/>${wave}</g>`;
        }
      });
      const aisles = [Math.PI * 1.15, Math.PI * 1.32, Math.PI * 1.68, Math.PI * 1.85, Math.PI * 0.14, Math.PI * 0.86];
      const aisleLines = aisles.map((ang) => {
        const x1 = (210 + Math.cos(ang) * 200).toFixed(1);
        const y1 = (172 + Math.sin(ang) * 97).toFixed(1);
        const x2 = (210 + Math.cos(ang) * 238).toFixed(1);
        const y2 = (172 + Math.sin(ang) * 132).toFixed(1);
        return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#334155" stroke-width="1.6" opacity="0.75"/>`;
      }).join('');
      return `
        <rect x="0" y="64" width="420" height="214" fill="#091120"/>
        <path d="M 0,52 Q 210,22 420,52 L 420,68 L 0,68 Z" fill="#132038" stroke="#334155" stroke-width="1"/>
        <ellipse cx="210" cy="172" rx="236" ry="130" fill="#0e182c" stroke="#334155" stroke-width="1.5"/>
        <path d="M 14,136 A 218,112 0 0,1 406,136" fill="none" stroke="#fef08a" stroke-width="2" opacity="0.22"/>
        <ellipse cx="210" cy="172" rx="224" ry="119" fill="none" stroke="#1e293b" stroke-width="1.2"/>
        <ellipse cx="210" cy="172" rx="212" ry="108" fill="none" stroke="#334155" stroke-width="1.1"/>
        ${aisleLines}
        ${dots}
        <ellipse cx="210" cy="172" rx="201" ry="98" fill="none" stroke="${batColor}" stroke-width="2.2" opacity="0.78"/>
      `;
    }
    const rows = [
      { y: yTop + 4, step: 7, r: 1.7, op: 0.72 },
      { y: yTop + 11, step: 6.5, r: 1.9, op: 0.84 },
      { y: yTop + 19, step: 6, r: 2.1, op: 0.95 },
    ];
    rows.forEach((row, rIdx) => {
      if (row.y > yBot - 3) return;
      for (let x = 5; x < 416; x += row.step) {
        const idx = Math.abs(Math.round(x * 7 + rIdx * 13)) % palette.length;
        const c = palette[idx];
        const wave = ((Math.round(x) + rIdx) % 5 === 0) ? `<line x1="${x - 1.6}" y1="${row.y + 1.5}" x2="${x - 2.6}" y2="${row.y - 1.5}" stroke="${c}" stroke-width="1" stroke-linecap="round"/>` : '';
        dots += `<g opacity="${row.op}"><rect x="${x - 2}" y="${row.y + 1.2}" width="4" height="3.6" rx="1" fill="${c}"/><circle cx="${x}" cy="${row.y}" r="${row.r}" fill="#e5b27a"/>${wave}</g>`;
      }
    });
    return `
      <rect x="0" y="${yTop}" width="420" height="${yBot - yTop}" fill="#0f1b33"/>
      <line x1="0" y1="${yTop + 8}" x2="420" y2="${yTop + 8}" stroke="#1e293b" stroke-width="1"/>
      <line x1="0" y1="${yTop + 16}" x2="420" y2="${yTop + 16}" stroke="#1e293b" stroke-width="1"/>
      ${dots}
      <line x1="0" y1="${yBot - 1}" x2="420" y2="${yBot - 1}" stroke="#475569" stroke-width="1.2"/>
    `;
  };

  const povButtons = ['BROADCAST', 'BATSMAN', 'BOWLER'].map((m) => {
    const lbl = m === 'BROADCAST' ? 'Broadcast' : m === 'BATSMAN' ? 'Batsman POV' : 'Bowler POV';
    return `<button type="button" data-pov="${m}" class="px-2.5 py-0.5 text-[10px] font-mono font-semibold rounded border transition-colors ${pov === m ? 'bg-blue-600 border-blue-500 text-white' : 'bg-surface-900 border-slate-700 text-slate-400 hover:text-white'}">${lbl}</button>`;
  }).join('');

  let svgBody = '';
  if (pov === 'BATSMAN') {
    svgBody = `
      <rect x="0" y="0" width="420" height="260" rx="6" fill="#091120"/>
      <rect x="0" y="0" width="420" height="64" fill="#0d182d"/>
      <circle cx="48" cy="18" r="14" fill="#fef08a" opacity="0.2"/><circle cx="48" cy="18" r="4" fill="#fef9c3"/>
      <circle cx="372" cy="18" r="14" fill="#fef08a" opacity="0.2"/><circle cx="372" cy="18" r="4" fill="#fef9c3"/>
      ${drawCrowdStand(38, 64)}
      <rect x="184" y="54" width="52" height="12" rx="1.5" fill="#e2e8f0" stroke="#475569" stroke-width="0.8"/>
      <rect x="0" y="64" width="420" height="196" fill="#0f172a"/>
      <ellipse cx="210" cy="164" rx="196" ry="90" fill="#15803d" stroke="#0f172a" stroke-width="3"/>
      <ellipse cx="210" cy="164" rx="192" ry="86" fill="#1e8238" stroke="#f8fafc" stroke-width="2"/>
      <ellipse cx="210" cy="162" rx="146" ry="66" fill="#239642" opacity="0.5"/>
      <ellipse cx="210" cy="160" rx="104" ry="56" fill="none" stroke="#f1f5f9" stroke-width="1.3" stroke-dasharray="5 3" opacity="0.8"/>
      <polygon points="186,78 234,78 282,240 138,240" fill="#d8b589" stroke="#a68153" stroke-width="1.2"/>
      <line x1="146" y1="212" x2="274" y2="212" stroke="#ffffff" stroke-width="1.8"/>
      <line x1="176" y1="94" x2="244" y2="94" stroke="#ffffff" stroke-width="1.3"/>
      <line x1="164" y1="202" x2="164" y2="226" stroke="#ffffff" stroke-width="1.3"/>
      <line x1="256" y1="202" x2="256" y2="226" stroke="#ffffff" stroke-width="1.3"/>
      ${drawFielder(96, 128, chaserIdx === 0)}
      ${drawFielder(324, 128, chaserIdx === 1)}
      ${drawFielder(148, 96, false)}
      ${drawFielder(272, 96, false)}
      ${drawBowler(210, 82, lbNow?.style)}
      <g stroke="#f8fafc" stroke-width="2.6">
        <line x1="198" y1="206" x2="198" y2="232"/>
        <line x1="210" y1="206" x2="210" y2="232"/>
        <line x1="222" y1="206" x2="222" y2="232"/>
      </g>
      <line id="bail-left" x1="198" y1="205" x2="210" y2="205" stroke="#fbbf24" stroke-width="2.4"/>
      <line id="bail-right" x1="210" y1="205" x2="222" y2="205" stroke="#fbbf24" stroke-width="2.4"/>
      ${drawStriker(178, 224)}
      ${lastBall !== null ? `<line id="stadium-traj" x1="210" y1="204" x2="${trajEndX}" y2="${Math.max(70, trajEndY - 24)}" stroke="${trajColor}" stroke-width="2.2" opacity="0.88"/>` : ''}
      <circle id="stadium-ball" cx="210" cy="88" r="4.6" fill="#dc2626" stroke="#fef2f2" stroke-width="1.1"/>
    `;
  } else if (pov === 'BOWLER') {
    svgBody = `
      <rect x="0" y="0" width="420" height="260" rx="6" fill="#091120"/>
      <rect x="0" y="0" width="420" height="64" fill="#0d182d"/>
      <circle cx="56" cy="18" r="14" fill="#fef08a" opacity="0.2"/><circle cx="56" cy="18" r="4" fill="#fef9c3"/>
      <circle cx="364" cy="18" r="14" fill="#fef08a" opacity="0.2"/><circle cx="364" cy="18" r="4" fill="#fef9c3"/>
      ${drawCrowdStand(38, 64)}
      <rect x="0" y="64" width="420" height="196" fill="#0f172a"/>
      <ellipse cx="210" cy="164" rx="196" ry="90" fill="#15803d" stroke="#0f172a" stroke-width="3"/>
      <ellipse cx="210" cy="164" rx="192" ry="86" fill="#1e8238" stroke="#f8fafc" stroke-width="2"/>
      <ellipse cx="210" cy="162" rx="146" ry="66" fill="#239642" opacity="0.5"/>
      <ellipse cx="210" cy="160" rx="104" ry="56" fill="none" stroke="#f1f5f9" stroke-width="1.3" stroke-dasharray="5 3" opacity="0.8"/>
      <polygon points="186,78 234,78 282,240 138,240" fill="#d8b589" stroke="#a68153" stroke-width="1.2"/>
      <line x1="176" y1="96" x2="244" y2="96" stroke="#ffffff" stroke-width="1.5"/>
      <line x1="146" y1="214" x2="274" y2="214" stroke="#ffffff" stroke-width="1.6"/>
      ${drawKeeper(210, 74)}
      ${drawFielder(124, 108, chaserIdx === 0)}
      ${drawFielder(296, 108, chaserIdx === 1)}
      ${drawFielder(82, 162, false)}
      ${drawFielder(338, 162, false)}
      <g stroke="#f8fafc" stroke-width="1.9">
        <line x1="204" y1="80" x2="204" y2="96"/>
        <line x1="210" y1="80" x2="210" y2="96"/>
        <line x1="216" y1="80" x2="216" y2="96"/>
      </g>
      <line id="bail-left" x1="204" y1="79" x2="210" y2="79" stroke="#fbbf24" stroke-width="1.8"/>
      <line id="bail-right" x1="210" y1="79" x2="216" y2="79" stroke="#fbbf24" stroke-width="1.8"/>
      ${drawStriker(190, 92)}
      ${drawBowler(210, 224, lbNow?.style)}
      ${lastBall !== null ? `<line id="stadium-traj" x1="210" y1="96" x2="${trajEndX}" y2="${Math.max(70, trajEndY - 20)}" stroke="${trajColor}" stroke-width="2.2" opacity="0.88"/>` : ''}
      <circle id="stadium-ball" cx="210" cy="204" r="4.6" fill="#dc2626" stroke="#fef2f2" stroke-width="1.1"/>
    `;
  } else {
    const oversTxt = fmtOvers(curInn.balls);
    const ledSpd = lbNow ? `${lbNow.speedKmh}` : '--';
    const crrNow = curInn.balls > 0 ? ((curInn.runs * 6) / curInn.balls).toFixed(1) : '0.0';
    svgBody = `
      <defs>
        <linearGradient id="sky-grad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#050b18"/>
          <stop offset="100%" stop-color="#112240"/>
        </linearGradient>
        <radialGradient id="turf-spotlight" cx="0.5" cy="0.5" r="0.55">
          <stop offset="0%" stop-color="#28a74a"/>
          <stop offset="65%" stop-color="#1c8438"/>
          <stop offset="100%" stop-color="#146329"/>
        </radialGradient>
        <linearGradient id="pitch-clay" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#caa374"/>
          <stop offset="50%" stop-color="#dab88c"/>
          <stop offset="100%" stop-color="#c9a171"/>
        </linearGradient>
        <linearGradient id="traj-grad" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0%" stop-color="${trajColor}" stop-opacity="0.25"/>
          <stop offset="100%" stop-color="${trajColor}" stop-opacity="0.95"/>
        </linearGradient>
        <clipPath id="outfield-clip">
          <ellipse cx="210" cy="172" rx="195" ry="93"/>
        </clipPath>
      </defs>

      <!-- Night Sky -->
      <rect x="0" y="0" width="420" height="66" fill="url(#sky-grad)"/>

      <!-- Architectural Floodlight Towers & Glowing Beams -->
      <polygon points="34,26 12,120 82,120" fill="#fef9c3" opacity="0.06"/>
      <polygon points="386,26 338,120 408,120" fill="#fef9c3" opacity="0.06"/>
      <line x1="34" y1="26" x2="34" y2="62" stroke="#64748b" stroke-width="2.6"/>
      <line x1="30" y1="30" x2="38" y2="60" stroke="#475569" stroke-width="1"/>
      <rect x="14" y="8" width="40" height="17" rx="3" fill="#0f172a" stroke="#94a3b8" stroke-width="1"/>
      <circle cx="22" cy="13.5" r="2" fill="#fef9c3"/><circle cx="30" cy="13.5" r="2" fill="#fef9c3"/><circle cx="38" cy="13.5" r="2" fill="#fef9c3"/><circle cx="46" cy="13.5" r="2" fill="#fef9c3"/>
      <circle cx="22" cy="19.5" r="2" fill="#fef9c3"/><circle cx="30" cy="19.5" r="2" fill="#fef9c3"/><circle cx="38" cy="19.5" r="2" fill="#fef9c3"/><circle cx="46" cy="19.5" r="2" fill="#fef9c3"/>
      <ellipse cx="34" cy="16.5" rx="32" ry="14" fill="#fef08a" opacity="0.16"/>

      <line x1="386" y1="26" x2="386" y2="62" stroke="#64748b" stroke-width="2.6"/>
      <line x1="390" y1="30" x2="382" y2="60" stroke="#475569" stroke-width="1"/>
      <rect x="366" y="8" width="40" height="17" rx="3" fill="#0f172a" stroke="#94a3b8" stroke-width="1"/>
      <circle cx="374" cy="13.5" r="2" fill="#fef9c3"/><circle cx="382" cy="13.5" r="2" fill="#fef9c3"/><circle cx="390" cy="13.5" r="2" fill="#fef9c3"/><circle cx="398" cy="13.5" r="2" fill="#fef9c3"/>
      <circle cx="374" cy="19.5" r="2" fill="#fef9c3"/><circle cx="382" cy="19.5" r="2" fill="#fef9c3"/><circle cx="390" cy="19.5" r="2" fill="#fef9c3"/><circle cx="398" cy="19.5" r="2" fill="#fef9c3"/>
      <ellipse cx="386" cy="16.5" rx="32" ry="14" fill="#fef08a" opacity="0.16"/>

      <!-- Full 360° Stadium Bowl & Crowd (behind Scoreboard & Sightscreen) -->
      ${drawCrowdStand(36, 64)}

      <!-- Giant Stadium LED Scoreboard with Brushed-Metal Bezel -->
      <rect x="113" y="3" width="194" height="60" rx="5" fill="#0f172a" stroke="#64748b" stroke-width="1.5"/>
      <rect x="115" y="5" width="190" height="56" rx="3.5" fill="#062e17" stroke="#94a3b8" stroke-width="0.9"/>
      <line x1="168" y1="5" x2="168" y2="61" stroke="#166534" stroke-width="1.3"/>
      <line x1="168" y1="23.5" x2="305" y2="23.5" stroke="#166534" stroke-width="1.1"/>
      <line x1="168" y1="43.5" x2="305" y2="43.5" stroke="#166534" stroke-width="1.1"/>
      <circle cx="141.5" cy="17.5" r="8.8" fill="${batColor}" stroke="#f8fafc" stroke-width="1.1"/>
      <text x="141.5" y="20.4" text-anchor="middle" fill="#ffffff" font-size="7.3" font-weight="900" font-family="monospace">${escapeHtml(batTeam)}</text>
      <text x="141.5" y="35.5" text-anchor="middle" fill="#facc15" font-size="7.3" font-weight="800" font-family="monospace">${oversTxt} OV</text>
      <text x="141.5" y="46" text-anchor="middle" fill="#fde047" font-size="6.8" font-weight="700" font-family="monospace">CRR ${crrNow}</text>
      <text x="141.5" y="56.5" text-anchor="middle" fill="#86efac" font-size="6.6" font-weight="700" font-family="monospace">${ledSpd} KM/H</text>

      <text x="237" y="19.2" text-anchor="middle" fill="#facc15" font-size="12.2" font-weight="900" font-family="monospace" letter-spacing="1.4">${escapeHtml(batTeam)} LIVE</text>
      <text x="237" y="39.8" text-anchor="middle" fill="#fde047" font-size="17" font-weight="900" font-family="monospace">${curInn.runs}/${curInn.wkts}</text>
      <text x="237" y="56" text-anchor="middle" fill="#facc15" font-size="9.6" font-weight="800" font-family="monospace">INN ${lm.innings} · ${lm.innings === 2 ? `TGT ${lm.inn1.runs + 1}` : 'T20'}</text>

      <!-- Sightscreen Behind Bowler's Arm -->
      <rect x="182" y="64" width="56" height="8" rx="1" fill="#f1f5f9" stroke="#334155" stroke-width="0.9"/>

      <!-- Padded Perimeter Boundary Cushion + Mowed Lawn Stripes & Turf Spotlight -->
      <ellipse cx="210" cy="172" rx="199" ry="96" fill="#156b2c" stroke="#0f172a" stroke-width="3.5"/>
      <ellipse cx="210" cy="172" rx="195" ry="93" fill="url(#turf-spotlight)"/>
      <g clip-path="url(#outfield-clip)" opacity="0.22">
        <rect x="10" y="79" width="400" height="16" fill="#064e3b"/>
        <rect x="10" y="111" width="400" height="16" fill="#064e3b"/>
        <rect x="10" y="143" width="400" height="16" fill="#064e3b"/>
        <rect x="10" y="175" width="400" height="16" fill="#064e3b"/>
        <rect x="10" y="207" width="400" height="16" fill="#064e3b"/>
        <rect x="10" y="239" width="400" height="16" fill="#064e3b"/>
      </g>
      <ellipse cx="210" cy="172" rx="156" ry="74" fill="none" stroke="#34d399" stroke-width="0.8" opacity="0.22"/>
      <!-- Crisp White Boundary Rope (100% visible with generous room behind keeper) -->
      <ellipse cx="210" cy="172" rx="192" ry="90" fill="none" stroke="#f8fafc" stroke-width="2" opacity="0.94"/>

      <!-- Authentic 30-Yard Inner Fielding Circle (Lighter Painted Line + Soft Floodlight Sheen) -->
      <path d="M 120,128 A 90,39 0 0,1 300,128 L 316,208 A 106,44 0 0,1 104,208 Z" fill="#fef9c3" fill-opacity="0.04" stroke="#f8fafc" stroke-width="1.1" stroke-dasharray="5 3.5" opacity="0.58"/>
      <circle cx="120" cy="128" r="1.4" fill="#f8fafc" opacity="0.58"/>
      <circle cx="300" cy="128" r="1.4" fill="#f8fafc" opacity="0.58"/>
      <circle cx="104" cy="208" r="1.4" fill="#f8fafc" opacity="0.58"/>
      <circle cx="316" cy="208" r="1.4" fill="#f8fafc" opacity="0.58"/>

      <!-- Perspective 22-Yard Cricket Pitch + Wear + Footmarks -->
      <polygon points="186,92 234,92 256,232 164,232" fill="url(#pitch-clay)" stroke="#9a7244" stroke-width="1.2"/>
      <polygon points="196,95 224,95 234,228 186,228" fill="#bf9565" opacity="0.38"/>
      <ellipse cx="201" cy="106" rx="4" ry="2.2" fill="#8c6538" opacity="0.35"/>
      <ellipse cx="210" cy="176" rx="8" ry="3" fill="#a67c4e" opacity="0.35"/>

      <!-- Official Cricket Crease Markings (Popping, Bowling, Return & Wide Lines) -->
      <line x1="186" y1="93" x2="234" y2="93" stroke="#ffffff" stroke-width="1.2" opacity="0.85"/>
      <line x1="178" y1="101" x2="242" y2="101" stroke="#ffffff" stroke-width="1.5" opacity="0.9"/>
      <line x1="191" y1="88" x2="191" y2="101" stroke="#ffffff" stroke-width="1.1" opacity="0.8"/>
      <line x1="229" y1="88" x2="229" y2="101" stroke="#ffffff" stroke-width="1.1" opacity="0.8"/>
      <line x1="166" y1="224" x2="254" y2="224" stroke="#ffffff" stroke-width="1.4" opacity="0.85"/>
      <line x1="156" y1="213" x2="264" y2="213" stroke="#ffffff" stroke-width="1.8" opacity="0.95"/>
      <line x1="174" y1="205" x2="174" y2="228" stroke="#ffffff" stroke-width="1.3" opacity="0.85"/>
      <line x1="246" y1="205" x2="246" y2="228" stroke="#ffffff" stroke-width="1.3" opacity="0.85"/>
      <line x1="186" y1="213" x2="186" y2="224" stroke="#ffffff" stroke-width="0.9" opacity="0.7"/>
      <line x1="234" y1="213" x2="234" y2="224" stroke="#ffffff" stroke-width="0.9" opacity="0.7"/>

      <!-- Umpire Behind Wicket, Far Stumps in Center, Bowler & Non-Striker Behind Popping Crease Line (y=101) -->
      ${drawUmpire(210, 78)}
      <g stroke="#dc2626" stroke-width="1.8">
        <line x1="206" y1="84" x2="206" y2="93"/>
        <line x1="210" y1="84" x2="210" y2="93"/>
        <line x1="214" y1="84" x2="214" y2="93"/>
      </g>
      ${drawBowler(192, 90, lbNow?.style)}
      ${drawNonStriker(234, 90)}

      <!-- 9 Fielders (Uniform Size) -->
      ${fielders.map(([fx, fy], idx) => drawFielder(fx, fy, idx === chaserIdx)).join('')}

      <!-- Near Stumps & Bails -->
      <g stroke="#dc2626" stroke-width="2.2">
        <line x1="204" y1="214" x2="204" y2="225"/>
        <line x1="210" y1="214" x2="210" y2="225"/>
        <line x1="216" y1="214" x2="216" y2="225"/>
      </g>
      <line id="bail-left" x1="204" y1="213" x2="210" y2="213" stroke="#fbbf24" stroke-width="2.2"/>
      <line id="bail-right" x1="210" y1="213" x2="216" y2="213" stroke="#fbbf24" stroke-width="2.2"/>

      <!-- Wicketkeeper & Striker (Uniform Size) -->
      ${drawKeeper(210, 234)}
      ${drawStriker(188, 214)}

      <!-- Bat-Ball Impact Burst, Catch Ring, Ball Trajectory & Animated Red Ball -->
      ${lastBall !== null ? `<line id="stadium-traj" x1="202" y1="212" x2="${trajEndX}" y2="${trajEndY}" stroke="url(#traj-grad)" stroke-width="2.8" stroke-linecap="round"/>` : ''}
      ${lastBall !== null && lastBall !== 'W' ? `<g id="stadium-impact" transform="translate(202,212)"><circle cx="0" cy="0" r="9" fill="none" stroke="#fde047" stroke-width="2"/><line x1="-11" y1="-4" x2="-6" y2="-2" stroke="#fef08a" stroke-width="1.4"/><line x1="11" y1="-4" x2="6" y2="-2" stroke="#fef08a" stroke-width="1.4"/><line x1="0" y1="-12" x2="0" y2="-7" stroke="#fef08a" stroke-width="1.4"/></g>` : ''}
      ${isCaught || lbNow?.fieldSaved ? `<g id="stadium-catch" transform="translate(${trajEndX},${trajEndY})"><circle cx="0" cy="0" r="11" fill="none" stroke="${isCaught ? '#fb7185' : '#34d399'}" stroke-width="1.8" stroke-dasharray="3 2"/><rect x="-19" y="-22" width="38" height="10" rx="2.5" fill="#0f172a" opacity="0.9"/><text x="0" y="-15" text-anchor="middle" fill="${isCaught ? '#fda4af' : '#6ee7b7'}" font-size="6.2" font-weight="800" font-family="monospace">${isCaught ? 'CAUGHT!' : 'SAVED!'}</text></g>` : ''}
      <circle id="stadium-ball" cx="204" cy="78" r="4.5" fill="#dc2626" stroke="#fef2f2" stroke-width="1.1"/>
    `;
  }

  // Real backend physics telemetry from curInn.lastBall
  const lb = curInn.lastBall || null;
  const speedKmh = lb ? lb.speedKmh : '--';
  const lengthLbl = lb ? `${lb.variation || lb.length} (${lb.line})` : (tactic === 'YORKER_LOCK' ? 'Yorker' : tactic === 'ATTACKING' ? 'Back of Length' : 'Good Length');
  const pitchY = pov === 'BROADCAST'
    ? (lb?.length === 'Yorker' || lb?.length === 'Full' ? 202 : lb?.length === 'Short' ? 148 : 176)
    : 146;
  const physExtra = lb
    ? (lb.outcome === '6'
        ? `${lb.shotName} · ${lb.distanceM}m (${lb.exitKmh} km/h)`
        : lb.outcome === '4'
        ? `${lb.shotName} · ${lb.exitKmh} km/h`
        : lb.fieldSaved
        ? `Diving Save! · ${lb.movementDeg}° ${lb.style === 'SPIN' ? 'Turn' : 'Swing'}`
        : `${lb.movementDeg}° ${lb.style === 'SPIN' ? 'Turn' : 'Swing'}`)
    : '';
  const pitchDot = (lastBall !== null && pov === 'BROADCAST')
    ? `<circle id="stadium-pitch-dot" cx="${206 + ((curInn.balls * 3) % 9)}" cy="${pitchY}" r="3.5" fill="#fbbf24" opacity="0.8"/>`
    : '';
  const partnershipRuns = (curInn.batters?.[String(curInn.strikerId)]?.r || 0) + (curInn.batters?.[String(curInn.nonStrikerId)]?.r || 0);
  const partnershipBalls = (curInn.batters?.[String(curInn.strikerId)]?.b || 0) + (curInn.batters?.[String(curInn.nonStrikerId)]?.b || 0);

  return `
    <div class="relative rounded-lg border border-slate-800 bg-surface-950 p-2 shadow-lg">
      <div class="flex flex-wrap items-center justify-between gap-2 px-1.5 pb-1.5 text-[11px] font-mono text-slate-400">
        <div class="flex items-center gap-1">${povButtons}${lastBall !== null ? `<button type="button" data-replay-ball class="px-2 py-0.5 text-[10px] font-mono rounded border bg-surface-900 border-slate-700 text-amber-300 hover:border-amber-500" title="Replay throw, hit and catch">↻ Replay</button>` : ''}</div>
        <span class="px-2.5 py-0.5 rounded border font-bold tracking-wide stadium-outcome-badge broadcast-banner ${outcomeCls}">${escapeHtml(outcomeLabel)}</span>
      </div>
      <svg id="stadium-arena" viewBox="0 0 420 278" class="w-full rounded ${animClasses}" style="height:auto; --bounce-x:${((curInn.balls * 3) % 7) - 3}px; --bounce-y:${Math.max(70, pitchY - 78)}px; --crease-x:-2px; --crease-y:134px; --hit-x:${hitX}; --hit-y:${hitY}; --end-x:${endX}; --end-y:${endY}; --hit-scale:${hitScale}; --chase-x:${chaseDx}px; --chase-y:${chaseDy}px;" role="img" aria-label="Animated cricket stadium in ${pov} view">
        ${svgBody}
        ${pitchDot}
      </svg>
      <div class="flex flex-wrap items-center justify-between gap-1.5 px-1.5 pt-1.5 text-[10px] font-mono text-slate-400 border-t border-slate-800/80 mt-1.5">
        <span><strong class="text-slate-100">${speedKmh} km/h</strong> · ${escapeHtml(lengthLbl)}${physExtra ? ` · <span class="text-sky-300">${escapeHtml(physExtra)}</span>` : ''}</span>
        <span>P'ship: <strong class="text-emerald-400">${partnershipRuns} (${partnershipBalls}b)</strong></span>
      </div>
    </div>
  `;
}

function renderBatterPicker(inn, pMap) {
  const avail = (inn.batXIIds || []).filter((pid) => !inn.batters[String(pid)]?.out && pid !== inn.nonStrikerId);
  return `
    <div class="mt-4 p-3 rounded-lg bg-amber-950/30 border border-amber-500/40">
      <div class="text-xs font-bold text-amber-300 mb-2">Wicket! Select Next Batter:</div>
      <div class="flex flex-wrap gap-2">
        ${avail.map((pid) => `<button type="button" data-pick-bat="${pid}" class="btn-secondary px-3 py-1.5 text-xs">${escapeHtml(pMap[pid]?.name)} (BAT ${pMap[pid]?.bat})</button>`).join('')}
      </div>
    </div>
  `;
}

function renderBowlerPicker(inn, pMap) {
  const avail = (inn.bowlXIIds || []).filter((pid) => pid !== inn.lastBowlerId && (inn.bowlers[String(pid)]?.balls || 0) < 24);
  return `
    <div class="mt-4 p-3 rounded-lg bg-blue-950/30 border border-blue-500/40">
      <div class="text-xs font-bold text-blue-300 mb-2">End of Over! Select Next Bowler:</div>
      <div class="flex flex-wrap gap-2">
        ${avail.map((pid) => `<button type="button" data-pick-bowl="${pid}" class="btn-secondary px-3 py-1.5 text-xs">${escapeHtml(pMap[pid]?.name)} (${Math.floor((inn.bowlers[String(pid)]?.balls || 0) / 6)}/4 ov)</button>`).join('')}
      </div>
    </div>
  `;
}

function renderWormSvg(w1 = [0], w2 = [0]) {
  const maxR = Math.max(120, ...w1, ...w2);
  const toPts = (arr) => arr.map((r, i) => `${(i / 20) * 280 + 10},${130 - (r / maxR) * 115}`).join(' ');
  return `
    <svg viewBox="0 0 300 140" class="w-full h-36 bg-surface-950 rounded border border-slate-800">
      <polyline fill="none" stroke="#38bdf8" stroke-width="2.5" points="${toPts(w1)}"/>
      ${w2.length > 1 ? `<polyline fill="none" stroke="#fbbf24" stroke-width="2.5" points="${toPts(w2)}"/>` : ''}
    </svg>
  `;
}

function renderManhattanSvg(overRuns = [], overWkts = []) {
  const maxR = Math.max(18, ...overRuns);
  return `
    <svg viewBox="0 0 300 140" class="w-full h-36 bg-surface-950 rounded border border-slate-800">
      ${overRuns.map((r, i) => {
        const h = (r / maxR) * 110;
        const x = 10 + i * 14;
        const y = 130 - h;
        const wk = overWkts[i] || 0;
        return `
          <rect x="${x}" y="${y}" width="10" height="${h}" rx="2" fill="${wk > 0 ? '#f43f5e' : '#3b82f6'}" />
          ${wk > 0 ? `<circle cx="${x + 5}" cy="${Math.max(8, y - 5)}" r="3" fill="#fbbf24" />` : ''}
        `;
      }).join('')}
    </svg>
  `;
}

function renderWagonWheelSvg(shots = []) {
  return `
    <svg viewBox="0 0 140 140" class="w-36 h-36 mx-auto bg-surface-950 rounded-full border-2 border-slate-700 shadow-inner">
      <circle cx="70" cy="70" r="66" fill="#14532d"/>
      <circle cx="70" cy="70" r="61" fill="#1e8238" stroke="#f8fafc" stroke-width="1.3"/>
      <circle cx="70" cy="70" r="34" fill="none" stroke="#f8fafc" stroke-dasharray="3 3" stroke-width="0.9" opacity="0.55"/>
      <rect x="65" y="54" width="10" height="32" rx="1" fill="#d8b589" stroke="#a68153" stroke-width="0.7"/>
      ${shots.slice(-80).map((s) => {
        const rad = Number.isFinite(s.ang) ? s.ang : (Number.isFinite(s.angle) ? (s.angle * Math.PI) / 180 : 0);
        const kind = s.type || String(s.runs || '4');
        const len = kind === '6' ? 62 : kind === '4' ? 56 : kind === 'W' ? 28 : 36;
        const x2 = 70 + Math.cos(rad) * len;
        const y2 = 70 + Math.sin(rad) * len;
        const col = kind === '6' ? '#fbbf24' : kind === '4' ? '#60a5fa' : kind === 'W' ? '#f87171' : '#4ade80';
        return `<line x1="70" y1="70" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${col}" stroke-width="${kind === '6' || kind === '4' ? 2 : 1.4}" opacity="0.88"/>`;
      }).join('')}
    </svg>
  `;
}

function bindMatchCenterEvents() {
  const id = state.dynasty.id;
  const mid = state.activeMatchId;

  document.getElementById('go-tourney-from-mc')?.addEventListener('click', () => {
    state.activeTab = 'TOURNAMENT';
    render();
  });
  document.getElementById('btn-sim-ai-only')?.addEventListener('click', async (ev) => {
    await morphButtonAction(ev.currentTarget, 'Simulating AI matches', async () => {
      const uid = state.dynasty.userTeamId;
      const aiPending = state.dynasty.matches.filter((x) => !x.done && x.home !== uid && x.away !== uid);
      for (const fm of aiPending) {
        await api(`/api/dynasties/${id}/matches/${fm.id}/quick-sim`, { method: 'POST' }, true);
      }
      return await api(`/api/dynasties/${id}`, {}, true);
    }, applyDynastyPayload);
  });
  document.getElementById('btn-start-live')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/matches/${mid}/start`, { method: 'POST' }).then((r) => {
      state.xiDraftIds = [...(r.liveMatch.userXIIds || [])];
      applyDynastyPayload(r);
    }).catch((e) => showToast(e.message, 'error'));
  });
  document.querySelectorAll('[data-toggle-xi]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const pid = Number(btn.getAttribute('data-toggle-xi'));
      if (state.xiDraftIds.includes(pid)) {
        state.xiDraftIds = state.xiDraftIds.filter((x) => x !== pid);
      } else if (state.xiDraftIds.length < 11) {
        state.xiDraftIds.push(pid);
      }
      render();
    });
  });
  document.getElementById('btn-confirm-xi')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/matches/${mid}/xi`, {
      method: 'POST',
      body: JSON.stringify({ player_ids: state.xiDraftIds }),
    }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
  });
  document.querySelectorAll('[data-toss-call]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/matches/${mid}/toss-call`, {
        method: 'POST',
        body: JSON.stringify({ call: btn.getAttribute('data-toss-call') }),
      }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.querySelectorAll('[data-toss-dec]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/matches/${mid}/toss-decision`, {
        method: 'POST',
        body: JSON.stringify({ decision: btn.getAttribute('data-toss-dec') }),
      }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.querySelectorAll('[data-sim-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/matches/${mid}/step`, {
        method: 'POST',
        body: JSON.stringify({ mode: btn.getAttribute('data-sim-mode') }),
      }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.getElementById('btn-watch-over')?.addEventListener('click', () => {
    if (state.watchOverTimer) {
      clearInterval(state.watchOverTimer);
      state.watchOverTimer = null;
      render();
      return;
    }
    let ballsLeft = 6;
    state.watchOverTimer = setInterval(async () => {
      try {
        const res = await api(`/api/dynasties/${id}/matches/${mid}/step`, {
          method: 'POST',
          body: JSON.stringify({ mode: 'BALL' }),
        }, true);
        state.dynasty = res.dynasty;
        ballsLeft -= 1;
        if (ballsLeft <= 0 || res.liveMatch.done || res.liveMatch.awaitingBatter || res.liveMatch.awaitingBowler) {
          clearInterval(state.watchOverTimer);
          state.watchOverTimer = null;
        }
        render();
      } catch (e) {
        clearInterval(state.watchOverTimer);
        state.watchOverTimer = null;
        showToast(e.message, 'error');
      }
    }, 600);
    render();
  });
  document.querySelectorAll('[data-quick-tempo]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const tempo = btn.getAttribute('data-quick-tempo');
      api(`/api/dynasties/${id}/matches/${mid}/tactics`, { method: 'POST', body: JSON.stringify({ tempo }) }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.querySelectorAll('[data-quick-bowl]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const bowl_tactic = btn.getAttribute('data-quick-bowl');
      api(`/api/dynasties/${id}/matches/${mid}/tactics`, { method: 'POST', body: JSON.stringify({ bowl_tactic }) }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.querySelectorAll('[data-aim-zone]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const aim_zone = btn.getAttribute('data-aim-zone');
      api(`/api/dynasties/${id}/matches/${mid}/tactics`, { method: 'POST', body: JSON.stringify({ aim_zone }) }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.getElementById('sel-tempo')?.addEventListener('change', (e) => {
    api(`/api/dynasties/${id}/matches/${mid}/tactics`, {
      method: 'POST',
      body: JSON.stringify({ tempo: e.target.value }),
    }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
  });
  document.getElementById('sel-bowl-tactic')?.addEventListener('change', (e) => {
    api(`/api/dynasties/${id}/matches/${mid}/tactics`, {
      method: 'POST',
      body: JSON.stringify({ bowl_tactic: e.target.value }),
    }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
  });
  document.querySelectorAll('[data-pick-bat]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/matches/${mid}/select-batter`, {
        method: 'POST',
        body: JSON.stringify({ player_id: Number(btn.getAttribute('data-pick-bat')) }),
      }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.querySelectorAll('[data-pick-bowl]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/matches/${mid}/select-bowler`, {
        method: 'POST',
        body: JSON.stringify({ player_id: Number(btn.getAttribute('data-pick-bowl')) }),
      }).then(applyDynastyPayload).catch((e) => showToast(e.message, 'error'));
    });
  });
  document.querySelectorAll('[data-pov]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.stadiumPov = btn.getAttribute('data-pov');
      render();
    });
  });
  document.querySelectorAll('[data-replay-ball]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const arena = document.getElementById('stadium-arena');
      if (!arena) return;
      const cls = ['anim-bowl', 'anim-bat', 'anim-ball', 'anim-wicket'];
      const had = cls.filter((c) => arena.classList.contains(c));
      had.forEach((c) => arena.classList.remove(c));
      void arena.offsetWidth;
      had.forEach((c) => arena.classList.add(c));
    });
  });
  document.querySelectorAll('[data-sc-inn]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.scorecardInn = Number(btn.getAttribute('data-sc-inn'));
      render();
    });
  });
}

// =========================================================================
// TAB 5: STATS & HALL OF FAME
// =========================================================================

function renderStatsTab() {
  const d = state.dynasty;
  const active = d.players.filter((p) => p.team);
  const orange = [...active].sort((a, b) => b.seasonStats.r - a.seasonStats.r).slice(0, 8);
  const purple = [...active].sort((a, b) => b.seasonStats.w - a.seasonStats.w).slice(0, 8);
  const mvp = [...active].sort((a, b) => b.seasonStats.mvp - a.seasonStats.mvp).slice(0, 8);

  return `
    <div class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div class="panel p-5">
          <h3 class="text-sm font-bold text-amber-400 uppercase tracking-wider mb-3">Orange Cap (Runs)</h3>
          <div class="space-y-2 text-xs">
            ${orange.map((p, i) => `
              <div class="flex items-center justify-between py-1 border-b border-slate-800/60">
                <span><span class="font-mono text-slate-500 mr-1">${i + 1}.</span><strong class="text-white">${escapeHtml(p.name)}</strong> (${p.team})</span>
                <span class="font-mono font-bold text-amber-300">${p.seasonStats.r}</span>
              </div>
            `).join('')}
          </div>
        </div>

        <div class="panel p-5">
          <h3 class="text-sm font-bold text-rose-400 uppercase tracking-wider mb-3">Purple Cap (Wickets)</h3>
          <div class="space-y-2 text-xs">
            ${purple.map((p, i) => `
              <div class="flex items-center justify-between py-1 border-b border-slate-800/60">
                <span><span class="font-mono text-slate-500 mr-1">${i + 1}.</span><strong class="text-white">${escapeHtml(p.name)}</strong> (${p.team})</span>
                <span class="font-mono font-bold text-rose-300">${p.seasonStats.w}</span>
              </div>
            `).join('')}
          </div>
        </div>

        <div class="panel p-5">
          <h3 class="text-sm font-bold text-emerald-400 uppercase tracking-wider mb-3">MVP Race</h3>
          <div class="space-y-2 text-xs">
            ${mvp.map((p, i) => `
              <div class="flex items-center justify-between py-1 border-b border-slate-800/60">
                <span><span class="font-mono text-slate-500 mr-1">${i + 1}.</span><strong class="text-white">${escapeHtml(p.name)}</strong> (${p.team})</span>
                <span class="font-mono font-bold text-emerald-300">${Math.round(p.seasonStats.mvp)}</span>
              </div>
            `).join('')}
          </div>
        </div>
      </div>

      <div class="panel p-5">
        <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-3">Dynasty Hall of Fame</h3>
        ${d.hallOfFame.length === 0 ? '<p class="text-xs text-slate-500">Complete Season 1 to record your first Hall of Fame entry.</p>' : `
          <div class="overflow-x-auto">
            <table class="w-full text-xs text-left">
              <thead>
                <tr class="border-b border-slate-800 text-slate-400 font-mono">
                  <th class="py-2">Season</th>
                  <th class="py-2">Champion</th>
                  <th class="py-2">Runner-Up</th>
                  <th class="py-2">Your Finish</th>
                  <th class="py-2">Orange Cap</th>
                  <th class="py-2">Purple Cap</th>
                  <th class="py-2">MVP</th>
                </tr>
              </thead>
              <tbody>
                ${d.hallOfFame.map((h) => `
                  <tr class="border-b border-slate-800/60">
                    <td class="py-2 font-mono text-white">S${h.season}</td>
                    <td class="py-2 font-bold text-amber-300">${escapeHtml(h.champion)}</td>
                    <td class="py-2 text-slate-300">${escapeHtml(h.runner_up)}</td>
                    <td class="py-2 text-blue-300">${escapeHtml(h.user_rank)}</td>
                    <td class="py-2 text-slate-300">${escapeHtml(h.orange_cap)}</td>
                    <td class="py-2 text-slate-300">${escapeHtml(h.purple_cap)}</td>
                    <td class="py-2 text-slate-300">${escapeHtml(h.mvp)}</td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        `}
      </div>
    </div>
  `;
}

// =========================================================================
// TAB 6: OFF-SEASON HUB
// =========================================================================

function renderOffseasonTab() {
  const d = state.dynasty;
  if (d.phase !== 'OFFSEASON') {
    return `
      <div class="panel p-8 text-center max-w-xl mx-auto">
        <h2 class="text-lg font-bold text-white mb-2">Off-Season Locked</h2>
        <p class="text-sm text-slate-400">Complete the Season ${d.season} Final in the Tournament tab to unlock Trades, Releases, Treasury Conversion, and the Next Season Auction.</p>
      </div>
    `;
  }

  const off = d.offseason;
  const uid = d.userTeamId;
  const mySquad = d.players.filter((p) => p.team === uid).sort((a, b) => b.ovr - a.ovr);
  const aiPlayers = d.players.filter((p) => p.team && p.team !== uid).sort((a, b) => b.ovr - a.ovr);
  const pMap = Object.fromEntries(d.players.map((p) => [p.id, p]));
  const inc = off.incomingOffer;

  return `
    <div class="space-y-6">
      <!-- Earnings & Launch Next Season -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div class="lg:col-span-6 panel p-5">
          <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-3">Season ${d.season} Revenue &amp; Treasury</h3>
          ${off.earnings ? `
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-2.5 text-xs font-mono mb-4">
              <div class="panel-inner p-2.5"><div class="text-slate-400">Gate</div><div class="text-white font-bold">${fmtMoney(off.earnings.homeGate)}</div></div>
              <div class="panel-inner p-2.5"><div class="text-slate-400">TV Rights</div><div class="text-white font-bold">${fmtMoney(off.earnings.awayTv)}</div></div>
              <div class="panel-inner p-2.5"><div class="text-slate-400">Win Bonus</div><div class="text-white font-bold">${fmtMoney(off.earnings.winBonus)}</div></div>
              <div class="panel-inner p-2.5"><div class="text-slate-400">Playoffs</div><div class="text-amber-300 font-bold">${fmtMoney(off.earnings.playoffPrize)}</div></div>
              <div class="panel-inner p-2.5"><div class="text-slate-400">Cap Awards</div><div class="text-emerald-300 font-bold">${fmtMoney(off.earnings.capBonus)}</div></div>
              <div class="panel-inner p-2.5"><div class="text-slate-400">Total Earned</div><div class="text-emerald-400 font-bold">${fmtMoney(off.earnings.totalEarned)}</div></div>
            </div>
          ` : ''}
          <form id="form-convert-treasury" class="flex items-center gap-2">
            <input id="conv-amount" type="number" min="100" max="5000" step="100" value="400"
              class="px-3 py-2 rounded-lg bg-surface-950 border border-slate-700 text-xs text-white w-36 font-mono" />
            <button type="submit" class="btn-secondary px-4 py-2 text-xs">Convert Treasury to Purse (2:1)</button>
          </form>
        </div>

        <div class="lg:col-span-6 panel p-5 flex flex-col justify-between">
          <div>
            <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-2">Advance to Season ${d.season + 1}</h3>
            <p class="text-xs text-slate-400 mb-4">Players evolve based on their Season ${d.season} MVP form. Choose a Mini Auction (retain your squad, +₹25 Cr purse) or Mega Reset (₹150 Cr fresh auction).</p>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <button type="button" id="btn-launch-mini" class="btn-primary py-2.5 px-4 text-sm">Launch Mini Auction (+₹25 Cr)</button>
            <button type="button" id="btn-launch-mega" class="btn-secondary py-2.5 px-4 text-sm">Launch Mega Reset (₹150 Cr)</button>
          </div>
        </div>
      </div>

      <!-- Incoming Offer & Swap -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div class="lg:col-span-5 panel p-5">
          <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-3">Incoming Trade Offer</h3>
          ${inc && pMap[inc.wantPlayerId] && pMap[inc.offerPlayerId] ? `
            <div class="panel-inner p-4 space-y-2 text-xs">
              <div class="font-bold text-white">${inc.fromTeam} wants <span class="text-rose-300">${escapeHtml(pMap[inc.wantPlayerId].name)}</span> (OVR ${pMap[inc.wantPlayerId].ovr})</div>
              <div class="text-slate-300">Offering: <strong class="text-emerald-300">${escapeHtml(pMap[inc.offerPlayerId].name)}</strong> (OVR ${pMap[inc.offerPlayerId].ovr}) + <strong>${fmtMoney(inc.cashSweetener)}</strong></div>
              <div class="flex gap-2 pt-2">
                <button type="button" data-offer-act="accept" class="btn-primary px-4 py-1.5 text-xs">Accept Trade</button>
                <button type="button" data-offer-act="reject" class="btn-secondary px-4 py-1.5 text-xs">Decline</button>
              </div>
            </div>
          ` : '<p class="text-xs text-slate-500">No pending trade offers.</p>'}
        </div>

        <div class="lg:col-span-7 panel p-5">
          <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-3">Propose Player Swap</h3>
          <form id="form-swap" class="grid grid-cols-1 sm:grid-cols-4 gap-2.5 text-xs">
            <select id="swap-my" class="px-2.5 py-2 rounded-lg bg-surface-950 border border-slate-700 text-white">
              ${mySquad.map((p) => `<option value="${p.id}">${escapeHtml(p.name)} (${p.ovr})</option>`).join('')}
            </select>
            <select id="swap-ai" class="px-2.5 py-2 rounded-lg bg-surface-950 border border-slate-700 text-white">
              ${aiPlayers.slice(0, 60).map((p) => `<option value="${p.id}">${p.team}: ${escapeHtml(p.name)} (${p.ovr})</option>`).join('')}
            </select>
            <input id="swap-cash" type="number" min="0" max="5000" step="25" value="50" placeholder="Cash (L)"
              class="px-2.5 py-2 rounded-lg bg-surface-950 border border-slate-700 text-white font-mono" />
            <button type="submit" class="btn-primary px-3 py-2">Propose Swap</button>
          </form>
        </div>
      </div>

      <!-- Squad Release / Resell / Loan + Advisor -->
      <div class="panel p-5">
        <div class="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <h3 class="text-sm font-bold text-white uppercase tracking-wider">Squad Management (${off.releasesThisSeason || 0}/3 Releases Used)</h3>
          </div>
          <button type="button" id="btn-run-advisor" class="btn-secondary px-3.5 py-1.5 text-xs">Run AI Release Advisor</button>
        </div>

        ${off.advisorList ? `
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mb-5">
            ${off.advisorList.map((a) => `
              <div class="panel-inner p-3 text-xs border-amber-500/30">
                <div class="font-bold text-white">${escapeHtml(a.player.name)} (OVR ${a.player.ovr})</div>
                <div class="text-amber-300 font-mono mb-1">${fmtMoney(a.player.soldPrice)}</div>
                <div class="text-slate-400">${escapeHtml(a.reasons.head)}</div>
              </div>
            `).join('')}
          </div>
        ` : ''}

        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left">
            <thead>
              <tr class="border-b border-slate-800 text-slate-400 font-mono">
                <th class="py-2">Player</th>
                <th class="py-2">Role</th>
                <th class="py-2">OVR</th>
                <th class="py-2">Salary</th>
                <th class="py-2">MVP</th>
                <th class="py-2 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              ${mySquad.map((p) => `
                <tr class="border-b border-slate-800/60">
                  <td class="py-2 font-medium text-white">${escapeHtml(p.name)}</td>
                  <td class="py-2 font-mono text-blue-300">${p.role}</td>
                  <td class="py-2 font-mono font-bold text-white">${p.ovr}</td>
                  <td class="py-2 font-mono text-emerald-400">${fmtMoney(p.soldPrice)}</td>
                  <td class="py-2 font-mono text-slate-300">${Math.round(p.seasonStats.mvp)}</td>
                  <td class="py-2 text-right space-x-1.5">
                    <button type="button" data-release-p="${p.id}" class="btn-secondary px-2.5 py-1 text-[11px]">Release</button>
                    <button type="button" data-resell-p="${p.id}" class="btn-secondary px-2.5 py-1 text-[11px]">Resell</button>
                    <button type="button" data-loan-p="${p.id}" class="btn-secondary px-2.5 py-1 text-[11px]">Loan Out</button>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;
}

function bindOffseasonEvents() {
  const id = state.dynasty.id;
  document.getElementById('form-convert-treasury')?.addEventListener('submit', (e) => {
    e.preventDefault();
    const amt = Number(document.getElementById('conv-amount').value);
    api(`/api/dynasties/${id}/offseason/convert-treasury`, {
      method: 'POST',
      body: JSON.stringify({ treasury_lakhs: amt }),
    }).then((r) => {
      showToast(`Converted ${fmtMoney(amt)} Treasury → +${fmtMoney(r.conversion.purseGain)} Purse`, 'success');
      applyDynastyPayload(r);
    }).catch((err) => showToast(err.message, 'error'));
  });
  document.getElementById('btn-launch-mini')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/offseason/launch-auction?mega=false`, { method: 'POST' }).then((r) => {
      applyDynastyPayload(r);
      state.activeTab = 'AUCTION';
      render();
    }).catch((err) => showToast(err.message, 'error'));
  });
  document.getElementById('btn-launch-mega')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/offseason/launch-auction?mega=true`, { method: 'POST' }).then((r) => {
      applyDynastyPayload(r);
      state.activeTab = 'AUCTION';
      render();
    }).catch((err) => showToast(err.message, 'error'));
  });
  document.querySelectorAll('[data-offer-act]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const act = btn.getAttribute('data-offer-act');
      api(`/api/dynasties/${id}/offseason/offer/${act}`, { method: 'POST' }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
    });
  });
  document.getElementById('form-swap')?.addEventListener('submit', (e) => {
    e.preventDefault();
    api(`/api/dynasties/${id}/offseason/swap`, {
      method: 'POST',
      body: JSON.stringify({
        my_player_id: Number(document.getElementById('swap-my').value),
        ai_player_id: Number(document.getElementById('swap-ai').value),
        cash_lakhs: Number(document.getElementById('swap-cash').value || 0),
      }),
    }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
  });
  document.getElementById('btn-run-advisor')?.addEventListener('click', () => {
    api(`/api/dynasties/${id}/offseason/release-advisor`, { method: 'POST' }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
  });
  document.querySelectorAll('[data-release-p]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/offseason/release`, {
        method: 'POST',
        body: JSON.stringify({ player_id: Number(btn.getAttribute('data-release-p')) }),
      }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
    });
  });
  document.querySelectorAll('[data-resell-p]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/offseason/resell`, {
        method: 'POST',
        body: JSON.stringify({ player_id: Number(btn.getAttribute('data-resell-p')) }),
      }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
    });
  });
  document.querySelectorAll('[data-loan-p]').forEach((btn) => {
    btn.addEventListener('click', () => {
      api(`/api/dynasties/${id}/offseason/loan-out`, {
        method: 'POST',
        body: JSON.stringify({ player_id: Number(btn.getAttribute('data-loan-p')) }),
      }).then(applyDynastyPayload).catch((err) => showToast(err.message, 'error'));
    });
  });
}

bootstrap();


// ---- PWA Service Worker & Mobile Install Prompt ----
let deferredInstallPrompt = null;
if (typeof window !== 'undefined' && 'serviceWorker' in navigator && window.location && window.location.protocol.startsWith('http')) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  });
}
if (typeof window !== 'undefined') {
  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredInstallPrompt = e;
    const btn = document.getElementById('btn-install-pwa');
    if (btn) btn.classList.remove('hidden');
  });
  window.addEventListener('appinstalled', () => {
    deferredInstallPrompt = null;
    const btn = document.getElementById('btn-install-pwa');
    if (btn) btn.classList.add('hidden');
  });
}


// ---- Keyboard Shortcuts (Auction: B=Bid, H=Hammer, P=Pause | Match: Space=Ball, O=Over) ----
if (typeof window !== 'undefined' && !window.__ipl2KbdBound) {
  window.__ipl2KbdBound = true;
  window.addEventListener('keydown', (ev) => {
    const tag = (ev.target && ev.target.tagName) || '';
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (!state.dynasty) return;
    const k = ev.key.toLowerCase();
    if (state.activeTab === 'AUCTION') {
      if (k === 'b') document.getElementById('btn-bid-inc')?.click();
      else if (k === 'h') document.getElementById('btn-hammer')?.click();
      else if (k === 'p') document.getElementById('btn-clock-toggle')?.click();
    } else if (state.activeTab === 'MATCH') {
      if (ev.code === 'Space') {
        const btn = document.querySelector('[data-sim-mode="BALL"]');
        if (btn) { ev.preventDefault(); btn.click(); }
      } else if (k === 'o') {
        document.querySelector('[data-sim-mode="OVER"]')?.click();
      }
    }
  });
}
