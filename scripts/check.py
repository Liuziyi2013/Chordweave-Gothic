#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chordweave / 织弦黑体 —— 成品自检
=================================

读回构建出的 TTF，打印：

  * fvar 轴与范围、默认值、命名实例
  * name 表关键字段（英文 / 中文）
  * 字形数量、cmap 码位数、UPM
  * STAT 轴与命名值
  * 是否残留旧名（Inter Han Sans / InterHanSans / IHSC 等）
  * 是否误留 opsz 轴、是否还有 hinting 表

发现旧名残留或轴不对时以非零状态退出，方便挂到 CI 或 pre-push 钩子。

用法：
    python3 scripts/check.py
    python3 scripts/check.py fonts/Chordweave-VF.ttf
    python3 scripts/check.py --strict        # 任何警告也算失败
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path
from typing import Dict, List, Optional

from fontTools.ttLib import TTFont

OLD_NAMES = (
    "Inter Han Sans",
    "InterHanSans",
    "InterHanSansSC",
    "Inter Han Sans SC",
    "IHSC",
)

KEY_NAME_IDS = {
    0: "版权",
    1: "家族名",
    2: "子家族名",
    3: "唯一 ID",
    4: "全名",
    5: "版本",
    6: "PostScript 名",
    13: "授权说明",
    14: "授权 URL",
    16: "排版家族名",
    17: "排版子家族名",
    25: "可变字体 PS 前缀",
}


def human_size(n: int) -> str:
    return f"{n / 1024 / 1024:.1f} MB" if n >= 1024 * 1024 else f"{n / 1024:.0f} KB"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def name_at(font: TTFont, name_id: int, platform: int, lang: int) -> Optional[str]:
    rec = font["name"].getName(name_id, platform, 1, lang)
    return rec.toUnicode() if rec is not None else None


def show_names(font: TTFont) -> None:
    print("\nname 表关键字段")
    print("-" * 78)
    for nid, label in KEY_NAME_IDS.items():
        en = name_at(font, nid, 3, 0x409) or name_at(font, nid, 1, 0)
        zh = name_at(font, nid, 3, 0x804)
        if en is None and zh is None:
            continue
        print(f"  {nid:>3} {label:<12} en: {en}")
        if zh:
            print(f"      {'':<12} zh: {zh}")


def show_fvar(font: TTFont) -> List[str]:
    problems: List[str] = []
    print("\nfvar 轴")
    print("-" * 78)
    if "fvar" not in font:
        problems.append("没有 fvar，这不是可变字体")
        print("  （无 fvar）")
        return problems

    fvar = font["fvar"]
    for axis in fvar.axes:
        print(
            f"  {axis.axisTag}: {axis.minValue:g} – {axis.maxValue:g}"
            f"（默认 {axis.defaultValue:g}，名称 ID {axis.axisNameID}"
            f" = {font['name'].getDebugName(axis.axisNameID)}）"
        )
    tags = [a.axisTag for a in fvar.axes]
    if tags != ["wght"]:
        problems.append(f"轴应为单一 wght，实际是 {tags}")
    if "opsz" in tags:
        problems.append("残留 opsz 轴（应固定在 14 后丢弃）")

    print("\nfvar 命名实例")
    print("-" * 78)
    for inst in fvar.instances:
        coords = ", ".join(f"{k}={v:g}" for k, v in inst.coordinates.items())
        flag = ""
        if getattr(inst, "flags", 0) & 0x1:
            flag = "  [Bold]"
        elif getattr(inst, "flags", 0) & 0x2:
            flag = "  [Regular]"
        en = name_at(font, inst.subfamilyNameID, 3, 0x409) or font["name"].getDebugName(
            inst.subfamilyNameID
        )
        zh = name_at(font, inst.subfamilyNameID, 3, 0x804)
        label = f"{en} / {zh}" if zh else str(en)
        print(f"  {coords:<14} {label}{flag}")
    return problems


