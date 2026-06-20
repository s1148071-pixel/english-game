# 接手指引

> 2026-06-05 会话结束。下一步新对话先读这个。

## 快速接手

| 读这个 | 了解什么 |
|--------|---------|
| `_edu-game-template-v2.html` | 新模版 — 14 个 bug 已 baked-in，填占位符即可生成游戏 |
| `_edu-game-template-README.md` | 模版使用说明 — 6 轮替换 + 28 项自查清单 |
| `_template-to-product-changes.md` | 完整 bug 记录 — 14 个 bug + 根因 + 教训 |

## 当前状态

```
11 款游戏: 全部语法通过 ✅、全部核心功能正常 ✅
剩余非严重问题:
  - or/ur VOCAB 仅 7 词（应 10 词）→ 需人工选词补充
  - br_dr kw词 'drinks' 在 VOCAB 外 → 故事自然用词
  - oo kw词 'schoolbag/football/zoo' 在 VOCAB 外 → 复合词
```

## 生成新游戏流程

```
cp _edu-game-template-v2.html 新课.html
→ 6 轮占位符替换（详见 README）
→ python embed_bg_images.py
→ python test_syntax.py
→ python test_runtime.py
→ 对照 _edu-game-checklist.md 打勾
```

## 工具脚本

| 脚本 | 命令 |
|------|------|
| 语法检查 | `python test_syntax.py` |
| 综合检测 | `python test_runtime.py` |
| 嵌入背景 | `python embed_bg_images.py` |
| 批量修复 | `python fix_all_games.py` |
