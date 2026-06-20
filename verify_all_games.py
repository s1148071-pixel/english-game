#!/usr/bin/env python3
"""批量扫描课后游戏文件夹中的所有 HTML 游戏，执行 28 项自查清单的自动化检查。"""

import os
import re
import sys
import io
from pathlib import Path
from collections import Counter

# 强制 UTF-8 输出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

GAMES_DIR = Path("C:/Users/23899/Projects/english-game/课后游戏")

def find_games():
    return sorted(GAMES_DIR.glob("*.html"))

def read_game(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def extract_vocab(html):
    patterns = [
        r'const\s+VOCAB\s*=\s*(\[[^\]]*\])',
        r'VOCAB\s*=\s*(\[[^\]]*\])',
    ]
    for p in patterns:
        m = re.search(p, html, re.DOTALL)
        if m:
            arr_text = m.group(1)
            words = re.findall(r'en\s*:\s*"([^"]*)"', arr_text)
            return words
    return []

# ============================================================
# 单项检查函数 — 每个返回 (status, detail_str)
# status: True=通过, False=失败, None=需手动
# ============================================================

def check_01_vocab_count(html):
    """VOCAB 恰好 10 词"""
    vocab = extract_vocab(html)
    count = len(vocab)
    if count == 10:
        return True, f"{count}词"
    else:
        return False, f"只有{count}词: {vocab}"

def check_02_answer_dedup(html):
    """10 关主答案互不重复（L6 塔罗牌可重叠）"""
    answer_words = []
    for m in re.finditer(r'(?:L(\d+)_ANSWER|ANSWER\s*=\s*)\s*["\']([^"\']*)["\']', html):
        level = m.group(1)
        word = m.group(2)
        answer_words.append((level, word))

    seen = {}
    duplicates = []
    for level, word in answer_words:
        if word in seen:
            duplicates.append(f"{word}: L{seen[word]} & L{level}")
        else:
            seen[word] = level
    if duplicates:
        return False, "; ".join(duplicates)
    return True, ""

def check_03_meteor_guarantee(html):
    """L5 接流星有保底计数器"""
    has_counter = 'meteorSpawnCount' in html
    has_force = 'meteorSpawnCount >= 6' in html or 'meteorSpawnCount>=6' in html
    if has_counter and has_force:
        return True, ""
    else:
        return False, f"counter={has_counter}, force={has_force}"

def check_04_confetti_cleanup(html):
    """goHome() 中有 confetti canvas clearRect"""
    has_clear_rect = 'clearRect' in html
    has_confetti = 'confetti-canvas' in html
    if has_clear_rect and has_confetti:
        return True, ""
    else:
        return False, f"clearRect={has_clear_rect}, confetti-canvas={has_confetti}"

def check_05_dreamcatcher_orbit(html):
    """捕梦网轨道半径 28（非 36）"""
    orbits = re.findall(r'Math\.cos\(angle\)\s*\*\s*(\d+)', html)
    bad = [o for o in orbits if int(o) >= 30]
    if not bad:
        return True, f"半径值: {orbits}"
    else:
        return False, f"轨道半径过大: {bad}"

def check_06_meteor_speed(html):
    """流星速度已降低"""
    if '0.8 + Math.random() * 1.2' in html or '0.8+Math.random()*1.2' in html:
        return True, "新速度 (0.8+rand*1.2)"
    elif '1.2 + Math.random() * 2.5' in html or '1.2+Math.random()*2.5' in html:
        return False, "旧速度 (1.2+rand*2.5)"
    else:
        return None, "未识别速度模式"

def check_07_l4_distractors(html):
    """L4 DISTRACTORS 每个字母 >= CORRECT 所需"""
    # 找 L4 CORRECT 和 DISTRACTORS
    m_correct = re.search(r'CORRECT\s*=\s*["\']([^"\']*)["\']', html)
    m_dist = re.search(r'DISTRACTORS\s*=\s*\[([^\]]*)\]', html)
    if not m_correct or not m_dist:
        return None, "未找到 CORRECT/DISTRACTORS"
    target = m_correct.group(1)
    dist_letters = [x.strip().strip('"\'') for x in m_dist.group(1).split(',')]
    tc = Counter(target)
    dc = Counter(dist_letters)
    missing = []
    for letter, count in tc.items():
        if dc.get(letter, 0) < count:
            missing.append(f"{letter}(需{count},仅{dc.get(letter,0)})")
    if not missing:
        return True, f"target={target}"
    else:
        return False, ", ".join(missing)

def check_08_l7_scrambled(html):
    """L7 SCRAMBLED 字母 = TARGET"""
    m_target = re.search(r'TARGET\s*=\s*["\']([^"\']*)["\']', html)
    m_scram = re.search(r'SCRAMBLED\s*=\s*["\']([^"\']*)["\']', html)
    if not m_target or not m_scram:
        return None, "未找到 TARGET/SCRAMBLED"
    target = m_target.group(1)
    scram = m_scram.group(1)
    if Counter(target) == Counter(scram):
        return True, f"target={target}"
    else:
        return False, f"TARGET={target}, SCRAMBLED={scram}"

def check_09_dreamcatcher_letter_match(html):
    """捕梦网按 letter 值匹配（非 idx）"""
    if 'dataset.letter' in html:
        return True, ""
    elif 'dataset.idx' in html:
        return False, "仍用 idx 索引匹配"
    else:
        return None, "未找到捕梦网逻辑"

def check_10_constellation_letter_match(html):
    """星座连线按字母值匹配"""
    if '.letter !== nextLetter' in html or 'starPositions[i].letter' in html:
        return True, ""
    elif 'starPositions[nextIdx]' in html:
        return False, "仍用 nextIdx 匹配"
    else:
        return None, "未找到星座逻辑"

def check_11_l2_no_emoji(html):
    """暗夜搜寻题干不暴露 emoji"""
    if 'CN_TARGET} ${ANSWER_EMOJI' in html or 'CN_TARGET}${ANSWER_EMOJI' in html:
        return False, "题干显示 emoji"
    return True, ""

def check_12_l8_cn_hint(html):
    """星座连线有中文 target 提示"""
    if 'getCN(TARGET)' in html or 'getCN' in html:
        return True, ""
    return False, "缺少中文提示"

def check_13_bg_deco(html):
    """BG_DECO 前 10 个 emoji 来自 VOCAB"""
    bg_m = re.search(r'BG_DECO\s*=\s*\[([^\]]*)\]', html, re.DOTALL)
    if not bg_m:
        return None, "未找到 BG_DECO"
    deco_text = bg_m.group(1)
    emojis = re.findall(r'"([^"]*)"', deco_text)
    if len(emojis) < 10:
        return False, f"仅{len(emojis)}个"
    # 提取 VOCAB 的 emoji
    vocab_emojis = re.findall(r'emoji\s*:\s*"([^"]*)"', html)
    first_10 = emojis[:10]
    not_from_vocab = [e for e in first_10 if e not in vocab_emojis and e not in ['⭐','🎉','💪','🎯']]
    if len(not_from_vocab) > 2:
        return False, f"非VOCAB emoji: {not_from_vocab[:4]}"
    return True, ""

def check_14_active_cleanup(html):
    """有 activeLevelCleanup 回调"""
    if 'activeLevelCleanup' in html:
        return True, ""
    return False, "缺少 activeLevelCleanup"

def check_15_l4_listen_button(html):
    """L4 视觉拼写有发音按钮"""
    if 'makeListenButton' in html:
        return True, ""
    return False, "缺少发音按钮"

def check_16_l10_scene_text(html):
    """刮刮卡有自定义文字（>=3处 fillText）"""
    filltexts = re.findall(r"fillText\('([^']*)'", html)
    if len(filltexts) >= 3:
        return True, f"{len(filltexts)}处"
    return False, f"仅{len(filltexts)}处 fillText"

# 检查列表
ALL_CHECKS = [
    ("VOCAB=10词", check_01_vocab_count),
    ("答案去重", check_02_answer_dedup),
    ("流星保底(L5)", check_03_meteor_guarantee),
    ("confetti清理", check_04_confetti_cleanup),
    ("捕梦网轨道半径", check_05_dreamcatcher_orbit),
    ("流星速度", check_06_meteor_speed),
    ("L4 DISTRACTORS充足", check_07_l4_distractors),
    ("L7 SCRAMBLED正确", check_08_l7_scrambled),
    ("捕梦网字母匹配", check_09_dreamcatcher_letter_match),
    ("星座字母匹配", check_10_constellation_letter_match),
    ("L2不暴露emoji", check_11_l2_no_emoji),
    ("L8中文提示", check_12_l8_cn_hint),
    ("BG_DECO对齐", check_13_bg_deco),
    ("activeLevelCleanup", check_14_active_cleanup),
    ("L4发音按钮", check_15_l4_listen_button),
    ("L10刮刮卡文字", check_16_l10_scene_text),
]

def run_all_checks():
    games = find_games()
    print(f"=== 课后游戏批量自查 ===\n")
    print(f"共发现 {len(games)} 个游戏文件\n")

    results = {}

    for game_path in games:
        name = game_path.stem
        print(f"\n{'='*60}")
        print(f"[ ] {name}")
        print(f"{'='*60}")
        html = read_game(game_path)

        game_results = []
        for check_name, check_fn in ALL_CHECKS:
            status, detail = check_fn(html)
            if status is True:
                icon = "PASS"
            elif status is False:
                icon = "FAIL"
            else:
                icon = "???"

            detail_str = f" -- {detail}" if detail else ""
            print(f"  [{icon}] {check_name}{detail_str}")
            game_results.append((check_name, status, detail))

        results[name] = game_results

    # 汇总
    print(f"\n\n{'='*60}")
    print("汇总")
    print(f"{'='*60}")
    for name, game_results in results.items():
        fails = [(n, d) for n, s, d in game_results if s is False]
        unknowns = [(n, d) for n, s, d in game_results if s is None]
        passes = sum(1 for _, s, _ in game_results if s is True)
        print(f"\n{name}: {passes}/16 通过")
        if fails:
            for n, d in fails:
                print(f"  FAIL [{n}]: {d}")
        if unknowns:
            for n, d in unknowns:
                print(f"  ??? [{n}]: {d}")
        if not fails and not unknowns:
            print(f"  全部通过!")

if __name__ == "__main__":
    run_all_checks()
