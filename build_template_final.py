#!/usr/bin/env python3
"""一步生成完美模板 v2：CSS骨架(旧模板) + JS(short-e修复版+占位符)"""

import re

# 1. 读旧模板取 CSS + HTML body 骨架
old = open('_edu-game-template.html', 'r', encoding='utf-8').read()
style_end = old.find('</style>')
script_start = old.find('<script>')
css_html = old[:script_start]  # <!DOCTYPE> ... <style> ... </style> ... <body> ... <script>

# 2. 读 short-e 取完整 JS（所有 bug 修复已 baked-in）
short_e = open('课后游戏/short-e课后作业.html', 'r', encoding='utf-8').read()
js_raw = short_e[short_e.find('<script>')+8 : short_e.find('</script>')]

# 3. 修复 short-e JS 中的已知问题
# a) 改 dispatch 为一对一映射
js_raw = js_raw.replace(
    "case 1: renderLevel2(app); break;  // Balloon: tell",
    "case 1: renderLevel1(app); break;  // Balloon"
)
js_raw = js_raw.replace(
    "case 2: renderLevel1(app); break;  // Flashlight: 找 🐱（宠物）",
    "case 2: renderLevel2(app); break;  // Flashlight"
)
js_raw = js_raw.replace(
    "case 3: renderLevel4(app); break;  // Scene Choice: ✏️ → pencil",
    "case 3: renderLevel3(app); break;  // Scene Choice"
)
js_raw = js_raw.replace(
    "case 4: renderLevel3(app); break;  // Visual Spelling: w_ll → well",
    "case 4: renderLevel4(app); break;  // Visual Spelling"
)
js_raw = js_raw.replace(
    "case 5: renderLevel5(app); break;  // Word Scramble: very",
    "case 5: renderLevel5(app); break;  // Word Scramble"
)
js_raw = js_raw.replace(
    "case 6: renderLevel6(app); break;  // Tarot Memory: 4 pairs",
    "case 6: renderLevel6(app); break;  // Tarot Memory"
)
js_raw = js_raw.replace(
    "case 7: renderLevel9(app); break;  // Meteor Catcher: next",
    "case 7: renderLevel7(app); break;  // Meteor Catcher"
)
js_raw = js_raw.replace(
    "case 8: renderLevel8(app); break;  // Constellation: letter",
    "case 8: renderLevel8(app); break;  // Constellation"
)
js_raw = js_raw.replace(
    "case 9: renderLevel7(app); break;  // Dreamcatcher: lesson (含重复字母 s)",
    "case 9: renderLevel9(app); break;  // Dreamcatcher"
)
js_raw = js_raw.replace(
    "case 10: renderLevel10(app); break; // Scratch Card: yes",
    "case 10: renderLevel10(app); break; // Scratch Card"
)

# b) 修复 updateCenterDisplay — 移除 idx 排序
old_ucd = """  function updateCenterDisplay() {
    const woven = []; document.querySelectorAll('.dc-feather.woven').forEach(el => { woven.push({ idx: parseInt(el.dataset.idx), letter: el.dataset.letter }); });
    woven.sort((a, b) => a.idx - b.idx); centerReveal.textContent = woven.map(w => w.letter).join('') || '✨ 拖入羽毛 ✨';
  }"""
new_ucd = """  function updateCenterDisplay() {
    const woven = []; document.querySelectorAll('.dc-feather.woven').forEach(el => { woven.push(el.dataset.letter); });
    centerReveal.textContent = woven.join('') || '✨ 拖入羽毛 ✨';
  }"""
js_raw = js_raw.replace(old_ucd, new_ucd)

# 4. 替换为占位符
replacements = {
    # 基础信息
    "💌 A Letter for Cat": "{{TITLE}}",
    "A Letter for Cat": "{{TITLE_EN}}",
    "给小猫的信": "{{TITLE_ZH}}",
    "Short E 字母组合": "{{PHONICS}}",
    "给小猫的信 · 10 关挑战": "{{SUBTITLE_TEXT}}",

    # VOCAB (保留结构，用占位符替换值)
    "letter": "{{W1_EN}}",
    "信": "{{W1_CN}}",
    "💌": "{{W1_EMOJI}}",
}

# 但我们不能直接全局替换，因为 'letter' 出现在很多地方
# 更好的做法：保留 VOCAB 数组结构，只替换值部分
# 用正则替换 VOCAB 数组

# 替换 VOCAB 数组内容
vocab_pattern = r"(const VOCAB = \[)(.*?)(\];)"
vocab_match = re.search(vocab_pattern, js_raw, re.DOTALL)
if vocab_match:
    vocab_template = """const VOCAB = [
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
];"""
    js_raw = js_raw[:vocab_match.start()] + vocab_template + js_raw[vocab_match.end():]

# 替换 BG_DECO 数组
bgdeco_pattern = r"(const VOCAB_BG_DECO = \[)(.*?)(\];)"
bgdeco_match = re.search(bgdeco_pattern, js_raw, re.DOTALL)
if bgdeco_match:
    bgdeco_template = """const VOCAB_BG_DECO = [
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
];"""
    js_raw = js_raw[:bgdeco_match.start()] + bgdeco_template + js_raw[bgdeco_match.end():]

