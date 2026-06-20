#!/usr/bin/env python3
"""第二层+第三层：静态运行时错误检测 + DOM 结构验证"""

import re
import io
import sys
from pathlib import Path
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

GAMES_DIR = Path("C:/Users/23899/Projects/english-game/课后游戏")

def read_game(path):
    return path.read_text(encoding='utf-8')

def strip_comments(html):
    """移除 JS 注释，避免误匹配"""
    html = html.replace('\r\n', '\n')
    # 移除 // 行注释
    js = re.sub(r'//[^\n]*', '', html)
    # 移除 /* */ 块注释
    js = re.sub(r'/\*.*?\*/', '', js, flags=re.DOTALL)
    return js

# ============================================================
# 检测函数
# ============================================================

def check_let_redeclaration(html, name):
    """检测同一作用域内 let 重复声明"""
    funcs = re.findall(r'function\s+\w+\s*\([^)]*\)\s*\{([^}]*(?:\{[^}]*\}[^}]*)*)\}', html)
    issues = []
    for func_body in funcs:
        lets = re.findall(r'\blet\s+(\w+)', func_body)
        counts = Counter(lets)
        for var, count in counts.items():
            if count > 1:
                issues.append(f"{var} 声明了 {count} 次")
    return len(issues) == 0, issues

def check_vocab_access(html, name):
    """检查 VOCAB 是否在顶层代码中先于定义被引用（函数体内引用安全）"""
    clean = strip_comments(html)

    # 找 VOCAB 定义位置
    vocab_match = re.search(r'const\s+VOCAB\s*=', clean)
    if not vocab_match:
        return False, "VOCAB 未定义!"

    vocab_lineno = clean[:vocab_match.start()].count('\n') + 1

    # 找 VOCAB 引用出现在函数体外的位置
    # 简化：检查所有顶层代码（不在 function(){} 内的）
    # 提取所有函数体范围
    func_ranges = []
    for m in re.finditer(r'function\s+\w+\s*\([^)]*\)\s*\{', clean):
        start = m.start()
        # 简单括号匹配找函数体结束
        depth = 1
        pos = m.end()
        while pos < len(clean) and depth > 0:
            if clean[pos] == '{':
                depth += 1
            elif clean[pos] == '}':
                depth -= 1
            pos += 1
        func_ranges.append((start, pos))

    # 找所有 VOCAB 引用
    for m in re.finditer(r'\bVOCAB\b', clean):
        pos = m.start()
        # 跳过定义本身
        if pos >= vocab_match.start() and pos <= vocab_match.end():
            continue
        # 检查是否在函数体内
        in_func = any(start <= pos < end for start, end in func_ranges)
        if not in_func and pos < vocab_match.start():
            lineno = clean[:pos].count('\n') + 1
            return False, f"顶层代码第{lineno}行引用了 VOCAB（const TDZ 违规）"

    return True, f"定义在第{vocab_lineno}行"

def check_init_called(html, name):
    """检查 init 调用模式"""
    has_init_def = re.search(r'function\s+init\s*\(', html) is not None
    has_init_call = 'init();' in html or 'init()' in html or "init();" in html
    has_dom = 'DOMContentLoaded' in html

    if not has_init_def:
        return None, "无 init() 函数"
    if not has_init_call:
        return False, "init() 定义了但从未被调用"
    return True, f"调用方式: {'DOMContentLoaded' if has_dom else '直接调用'}"

def check_key_functions(html, name):
    """检查关键函数是否都定义了"""
    required = [
        'renderHome', 'getCN', 'getEmoji',
        'makeListenButton', 'handleCorrect', 'handleWrong',
        'goHome', 'showToast', 'speakWord',
        'makeLevelContainer', 'bindNavButtons',
        'showCelebration', 'updateProgress',
    ]
    missing = []
    for func in required:
        if not re.search(rf'function\s+{func}\s*\(', html):
            missing.append(func)
    if missing:
        return False, f"缺少函数: {missing}"
    return True, ""

