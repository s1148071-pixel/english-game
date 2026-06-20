# edu-game 生成自查清单

> 每次从 `_edu-game-template.html` 生成新游戏后，逐项打勾确认。

---

## 📊 词汇与数据（6 项）

- [ ] **VOCAB 恰好 10 词** — 不多不少，用 `VOCAB.length` 验证
- [ ] **故事 kw 词全覆盖** — 所有 `<span class="kw" data-word="...">` 的词都在 VOCAB 中
- [ ] **BG_DECO 前 10 个 emoji 来自 VOCAB** — 后 4 个（⭐🎉💪🎯）通用可保留
- [ ] **跨游戏无意外共用词** — 搜索同一词是否出现在其他游戏的 VOCAB
- [ ] **每词至少一关做主答案** — L6 塔罗牌不算"主答案"
- [ ] **`getCN()` / `getEmoji()` 不抛空** — 每个 VOCAB 词都能查到中文和 emoji

## 🎯 关卡答案（6 项）

- [ ] **10 关主答案互不重复** — L6 塔罗牌允许与其他关重叠
- [ ] **L4 视觉拼写**：CORRECT 中每个字母在 DISTRACTORS 中出现 ≥ 所需次数
- [ ] **L7 字母拼图**：SCRAMBLED 字母集合 = TARGET 字母集合（数量也要一致）
- [ ] **L8 星座连线**：含重复字母时用字母值匹配（不是位置索引）
- [ ] **L9 捕梦网**：含重复字母时用 `feather.dataset.letter === letters[wovenCount]`
- [ ] **L1 气球**：ANSWER + 4 个 distractors 都在 VOCAB 中

## ⚙️ 机制保证（4 项）

- [ ] **L5 接流星**：`spawnMeteor` 有保底计数器 `meteorSpawnCount >= 6` → 强制正确
- [ ] **goHome()**：`cancelAnimationFrame` + `clearRect` 双清 confetti canvas
- [ ] **所有 Canvas/定时器**：设置 `activeLevelCleanup` 回调
- [ ] **拖拽只用单例**：`activeDragFeather` 状态机，不每元素独立绑定

## 🚫 题干防泄题（4 项）

- [ ] **L2 暗夜搜寻**：题干只显示中文，**不显示目标 emoji**（`${CN_TARGET}` 不带 `${ANSWER_EMOJI}`）
- [ ] **L3 情景辨析**：题干不显示 `makeListenButton(ANSWER)` 播放答案
- [ ] **L8 星座连线**：题干含 `getCN(TARGET)` + `getEmoji(TARGET)` 中文提示
- [ ] **所有考英文单词的关**：题干不出现英文答案词

## 🎨 刮刮卡 L10（5 项）

- [ ] **标题** `ctx4.fillText('...', ...)` — 匹配主题
- [ ] **问题** `ctx4.fillText('...', ...)` — 语义匹配 ANSWER 词
- [ ] **大 emoji** `ctx4.fillText('...', ...)` — 匹配 ANSWER 的 emoji
- [ ] **底栏文字** `ctx4.fillText('...', ...)` — 匹配主题的英文 slogan
- [ ] **背景色** `skyGrad` — 匹配主题色调

## 📱 兼容性（3 项）

- [ ] touch + mouse 均可用
- [ ] 总分 < 50 时显示鼓励页（无 confetti 无欢呼）
- [ ] 移动端 max-width: 480px 布局不溢出

---

**总计：28 项。** 全部通过后游戏才算"可发布"质量。

参考文档：`.claude/commands/edu-game.md`（完整 skill）、`Projects/english-game/_template-to-product-changes.md`（实战 bug 记录）
