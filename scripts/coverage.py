#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
coverage.py —— 字符覆盖核查
===========================

把三份东西逐码位对一遍，不打折扣地把结果打出来：

    1. 目标字符表   《通用规范汉字表》8,105 字 + GB2312
    2. 源字体       NotoSansSC[wght].ttf（可变版）的 cmap
    3. 成品         fonts/Chordweave-VF.ttf 的 cmap

用法
----
    python3 scripts/coverage.py                        # 源字体从 build/src 找，找不到就跳过源比对
    python3 scripts/coverage.py --source NotoSansSC[wght].ttf
    python3 scripts/coverage.py --product fonts/Chordweave-VF.ttf --font cmap   # 只看成品
    python3 scripts/coverage.py --show all              # 打印全部汉字逐字表（很吵）

退出码：未命中数 > 0 时返回 1（除非用 --allow-missing），方便挂 CI。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# 汉字区段：名字 → (起始, 结束)
BLOCKS = (
    ("扩展 A", 0x3400, 0x4DBF),
    ("基本区", 0x4E00, 0x9FFF),
    ("兼容区", 0xF900, 0xFAFF),
    ("扩展 B", 0x20000, 0x2A6DF),
    ("扩展 C", 0x2A700, 0x2B73F),
    ("扩展 D", 0x2B740, 0x2B81F),
    ("扩展 E", 0x2B820, 0x2CEAF),
    ("扩展 F", 0x2CEB0, 0x2EBEF),
    ("扩展 G", 0x30000, 0x3134F),
    ("扩展 H", 0x31350, 0x323AF),
    ("扩展 I", 0x2EBF0, 0x2EE5F),
)

MARKS = (0x3005, 0x3007, 0x303B)   # 々 〇 〻


def block_of(cp: int) -> str:
    for name, lo, hi in BLOCKS:
        if lo <= cp <= hi:
            return name
    return "非汉字"


def is_han(cp: int) -> bool:
    return block_of(cp) != "非汉字"


def read_list(path: Path) -> set[int]:
    cps: set[int] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cps.add(int(line.split()[0].lstrip("Uu+"), 16))
    return cps


def gb2312() -> set[int]:
    """枚举 GB2312 全部字符（6,763 汉字 + 682 符号/全角）。"""
    out: set[int] = set()
    for hi in range(0xA1, 0xF8):
        for lo in range(0xA1, 0xFF):
            try:
                out.add(ord(bytes([hi, lo]).decode("gb2312")))
            except UnicodeDecodeError:
                continue
    return out


def cmap_of(path: Path) -> set[int]:
    font = TTFont(path, lazy=True)
    return set(font.getBestCmap().keys())


