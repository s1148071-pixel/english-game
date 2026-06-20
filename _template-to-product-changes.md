# 从模板到成品：全部游戏的修改历程

> 以 `_edu-game-template.html` 为基础模板，生成 11 款自然拼读教学游戏后的完整修改记录。
> 本文档记录了所有 bug 修复、架构改进和最佳实践沉淀。

---

## 一、11 款游戏概况

| 文件 | 音素规律 | VOCAB 词数 | 最终大小 | 批次 |
|------|---------|-----------|---------|:--:|
| `oo课后作业.html` | oo 长短音 | 10 | 4.9 MB | 1 |
| `bl_cl_fl_gl_pl_sl课后作业.html` | L-blend 辅音连缀 | 10 | 5.2 MB | 1 |
| `sk_sm_sn_st课后作业.html` | S-blend 辅音连缀 | 10 | 5.0 MB | 1 |
| `br_dr_fr_gr_tr_str_spr课后作业.html` | R-blend 辅音连缀 | 10 | 5.5 MB | 1 |
| `al_all_au课后作业.html` | al/all/au 组合 | 10 | 5.8 MB | 1 |
| `or课后作业.html` | or 音 | ⚠️ 7 | 5.2 MB | 2 |
| `ur课后作业.html` | ur 音 | ⚠️ 7 | 4.0 MB | 2 |
| `short-e课后作业.html` | Short E | 10 | 4.5 MB | 3 |
| `ph课后作业.html` | PH (/f/) | 10 | 4.0 MB | 3 |
| `ay_oy课后作业.html` | AY & OY | 10 | 7.7 MB | 3 |
| `silent-e-i-e课后作业.html` | Silent E (i-e) | 10 | 6.3 MB | 3 |

---

## 二、模板到成品的必然修改步骤

### 2.1 占位符替换（模板 → 初版）

模板中 ~80 个 `{{PLACEHOLDER}}` 需要替换为实际内容：

1. **基础信息**：`{{TITLE}}` `{{TITLE_EMOJI}}` `{{TITLE_EN}}` `{{TITLE_ZH}}` `{{PHONICS}}` `{{BG_PHOTO}}`
2. **VOCAB 数据**：`{{W1_EN}}` ~ `{{W10_EN}}` 及其对应中文/emoji
3. **BG_DECO**：`{{D1}}` ~ `{{D10}}` 背景漂浮 emoji
4. **故事**：`{{STORY_EN_PARAS}}` `{{STORY_ZH_PARAS}}` 中英对照故事
5. **关卡答案**：`{{L1_ANSWER}}` ~ `{{L10_CORRECT}}` 等 ~30 个占位符
6. **刮刮卡场景**：`{{L10_TITLE}}` `{{L10_QUESTION}}` `{{L10_EMOJI}}` `{{L10_BOTTOM_TEXT}}`

### 2.2 初版到可用的必然检查清单

生成初版后，必须逐项检查以下内容，这些都曾在五款游戏中出现过 bug：

---

## 三、Bug 修复记录（按发现顺序）

### Bug 1：VOCAB 词汇量不足 ❗Critical

**症状**：游戏有 10 个关卡，但 VOCAB 只有 7-9 个词，导致同一单词在多关重复出现。

**影响**：4/5 款游戏（oo 除外）。

**根因**：模板假设 10 词，但生成时只填了 7-9 词。

**修复**：补足到 10 词。新增词应符合目标音素规律，最好从**已写好的故事中提取**——故事中已经出现但未收入 VOCAB 的词是最佳候选。

```
修复前：sk_sm_sn_st: 7词 (含school，但sch不是目标音素)
修复后：sk_sm_sn_st: 10词 (补sky, star, skip)
```

**教训**：
- **生成时必须确保 VOCAB 恰好 10 词**
- 如果故事中用了某个词的 `<span class="kw">` 标记，这个词必须出现在 VOCAB 中（否则 `getCN()` 返回英文原文）
- 故事不需要包含所有 10 个词——可以在词表中补充"课外词"

---

### Bug 2：关卡答案词重复 ❗Critical

**症状**：同一单词在多个关卡中作为主答案（如 L4 和 L9 都用 `spring`）。

**影响**：5/5 款游戏均有不同程度重复。

**根因**：关卡答案手动填写，未做全局去重检查。

**各游戏修复**：