def check_dom_structure(html, name):
    """检查 HTML DOM 结构完整性"""
    issues = []
    checks = [
        ('page-bg-photo', '背景图层'),
        ('bg-deco-layer', '装饰图层'),
        ('app', '应用容器'),
        ('page-container', '页面容器'),
        ('confetti-canvas', '彩带画布'),
    ]
    for elem_id, desc in checks:
        if elem_id not in html:
            issues.append(f"缺少 {desc} (#{elem_id})")

    if '<!DOCTYPE html>' not in html:
        issues.append("缺少 DOCTYPE")
    if '</html>' not in html:
        issues.append("缺少 </html>")
    if '</script>' not in html:
        issues.append("缺少 </script>")

    return len(issues) == 0, issues

def check_level_count(html, name):
    """检查是否有恰好 10 个关卡的渲染函数"""
    # 找 renderLevel 的 dispatch 逻辑
    body = html
    levels_rendered = set()

    # 从 renderLevel(n) 的 switch/if-else 中提取
    dispatch = re.search(r'function renderLevel[^{]*\{([^}]+)\}', body)
    if dispatch:
        # 找 n === 数字 → renderLevel数字
        cases = re.findall(r'(?:case|n\s*===)\s*(\d+)', dispatch.group(1))
        levels_rendered.update(int(x) for x in cases if 1 <= int(x) <= 10)

    # 找实际函数定义
    func_defs = set()
    for m in re.finditer(r'function renderLevel(\d+)', body):
        func_defs.add(int(m.group(1)))

    missing_dispatch = [i for i in range(1, 11) if i not in levels_rendered]
    missing_funcs = [i for i in range(1, 11) if i not in func_defs]

    if missing_funcs:
        return False, f"缺少关卡函数: L{missing_funcs}"
    return True, f"dispatch={sorted(levels_rendered)}, funcs={sorted(func_defs)}"

def check_vocab_count(html, name):
    """检查 VOCAB 词数（只统计 VOCAB 数组内的词条）"""
    # 提取 VOCAB 数组块
    vocab_block = re.search(r'const\s+VOCAB\s*=\s*\[(.*?)\];', html, re.DOTALL)
    if not vocab_block:
        return None, "未找到 VOCAB 数组"
    words = re.findall(r"""en\s*:\s*['"]([^'"]*)['"]""", vocab_block.group(1))
    count = len(words)
    # 去重统计
    unique = set(words)
    if count > 10 and len(unique) == 10:
        return True, f"10词 (数组内有{count}条记录，含重复项)"
    elif count == 10:
        return True, f"词语: {words}"
    elif count == 0:
        return None, "VOCAB 数组内未匹配到词条"
    else:
        return False, f"VOCAB 有 {count} 条记录 (去重{len(unique)}词): {words}"

def check_answer_dedup(html, name):
    """检查关卡答案是否有重复"""
    clean = strip_comments(html)
    # 找 ANSWER = 赋值（注意不同命名模式）
    answers = re.findall(r'(?:ANSWER|L\d+_CORRECT)\s*=\s*["\'](\w+)["\']', clean)
    if len(answers) < 3:
        answers = re.findall(r'(?:ANSWER|TARGET)\s*=\s*["\'](\w+)["\']', clean)
        # 去重后可能包含 TARGET（中文），过滤掉非英文
        answers = [a for a in answers if a.isascii() and len(a) > 1]

    seen = {}
    dups = []
    for w in answers:
        if w in seen:
            dups.append(w)
        else:
            seen[w] = True
    if dups:
        return False, f"答案重复: {dups}"
    return True, f"共{len(answers)}个答案词" if answers else None

def check_kw_coverage(html, name):
    """检查故事中所有 <span class="kw"> 词是否在 VOCAB 中"""
    kw_words = set(re.findall(r'data-word="(\w+)"', html))
    vocab_block = re.search(r'const\s+VOCAB\s*=\s*\[(.*?)\];', html, re.DOTALL)
    if not vocab_block:
        return None, "未找到 VOCAB 数组"
    vocab_words = set(re.findall(r"""en\s*:\s*['"](\w+)['"]""", vocab_block.group(1)))

    missing = kw_words - vocab_words - {'xxx'}  # xxx 是模板占位符
    if missing:
        return False, f"故事 kw 词不在 VOCAB 中: {missing}"
    return True, f"kw词={len(kw_words)}"