def find_source() -> Path | None:
    for cand in (
        ROOT / "build" / "src" / "NotoSansSC[wght].ttf",
        ROOT / "build" / "src" / "NotoSansSC-VF.ttf",
        Path.home() / "fonts" / "src" / "NotoSansSC[wght].ttf",
    ):
        if cand.exists():
            return cand
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="字符覆盖核查")
    ap.add_argument("--product", default=str(ROOT / "fonts" / "Chordweave-VF.ttf"))
    ap.add_argument("--source", default=None, help="NotoSansSC[wght].ttf；不给就自动找")
    ap.add_argument("--tgf", default=str(ROOT / "data" / "tgf-8105.txt"))
    ap.add_argument("--show", choices=("summary", "extb", "all"), default="summary",
                    help="summary 只打摘要；extb 加打扩展 B 逐字表；all 打全部汉字")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--skip-outlines", action="store_true",
                    help="跳过轮廓非空检查（快一点，但只看 cmap）")
    args = ap.parse_args()

    tgf = read_list(Path(args.tgf))
    gb = gb2312()
    target = tgf | gb
    product = cmap_of(Path(args.product))

    src_path = Path(args.source) if args.source else find_source()
    source = cmap_of(src_path) if src_path and src_path.exists() else None

    han_target = {c for c in target if is_han(c)}
    han_product = {c for c in product if is_han(c)}

    print("=" * 62)
    print("Chordweave / 织弦黑体 —— 字符覆盖核查")
    print("=" * 62)
    print(f"《通用规范汉字表》      {len(tgf):>7,}")
    print(f"GB2312（含符号）        {len(gb):>7,}")
    print(f"目标并集                {len(target):>7,}  其中汉字 {len(han_target):,}")
    print("-" * 62)
    print(f"成品 {Path(args.product).name:<20} cmap {len(product):>7,}  其中汉字 {len(han_product):,}")
    if source is not None:
        print(f"源   {src_path.name:<20} cmap {len(source):>7,}")
    else:
        print("源   未找到（跳过源侧比对，用 --source 指路）")
    print("-" * 62)

    miss_product = sorted(target - product)
    print(f"目标在成品里命中        {len(target - set(miss_product)):>7,} / {len(target):,}")
    print(f"目标在成品里未命中      {len(miss_product):>7,}")
    if source is not None:
        miss_source = sorted(target - source)
        print(f"目标在源字体里未命中    {len(miss_source):>7,}")
        both = sorted((target - product) & source)
        print(f"源有、成品没有（丢字）  {len(both):>7,}")
        if both:
            print("    " + "  ".join(f"U+{c:04X} {chr(c)}" for c in both))

    print("-" * 62)
    print("汉字按区段（成品）：")
    for name, lo, hi in BLOCKS:
        n = sum(1 for c in han_product if lo <= c <= hi)
        if n:
            print(f"  {name:<8} {n:>6,}")
    print(f"  合计       {len(han_product):>6,}")
    marks = [c for c in MARKS if c in product]
    print(f"  另含 々 〇 〻：{len(marks)}/3   ({' '.join(chr(c) for c in marks)})")

    print("-" * 62)
    print("《通用规范汉字表》逐区命中：")
    for name, lo, hi in BLOCKS:
        want = [c for c in tgf if lo <= c <= hi]
        if not want:
            continue
        hit = sum(1 for c in want if c in product)
        print(f"  {name:<8} {hit:>6,} / {len(want):>6,}" + ("" if hit == len(want) else "   ← 有缺"))

    if args.show in ("extb", "all"):
        print("-" * 62)
        print("扩展 B 区逐字表（《通用规范汉字表》里的 36 字）：")
        print(f"{'码位':<10}{'字':<4}{'源有':<6}{'成品有'}")
        for c in sorted(c for c in tgf if 0x20000 <= c <= 0x2A6DF):
            src = "—" if source is None else ("是" if c in source else "否")
            print(f"U+{c:05X}  {chr(c):<4}{src:<6}{'是' if c in product else '否'}")

    if args.show == "all":
        print("-" * 62)
        print("全部汉字逐字表：")
        print(f"{'码位':<10}{'字':<4}{'区段':<8}{'源':<4}{'成品':<4}{'字表'}")
        for c in sorted(han_target):
            src = "-" if source is None else ("有" if c in source else "无")
            print(f"U+{c:04X}  {chr(c):<4}{block_of(c):<8}{src:<4}{'有' if c in product else '无':<4}"
                  f"{'通规' if c in tgf else ''}{'+GB' if c in gb and c not in tgf else ''}")

    if not args.skip_outlines:
        print("-" * 62)
        font = TTFont(args.product)
        cmap = font.getBestCmap()
        gs = font.getGlyphSet()
        blank = []
        for c in sorted(han_target):
            gn = cmap.get(c)
            if gn is None:
                continue                      # 缺 cmap 的已在上面报过
            pen = BoundsPen(gs)
            gs[gn].draw(pen)
            b = pen.bounds
            if b is None or b[2] - b[0] <= 0 or b[3] - b[1] <= 0:
                blank.append(c)
        print(f"目标汉字轮廓非空          {len(han_target) - len(blank):>7,} / {len(han_target):,}")
        if blank:
            print("    空轮廓：  " + "  ".join(f"U+{c:04X} {chr(c)}" for c in blank))

    print("=" * 62)
    ok = not miss_product
    if not ok:
        print("未命中清单：")
        for c in miss_product:
            print(f"  U+{c:04X} {chr(c)}  {block_of(c)}  "
                  f"{'通规' if c in tgf else ''}{' / GB2312' if c in gb else ''}  "
                  f"源{'有' if source and c in source else '无'}")
    print("结论：" + ("目标字符表全部命中，0 缺字。" if ok else f"缺 {len(miss_product)} 个。"))
    return 0 if (ok or args.allow_missing) else 1


if __name__ == "__main__":
    sys.exit(main())