| 游戏 | 重复词 | 重复关卡 | 修复 |
|------|--------|---------|------|
| oo | `school` | L7 & L9 | L9 → `cool` |
| bl_cl | `plant` | L3 & L9 | L9 → `blue` |
| sk_sm | `school`×3, `snow`×3 | 多关 | L4→star, L7→sky, L8→skip, L9→small |
| br_dr | `spring` | L4 & L9 | L9 → `brown` |
| al_all | `autumn` | L7 & L9 | L9 → `hall`; 另修 L3→talk, L8→walk |

**教训**：
- **生成后必须执行「关卡答案去重检查」**：列出每关的 ANSWER/TARGET，确保 10 个词各出现至少 1 次作为主答案
- 塔罗牌（L6）的 4 对词可以与主答案重叠（塔罗牌是二次强化）
- `handleCorrect(levelIdx)` 基于 `levelIdx` 标记成绩，答案去重不影响评分

---

### Bug 3：刮刮卡文字是复制粘贴残留 🟡Medium

**症状**：`sk_sm_sn_st` 的刮刮卡显示 "Glug 想要吃什么？"，但 Glug 是 `bl_cl` 游戏的角色。

**影响**：sk_sm（Glug 串场）、al_all（场景与故事脱节）、br_dr（问题不匹配答案词）。

**根因**：从 bl_cl 模板复制刮刮卡代码时只改了答案词，忘了改下面 Canvas 绘制的场景文字。

**各游戏修复**：

| 游戏 | 修复前场景 | 修复后场景 |
|------|-----------|-----------|
| sk_sm | "🍪 零食时间 — Glug 想要吃什么？" | "🏫 上学路上 — Glug 要去哪里？" |
| al_all | "🌙 秋夜漫步 — 刮开看看是什么单词？" | "🏀 篮球比赛 — 小猫赢了会做什么？" |
| br_dr | "🚂 春日火车 — Glug 乘坐什么交通工具？" | "🌿 春日草地 — Glug 跑过了什么地方？" |

**教训**：
- **刮刮卡的 `drawUnderlay()` 函数有 5 处硬编码文字**（标题、问题、大 emoji、底栏、颜色），生成时必须全部匹配主题
- 如果答案词变了，刮刮卡场景问题的**语义**也要匹配（比如答案从 train 变成 grass，问题就不能还是"坐什么交通工具"）

---

### Bug 4：BG_DECO emoji 与 VOCAB 不对齐 🟢Minor

**症状**：`br_dr` 的 BG_DECO 中有 🍇（葡萄）和 🌿（香草），但 VOCAB 里没有这两个词。

**影响**：br_dr×2、bl_cl×1（🍰蛋糕）、sk_sm×1（🍪零食）、al_all×2（🥫酱汁）。

**修复**：将 BG_DECO 的前 10 个 emoji 替换为 VOCAB 中各词的 emoji + 主题装饰。

**教训**：
- BG_DECO 的 emoji 应**优先从 VOCAB 的 emoji 中选取**
- 末 4 个（⭐🎉💪🎯）是通用装饰可保留
- 如果 VOCAB 只有 10 词，BG_DECO 前 10 个正好各取一个

---

### Bug 5：接流星纯随机，正确答案可能永远不出现 ❗Critical

**症状**：每颗流星从 VOCAB 中完全随机抽取，没有任何保证正确答案会出现。

**影响**：5/5 款游戏。

**根因**：
```javascript
// 修复前
function spawnMeteor() {
    const allWords = VOCAB.map(v => v.en);
    const word = allWords[Math.floor(Math.random() * allWords.length)];
    // 10 个词，每颗流星只有 10% 概率是正确答案
    // 0.9^10 ≈ 35% — 10 颗流星一颗都不对的概率高达 35%！
}
```

**修复**：加入保证计数器：
```javascript
let meteorSpawnCount = 0;
function spawnMeteor() {
    const allWords = VOCAB.map(v => v.en);
    let word;
    if (meteorSpawnCount >= 6) {
        word = TARGET.en;         // 第 7 颗强制为正确答案
        meteorSpawnCount = 0;
    } else {
        word = allWords[Math.floor(Math.random() * allWords.length)];
        if (word !== TARGET.en) meteorSpawnCount++;
    }
}
```

