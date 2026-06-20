#!/usr/bin/env python3
"""为第三批新游戏嵌入背景图片（base64）。"""

import base64
import re
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DESKTOP_IMG = Path("C:/Users/23899/Desktop/自然拼读文章图片")
GAMES_DIR = Path("C:/Users/23899/Projects/english-game/课后游戏")

# 占位符 — 1x1 透明 PNG 的 base64
PLACEHOLDER = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="

# 游戏 → 图片映射
MAPPING = {
    "ay_oy课后作业.html": "ay oy.png",
    "ph课后作业.html": "ph.png",
    "short-e课后作业.html": "short-e.png",
    "silent-e-i-e课后作业.html": "silent e  i-e.png",
}

def main():
    for game_file, img_file in MAPPING.items():
        game_path = GAMES_DIR / game_file
        img_path = DESKTOP_IMG / img_file

        if not game_path.exists():
            print(f"[SKIP] {game_file} — 游戏文件不存在")
            continue
        if not img_path.exists():
            print(f"[SKIP] {game_file} — 图片 {img_file} 不存在")
            continue

        print(f"处理: {game_file} ← {img_file}")

        # 读取图片并 base64 编码
        with open(img_path, 'rb') as f:
            img_data = base64.b64encode(f.read()).decode('ascii')

        new_url = f"data:image/png;base64,{img_data}"

        # 读取游戏文件
        html = game_path.read_text(encoding='utf-8')

        if PLACEHOLDER not in html:
            print(f"  [WARN] 未找到占位符")
            continue

        # 替换
        html = html.replace(PLACEHOLDER, new_url)

        # 保存
        game_path.write_text(html, encoding='utf-8')
        size_kb = len(img_data) * 3 / 4 / 1024  # 大约的原始大小
        print(f"  [OK] 已嵌入 (~{size_kb:.0f} KB base64) → {game_path.stat().st_size / (1024*1024):.1f} MB")

    print("\n完成!")

if __name__ == "__main__":
    main()