def check_meteor_guarantee(html, name):
    """检查流星关卡有保底计数器"""
    if re.search(r'meteorSpawnCount\s*>=\s*6', html):
        return True, ""
    elif 'spawnMeteor' in html and 'meteorSpawnCount' not in html:
        return False, "有流星关但缺少保底计数器"
    elif 'spawnMeteor' not in html:
        return None, "无流星关卡"
    return False, "流星保底计数器异常"

def check_constellation_match(html, name):
    """检查星座连线使用字母值匹配"""
    if 'starPositions[nextIdx]' in html:
        return False, "仍使用 nextIdx 索引匹配"
    if 'starPositions' not in html:
        return None, "无星座关卡"
    return True, ""

def check_dreamcatcher_orbit(html, name):
    """检查捕梦网轨道半径"""
    has_big = bool(re.search(r'Math\.cos\(angle\)\s*\*\s*3[6-9]', html))
    has_small = bool(re.search(r'Math\.cos\(angle\)\s*\*\s*2[0-8]', html))
    if has_big:
        return False, "轨道半径仍然过大 (>=36)"
    if 'dreamcatcher' not in html.lower() and 'dc-canvas' not in html:
        return None, "无捕梦网关卡"
    return True, ""

# ============================================================
# All checks
# ============================================================

CHECKS = [
    # 致命问题
    ("let重复声明", check_let_redeclaration, True),
    ("VOCAB顶层引用", check_vocab_access, True),
    ("init()调用", check_init_called, True),
    ("关键函数完整", check_key_functions, True),
    ("DOM结构完整", check_dom_structure, True),
    # 数据质量
    ("VOCAB词数", check_vocab_count, False),
    ("答案去重", check_answer_dedup, False),
    ("kw词覆盖", check_kw_coverage, False),
    # Bug 回归检测
    ("流星保底", check_meteor_guarantee, False),
    ("星座匹配", check_constellation_match, False),
    ("捕梦网轨道", check_dreamcatcher_orbit, False),
    ("关卡完整", check_level_count, False),
]

def main():
    games = sorted(GAMES_DIR.glob("*.html"))
    print(f"=== 11 款游戏综合测试 ===\n")

    summary = []
    critical_fails = []

    for game_path in games:
        name = game_path.stem
        html = read_game(game_path)

        errors = []
        warnings = []
        infos = []

        for check_name, check_fn, is_critical in CHECKS:
            status, detail = check_fn(html, name)
            if status is False:
                if is_critical:
                    errors.append((check_name, detail))
                else:
                    warnings.append((check_name, detail))
            elif status is None:
                infos.append((check_name, detail))

        if errors:
            print(f"❌ {name}")
            for cn, d in errors:
                print(f"   ❌ [{cn}] {d}")
            for cn, d in warnings:
                print(f"   ⚠️ [{cn}] {d}")
            critical_fails.append(name)
        elif warnings:
            print(f"⚠️ {name}")
            for cn, d in warnings:
                print(f"   ⚠️ [{cn}] {d}")
            summary.append((name, 'warn'))
        else:
            print(f"✅ {name}")
            summary.append((name, 'ok'))

    # 汇总
    print(f"\n{'='*50}")
    print("📊 测试汇总")
    print(f"{'='*50}")
    ok_count = sum(1 for _, s in summary if s == 'ok')
    warn_count = sum(1 for _, s in summary if s == 'warn')
    print(f"  ✅ 通过: {ok_count}")
    print(f"  ⚠️ 警告: {warn_count}")
    print(f"  ❌ 严重: {len(critical_fails)}")

    if critical_fails:
        print(f"\n  🚨 严重问题游戏: {critical_fails}")
    elif not warnings:
        print(f"\n  🎉 全部 11 款游戏的核心测试通过！")

    print(f"{'='*50}")

if __name__ == "__main__":
    main()
