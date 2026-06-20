#!/usr/bin/env python3
"""构建 _edu-game-template-v2.html 的剩余部分（L1-L10 + celebration + init）"""

# 读取已写入的基础部分
base = open('_edu-game-template-v2.html', 'r', encoding='utf-8').read()

# 关卡 L1-L10 + 庆祝页 + 初始化的完整 JS 代码
levels_js = r"""

/* ============================================================
   关卡分发 — 一对一映射，避免导航 bug
   ============================================================ */
function renderLevel(n) {
  const app = document.getElementById('page-container');
  switch (n) {
    case 1: renderLevel1(app); break;
    case 2: renderLevel2(app); break;
    case 3: renderLevel3(app); break;
    case 4: renderLevel4(app); break;
    case 5: renderLevel5(app); break;
    case 6: renderLevel6(app); break;
    case 7: renderLevel7(app); break;
    case 8: renderLevel8(app); break;
    case 9: renderLevel9(app); break;
    case 10: renderLevel10(app); break;
  }
}

/* ============================================================
   首页
   ============================================================ */
function renderHome() {
  const container = document.getElementById('page-container');
  container.innerHTML = `
    <div class="page active" id="page-home">
      <div class="home-header">
        <h1>{{TITLE}}</h1>
        <p class="subtitle">「{{PHONICS}}」· {{SUBTITLE_TEXT}}</p>
      </div>
      <div class="card reading-card">
        <div class="card-title">📖 故事阅读 <span style="font-size:0.7em;color:#999;">（点击橙色单词听发音）</span></div>
        <div class="reading-split">
          <div class="reading-block reading-block-en">
            <div class="reading-block-label">English</div>
            {{STORY_PARAS_EN}}
          </div>
          <div class="reading-block reading-block-zh">
            <div class="reading-block-label">中文</div>
            {{STORY_PARAS_ZH}}
          </div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">📋 目标词汇 <span style="font-size:0.7em;color:#999;">（点击单词听发音）</span></div>
        <table class="word-table">
          <thead><tr><th>单词</th><th>中文</th><th>图标</th><th>发音</th></tr></thead>
          <tbody>
            ${VOCAB.map(v => `
              <tr>
                <td>${v.en}</td><td>${v.cn}</td>
                <td style="font-size:1.4em;">${v.emoji}</td>
                <td><button class="btn-listen" data-word="${v.en}" style="margin:0;padding:5px 12px;font-size:0.75em;">🔊</button></td>
              </tr>`).join('')}
          </tbody>
        </table>
      </div>
      <button class="btn-start" id="btn-start-game">🚀 开始挑战！</button>
    </div>`;
  document.querySelectorAll('.kw').forEach(kw => {
    kw.addEventListener('click', (e) => { e.stopPropagation(); speakWord(kw.dataset.word); });
  });
  bindListenButtons(container);
  document.getElementById('btn-start-game').addEventListener('click', () => {
    getAudioCtx().resume(); goToLevel(1);
  });
}
"""

# Append using the write+ mode (append)
with open('_edu-game-template-v2.html', 'a', encoding='utf-8') as f:
    f.write(levels_js)

print(f"Part appended. Current size: {len(base) + len(levels_js)} chars")
print("Still need: L1-L10 renderers + celebration + init")
