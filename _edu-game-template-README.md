# 完美 HTML 模板使用说明

> 基于 11 款游戏、14 个 Bug 的实战经验提炼。此模板已 baked-in 所有已知修复。

---

## 快速开始

### 1. 复制模板
```
cp _edu-game-template-v2.html 新课游戏.html
```

### 2. 全局替换占位符（6 轮）

#### 第一轮：基础信息
| 占位符 | 说明 | 示例 |
|--------|------|------|
| `{{TITLE}}` | 游戏标题 | `A Letter for Cat` |
| `{{TITLE_EN}}` | 英文副标题 | `A Letter for Cat` |
| `{{TITLE_ZH}}` | 中文副标题 | `给小猫的信` |
| `{{PHONICS}}` | 音素规律 | `Short E 字母组合` |
| `{{SUBTITLE_TEXT}}` | 关卡描述 | `给小猫的信 · 10 关挑战` |
| `{{BG_PHOTO}}` | base64 图片 | 见"背景图片"章节 |

#### 第二轮：VOCAB（10 词 × 3 字段）
```javascript
const VOCAB = [
  { en: "{{W1_EN}}", cn: "{{W1_CN}}", emoji: "{{W1_EMOJI}}" },
  // ... 恰好 10 词，不可多不可少
];
```

#### 第三轮：BG_DECO
前 10 个 emoji 必须来自 VOCAB，后 4 个通用装饰保留。

#### 第四轮：故事
- `{{STORY_TITLE_EN}}` / `{{STORY_TITLE_ZH}}` — 故事标题
- `{{STORY_PARAS_EN}}` / `{{STORY_PARAS_ZH}}` — 段落
- 关键词用 `<span class="kw" data-word="xxx">` 标记

#### 第五轮：关卡答案（~50 个占位符）
详见模板中各关卡注释的 `{{Lx_*}}` 标记。

#### 第六轮：刮刮卡 L10（6 处）
| 占位符 | 说明 |
|--------|------|
| `{{L10_TITLE}}` | 标题 |
| `{{L10_QUESTION}}` | 场景问题（语义配 ANSWER） |
| `{{L10_EMOJI}}` | 大 emoji |
| `{{L10_BOTTOM_TEXT}}` | 底栏 slogan |
| `{{L10_BG_COLOR1}}` / `{{L10_BG_COLOR2}}` | 渐变背景色 |

### 3. 嵌入背景图片
```bash
python embed_bg_images.py
```

### 4. 跑自查
```bash
python test_syntax.py     # 语法检查
python test_runtime.py    # 12 项综合检测
```

---

## 已 Baked-in 的 14 个 Bug

| Bug | 修复内容 | 模板位置 |
|-----|---------|---------|
| #1 VOCAB 不足 | 强制 10 词注释 | VOCAB 区域 |
| #2 答案重复 | 去重检查 + 独立占位符 | L1-L10 |
| #3 刮刮卡残留 | 全独立占位符 | L10 |
| #4 BG_DECO 不对齐 | 前 10 个来自 VOCAB | BG_DECO 注释 |
| #5 流星无保底 | `meteorSpawnCount >= 6` | renderLevel5/9 |
| #6 捕梦网 idx 匹配 | `feather.dataset.letter === letters[wovenCount]` | renderLevel7 |
| #7 星座按位置 | 字母值扫描 + `connected.includes()` | renderLevel8 |
| #8 DISTRACTORS 不足 | 注释强调字母数量检查 | renderLevel3 |
| #9 暗夜搜寻泄题 | `找到代表「中文」的图标` | renderLevel1 |
| #10 彩带残留 | `clearRect` in goHome + goToLevel | Navigation |
| #11 星座缺中文 | `getCN(TARGET) getEmoji(TARGET)` | renderLevel8 |
| #12 答案重复复发 | 去重提醒 | L1-L10 |
| #13 捕梦网裁切 | 轨道半径 28（非 36） | renderLevel7 |
| #14 流星过快 | 速度 `0.8 + rand*1.2` | renderLevel5/9 |

### 额外 Baked-in 改进
| 改进 | 内容 | 位置 |
|------|------|------|
| L4 发音按钮 | `makeListenButton(TARGET)` | renderLevel3 |
| 导航一致 | 一对一 dispatch，LVL 变量统一 | renderLevel |
| updateCenterDisplay | 无 idx 排序 | renderLevel7 |
| 流星词表 | `VOCAB.map(v => v.en)` | renderLevel5/9 |
| let 声明合并 | 单行避免重复声明 | 各关卡 |
| confetti 双清 | goHome + goToLevel 均有 | Navigation |

---

## 自查清单（28 项）

### 词汇与数据（6）
- [ ] VOCAB 恰好 10 词
- [ ] 故事 kw 词全覆盖
- [ ] BG_DECO 前 10 个 emoji 来自 VOCAB
- [ ] 跨游戏无意外共用词
- [ ] 每词至少一关做主答案
- [ ] getCN/getEmoji 不抛空

### 关卡答案（6）
- [ ] 10 关主答案互不重复
- [ ] L4 CORRECT 字母在 DISTRACTORS 中出现次数充足
- [ ] L7 SCRAMBLED = TARGET 字母集合
- [ ] L8 含重复字母时字母值匹配
- [ ] L9 含重复字母时 letter===letters[wovenCount]
- [ ] L1 ANSWER+4 distractors 在 VOCAB 中

### 机制保证（4）
- [ ] L5 spawnMeteor 有保底计数器
- [ ] goHome+goToLevel 有 clearRect
- [ ] 所有 Canvas/定时器有 activeLevelCleanup
- [ ] 拖拽只用单例

### 题干防泄题（4）
- [ ] L2 题干只显示中文
- [ ] L3 题干不播放答案
- [ ] L8 题干含中文提示
- [ ] 考英文的关中不出现英文答案

### 刮刮卡（5）
- [ ] 标题匹配主题
- [ ] 问题语义匹配 ANSWER
- [ ] 大 emoji 匹配
- [ ] 底栏文字匹配
- [ ] 背景色匹配

### 兼容性（3）
- [ ] touch + mouse 均可用
- [ ] 总分<50 鼓励页
- [ ] 移动端不溢出

---

## 与旧模板 v1 的关键区别

| 项目 | v1 | v2 |
|------|:--:|:--:|
| 流星保底 | ❌ | ✅ |
| 流星速度 | ❌ 1.2+rand*2.5 | ✅ 0.8+rand*1.2 |
| 捕梦网匹配 | ❌ idx | ✅ letter |
| 捕梦网轨道 | ❌ 36% | ✅ 28% |
| 星座匹配 | ❌ nextIdx | ✅ 字母扫描 |
| 暗夜搜寻题干 | ❌ 暴露 emoji | ✅ 不泄题 |
| confetti 清理 | ❌ 仅 cancel | ✅ + clearRect |
| 星座中文提示 | ❌ | ✅ |
| L4 发音按钮 | ❌ | ✅ |
| 关卡调度 | ❌ 可能交叉 | ✅ 一对一 |
| 导航 ID | ❌ 可能不匹配 | ✅ LVL 统一 |
| 流星词表 | ❌ 硬编码 | ✅ VOCAB.map |