**教训**：
- 任何涉及"等到正确答案出现"的游戏机制，**必须有保底机制**
- 最长等待 = 6 × 1.8s(生成间隔) ≈ 11 秒，符合儿童注意力时长

---

### Bug 6：捕梦网按位置索引判定，重复字母不可互换 ❗Critical

**症状**：拼写 `small` 时有两个 `l`，但只有"正确的那个" `l` 羽毛能被接受，另一个 `l` 拖到中心会被拒绝。

**影响**：含重复字母的捕梦网词 — oo(`cool`)、sk_sm(`small`)、al_all(`hall`)、bl_cl(`classroom`)。

**根因**：
```javascript
// 修复前 — 按 data-idx（羽毛序号）严格匹配
if (dist < 70 && wovenCount === parseInt(feather.dataset.idx)) {
    // small: s=0, m=1, a=2, l=3, l=4
    // 位置 3 只接受 idx=3 的 l，位置 4 只接受 idx=4 的 l
}
```

**修复**：改为按字母值匹配：
```javascript
if (dist < 70 && feather.dataset.letter === letters[wovenCount]) {
    // 两个 l 都可以充任任何 l 位置
}
```

**教训**：
- 捕梦网、拼图等"从一堆相同字母中选一个填入槽位"的机制，**必须按值匹配，不能按索引匹配**

---

### Bug 7：星座连线同病 — 重复字母星星必须按特定位置点击 ❗Critical

**症状**：`foot` 有两个 `o` 星星，必须点击"正确位置"的那个，位置错就重置。

**影响**：oo(`foot`)。

**根因**：同 Bug 6，`handleStarTap` 使用 `starPositions[nextIdx]` 按位置匹配。

**修复**：扫描所有未连线星星，接受任意一个字母匹配的星星：
```javascript
// 修复前
const target = starPositions[nextIdx];  // 必须点第 nextIdx 颗星
if (Math.hypot(ex - target.x, ey - target.y) < 45) { ... }

// 修复后 — 搜索所有未连线且字母匹配的星星
for (let i = 0; i < starPositions.length; i++) {
    if (connected.includes(starPositions[i])) continue;
    if (starPositions[i].letter !== nextLetter) continue;
    if (Math.hypot(ex - starPositions[i].x, ey - starPositions[i].y) < 45) {
        hitStar = starPositions[i]; break;
    }
}
```

**教训**：与 Bug 6 完全对称——任何按顺序从多个候选中选一个填槽的机制，都要按值匹配。

---

### Bug 8：视觉拼写重复字母选项不足 ❗Critical

**症状**：`room` 需要填两个 `o`，但 DISTRACTORS 中只有一个 `o` 按钮。第一个 `o` 点击后变灰不可再点。

**影响**：oo(`room`)。

**根因**：
```javascript
// 修复前
const DISTRACTORS = 'o,m,r,f,t,b,p,s'.split(',');  // 只有 1 个 o
// room 的 CORRECT = 'oo'，需要 2 个 o！
```

**修复**：DISTRACTORS 中重复字母要出现对应次数：
```javascript
const DISTRACTORS = 'o,o,m,r,f,t,b,s'.split(',');  // 2 个 o
```

**教训**：
- 生成时检查 `CORRECT` 中每个字母的出现次数，确保 `DISTRACTORS` 中有 ≥ 该次数的同字母按钮
- 生成时同时验证 `SCRAMBLED`（字母拼图）中每个字母数量 = 目标词中该字母数量

---

### Bug 9：暗夜搜寻题干暴露答案 emoji 🟡Medium

**症状**：题干显示「目标：雪 ❄️」— 学生看到 ❄️，直接在网格里找 ❄️ 就行，完全不需要知道英文 `snow`。

**影响**：5/5 款游戏。

**修复**：
```javascript
// 修复前
目标：<span>${CN_TARGET} ${ANSWER_EMOJI}</span>   // "雪 ❄️" — 暴露答案！

// 修复后
目标：找到代表 <span>「${CN_TARGET}」</span> 的图标  // "找到代表「雪」的图标" — 需要自己联想
```

**教训**：
- 符合 skill 中的"题干语言分离原则"：考英文单词时题干只用中文，不展示 emoji 图标
- 学生需要完成"中文→英文单词→对应图标"的认知链，而不是"图标→图标"的视觉匹配

---

### Bug 10：彩带残留 🟡Medium