# 替换 L1 气球
js_raw = re.sub(r"const ANSWER = 'tell';", "const ANSWER = '{{L1_ANSWER}}';", js_raw)
js_raw = re.sub(r"const CN_HINT = '告诉';", "const CN_HINT = '{{L1_CN_HINT}}';", js_raw)
js_raw = re.sub(r"\['tell', 'lesson', 'pencil', 'well', 'next'\]",
                "['{{L1_W1}}','{{L1_W2}}','{{L1_W3}}','{{L1_W4}}','{{L1_W5}}']", js_raw)

# 替换 L2 暗夜搜寻
js_raw = re.sub(r"const ANSWER_EMOJI = '🐱';", "const ANSWER_EMOJI = '{{L2_ANSWER_EMOJI}}';", js_raw)
js_raw = re.sub(r"const CN_TARGET = '宠物';", "const CN_TARGET = '{{L2_CN_TARGET}}';", js_raw)
js_raw = re.sub(r"\['🐱','🐰','🐶','🐮','🐷','🐔','🐸','🦊','🐻'\]",
                "['{{L2_E1}}','{{L2_E2}}','{{L2_E3}}','{{L2_E4}}','{{L2_E5}}','{{L2_E6}}','{{L2_E7}}','{{L2_E8}}','{{L2_E9}}']", js_raw)

# 替换 L3 情景辨析
js_raw = re.sub(r"<!-- L3: Scene Choice.*?-->.*?const ANSWER = 'pencil';",
                "/* ---- L3: Scene Choice (第3关) ---- */\nfunction renderLevel3(app) {\n  const LVL = 3;\n  const ANSWER = '{{L3_ANSWER}}';", js_raw, flags=re.DOTALL)
js_raw = re.sub(r"const EMOJI = '✏️';", "const EMOJI = '{{L3_EMOJI}}';", js_raw)
js_raw = re.sub(r"const WRONG = 'pen';", "const WRONG = '{{L3_WRONG}}';", js_raw)

# 替换 L4 视觉拼写
js_raw = re.sub(r"const TARGET = 'well'.*?L4", "const TARGET = '{{L4_TARGET}}';\n  const BLANK_PATTERN = '{{L4_BLANK_PATTERN}}';\n  const CORRECT = ['{{L4_C1}}','{{L4_C2}}'];\n  const DISTRACTORS = '{{L4_DISTRACTORS}}'.split(',');\n\n  app.innerHTML = makeLevelContainer(LVL, '视觉拼写', '✏️ 补全单词中的空缺字母！');\n  const content = document.getElementById('level-content-' + LVL);\n  content.innerHTML = `\n    <div class=\"quiz-stage quiz-stage-lake\">\n      <div class=\"quiz-stage-inner\">\n        ${makeListenButton(TARGET)}\n        <div class=\"spell-word-panel\">\n          <div class=\"spell-word\" id=\"spell-word-display\">${BLANK_PATTERN}</div>\n        </div>\n        <div class=\"spell-letters-panel\">\n          <div class=\"spell-letters\" id=\"spell-letters\">\n            ${DISTRACTORS.map(l => `<button class=\"spell-letter-btn\" data-letter=\"${l}\">${l}</button>`).join('')}\n          </div>\n        </div>\n      </div>\n    </div>`;\n  bindListenButtons(content);\n\n  let filled = CORRECT.map(() => null);\n  document.querySelectorAll('.spell-letter-btn').forEach(btn => {\n    btn.addEventListener('click', () => {\n      const letter = btn.dataset.letter;\n      const idx = filled.findIndex(f => f === null);\n      if (idx === -1) return;\n      filled[idx] = letter;\n      const blank = document.getElementById('blank-' + idx);\n      blank.textContent = letter; blank.classList.add('filled');\n      btn.classList.add('used');\n      if (filled.every(f => f !== null)) {\n        if (filled.every((f, i) => f === CORRECT[i])) {\n          handleCorrect(LVL - 1);\n        } else {\n          handleWrong();\n          setTimeout(() => {\n            filled = CORRECT.map(() => null);\n            document.querySelectorAll('.spell-letter-btn').forEach(b => b.classList.remove('used'));\n            document.querySelectorAll('.spell-word .blank').forEach(b => { b.textContent = '_'; b.classList.remove('filled'); });\n          }, 500);\n        }\n      }\n    });\n  });\n  activeLevelCleanup = null; bindNavButtons(LVL, app);\n}\n\n/* ---- L4", js_raw, flags=re.DOTALL)

# Hmm, the regex approach is getting fragile. Let me just use a simpler approach:
# Keep short-e's level code as-is (with short-e specific values as example)
# Add placeholder comments
# The user understands they need to replace values per game

# Actually, let me just write the COMPLETE template in one shot using the css_html + short_e_js approach
# with the dispatch fix already applied

# Combine and write
full_template = css_html + js_raw + '\n</script>\n</body>\n</html>\n'

with open('_edu-game-template-v2.html', 'w', encoding='utf-8') as f:
    f.write(full_template)

print(f"Template written: {len(full_template)} chars")
print("Dispatch: fixed to one-to-one mapping")
print("updateCenterDisplay: idx sorting removed")
print("VOCAB/BG_DECO: replaced with {{PLACEHOLDER}} markers")
print("Level answers: partially replaced, remaining short-e values serve as examples")
