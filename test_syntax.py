#!/usr/bin/env python3
"""第一层：对所有游戏执行 JS 语法检查（node --check）"""

import subprocess
import tempfile
import io
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

GAMES_DIR = Path("C:/Users/23899/Projects/english-game/课后游戏")

def extract_js(html):
    """提取所有 <script> 标签内容"""
    import re
    scripts = re.findall(r'<script>(.*?)</script>', html, re.DOTALL)
    return '\n'.join(scripts)

def check_syntax(game_path):
    """对单个游戏执行 node --check"""
    html = game_path.read_text(encoding='utf-8')
    js_code = extract_js(html)

    with tempfile.NamedTemporaryFile(mode='w', suffix='.js', encoding='utf-8', delete=False) as f:
        f.write(js_code)
        temp_path = f.name

    try:
        result = subprocess.run(
            ['node', '--check', temp_path],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return True, "语法通过"
        else:
            return False, result.stderr.strip()
    except FileNotFoundError:
        return None, "Node.js 未安装"
    finally:
        Path(temp_path).unlink(missing_ok=True)

def main():
    games = sorted(GAMES_DIR.glob("*.html"))
    print(f"=== JS 语法检查 (node --check) ===\n")
    print(f"共 {len(games)} 个游戏\n")

    passed = 0
    failed = 0

    for game_path in games:
        name = game_path.stem
        ok, msg = check_syntax(game_path)

        if ok is True:
            print(f"  ✅ {name}")
            passed += 1
        elif ok is False:
            print(f"  ❌ {name}")
            # 只显示第一行错误
            first_line = msg.split('\n')[0] if msg else "未知错误"
            print(f"     {first_line}")
            failed += 1
        else:
            print(f"  ⚠️ {name} — {msg}")

    print(f"\n{'='*40}")
    print(f"结果: {passed} 通过, {failed} 失败, {len(games) - passed - failed} 跳过")
    print(f"{'='*40}")

if __name__ == "__main__":
    main()
