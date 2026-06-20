#!/usr/bin/env python3
"""批量修复课后游戏的已知 bug。"""

import re
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

GAMES_DIR = Path("C:/Users/23899/Projects/english-game/课后游戏")

# ============================================================
# Fix 1: Dreamcatcher orbit radius 36 → 28
# ============================================================
def fix_dreamcatcher_orbit(html, name):
    """将捕梦网羽毛轨道半径从 36 改为 28"""
    changed = 0

    # Pattern 1: const lx = 50 + Math.cos(angle) * 36, ly = 38 + Math.sin(angle) * 36;
    old1 = r'const lx = 50 \+ Math\.cos\(angle\) \* 36, ly = 38 \+ Math\.sin\(angle\) \* 36'
    new1 = r'const lx = 50 + Math.cos(angle) * 28, ly = 38 + Math.sin(angle) * 28'
    html, n = re.subn(old1, new1, html)
    changed += n

    # Pattern 2: feather.style.left = (50 + Math.cos(angle) * 36) + '%'; feather.style.top = (38 + Math.sin(angle) * 36) + '%';
    old2 = r"feather\.style\.left = \(50 \+ Math\.cos\(angle\) \* 36\) \+ '%'; feather\.style\.top = \(38 \+ Math\.sin\(angle\) \* 36\) \+ '%'"
    new2 = r"feather.style.left = (50 + Math.cos(angle) * 28) + '%'; feather.style.top = (38 + Math.sin(angle) * 28) + '%'"
    html, n = re.subn(old2, new2, html)
    changed += n

    if changed > 0:
        print(f"  [FIX] 捕梦网轨道: {changed} 处 36→28")
    return html

# ============================================================
# Fix 2: Meteor guarantee counter for or/ur
# ============================================================
def fix_meteor_guarantee(html, name):
    """为缺少保底计数器的 spawnMeteor 添加 meteorSpawnCount"""
    if 'meteorSpawnCount' in html:
        return html  # 已修复

    # 检查是否需要修复
    if 'function spawnMeteor()' not in html:
        return html

    changed = 0

    # Step 1: 添加变量声明 (在 let meteors = [], animId, meteorInterval 后面)
    old_decl = r'(let meteors = \[\], animId, meteorInterval);'
    new_decl = r'\1, meteorSpawnCount = 0;'
    html, n = re.subn(old_decl, new_decl, html)
    if n == 0:
        # Alternative pattern
        old_decl = r'(let meteors = \[\], animId, meteorInterval)'
        new_decl = r'\1, meteorSpawnCount = 0'
        html, n = re.subn(old_decl, new_decl, html)
    changed += n

    # Step 2: 替换 spawnMeteor 函数体 — 添加保底逻辑
    # 旧模式: const allWords = [...]; const word = allWords[Math.floor(Math.random() * allWords.length)];
    old_spawn = r'(function spawnMeteor\(\) \{\s*)(const allWords = \[[^\]]*\];\s*)(const word = allWords\[Math\.floor\(Math\.random\(\) \* allWords\.length\)\];)'
    new_spawn = r'\1\2let word;\n    if (meteorSpawnCount >= 6) {\n      word = TARGET.en; meteorSpawnCount = 0;\n    } else {\n      \3\n      if (word !== TARGET.en) meteorSpawnCount++;\n    }'
    html, n = re.subn(old_spawn, new_spawn, html, flags=re.DOTALL)
    if n == 0:
        # 尝试更宽松的模式
        old_spawn2 = r'(function spawnMeteor\(\) \{\s*)(const allWords = \[[^\]]*\];)\s*(const word = allWords\[Math\.floor\(Math\.random\(\) \* allWords\.length\)\];)'
        new_spawn2 = r'\1\2\n    let word;\n    if (meteorSpawnCount >= 6) {\n      word = TARGET.en; meteorSpawnCount = 0;\n    } else {\n      \3\n      if (word !== TARGET.en) meteorSpawnCount++;\n    }'
        html, n = re.subn(old_spawn2, new_spawn2, html, flags=re.DOTALL)
    changed += n

    if changed >= 2:
        print(f"  [FIX] 流星保底: 添加 meteorSpawnCount")
    elif 'meteorSpawnCount' not in html:
        print(f"  [WARN] 流星保底: 未能自动修复")

    return html

