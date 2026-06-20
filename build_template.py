#!/usr/bin/env python3
"""构建 _edu-game-template-v2.html — 完美 HTML 模板"""

import re

# 读旧模板取 CSS + HTML 骨架
old = open('_edu-game-template.html', 'r', encoding='utf-8').read()
style_end = old.find('</style>')
script_start = old.find('<script>')
script_end = old.find('</script>') + len('</script>')

css_html = old[:script_start]  # CSS + body + <script>
post = old[script_end:]         # </body></html>

# ============================================================
# 构建新 JS（所有 bug 修复已 baked-in）
# ============================================================

js = r"""/* ============================================================
   音频系统 — 固定代码
   ============================================================ */
const AudioCtx = window.AudioContext || window.webkitAudioContext;
let audioCtx = null;
function getAudioCtx() { if (!audioCtx) audioCtx = new AudioCtx(); return audioCtx; }
function playBeep(freq, duration, type = 'sine', vol = 0.15) {
  try {
    const ctx = getAudioCtx();
    const osc = ctx.createOscillator(); const gain = ctx.createGain();
    osc.type = type; osc.frequency.setValueAtTime(freq, ctx.currentTime);
    gain.gain.setValueAtTime(vol, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
    osc.connect(gain); gain.connect(ctx.destination);
    osc.start(ctx.currentTime); osc.stop(ctx.currentTime + duration);
  } catch(e) {}
}
function sfxCorrect() {
  playBeep(523, 0.12, 'sine', 0.18);
  setTimeout(() => playBeep(659, 0.12, 'sine', 0.16), 90);
  setTimeout(() => playBeep(784, 0.22, 'sine', 0.14), 180);
}
function sfxWrong() { playBeep(200, 0.3, 'square', 0.08); }
function sfxPop() { playBeep(500, 0.08); playBeep(700, 0.12); }
function sfxCheer() {
  const melody = [523, 659, 784, 1047, 784, 1047, 1318];
  melody.forEach((f, i) => setTimeout(() => playBeep(f, 0.22, 'sine', 0.13), i * 110));
  setTimeout(() => {
    for (let i = 0; i < 8; i++)
      setTimeout(() => playBeep(700 + Math.random() * 400, 0.12, 'triangle', 0.09), i * 70);
  }, 900);
}
function speakWord(word) {
  const a = new Audio(`https://dict.youdao.com/dictvoice?audio=${encodeURIComponent(word)}&type=2`);
  a.play().catch(() => {});
}
function makeListenButton(word) {
  return `<button class="btn-listen" data-word="${word}">🔊 听发音</button>`;
}
function bindListenButtons(root) {
  root.querySelectorAll('.btn-listen').forEach(btn => {
    btn.addEventListener('click', (e) => { e.stopPropagation(); speakWord(btn.dataset.word); });
  });
}

/* ============================================================
   全局状态 — 固定代码
   ============================================================ */
let currentLevel = 0, totalScore = 0;
let levelScores = new Array(10).fill(0);
let levelCompleted = new Array(10).fill(false);
let autoAdvanceTimer = null, confettiAnimId = null, activeLevelCleanup = null;

/* ============================================================
   VOCAB — {{PHONICS}} 主题词汇（⚠️ 必须恰好 10 词）
   ============================================================ */
const VOCAB = [
  { en: '{{W1_EN}}',  cn: '{{W1_CN}}',  emoji: '{{W1_EMOJI}}' },
  { en: '{{W2_EN}}',  cn: '{{W2_CN}}',  emoji: '{{W2_EMOJI}}' },
  { en: '{{W3_EN}}',  cn: '{{W3_CN}}',  emoji: '{{W3_EMOJI}}' },
  { en: '{{W4_EN}}',  cn: '{{W4_CN}}',  emoji: '{{W4_EMOJI}}' },
  { en: '{{W5_EN}}',  cn: '{{W5_CN}}',  emoji: '{{W5_EMOJI}}' },
  { en: '{{W6_EN}}',  cn: '{{W6_CN}}',  emoji: '{{W6_EMOJI}}' },
  { en: '{{W7_EN}}',  cn: '{{W7_CN}}',  emoji: '{{W7_EMOJI}}' },
  { en: '{{W8_EN}}',  cn: '{{W8_CN}}',  emoji: '{{W8_EMOJI}}' },
  { en: '{{W9_EN}}',  cn: '{{W9_CN}}',  emoji: '{{W9_EMOJI}}' },
  { en: '{{W10_EN}}', cn: '{{W10_CN}}', emoji: '{{W10_EMOJI}}' },
];

function getCN(w) { const v = VOCAB.find(x => x.en === w); return v ? v.cn : w; }
function getEmoji(w) { const v = VOCAB.find(x => x.en === w); return v ? v.emoji : '📝'; }

/* ============================================================
   BG_DECO — 背景飘浮装饰（前10个必须来自 VOCAB，后4个通用）
   ============================================================ */
const VOCAB_BG_DECO = [
  { emoji:'{{D1}}',  x:'6%',  y:'8%',  size:'2.6rem', opacity:0.28, delay:'0s',   dur:'4.8s' },
  { emoji:'{{D2}}',  x:'82%', y:'6%',  size:'3rem',   opacity:0.30, delay:'0.6s', dur:'5.2s' },
  { emoji:'{{D3}}',  x:'12%', y:'72%', size:'3.2rem', opacity:0.32, delay:'1.2s', dur:'4.5s' },
  { emoji:'{{D4}}',  x:'78%', y:'68%', size:'2.5rem', opacity:0.27, delay:'0.3s', dur:'5.5s' },
  { emoji:'{{D5}}',  x:'48%', y:'4%',  size:'2.8rem', opacity:0.30, delay:'1.8s', dur:'4.2s' },
  { emoji:'{{D6}}',  x:'4%',  y:'42%', size:'2.4rem', opacity:0.26, delay:'2.1s', dur:'5.8s' },
  { emoji:'{{D7}}',  x:'90%', y:'38%', size:'2.7rem', opacity:0.29, delay:'0.9s', dur:'4.6s' },
  { emoji:'{{D8}}',  x:'22%', y:'22%', size:'2.2rem', opacity:0.24, delay:'1.5s', dur:'6s'   },
  { emoji:'{{D9}}',  x:'68%', y:'24%', size:'2.5rem', opacity:0.28, delay:'2.4s', dur:'5s'   },
  { emoji:'{{D10}}', x:'55%', y:'78%', size:'3rem',   opacity:0.31, delay:'0.4s', dur:'4.4s' },
  { emoji:'⭐', x:'35%', y:'55%', size:'2rem',   opacity:0.22, delay:'3s',   dur:'5.3s' },
  { emoji:'🎉', x:'92%', y:'82%', size:'1.8rem', opacity:0.20, delay:'1.1s', dur:'4.9s' },
  { emoji:'💪', x:'8%',  y:'88%', size:'2rem',   opacity:0.23, delay:'2.7s', dur:'6.2s' },
  { emoji:'🎯', x:'72%', y:'52%', size:'2.1rem', opacity:0.21, delay:'3.3s', dur:'5.6s' },
];

/* ============================================================
   Toast / 进度条 / 导航
   Bug #10 confetti 双清 (goHome + goToLevel) 已 baked-in
   ============================================================ */
function showToast(msg, type) {
  const toast = document.getElementById('feedback-toast');
  toast.textContent = msg; toast.className = 'feedback-toast ' + type + ' show';
  clearTimeout(toast._timeout);
  toast._timeout = setTimeout(() => { toast.classList.remove('show'); }, 1200);
}
function updateProgress() {
  const wrap = document.getElementById('progress-bar-wrap');
  const text = document.getElementById('progress-text');
  const inner = document.getElementById('progress-inner');
  const score = document.getElementById('progress-score');
  if (currentLevel === 0 || currentLevel === 11) { wrap.classList.remove('active'); }
  else {
    wrap.classList.add('active');
    const done = levelScores.filter((s, i) => s > 0 || levelCompleted[i]).length;
    text.textContent = currentLevel + '/10';
    inner.style.width = (done * 10) + '%';
    score.textContent = totalScore + ' 分';
  }
}
function goToLevel(n) {
  if (activeLevelCleanup) { activeLevelCleanup(); activeLevelCleanup = null; }
  if (autoAdvanceTimer) { clearTimeout(autoAdvanceTimer); autoAdvanceTimer = null; }
  if (confettiAnimId) { cancelAnimationFrame(confettiAnimId); confettiAnimId = null; }
  const cc = document.getElementById('confetti-canvas');
  if (cc) { const cfg = cc.getContext('2d'); cfg.clearRect(0, 0, cc.width, cc.height); }
  document.body.classList.remove('celebrating');
  currentLevel = n; updateProgress(); renderLevel(n);
  document.getElementById('app').scrollIntoView({ behavior: 'smooth' });
}
function goNext() {
  if (currentLevel < 10) goToLevel(currentLevel + 1);
  else if (currentLevel === 10) showCelebration();
}
function goPrev() { if (currentLevel > 1) goToLevel(currentLevel - 1); }
function goHome() {
  if (activeLevelCleanup) { activeLevelCleanup(); activeLevelCleanup = null; }
  if (autoAdvanceTimer) { clearTimeout(autoAdvanceTimer); autoAdvanceTimer = null; }
  if (confettiAnimId) { cancelAnimationFrame(confettiAnimId); confettiAnimId = null; }
  const cc = document.getElementById('confetti-canvas');
  if (cc) { const cfg = cc.getContext('2d'); cfg.clearRect(0, 0, cc.width, cc.height); }
  document.body.classList.remove('celebrating');
  currentLevel = 0; updateProgress(); renderHome();
  document.getElementById('app').scrollIntoView({ behavior: 'smooth' });
}
function handleCorrect(levelIdx) {
  sfxCorrect();
  if (levelCompleted[levelIdx]) { showToast('Perfect! ✨', 'correct'); return; }
  levelCompleted[levelIdx] = true; levelScores[levelIdx] = 10;
  totalScore = levelScores.reduce((a, b) => a + b, 0);
  updateProgress(); showToast('Awesome! 🚀', 'correct');
  const nextBtn = document.getElementById('btn-next-' + (levelIdx + 1));
  if (nextBtn) nextBtn.disabled = false;
  autoAdvanceTimer = setTimeout(() => {
    autoAdvanceTimer = null;
    if (levelIdx + 1 < 10) goToLevel(levelIdx + 2);
    else showCelebration();
  }, 800);
}
function handleWrong() { sfxWrong(); showToast('再试一次！🤔', 'wrong'); }
function makeLevelContainer(n, title, hint) {
  return `
    <div class="page active" id="page-level-${n}">
      <div class="level-title">第 ${n} 关：${title}</div>
      <div class="level-hint">${hint}</div>
      <div class="card level-quiz-card" id="level-content-${n}"></div>
      <div class="nav-row">
        <button class="nav-btn prev" id="btn-prev-${n}" ${n === 1 ? 'disabled' : ''}>⬅ 上一关</button>
        <button class="nav-btn home-btn" id="btn-home-${n}">🏠 首页</button>
        <button class="nav-btn next" id="btn-next-${n}">下一关 ➡</button>
      </div>
    </div>`;
}
function bindNavButtons(n, app) {
  const prevBtn = document.getElementById('btn-prev-' + n);
  const homeBtn = document.getElementById('btn-home-' + n);
  const nextBtn = document.getElementById('btn-next-' + n);
  if (prevBtn) prevBtn.addEventListener('click', goPrev);
  if (homeBtn) homeBtn.addEventListener('click', goHome);
  if (nextBtn) {
    nextBtn.addEventListener('click', goNext);
    if (!levelCompleted[n - 1]) nextBtn.disabled = true;
  }
}
"""

with open('_edu-game-template-v2.html', 'w', encoding='utf-8') as f:
    f.write(css_html)
    f.write(js)

print(f"Base written: {len(css_html) + len(js)} chars")
print("Now need to append renderHome + 10 levels + celebration + init")