**症状**：完成游戏后点击「再来一次」或「回到首页」，庆祝页的 confetti 彩带仍然留在屏幕上。

**影响**：5/5 款游戏。

**根因**：`goHome()` 只取消了 `requestAnimationFrame`，没有清空 canvas 上的图像像素。

**修复**：
```javascript
function goHome() {
    // ... 原有清理 ...
    // 新增：清除彩带 canvas 残留像素
    const cc = document.getElementById('confetti-canvas');
    if (cc) { const cfg = cc.getContext('2d'); cfg.clearRect(0, 0, cc.width, cc.height); }
    // ...
}
```

**教训**：
- `cancelAnimationFrame` 只停止未来帧，不清理已绘制内容
- 任何 canvas 的 `requestAnimationFrame` 循环，停止后都必须 `clearRect`

---

### Bug 11：星座连线缺少中文提示 🟡Medium

**症状**：题干只有"按顺序点击星星连出单词"，学生不知道要拼什么词。对比字母拼图关卡有 `getCN(TARGET)` 中文提示。

**影响**：5/5 款游戏。

**修复**：
```javascript
// 修复前
按顺序点击星星连出单词

// 修复后
拼出：<span>${getCN(TARGET)} ${getEmoji(TARGET)}</span>
// 例如：拼出：脚 🦶
```

---

## 四、架构层面改进

### 4.1 背景图片嵌入

模板中 `{{BG_PHOTO}}` 默认为 `PLACEHOLDER`。五款游戏各自嵌入了桌面「自然拼读文章图片」文件夹中对应的 PNG（3.7-4.4 MB 每张），通过 Python 脚本 base64 编码后替换。

**脚本路径**：临时 Python 脚本，核心逻辑：
```python
import base64
with open('image.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()
html = html.replace('PLACEHOLDER', b64)
```

### 4.2 游戏间词汇独立性

五款游戏的 VOCAB 之间不应该有共用词（即使同一单词可能属于不同音素规律）。例如：
- `school` 从 sk_sm_sn_st 移除（sch ≠ sk/sm/sn/st），保留在 oo（oo 音）
- `small` 在 sk_sm_sn_st（sm 连缀）和 al_all_au（all 组合）之间共享——保留在双方，因为故事需要

---

## 五、生成检查清单（Checklist）

完成模板填充后，逐项检查：

### 词汇检查
- [ ] VOCAB 恰好 10 词
- [ ] 故事中所有 `<span class="kw">` 标记的词都在 VOCAB 中
- [ ] 跨游戏无意外共用词（除非有意为之）
- [ ] 每个 VOCAB 词至少作为 1 关的主答案出现

### 关卡答案检查
- [ ] 10 关主答案互不重复
- [ ] L6（塔罗牌）4 对词的 emoji 在 VOCAB 中
- [ ] L4（视觉拼写）CORRECT 中每个字母在 DISTRACTORS 中出现足够次数
- [ ] L7（字母拼图）SCRAMBLED 字母数量 = TARGET 字母数量
- [ ] 含重复字母的词（如 cool/small/classroom）在 L7/L8/L9 中正确处理

### 文案检查
- [ ] 刮刮卡 drawUnderlay() 中 5 处硬编码文字匹配当前主题
- [ ] 刮刮卡 ANSWER/WRONG 与场景问题语义一致
- [ ] 暗夜搜寻题干只显示中文，不显示 emoji
- [ ] 星座连线有中文 target 提示
- [ ] 捕梦网显示 `getCN(TARGET)` 中文提示

### 机制检查
- [ ] 接流星 spawnMeteor 有正确答案保底计数器
- [ ] goHome() 中有 confetti canvas clearRect
- [ ] 所有 Canvas 动画有 activeLevelCleanup

---

## 六、第六批游戏记录（2026-06-05）

### 四款新游戏

| 文件 | 音素规律 | VOCAB 词数 | 来源文章 |
|------|---------|-----------|---------|
| `short-e课后作业.html` | Short E | 10 | A Letter for Cat 给小猫的信 |
| `ph课后作业.html` | PH (/f/) | 10 | Elephant's Photo 大象的照片 |
| `ay_oy课后作业.html` | AY & OY | 10 | The Lost Toy 丢失的玩具 |
| `silent-e-i-e课后作业.html` | Silent E (i-e) | 10 | Max the Mouse Max小老鼠 |