# ============================================================
# Fix 3: Meteor speed 1.2+rand*2.5 → 0.8+rand*1.2
# ============================================================
def fix_meteor_speed(html, name):
    """降低流星下落速度"""
    old_speed = r'speed: 1\.2 \+ Math\.random\(\) \* 2\.5'
    new_speed = r'speed: 0.8 + Math.random() * 1.2'
    html, n = re.subn(old_speed, new_speed, html)
    if n > 0:
        print(f"  [FIX] 流星速度: 1.2+rand*2.5 → 0.8+rand*1.2 ({n}处)")
    return html

# ============================================================
# Fix 4: Constellation: starPositions[nextIdx] → letter-based matching
# ============================================================
def fix_constellation_letter_match(html, name):
    """星座连线改为按字母值匹配（而非按位置索引）"""
    if 'starPositions[nextIdx]' not in html:
        return html

    # 找到 handleStarTap 函数体并替换
    # 旧：const nextIdx = connectedIdx + 1; if (nextIdx >= letters.length) return;
    #     const target = starPositions[nextIdx];
    #     if (Math.hypot(...) < 45) { connectedIdx = nextIdx; connected.push(target); ... }
    #     else { let hitWrong = false; starPositions.forEach(...); if (hitWrong) { connectedIdx = -1; ... } }

    old_pattern = r"""function handleStarTap\(ex, ey\) \{
    const nextIdx = connectedIdx \+ 1; if \(nextIdx >= letters\.length\) return;
    const target = starPositions\[nextIdx\];
    if \(Math\.hypot\(ex - target\.x, ey - target\.y\) < 45\) \{
      connectedIdx = nextIdx; connected\.push\(target\); drawConstellation\(\); sfxPop\(\);
      if \(connected\.length === letters\.length\) \{ handleCorrect\(LVL - 1\); \}
    \} else \{
      let hitWrong = false;
      starPositions\.forEach\(\(s, i\) => \{ if \(i !== nextIdx && Math\.hypot\(ex - s\.x, ey - s\.y\) < 45\) hitWrong = true; \}\);
      if \(hitWrong\) \{ connectedIdx = -1; connected\.length = 0; drawConstellation\(\); handleWrong\(\); \}
    \}
  \}"""

    new_code = """function handleStarTap(ex, ey) {
    if (connectedIdx + 1 >= letters.length) return;
    let hitStar = null;
    for (let i = 0; i < starPositions.length; i++) {
      if (connected.includes(starPositions[i])) continue;
      if (starPositions[i].letter !== letters[connectedIdx + 1]) continue;
      if (Math.hypot(ex - starPositions[i].x, ey - starPositions[i].y) < 45) {
        hitStar = starPositions[i]; break;
      }
    }
    if (hitStar) {
      connected.push(hitStar); connectedIdx = connected.length - 1; drawConstellation(); sfxPop();
      if (connected.length === letters.length) { handleCorrect(LVL - 1); }
    } else {
      let hitWrong = false;
      for (let i = 0; i < starPositions.length; i++) {
        if (connected.includes(starPositions[i])) continue;
        if (Math.hypot(ex - starPositions[i].x, ey - starPositions[i].y) < 45) { hitWrong = true; break; }
      }
      if (hitWrong) { connectedIdx = -1; connected.length = 0; drawConstellation(); handleWrong(); }
    }
  }"""

    html, n = re.subn(old_pattern, new_code, html, flags=re.DOTALL)
    if n > 0:
        print(f"  [FIX] 星座字母匹配: {n} 处 handleStarTap 已替换")
        # 同时修复 drawConstellation 中的 isConnected 判断
        # 旧：const isConnected = i <= connectedIdx;
        # 新：const isConnected = connected.includes(starPositions[i]);
        old_draw = r'const isConnected = i <= connectedIdx;'
        new_draw = r'const isConnected = connected.includes(starPositions[i]);'
        html, n2 = re.subn(old_draw, new_draw, html)
        if n2 > 0:
            print(f"  [FIX] 星座 isConnected: {n2} 处已替换")
    else:
        print(f"  [WARN] 星座: handleStarTap 模式不匹配，需手动修复")

    return html

