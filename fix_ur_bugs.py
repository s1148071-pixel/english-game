#!/usr/bin/env python3
"""修复 ur 课后游戏的 5 个 bug — 用上下文精确替换"""

import re
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UR_PATH = Path("C:/Users/23899/Projects/english-game/课后游戏/ur课后作业.html")

def main():
    html = UR_PATH.read_text(encoding='utf-8')
    changes = 0

    # === Bug 1: L2 暗夜搜寻题干隐藏 emoji ===
    old = "${getCN('nurse')} ${getEmoji('nurse')}"
    new = "找到代表「${getCN('nurse')}」的图标"
    if old in html:
        html = html.replace(old, new)
        print("[FIX 1] L2 暗夜搜寻: 题干不再暴露 emoji")
        changes += 1
    else:
        print("[WARN 1] L2 题干模式不匹配")

    # === Bug 2: 导航按钮 — 逐个用上下文精确替换 ===
    nav_fixes = [
        # (上下文特征, 旧值, 新值, 描述)
        # renderLevel1 (L2 Flashlight): "在黑暗中找到对应图标" → bindNavButtons(2)
        ('在黑暗中找到对应图标', 'bindNavButtons(1, app)', 'bindNavButtons(2, app)', 'renderLevel1(L2)→2'),

        # renderLevel2 (L1 Balloon): "气球挑战" → bindNavButtons(1)
        ('气球挑战', 'bindNavButtons(2, app)', 'bindNavButtons(1, app)', 'renderLevel2(L1)→1'),

        # renderLevel3 (L4 Visual): "视觉拼写" → bindNavButtons(4)
        ('视觉拼写', 'bindNavButtons(3, app)', 'bindNavButtons(4, app)', 'renderLevel3(L4)→4'),

        # renderLevel4 (L3 Scene): "情景辨析" → bindNavButtons(3)
        ('情景辨析', 'bindNavButtons(4, app)', 'bindNavButtons(3, app)', 'renderLevel4(L3)→3'),

        # renderLevel5 (L7 Scramble): "字母拼图" → bindNavButtons(7)
        ('字母拼图', 'bindNavButtons(5, app)', 'bindNavButtons(7, app)', 'renderLevel5(L7)→7'),

        # renderLevel7 (L9 Dreamcatcher): "捕梦网编织" → bindNavButtons(9)
        ('捕梦网编织', 'bindNavButtons(7, app)', 'bindNavButtons(9, app)', 'renderLevel7(L9)→9'),

        # renderLevel9 (L5 Meteor): "接流星" → bindNavButtons(5)
        ('接流星', 'bindNavButtons(9, app)', 'bindNavButtons(5, app)', 'renderLevel9(L5)→5'),
    ]

    for context, old_val, new_val, desc in nav_fixes:
        # 找到包含 context 的行附近 old_val
        ctx_pos = html.find(context)
        if ctx_pos == -1:
            print(f"[WARN 2] {desc}: 未找到上下文 '{context}'")
            continue

        # 在上下文前后 50 行内搜索 old_val
        search_start = max(0, ctx_pos - 3000)
        search_end = min(len(html), ctx_pos + 3000)
        search_area = html[search_start:search_end]

        if old_val in search_area:
            # 计算在完整 html 中的位置
            actual_pos = search_start + search_area.index(old_val)
            html = html[:actual_pos] + new_val + html[actual_pos + len(old_val):]
            print(f"[FIX 2] {desc}")
            changes += 1
        else:
            print(f"[WARN 2] {desc}: 在上下文中未找到 {old_val}")

    # === Bug 3: L4 视觉拼写缺发音按钮 (renderLevel3, context: "视觉拼写") ===
    # 在 spell-word-panel 之前插入
    ctx_visual = html.find('视觉拼写')
    if ctx_visual != -1:
        search_area = html[ctx_visual:ctx_visual + 3000]
        old_panel = '<div class="spell-word-panel">'
        if old_panel in search_area:
            new_panel = "${makeListenButton('turn')}\n          <div class=\"spell-word-panel\">"
            actual_pos = ctx_visual + search_area.index(old_panel)
            html = html[:actual_pos] + new_panel + html[actual_pos + len(old_panel):]
            print("[FIX 3] L4 视觉拼写: 添加发音按钮")
            changes += 1
        else:
            print("[WARN 3] L4 视觉拼写: 未找到 spell-word-panel")
    else:
        print("[WARN 3] 未找到 renderLevel3")

    # === Bug 4: L8 星座连线缺中文提示 ===
    # makeLevelContainer(8, '星座连线', '...') 的 hint 部分
    old_l8 = "makeLevelContainer(8, '星座连线', '⭐ 按字母顺序点击星星，连出单词！')"
    new_l8 = "makeLevelContainer(8, '星座连线', '拼出：<span>${getCN('turtle')} ${getEmoji('turtle')}</span>')"
    if old_l8 in html:
        html = html.replace(old_l8, new_l8)
        print("[FIX 4] L8 星座连线: 添加中文提示")
        changes += 1
    else:
        print("[WARN 4] L8 星座连线: 模式不匹配")

    # === Bug 5: L9 捕梦网羽毛遮挡 ===
    # 查找 renderLevel7 (捕梦网编织) 附近的轨道半径
    ctx_dream = html.find('捕梦网编织')
    if ctx_dream != -1:
        search_area = html[ctx_dream:ctx_dream + 5000]
        # 找 Math.cos(angle) * 36 或类似的大数值
        orbit_matches = list(re.finditer(r'Math\.cos\(angle\)\s*\*\s*(\d+)', search_area))
        big_found = False
        for m in orbit_matches:
            val = int(m.group(1))
            if val >= 30:
                # 找到并替换
                old_orbit = m.group(0)
                new_orbit = f"Math.cos(angle) * 28"
                actual_pos = ctx_dream + m.start()
                html = html[:actual_pos] + new_orbit + html[actual_pos + len(old_orbit):]
                print(f"[FIX 5] 捕梦网轨道: {val} → 28")
                changes += 1
                big_found = True
        if not big_found:
            print("[FIX 5] 捕梦网轨道: 已正确(未找到>=30的半径)")

    if changes > 0:
        UR_PATH.write_text(html, encoding='utf-8')
        print(f"\n共 {changes} 处修改，已保存")
    else:
        print("\n无需修改")

if __name__ == "__main__":
    main()