### Bug 12：跨关答案词重复 ❗Critical（复发）

**症状**：生成四款游戏后发现 7 处答案词重复——与 Bug 2 完全同根，属复发 bug。

**修复**：

| 游戏 | 重复 | 修复 |
|------|------|------|
| short-e | L1=letter, L8=letter | L1 → tell, L2 同步改为 🐱→pet |
| short-e | L2=💌→letter, L1 已测 letter | 已在上述修复中连带解决 |
| ph | L1=phone, L10=phone | L1 → trophy |
| ph | L7=trophy 与新 L1 冲突 | L7 → nephew |
| ph | L2=🐘→elephant, L9=elephant | L2 → 🔤→alphabet |
| ph | "phonics" 未在任何关卡出现 | L5 sphere → phonics |
| silent-e-i-e | L2=🪁→kite, L10=kite | L2 → ❄️→ice |

**教训**：去重检查不能靠人眼——必须用脚本扫描所有 `ANSWER =` 和 `TARGET =` 赋值去重。

---

### Bug 13：捕梦网羽毛被容器边框裁切 🟡Medium（新类型）

**症状**：捕梦网羽毛初始位置使用 `36%` 轨道半径，外层羽毛超出 `.dreamcatcher-area` 的 `overflow:hidden` 边界被裁切。

**根因**：
```css
.dreamcatcher-area { overflow: hidden; border-radius: 20px; }
/* 羽毛 lx = 50 + Math.cos(angle) * 36  →  14%~86% */
/* 52px 宽的羽毛在 360px 容器中，14% = 50px，羽毛一半在容器外 */
```

**修复**：轨道半径从 `36` → `28`（位置范围 `22%–78%`，每条边留 ~8% 安全边距）：
```javascript
// 修复前
const lx = 50 + Math.cos(angle) * 36;
// 修复后
const lx = 50 + Math.cos(angle) * 28;
```
同时修改 `endDrag()` 回弹位置中的相同数值。**每款游戏共 2 处**需修改。

---

### Bug 14：接流星速度过快 🟢Minor（新类型）

**症状**：流星下落速度 `1.2 + Math.random() * 2.5`（范围 1.2–3.7 px/帧），低龄学习者来不及识别单词。

**修复**：速度降到约一半 — `0.8 + Math.random() * 1.2`（范围 0.8–2.0 px/帧）。

---

### 改进 1：视觉拼写增加发音按钮 ✨Enhancement

**需求**：视觉拼写关卡（L4）需要发音按钮提示，让学生听到完整单词发音来辅助判断空缺字母。

**实现**：在 `renderLevel3` 的 HTML 中拼写区域上方插入 `${makeListenButton(TARGET)}`。

---

### 改进 2：自动化自查脚本 ✨Tooling

本次使用 Python 脚本（`verify_games.py`）对四款游戏批量执行 28 项检查清单的自动扫描，覆盖 VOCAB 计数、关卡答案去重、L4 DISTRACTORS 充足性、L7 SCRAMBLED 字母匹配、流星保底计数器等关键项。

**已知限制**：缩进格式不同的游戏（如 silent-e-i-e 使用单行 `const` 声明）会导致正则匹配失败，需手动补查。

---

## 七、第七批全量同步（2026-06-05）

对全部 11 款课后游戏进行批量自查和同步，确保所有已知 bug 修复覆盖到每一款游戏。

### 覆盖范围

| 批次 | 游戏数 | 状态 |
|------|--------|------|
| 第一批（oo, bl_cl, sk_sm, br_dr, al_all） | 5 款 | 已有 Bug 1-11 修复，但 Bug 7/13/14 修复不完整 |
| 第二批（or, ur） | 2 款 | 较旧版本，缺少 Bug 5/7/14 修复 |
| 第三批（short-e, ph, ay_oy, silent-e-i-e） | 4 款 | 已包含全部修复，无需改动 |

### Bug 13 补修：捕梦网轨道半径 36→28

**症状**：第一批 5 款游戏（al_all, bl_cl, br_dr, oo, sk_sm）的捕梦网羽毛仍使用 `Math.cos(angle) * 36` 旧轨道半径。

**根因**：Bug 13 修复仅应用到了第三批 4 款新游戏，第一批 5 款未回溯更新。