def show_stat(font: TTFont) -> None:
    print("\nSTAT")
    print("-" * 78)
    if "STAT" not in font:
        print("  （无 STAT）")
        return
    stat = font["STAT"].table
    for axis in stat.DesignAxisRecord.Axis:
        print(f"  轴 {axis.AxisTag} = {font['name'].getDebugName(axis.AxisNameID)}")
    print(f"  elided fallback = {font['name'].getDebugName(stat.ElidedFallbackNameID)}")
    if stat.AxisValueArray:
        for value in stat.AxisValueArray.AxisValue:
            label = font["name"].getDebugName(value.ValueNameID)
            print(f"  {getattr(value, 'Value', '?')}: {label}")


def scan_old_names(font: TTFont) -> List[str]:
    hits: List[str] = []
    for rec in font["name"].names:
        try:
            text = rec.toUnicode()
        except Exception:
            continue
        for old in OLD_NAMES:
            if old.lower() in text.lower():
                hits.append(f"name ID {rec.nameID} ({rec.platformID}/{rec.langID}): {text[:120]}")
                break
    for glyph_name in font.getGlyphOrder():
        for old in OLD_NAMES:
            if old.lower() in glyph_name.lower():
                hits.append(f"glyph 名: {glyph_name}")
                break
    return hits


def main(argv: Optional[List[str]] = None) -> int:
    here = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Chordweave 成品自检")
    parser.add_argument("font", nargs="?",
                        default=str(here / "fonts" / "Chordweave-VF.ttf"))
    parser.add_argument("--strict", action="store_true", help="有警告也算失败")
    args = parser.parse_args(argv)

    path = Path(args.font).expanduser()
    if not path.exists():
        print(f"找不到字体：{path}", file=sys.stderr)
        return 2

    font = TTFont(path, lazy=False)
    problems: List[str] = []
    warnings: List[str] = []

    print("Chordweave / 织弦黑体 · 自检报告")
    print("=" * 78)
    print(f"文件      {path}")
    print(f"大小      {path.stat().st_size:,} B（{human_size(path.stat().st_size)}）")
    print(f"SHA-256   {sha256(path)}")
    print(f"UPM       {font['head'].unitsPerEm}")
    print(f"字形数    {font['maxp'].numGlyphs:,}")
    print(f"码位数    {len(font.getBestCmap()):,}")
    print(f"表        {', '.join(sorted(font.keys()))}")

    cmap_formats = sorted({t.format for t in font["cmap"].tables})
    print(f"cmap 格式 {cmap_formats}")
    if 12 not in cmap_formats:
        warnings.append("cmap 没有 format 12，扩展 B 区汉字会丢")

    problems += show_fvar(font)
    show_names(font)
    show_stat(font)

    print("\n字体度量")
    print("-" * 78)
    os2 = font["OS/2"]
    print(f"  usWeightClass {os2.usWeightClass}")
    print(f"  fsSelection   0x{os2.fsSelection:04X}"
          f"（REGULAR={'是' if os2.fsSelection & 0x40 else '否'}）")
    print(f"  achVendID     {os2.achVendID!r}")
    print(f"  macStyle      {font['head'].macStyle}")
    if os2.usWeightClass != 400:
        warnings.append(f"usWeightClass 应为 400，实际 {os2.usWeightClass}")

    print("\n旧名扫描")
    print("-" * 78)
    hits = scan_old_names(font)
    if hits:
        for hit in hits:
            print(f"  ✗ {hit}")
        problems.append(f"发现 {len(hits)} 处旧名残留")
    else:
        print(f"  未发现 {' / '.join(OLD_NAMES[:3])} 等旧名")

    if "fpgm" in font or "prep" in font:
        warnings.append("仍有 hinting 表（fpgm/prep），与文档描述不一致")
    if "gasp" not in font:
        warnings.append("缺 gasp，小字号渲染可能偏硬")
    if "gvar" not in font:
        problems.append("缺 gvar，字重轴不会真的驱动轮廓")

    print("\n结论")
    print("=" * 78)
    for w in warnings:
        print(f"  警告：{w}")
    for p in problems:
        print(f"  失败：{p}")
    ok = not problems and not (args.strict and warnings)
    print("  通过" if ok else "  未通过")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
