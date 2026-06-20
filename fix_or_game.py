import re, os

# Resolve file paths with Chinese chars
base = r'C:\Users\23899\Projects\english-game'
html_path = os.path.join(base, 'or课后作业.html')
b64_path = os.path.join(base, 'bg-base64-temp.txt')

# Read the HTML file
with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Replace background placeholder with actual base64
with open(b64_path, 'r') as f:
    b64 = f.read().strip()

html = html.replace(
    "url('data:image/png;base64,placeholder')",
    f"url('data:image/png;base64,{b64}')"
)
print('Base64 background replaced.')

# 2. Rewrite Level 7 - Fix drag logic
old_level7_start = '// ==================== 第 7 关：捕梦网 ===================='
old_level7_end = '// ==================== 第 8 关：星座连线 ===================='

new_level7 = '''// ==================== 第 7 关：捕梦网 ====================
function renderLevel7(app) {
  app.innerHTML = makeLevelContainer(7, '捕梦网编织', '🪶 把羽毛拖到捕梦网中心，拼出单词！');
  const content = document.getElementById('level-content-7');
  const targetWord = 'tomorrow';
  const letters = targetWord.split('');
  const featherColors = ['#FF6B6B','#FFD93D','#6BCB77','#4D96FF','#9B59B6','#FF85A2','#4ECDC4','#FF8C42'];

  content.innerHTML = `
    <div style="text-align:center;margin-bottom:8px;">
      ${makeListenButton('tomorrow')}
      <span style="font-size:1.1em;font-weight:700;color:var(--dark);">拼出单词：<span style="color:var(--coral);">tomorrow</span>（明天）</span>
    </div>
    <div class="dreamcatcher-area" id="dreamcatcher-area">
      <canvas class="dreamcatcher-canvas" id="dc-canvas" width="460" height="460"></canvas>
      <div class="dc-feathers-layer" id="dc-feathers"></div>
      <div class="dc-center-reveal" id="dc-center"></div>
    </div>
  `;
  bindListenButtons(content);

  const area = document.getElementById('dreamcatcher-area');
  const feathersEl = document.getElementById('dc-feathers');
  const centerReveal = document.getElementById('dc-center');
  const canvas = document.getElementById('dc-canvas');
  const ctx = canvas.getContext('2d');
  const W = 460, H = 460;

  function drawDreamcatcher() {
    ctx.clearRect(0, 0, W, H);
    const cx = W/2, cy = H/2, outerR = 120;
    ctx.beginPath(); ctx.arc(cx, cy, outerR, 0, Math.PI*2);
    ctx.strokeStyle = '#c9a227'; ctx.lineWidth = 4; ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, outerR-8, 0, Math.PI*2);
    ctx.strokeStyle = 'rgba(201,162,39,0.4)'; ctx.lineWidth = 1; ctx.stroke();
    for (let i = 0; i < 8; i++) {
      const angle = (i / 8) * Math.PI * 2 - Math.PI/2;
      ctx.beginPath(); ctx.moveTo(cx, cy);
      ctx.lineTo(cx + Math.cos(angle)*outerR, cy + Math.sin(angle)*outerR);
      ctx.strokeStyle = 'rgba(201,162,39,0.3)'; ctx.lineWidth = 1; ctx.stroke();
    }
    for (let r = 20; r < outerR; r += 20) {
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI*2);
      ctx.strokeStyle = 'rgba(201,162,39,0.2)'; ctx.lineWidth = 0.5; ctx.stroke();
    }
    ctx.beginPath(); ctx.arc(cx, cy, 30, 0, Math.PI*2);
    ctx.fillStyle = 'rgba(201,162,39,0.15)'; ctx.fill();
    ctx.strokeStyle = '#c9a227'; ctx.lineWidth = 2; ctx.stroke();
    for (let i = 0; i < 3; i++) {
      const angle = (i/3)*Math.PI*2 - Math.PI/2 + 0.3;
      ctx.beginPath();
      const fx = cx + Math.cos(angle)*(outerR+10);
      const fy = cy + Math.sin(angle)*(outerR+10);
      ctx.moveTo(fx, fy);
      ctx.lineTo(fx + 8, fy + 35);
      ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 1.5; ctx.stroke();
    }
    ctx.fillStyle = 'rgba(255,255,255,0.6)';
    ctx.font = '14px "Segoe UI","PingFang SC",sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('✨ 拖入羽毛 ✨', cx, cy + 60);
  }
  drawDreamcatcher();

  const rect = area.getBoundingClientRect();
  const areaW = rect.width, areaH = rect.height;

  feathersEl.innerHTML = letters.map((letter, i) => {
    const angle = (i / letters.length) * Math.PI * 2 - Math.PI/2;
    const radius = 0.38;
    const lx = 0.5 + Math.cos(angle) * radius;
    const ly = 0.5 + Math.sin(angle) * radius;
    return `
      <div class="dc-feather" id="feather-${i}" data-letter="${letter}" data-idx="${i}"
        style="left:${lx*100}%;top:${ly*100}%;transform:translate(-50%,-50%) rotate(${angle*180/Math.PI+90}deg);">
        <div class="dc-feather-body" style="background:linear-gradient(180deg,${featherColors[i]},${featherColors[i]}dd);">${letter}</div>
        <div class="dc-feather-tail"></div>
      </div>
    `;
  }).join('');

  let wovenCount = 0;
  const wovenOrder = [];
  let activeDragFeather = null;
  let dragStartX = 0, dragStartY = 0;
  let dragOrigLeft = 0, dragOrigTop = 0;

  function getAreaPos(e) {
    const ar = area.getBoundingClientRect();
    const cx2 = e.clientX || (e.touches && e.touches[0].clientX);
    const cy2 = e.clientY || (e.touches && e.touches[0].clientY);
    return { x: cx2 - ar.left, y: cy2 - ar.top };
  }

  function startDrag(feather, e) {
    if (feather.classList.contains('woven')) return;
    activeDragFeather = feather;
    const p = getAreaPos(e);
    dragStartX = p.x; dragStartY = p.y;
    dragOrigLeft = feather.offsetLeft;
    dragOrigTop = feather.offsetTop;
    feather.classList.add('dragging');
    feather.style.transform = 'translate(-50%,-50%)';
    feather.style.zIndex = '20';
    e.preventDefault();
  }

  function moveDrag(e) {
    if (!activeDragFeather) return;
    const p = getAreaPos(e);
    const dx = p.x - dragStartX;
    const dy = p.y - dragStartY;
    activeDragFeather.style.left = (dragOrigLeft + dx) + 'px';
    activeDragFeather.style.top = (dragOrigTop + dy) + 'px';
    activeDragFeather.style.transform = 'translate(-50%,-50%)';
    e.preventDefault();
  }

  function endDrag() {
    if (!activeDragFeather) return;
    const feather = activeDragFeather;
    activeDragFeather = null;
    feather.classList.remove('dragging');
    feather.style.zIndex = '5';

    const fr = feather.getBoundingClientRect();
    const ar = area.getBoundingClientRect();
    const fcX = fr.left + fr.width/2 - ar.left;
    const fcY = fr.top + fr.height/2 - ar.top;
    const centerX = ar.width/2, centerY = ar.height/2;
    const dist = Math.hypot(fcX - centerX, fcY - centerY);

    if (dist < 70) {
      if (parseInt(feather.dataset.idx) === wovenCount) {
        feather.classList.add('woven');
        feather.style.left = '50%';
        feather.style.top = '50%';
        feather.style.transform = 'translate(-50%,-50%)';
        wovenOrder.push(feather.dataset.letter);
        wovenCount++;
        sfxCorrect();
        if (wovenCount === letters.length) {
          centerReveal.textContent = getEmoji('tomorrow');
          centerReveal.classList.add('show');
          handleCorrect(6);
        }
      } else {
        feather.classList.add('wrong-drop');
        setTimeout(() => {
          feather.classList.remove('wrong-drop');
          const angle = (parseInt(feather.dataset.idx) / letters.length) * Math.PI * 2 - Math.PI/2;
          const radius = 0.38;
          const lx = 0.5 + Math.cos(angle) * radius;
          const ly = 0.5 + Math.sin(angle) * radius;
          feather.style.left = (lx * 100) + '%';
          feather.style.top = (ly * 100) + '%';
          feather.style.transform = 'translate(-50%,-50%) rotate(' + (angle*180/Math.PI+90) + 'deg)';
        }, 450);
        handleWrong();
      }
    } else {
      const angle = (parseInt(feather.dataset.idx) / letters.length) * Math.PI * 2 - Math.PI/2;
      const radius = 0.38;
      const lx = 0.5 + Math.cos(angle) * radius;
      const ly = 0.5 + Math.sin(angle) * radius;
      feather.style.left = (lx * 100) + '%';
      feather.style.top = (ly * 100) + '%';
      feather.style.transform = 'translate(-50%,-50%) rotate(' + (angle*180/Math.PI+90) + 'deg)';
    }
  }

  area.addEventListener('mousedown', (e) => {
    const feather = e.target.closest('.dc-feather');
    if (feather) startDrag(feather, e);
  });
  document.addEventListener('mousemove', (e) => { if (activeDragFeather) moveDrag(e); });
  document.addEventListener('mouseup', () => { if (activeDragFeather) endDrag(); });

  area.addEventListener('touchstart', (e) => {
    const feather = e.target.closest('.dc-feather');
    if (feather) startDrag(feather, e.touches[0]);
  }, {passive: false});
  document.addEventListener('touchmove', (e) => { if (activeDragFeather) moveDrag(e); }, {passive: false});
  document.addEventListener('touchend', () => { if (activeDragFeather) endDrag(); });

  activeLevelCleanup = () => {
    activeDragFeather = null;
  };

  bindNavButtons(7, app);
}
'''