**修复**：每款游戏 2 处（初始渲染 + endDrag 回弹）：
```javascript
// 修复前
const lx = 50 + Math.cos(angle) * 36, ly = 38 + Math.sin(angle) * 36;
feather.style.left = (50 + Math.cos(angle) * 36) + '%';
feather.style.top = (38 + Math.sin(angle) * 36) + '%';

// 修复后
const lx = 50 + Math.cos(angle) * 28, ly = 38 + Math.sin(angle) * 28;
feather.style.left = (50 + Math.cos(angle) * 28) + '%';
feather.style.top = (38 + Math.sin(angle) * 28) + '%';
```

**影响**：al_all, bl_cl, br_dr, oo, sk_sm（5 款，共 10 处修改）

### Bug 7 补修：星座连线按字母值匹配

**症状**：第一批 5 款 + 第二批 ur 的星座连线仍使用 `starPositions[nextIdx]` 按位置索引匹配，含重复字母时出错。

**影响**：al_all, bl_cl, br_dr, sk_sm, ur（5 款，oo 已提前修复）

**修复**：`handleStarTap` 函数改为扫描所有未连线星星，按字母值匹配：
```javascript
// 修复前
const target = starPositions[nextIdx];
if (Math.hypot(ex - target.x, ey - target.y) < 45) { ... }

// 修复后
for (let i = 0; i < starPositions.length; i++) {
  if (connected.includes(starPositions[i])) continue;
  if (starPositions[i].letter !== letters[connectedIdx + 1]) continue;
  if (Math.hypot(ex - starPositions[i].x, ey - starPositions[i].y) < 45) {
    hitStar = starPositions[i]; break;
  }
}
```

同时修复 `drawConstellation` 中的 `isConnected` 判断：
```javascript
// 修复前
const isConnected = i <= connectedIdx;
// 修复后
const isConnected = connected.includes(starPositions[i]);
```

### Bug 5 + Bug 14 补修：or/ur 流星保底和速度

**症状**：or 和 ur 缺少流星保底计数器（Bug 5），且使用旧速度 `1.2 + Math.random() * 2.5`（Bug 14）。

**修复**：
1. 添加 `meteorSpawnCount = 0` 变量声明和保底逻辑
2. 速度从 `1.2 + Math.random() * 2.5` → `0.8 + Math.random() * 1.2`
3. 硬编码词表改为 `VOCAB.map(v => v.en)`（与其他游戏一致）

同时修复变量遮蔽 bug：else 块内 `const word = ...` 改为 `word = ...`。

### 同步检查结果

使用 Python 脚本 `verify_all_games.py` 对 11 款游戏执行 16 项自动化检查：

| 检查项 | 修复前 FAIL | 修复后 FAIL |
|--------|------------|------------|
| 捕梦网轨道半径 36 | 5 款 | **0 款** ✅ |
| 星座字母匹配 (nextIdx) | 5 款 | **0 款** ✅ |
| 流星保底计数器 | 2 款 | **0 款** ✅ |
| 流星旧速度 (1.2+2.5) | 2 款 | **0 款** ✅ |

其余 FAIL 项经核实均为正则匹配误报（VOCAB 多行格式、BG_DECO 变量名 `VOCAB_BG_DECO`、L7 TARGET 匹配到中文显示文本等），非真实 bug。

### 脚本工具

- `verify_all_games.py` — 批量运行 16 项自动化检查
- `fix_all_games.py` — 批量应用文本替换修复

---

## 八、第八批收尾（2026-06-05）

### 背景图片嵌入

第三批 4 款新游戏（ay_oy, ph, short-e, silent-e-i-e）生成时使用 1×1 像素透明 PNG 占位图，文件仅 60-80 KB。

**修复**：用 Python 脚本 `embed_bg_images.py` 将桌面「自然拼读文章图片」文件夹中同名 PNG base64 编码后替换占位符。

| 游戏 | 图片 | 修复前 | 修复后 |
|------|------|--------|--------|
| ay_oy | ay oy.png | 71 KB | 7.7 MB |
| ph | ph.png | 72 KB | 4.0 MB |
| short-e | short-e.png | 71 KB | 4.5 MB |
| silent-e-i-e | silent e i-e.png | 61 KB | 6.3 MB |

### ur 专项修复（5 个 bug）

经用户反馈排查，ur 游戏存在 5 个遗留问题：