# ============================================================
# Fix 5: Constellation fix for ur (different pattern — scaled coords)
# ============================================================
def fix_constellation_ur(html, name):
    """ur 的星座代码使用缩放坐标，需要特殊处理"""
    if name != 'ur课后作业':
        return html

    # ur 有两处 handleStarTap（可能在两个不同的 level renderer 中）
    # 使用的是 connectedIdx 模式
    old_pattern = r"""    const nextIdx = connectedIdx \+ 1;
    if \(nextIdx >= letters\.length\) return;

    const target = starPositions\[nextIdx\];
    const dist = Math\.hypot\(scaledX - target\.x, scaledY - target\.y\);
    if \(dist < 45\) \{
      connectedIdx = nextIdx;
      connected\.push\(target\);
      drawConstellation\(\);
      sfxPop\(\);
      if \(connected\.length === letters\.length\) \{
        handleCorrect\(7\);
      \}
    \} else \{
      // Wrong star clicked - check if any wrong star was clicked
      let hitWrong = false;
      starPositions\.forEach\(\(s, i\) => \{
        if \(i !== nextIdx && Math\.hypot\(scaledX - s\.x, scaledY - s\.y\) < 45\) \{
          hitWrong = true;
        \}
      \}\);
      if \(hitWrong\) \{
        connectedIdx = -1;
        connected\.length = 0;
        drawConstellation\(\);\s*handleWrong\(\);\s*\}\s*\}"""

    new_code = """    if (connectedIdx + 1 >= letters.length) return;
    let hitStar = null;
    for (let i = 0; i < starPositions.length; i++) {
      if (connected.includes(starPositions[i])) continue;
      if (starPositions[i].letter !== letters[connectedIdx + 1]) continue;
      if (Math.hypot(scaledX - starPositions[i].x, scaledY - starPositions[i].y) < 45) {
        hitStar = starPositions[i]; break;
      }
    }
    if (hitStar) {
      connected.push(hitStar); connectedIdx = connected.length - 1;
      drawConstellation(); sfxPop();
      if (connected.length === letters.length) { handleCorrect(7); }
    } else {
      let hitWrong = false;
      for (let i = 0; i < starPositions.length; i++) {
        if (connected.includes(starPositions[i])) continue;
        if (Math.hypot(scaledX - starPositions[i].x, scaledY - starPositions[i].y) < 45) { hitWrong = true; break; }
      }
      if (hitWrong) { connectedIdx = -1; connected.length = 0; drawConstellation(); handleWrong(); }
    }"""

    html, n = re.subn(old_pattern, new_code, html, flags=re.DOTALL)
    if n > 0:
        print(f"  [FIX] 星座字母匹配(ur): {n} 处已替换")
        # Also fix isConnected
        old_draw = r'const isConnected = i <= connectedIdx;'
        new_draw = r'const isConnected = connected.includes(starPositions[i]);'
        html, n2 = re.subn(old_draw, new_draw, html)
        if n2 > 0:
            print(f"  [FIX] 星座 isConnected(ur): {n2} 处已替换")
    else:
        print(f"  [WARN] 星座(ur): 模式不匹配，需手动修复")

    return html


# ============================================================
# Main
# ============================================================
def main():
    games = sorted(GAMES_DIR.glob("*.html"))
    print(f"=== 批量修复 {len(games)} 个游戏 ===\n")

    for game_path in games:
        name = game_path.stem
        print(f"\n--- {name} ---")
        html = game_path.read_text(encoding='utf-8')
        original = html

        html = fix_dreamcatcher_orbit(html, name)
        html = fix_meteor_guarantee(html, name)
        html = fix_meteor_speed(html, name)
        html = fix_constellation_letter_match(html, name)
        html = fix_constellation_ur(html, name)

        if html != original:
            game_path.write_text(html, encoding='utf-8')
            print(f"  [SAVED] 已保存")
        else:
            print(f"  无需修改")

    print(f"\n=== 完成 ===")

if __name__ == "__main__":
    main()