# Find and replace Level 7
start_idx = html.find(old_level7_start)
end_idx = html.find(old_level7_end)
if start_idx != -1 and end_idx != -1:
    html = html[:start_idx] + new_level7 + '\n\n' + html[end_idx:]
    print('Level 7 replaced.')
else:
    print(f'Level 7 markers not found! start={start_idx}, end={end_idx}')

# 3. Fix Level 9 - static night sky
old_level9_draw = """  function drawMeteor() {
    ctx3.clearRect(0, 0, W3, H3);
    // Stars
    for (let i = 0; i < 50; i++) {
      ctx3.fillStyle = `rgba(255,255,255,${0.4+Math.random()*0.6})`;
      ctx3.beginPath();
      ctx3.arc(Math.random()*W3, Math.random()*H3, 1+Math.random()*1.5, 0, Math.PI*2);
      ctx3.fill();
    }
    // Meteors"""

new_level9_draw = """  // Pre-render static star field
  const starLayer = document.createElement('canvas');
  starLayer.width = W3; starLayer.height = H3;
  const starCtx = starLayer.getContext('2d');
  for (let i = 0; i < 80; i++) {
    starCtx.fillStyle = `rgba(255,255,255,${0.3 + Math.random()*0.5})`;
    starCtx.beginPath();
    starCtx.arc(Math.random()*W3, Math.random()*H3, 1+Math.random()*2, 0, Math.PI*2);
    starCtx.fill();
  }
  // Draw a moon
  starCtx.fillStyle = 'rgba(255,255,200,0.6)';
  starCtx.beginPath();
  starCtx.arc(W3 - 80, 70, 35, 0, Math.PI*2);
  starCtx.fill();
  starCtx.fillStyle = '#0a0a2e';
  starCtx.beginPath();
  starCtx.arc(W3 - 68, 62, 30, 0, Math.PI*2);
  starCtx.fill();

  function drawMeteor() {
    ctx3.clearRect(0, 0, W3, H3);
    // Draw static star field
    ctx3.drawImage(starLayer, 0, 0);
    // Meteors"""

html = html.replace(old_level9_draw, new_level9_draw)
print('Level 9 static background fixed.')

# Write back
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)

print('All edits applied successfully.')