#### ur Bug A：L2 暗夜搜寻题干暴露答案 emoji

**症状**：题干显示 `目标：护士 👩‍⚕️`，学生直接找 emoji 即可不需认单词。

**修复**：`${getCN('nurse')} ${getEmoji('nurse')}` → `找到代表「${getCN('nurse')}」的图标`

**教训**：ur 游戏使用的是旧版代码框架，Bug 9 修复未回溯到它。

#### ur Bug B：导航按钮失效（7/10 关）

**症状**：「返回首页」「上一关」「下一关」按钮点击无反应。

**根因**：ur 使用非标准关卡调度（`renderLevel1` 对应显示 L2，`renderLevel2` 对应显示 L1 等），`makeLevelContainer(n)` 使用显示层号创建按钮 ID，但 `bindNavButtons(m)` 使用函数名序号查找按钮，导致 7 个关卡的按钮 ID 查找失败。

```
// 典型错位示例
makeLevelContainer(4, ...)  // 创建 btn-prev-4, btn-home-4, btn-next-4
bindNavButtons(3, app)      // 查找 btn-prev-3, btn-home-3, btn-next-3 → null!
```

**修复**：逐函数精确修正，使 `bindNavButtons` 参数与 `makeLevelContainer` 参数一致。

| 函数 | makeLevelContainer | bindNavButtons 修复前→后 |
|------|:--:|:--:|
| renderLevel1 (L2) | 2 | 1→**2** |
| renderLevel2 (L1) | 1 | 2→**1** |
| renderLevel3 (L4) | 4 | 3→**4** |
| renderLevel4 (L3) | 3 | 4→**3** |
| renderLevel5 (L7) | 7 | 5→**7** |
| renderLevel7 (L9) | 9 | 7→**9** |
| renderLevel9 (L5) | 5 | 9→**5** |

**教训**：非标准调度（dispatch 交叉映射）极易引入此类 bug。新游戏应使用一致的 `renderLevel(n)` → `renderLevelN` 一对一映射。

#### ur Bug C：L4 视觉拼写缺发音按钮

**症状**：没有 🔊 听发音按钮，学生不知道空缺字母对应什么单词。

**修复**：在 `content.innerHTML` 拼写面板前插入 `${makeListenButton('turn')}`。

#### ur Bug D：L8 星座连线缺中文提示

**症状**：题干只显示"按顺序点击星星连出单词"，学生不知道要拼哪个词。

**修复**：`'⭐ 按顺序点击星星...'` → `` `拼出：<span>${getCN('turtle')} ${getEmoji('turtle')}</span>` ``

**额外修复**：引号类型错误 — 原代码使用单引号包裹 `${}` 模板语法导致 JS 语法错误。

#### ur Bug E：L9 捕梦网三重问题

**症状**：
1. 羽毛被容器边框裁切
2. 含重复字母词（purple 有 p…p）时羽毛不可互换
3. 中心显示区域排序逻辑错误

**修复**：
| 子问题 | 修复前 | 修复后 |
|--------|--------|--------|
| 轨道半径 | `radius = 0.36`（36%） | `radius = 0.28`（28%） |
| 匹配逻辑 | `wovenCount === parseInt(feather.dataset.idx)` | `feather.dataset.letter === letters[wovenCount]` |
| 显示排序 | `woven.sort((a,b) => a.idx - b.idx)` | 移除排序，保持编织顺序 |

### or L8 中文提示修正

`or` 的星座连线题干显示英文答案词 `shorts` 而非中文提示。

**修复**：`${targetWord}` → `${getCN(targetWord)} ${getEmoji(targetWord)}`

### silent-e-i-e updateCenterDisplay 清理

`updateCenterDisplay` 中残留 idx 排序逻辑 `woven.sort((a,b)=>a.idx-b.idx)`，虽然不影响功能（因为 endDrag 已使用 letter 匹配），但代码不一致。

**修复**：移除 sort，改为直接按编织顺序 push letter 字符串。

### Bug 10 补修：or/ur confetti canvas 未清空

**症状**：or 和 ur 的 `goHome()` 和 `goToLevel()` 中只有 `cancelAnimationFrame`，没有 `clearRect` 清空 confetti canvas 像素，导致彩带残留。

**根因**：之前的扫描脚本用 `confetti-canvas.*clearRect` 匹配全文件，命中了 `showCelebration` 中的 `clearRect`，产生了"已修复"的误报。实际上 `goHome()` 函数体内缺少此清理。

**修复**：在 `goHome()` 和 `goToLevel()` 中添加：
```javascript
const cc = document.getElementById('confetti-canvas');
if (cc) { const cfg = cc.getContext('2d'); cfg.clearRect(0, 0, cc.width, cc.height); }
```

**影响**：or、ur（2 款，共 4 处）

**教训**：自动化检查必须精确到函数级别，全局字符串匹配会产生误报。

### 11 款游戏交叉扫描结果

以 `silent-e-i-e` 为基准，对全部 11 款游戏执行 5 类 bug 扫描：

| 游戏 | L2 暴露emoji | 导航错位 | L4 缺发音按钮 | L8 缺中文提示 | L9 idx匹配/轨道 |
|------|:--:|:--:|:--:|:--:|:--:|
| al_all_au | ✅ | ✅ | ✅ | ✅ | ✅ |
| ay_oy | ✅ | ✅ | ✅ | ✅ | ✅ |
| bl_cl | ✅ | ✅ | ✅ | ✅ | ✅ |
| br_dr | ✅ | ✅ | ✅ | ✅ | ✅ |
| oo | ✅ | ✅ | ✅ | ✅ | ✅ |
| or | ✅ | ✅ | ✅ | **已修** | ✅ |
| ph | ✅ | ✅ | ✅ | ✅ | ✅ |
| short-e | ✅ | ✅ | ✅ | ✅ | ✅ |
| silent-e-i-e | ✅ | ✅ | ✅ | ✅ | **已修** |
| sk_sm | ✅ | ✅ | ✅ | ✅ | ✅ |
| ur | **已修** | **已修** | **已修** | **已修** | **已修** |

### 工具链汇总

| 脚本 | 用途 | 使用场景 |
|------|------|---------|
| `test_syntax.py` | 提取 JS → `node --check` 语法检查 | 每次修改后 |
| `test_runtime.py` | 12 项静态分析（let声明/VOCAB引用/DOM/函数完整性/回归检测） | 生成新游戏后 |
| `fix_all_games.py` | 批量文本替换（轨道半径、星座匹配、流星保底） | 发现通用 bug 后 |
| `embed_bg_images.py` | Base64 PNG → data URI 嵌入 | 生成新游戏后 |
| `fix_ur_bugs.py` | ur 专项上下文精确修复 | 单游戏复杂修复 |

---

## 九、关键设计原则总结

1. **10 词是硬约束**：VOCAB 必须恰好 10 词，故事中出现的 kw 词都应在 VOCAB 中
2. **词汇独立**：同一音素规律的词不与其他游戏共享
3. **答案去重**：每关主答案唯一，塔罗牌可重叠
4. **题干不泄题**：考英文时不显示英文/emoji，考中文时不显示中文
5. **重复字母可互换**：Dreamcatcher、Constellation 等填槽机制必须按值匹配
6. **随机必有保底**：Meteor 等"等到正确答案"机制必须有强制出现逻辑
7. **Canvas 清理完整**：停止动画 + 清空像素
8. **场景文字独立**：刮刮卡的 Canvas 文字不是占位符，必须手动修改
9. **修复必须回溯**：每发现一个 bug，必须扫描全部游戏确认是否同样存在
10. **dispatch 一对一**：`renderLevel(n)` 调度应使用一致的映射，避免交叉导致导航 bug

1. **10 词是硬约束**：VOCAB 必须恰好 10 词，故事中出现的 kw 词都应在 VOCAB 中
2. **词汇独立**：同一音素规律的词不与其他游戏共享
3. **答案去重**：每关主答案唯一，塔罗牌可重叠
4. **题干不泄题**：考英文时不显示英文/emoji，考中文时不显示中文
5. **重复字母可互换**：Dreamcatcher、Constellation 等填槽机制必须按值匹配
6. **随机必有保底**：Meteor 等"等到正确答案"机制必须有强制出现逻辑
7. **Canvas 清理完整**：停止动画 + 清空像素
8. **场景文字独立**：刮刮卡的 Canvas 文字不是占位符，必须手动修改
9. **修复必须回溯**：每发现一个 bug，必须扫描全部游戏确认是否同样存在
