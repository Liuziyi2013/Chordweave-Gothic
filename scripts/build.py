#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chordweave / 织弦黑体 —— 可重跑的构建脚本
==========================================

流程（与 README 的「构建与复现」一致）：

    下载源字体 → 子集化 Noto → 九档静态母版 → merge → varLib 重建
    → 重写 name / fvar / STAT / OS2 → 输出 → 自检

设计要点
--------
* 两个源本身都是可变字体，所以「九档母版」是用 varLib.instancer 抽出来的真母版，
  不是拿静态字体硬凑。
* Noto Sans SC 的 UPM 是 1000，Inter 是 2048，合并前必须统一到 2048，
  否则 merge 出来的字形坐标会错位。
* 重复码位（ASCII、西文标点）在 merge 时由 **第一个** 字体（Inter）胜出，
  这正是我们想要的行为：西文保留 Inter 的步进和字距。
* 中文侧的 GSUB/GPOS/GDEF/BASE/vhea/vmtx 在子集化阶段就被丢掉，
  因为 Noto 的竖排/比例标点表和 Inter 的拉丁排版表混在一起没有意义。

用法
----
    python3 scripts/build.py                  # 默认从网上下载源字体
    python3 scripts/build.py --source-dir ~/fonts/src
    python3 scripts/build.py --weights 100,400,900 --keep-build
    python3 scripts/build.py --charset data/chordweave-unicodes.txt --out fonts/Chordweave-VF.ttf

依赖：fonttools >= 4.40（在 4.69.1 上验证）。转 WOFF2 另需 brotli。

注意：完整构建需要十几分钟和数 GB 临时空间；脚本不会修改源文件，
      所有中间产物都在 build/ 下，可以随时删掉重来。
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set

from fontTools import subset
from fontTools.designspaceLib import (
    AxisDescriptor,
    DesignSpaceDocument,
    SourceDescriptor,
)
from fontTools.merge import Merger
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.varLib import build as varLib_build
from fontTools.varLib import instancer
from fontTools.otlLib.builder import buildStatTable

# --------------------------------------------------------------------------
# 可调参数
# --------------------------------------------------------------------------

VERSION = "1.100"   # 1.101 是纯文档修正版，未重出字体，故构建版本号不跟
FAMILY_EN = "Chordweave"
FAMILY_ZH = "织弦黑体"
PS_NAME = "ChordweaveVF"
VENDOR_ID = "CHWV"
TARGET_UPM = 2048
OPSZ_PIN = 14.0                      # Inter 的光学尺寸轴固定在 14 后丢弃
WEIGHTS: Sequence[int] = (100, 200, 300, 400, 500, 600, 700, 800, 900)
DEFAULT_WEIGHT = 400
AXIS_NAME_ID = 298                  # 字重轴的名称 ID（实例名占用 256–264）

INTER_VERSION = "4.001"
NOTO_VERSION = "2.004"

# 上游地址。想换版本时只改这里；--source-dir 可完全跳过下载。
INTER_ZIP_URL = (
    "https://github.com/rsms/inter/releases/download/"
    f"v{INTER_VERSION}/Inter-{INTER_VERSION}.zip"
)
NOTO_URL = (
    "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssc/"
    "NotoSansSC%5Bwght%5D.ttf"
)

# 中文标点、全角符号、制表符：无论用哪种字符集模式都会补上
CJK_EXTRA_RANGES = (
    (0x3000, 0x303F),
    (0xFE10, 0xFE19),
    (0xFE30, 0xFE4F),
    (0xFF00, 0xFFEF),
    (0x2500, 0x257F),
)

# name 表里要写的字段（英文 / 中文）
NAME_FIELDS = {
    1: (FAMILY_EN, FAMILY_ZH),
    2: ("Regular", "常规体"),
    3: (f"{VERSION};{VENDOR_ID};{PS_NAME}", None),
    4: (f"{FAMILY_EN} Regular", f"{FAMILY_ZH} 常规体"),
    5: (
        f"Version {VERSION}; {FAMILY_EN} ({FAMILY_ZH}), "
        f"merged Inter {INTER_VERSION} + Noto Sans SC {NOTO_VERSION}",
        None,
    ),
    6: (PS_NAME, None),
    16: (FAMILY_EN, FAMILY_ZH),
    17: ("Regular", "常规体"),
    25: (PS_NAME, None),
}

COPYRIGHT = (
    "Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter). "
    "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name "
    "'Source'. Noto is a trademark of Google Inc. "
    "Reserved Font Name 相关：本改版按 OFL 1.1 重命名为 "
    f"{FAMILY_EN} / {FAMILY_ZH}，未使用原字体的保留字体名。"
)

LICENSE_DESC_EN = (
    "Licensed under the SIL Open Font License, Version 1.1. "
    f"This modified version ({FAMILY_EN} / {FAMILY_ZH}) is also licensed "
    "under the SIL Open Font License, Version 1.1. Original copyright notices "
    "are retained. Reserved Font Names are not used by this modified version."
)

WEIGHT_NAMES = {
    100: ("Thin", "极细"),
    200: ("ExtraLight", "特细"),
    300: ("Light", "细体"),
    400: ("Regular", "常规体"),
    500: ("Medium", "中黑"),
    600: ("SemiBold", "半粗"),
    700: ("Bold", "粗体"),
    800: ("ExtraBold", "特粗"),
    900: ("Black", "极粗"),
}


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------

def log(msg: str) -> None:
    print(f"[build] {msg}", flush=True)


def load(path: Path) -> TTFont:
    font = TTFont(path)
    font.ensureDecompiled()
    return font


def save(font: TTFont, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    font.save(path)


def ranges_to_unicodes(ranges: Iterable[tuple]) -> Set[int]:
    out: Set[int] = set()
    for lo, hi in ranges:
        out.update(range(lo, hi + 1))
    return out


def gb2312_chars() -> Set[int]:
    """枚举 GB2312 的全部字符（汉字 + 标点 + 全角符号）。"""
    chars: Set[int] = set()
    for hi in range(0xA1, 0xF8):
        for lo in range(0xA1, 0xFF):
            try:
                chars.add(ord(bytes([hi, lo]).decode("gb2312")))
            except UnicodeDecodeError:
                continue
    return chars


def read_unicode_list(path: Path) -> Set[int]:
    """读 data/chordweave-unicodes.txt：每行一个 U+XXXX，允许 # 注释。"""
    cps: Set[int] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        token = line.split()[0].lstrip("Uu+")
        cps.add(int(token, 16))
    return cps


def write_unicode_list(cps: Iterable[int], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = sorted(set(cps))
    with path.open("w", encoding="utf-8") as fp:
        fp.write(f"# Chordweave / {FAMILY_ZH} 目标字符集\n")
        fp.write(f"# 共 {len(ordered)} 个码位，每行一个 U+XXXX\n")
        for cp in ordered:
            fp.write(f"U+{cp:04X}\n")


# --------------------------------------------------------------------------
# 1. 取源字体
# --------------------------------------------------------------------------

def download(url: str, dest: Path, min_bytes: int = 1024) -> Path:
    """带缓存的下载：文件已存在且不太小就跳过。"""
    if dest.exists() and dest.stat().st_size >= min_bytes:
        log(f"复用缓存 {dest} ({dest.stat().st_size:,} B)")
        return dest
    from urllib.request import Request, urlopen

    dest.parent.mkdir(parents=True, exist_ok=True)
    log(f"下载 {url}")
    req = Request(url, headers={"User-Agent": f"chordweave-build/{VERSION}"})
    with urlopen(req, timeout=120) as resp, dest.open("wb") as fp:
        shutil.copyfileobj(resp, fp)
    if dest.stat().st_size < min_bytes:
        dest.unlink(missing_ok=True)
        raise RuntimeError(f"下载内容太小，可能被拦截：{url}")
    log(f"完成 {dest} ({dest.stat().st_size:,} B)")
    return dest


def fetch_sources(src_dir: Path, local_dir: Path | None, skip_download: bool) -> Dict[str, Path]:
    """
    返回 {"inter": InterVariable.ttf, "noto": NotoSansSC-VF.ttf}。

    local_dir：手工放好的源字体目录（优先），文件名需为
      InterVariable.ttf 与 NotoSansSC[wght].ttf（也接受 NotoSansSC-VF.ttf）。
    """
    inter_ttf = src_dir / "InterVariable.ttf"
    noto_ttf = src_dir / "NotoSansSC-VF.ttf"

    if local_dir is not None:
        candidates = {
            "inter": [local_dir / "InterVariable.ttf"],
            "noto": [
                local_dir / "NotoSansSC[wght].ttf",
                local_dir / "NotoSansSC-VF.ttf",
                local_dir / "NotoSansSC-VariableFont_wght.ttf",
            ],
        }
        for key, paths in candidates.items():
            found = next((p for p in paths if p.exists()), None)
            if found is None:
                raise FileNotFoundError(
                    f"{local_dir} 里找不到 {key} 源字体，试过：{', '.join(p.name for p in paths)}"
                )
            shutil.copy2(found, inter_ttf if key == "inter" else noto_ttf)
        return {"inter": inter_ttf, "noto": noto_ttf}

    if skip_download:
        for p in (inter_ttf, noto_ttf):
            if not p.exists():
                raise FileNotFoundError(f"--skip-download 但缓存缺失：{p}")
        return {"inter": inter_ttf, "noto": noto_ttf}

    # Inter 官方 release 是一个 zip，里面同时有 InterVariable.ttf 和可变斜体，
    # 只要正体（inter/InterVariable.ttf 或根目录）。
    zip_path = src_dir / f"Inter-{INTER_VERSION}.zip"
    download(INTER_ZIP_URL, zip_path, min_bytes=100_000)
    with zipfile.ZipFile(zip_path) as zf:
        member = next(
            (n for n in zf.namelist()
             if n.endswith("InterVariable.ttf") and "Italic" not in n),
            None,
        )
        if member is None:
            raise RuntimeError("Inter 压缩包里找不到 InterVariable.ttf")
        with zf.open(member) as src, inter_ttf.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    log(f"解出 {inter_ttf.name} ({inter_ttf.stat().st_size:,} B)")

    download(NOTO_URL, noto_ttf, min_bytes=1_000_000)
    return {"inter": inter_ttf, "noto": noto_ttf}


# --------------------------------------------------------------------------
# 2. 字符集
# --------------------------------------------------------------------------

def resolve_charset(
    charset_arg: str,
    tgf_table: Path | None,
    noto_cmap: Set[int],
    work_dir: Path,
    keep_build: bool,
) -> Set[int]:
    """
    三级策略：
      1. --charset 指向文件 → 直接读（默认 data/chordweave-unicodes.txt，最可复现）
      2. --charset gb2312     → GB2312 + 中文标点
      3. --charset auto       → 《通用规范汉字表》（需 --tgf-table）+ GB2312 + 标点
    最后与 Noto 的 cmap 取交集，并报告缺字数量。
    """
    extra = ranges_to_unicodes(CJK_EXTRA_RANGES)

    if charset_arg and charset_arg.lower() not in ("auto", "gb2312"):
        path = Path(charset_arg)
        if not path.exists():
            raise FileNotFoundError(f"字符集文件不存在：{path}")
        wanted = read_unicode_list(path)
        log(f"字符集：{path}（{len(wanted):,} 个码位）")
    elif charset_arg.lower() == "gb2312":
        wanted = gb2312_chars() | extra
        log(f"字符集：GB2312 + 标点（{len(wanted):,} 个码位）")
    else:
        wanted = gb2312_chars() | extra
        if tgf_table is not None:
            tgf = read_unicode_list(tgf_table)
            wanted |= tgf
            log(f"字符集：《通用规范汉字表》{len(tgf):,} 字 + GB2312 + 标点")
        else:
            log("字符集：auto 但未提供 --tgf-table，退化为 GB2312 + 标点")

    missing = sorted(wanted - noto_cmap)
    usable = wanted & noto_cmap
    if missing:
        log(f"源字体缺少 {len(missing)} 个请求字符（将跳过）："
            + "".join(chr(c) for c in missing[:32])
            + ("…" if len(missing) > 32 else ""))
    log(f"子集目标：{len(usable):,} 个码位")

    # 落一份实际使用的字符表，方便下次直接复用
    used_path = work_dir / "used-unicodes.txt"
    write_unicode_list(usable, used_path)   # 下次可直接 --charset 指这份
    return usable


# --------------------------------------------------------------------------
# 3. 子集化 + 统一 UPM
# --------------------------------------------------------------------------

def subset_noto(src: Path, cps: Set[int], dest: Path, work_dir: Path) -> Path:
    """
    只裁字，不裁轴：保留 fvar 的 wght 和 gvar 的变体数据，
    丢掉 hinting 和中文侧排版表（合并后这些表没有意义）。
    """
    unicodes_file = work_dir / "subset-unicodes.txt"
    write_unicode_list(cps, unicodes_file)
    args = [
        str(src),
        f"--unicodes-file={unicodes_file}",
        f"--output-file={dest}",
        "--no-hinting",
        "--layout-features=",           # 清空特性列表
        "--drop-tables+=BASE,vhea,vmtx,GSUB,GPOS,GDEF",
        "--name-IDs=0,1,2,3,4,5,6,13,14",
        "--notdef-outline",
    ]
    log(f"子集化 Noto：{len(cps):,} 个码位")
    subset.main(args)
    return dest


def normalise_upem(src: Path, dest: Path, target_upm: int = TARGET_UPM) -> Path:
    font = load(src)
    current = font["head"].unitsPerEm
    if current != target_upm:
        log(f"UPM {current} → {target_upm}（{src.name}）")
        scale_upem(font, target_upm)
    save(font, dest)
    return dest


# --------------------------------------------------------------------------
# 4. 九档静态母版
# --------------------------------------------------------------------------

def make_masters(
    inter: Path,
    noto: Path,
    weights: Sequence[int],
    masters_dir: Path,
    build_dir: Path,
) -> List[Path]:
    """
    两个源各实例化 N 档，逐档 merge。
    merge 时 Inter 放第一个 → 重复码位取 Inter 字形（文档承诺的行为）。
    """
    log(f"实例化 {len(weights)} 档：{', '.join(map(str, weights))}")
    paths: List[Path] = []

    for wght in weights:
        inter_static = build_dir / "static" / f"inter-{wght}.ttf"
        noto_static = build_dir / "static" / f"noto-{wght}.ttf"
        master = masters_dir / f"m{wght}.ttf"

        f = load(inter)
        axes = {a.axisTag for a in f["fvar"].axes}
        loc = {"wght": float(wght)}
        if "opsz" in axes:
            loc["opsz"] = OPSZ_PIN          # 先固定光学尺寸，再让 instancer 丢掉该轴
        f = instancer.instantiateVariableFont(f, loc, inplace=True, updateFontNames=False)
        save(f, inter_static)

        g = load(noto)
        g = instancer.instantiateVariableFont(
            g, {"wght": float(wght)}, inplace=True, updateFontNames=False
        )
        save(g, noto_static)

        merger = Merger([load(inter_static), load(noto_static)])
        merged = merger.merge()
        # merge 后 name / OS2 只是占位，最后统一重写
        save(merged, master)
        log(f"  母版 wght={wght}: {merged['maxp'].numGlyphs:,} 字形 → {master.name}")
        paths.append(master)

    counts = {load(p)["maxp"].numGlyphs for p in paths}
    if len(counts) != 1:
        raise RuntimeError(f"各档母版字形数不一致，varLib 会拒绝：{sorted(counts)}")
    log(f"母版字形数一致：{counts.pop():,}")
    return paths


# --------------------------------------------------------------------------
# 5. designspace + varLib 重建
# --------------------------------------------------------------------------

def build_designspace(masters: List[Path], weights: Sequence[int], path: Path) -> Path:
    doc = DesignSpaceDocument()
    axis = AxisDescriptor()
    axis.tag = "wght"
    axis.name = "Weight"
    axis.minimum = float(min(weights))
    axis.default = float(DEFAULT_WEIGHT if DEFAULT_WEIGHT in weights else weights[0])
    axis.maximum = float(max(weights))
    axis.labelNames = {"en": "Weight", "zh": "字重"}
    doc.addAxis(axis)

    default_source_name = None
    for wght, master in sorted(zip(weights, masters)):
        src = SourceDescriptor()
        src.path = str(master)
        src.name = f"master-{wght}"
        src.familyName = FAMILY_EN
        src.styleName = WEIGHT_NAMES.get(wght, (f"{wght}",))[0]
        # designspace 的 location 用「轴名」做键，不是轴 tag；写成 wght 会被静默丢掉
        src.location = {axis.name: float(wght)}
        src.copyInfo = wght == int(axis.default)
        doc.addSource(src)
        if src.copyInfo:
            default_source_name = src.name

    if default_source_name:
        doc.default = default_source_name       # 400 档作为默认源

    doc.write(path)
    log(f"designspace → {path}")
    return path


def build_vf(designspace: Path, out: Path) -> TTFont:
    log("varLib.build（九档母版 → 单 wght 轴）")
    font, _, _ = varLib_build(str(designspace), exclude=["MVAR"])
    # MVAR 里可能带有 opsz 相关记录；统一在下面重写，不要带进成品
    save(font, out)
    return font


# --------------------------------------------------------------------------
# 6. 名称、fvar、STAT、OS/2、gasp
# --------------------------------------------------------------------------

def set_localised_name(name_table, name_id: int, en: str | None, zh: str | None) -> None:
    if en:
        name_table.setName(en, name_id, 3, 1, 0x409)   # Windows / en-US
        # Mac Roman 存不了中文；含中文的“英文”串（比如版本行里的织弦黑体）就跳过 Mac
        try:
            en.encode("mac_roman")
        except UnicodeEncodeError:
            pass
        else:
            name_table.setName(en, name_id, 1, 0, 0)
    if zh:
        name_table.setName(zh, name_id, 3, 1, 0x804)   # Windows / zh-CN


def rewrite_names(font: TTFont) -> None:
    name = font["name"]
    for name_id, (en, zh) in NAME_FIELDS.items():
        set_localised_name(name, name_id, en, zh)

    name.setName(COPYRIGHT, 0, 3, 1, 0x409)
    name.setName(COPYRIGHT, 0, 3, 1, 0x804)
    name.setName(LICENSE_DESC_EN, 13, 3, 1, 0x409)
    name.setName(
        "本字体以 SIL Open Font License 1.1 授权发布；本改版（Chordweave / 织弦黑体）"
        "同样以 SIL Open Font License 1.1 发布，原始版权声明原样保留。"
        "按 OFL 要求，未沿用上游的保留字体名（Reserved Font Name）。",
        13, 3, 1, 0x804,
    )
    name.setName("https://scripts.sil.org/OFL", 14, 3, 1, 0x409)
    name.setName("https://scripts.sil.org/OFL", 14, 3, 1, 0x804)
    log("name 表：家族名/子家族名/全名/PS 名/版权/授权说明已写入")


def rewrite_fvar(font: TTFont, weights: Sequence[int]) -> None:
    """清空 varLib 生成的实例，写九档中英双语实例名。"""
    from fontTools.ttLib.tables._f_v_a_r import NamedInstance

    fvar = font["fvar"]
    fvar.axes = [a for a in fvar.axes if a.axisTag == "wght"]
    axis = fvar.axes[0]
    axis.minValue, axis.defaultValue, axis.maxValue = 100.0, 400.0, 900.0

    # 轴名单独占一个 ID，绝不能和实例名（256–264）撞车，
    # 否则字体面板里字重轴会显示成「ExtraLight」。
    axis_name_id = AXIS_NAME_ID
    if "STAT" in font:
        axes = font["STAT"].table.DesignAxisRecord.Axis
        if axes:
            axis_name_id = axes[0].AxisNameID
    axis.axisNameID = axis_name_id

    name = font["name"]
    set_localised_name(name, axis_name_id, "Weight", "字重")

    instances = []
    for i, wght in enumerate(weights):
        en, zh = WEIGHT_NAMES.get(wght, (str(wght), str(wght)))
        name_id = 256 + i
        set_localised_name(name, name_id, en, zh)
        inst = NamedInstance()
        inst.coordinates = {"wght": float(wght)}
        inst.subfamilyNameID = name_id
        inst.postscriptNameID = 0xFFFF
        if wght == 700:
            inst.flags = 0x1         # fvar 实例标志 bit0 = Bold
        elif wght == DEFAULT_WEIGHT:
            inst.flags = 0x2         # bit1 = Regular
        instances.append(inst)
    fvar.instances = instances
    log(f"fvar：wght 100–900，默认 400，{len(instances)} 个命名实例")


def rewrite_stat(font: TTFont, weights: Sequence[int]) -> None:
    if "STAT" in font:
        del font["STAT"]
    values = []
    for wght in weights:
        en, zh = WEIGHT_NAMES.get(wght, (str(wght), str(wght)))
        values.append({
            "value": wght,
            "name": f"{en} {zh}",
            "flags": 0x2 if wght == 400 else 0,   # 2 = elidable
        })
    buildStatTable(
        font,
        [{"tag": "wght", "name": "Weight", "ordering": 0, "values": values}],
        elidedFallbackName="Regular",
    )
    log("STAT：wght 轴 + 九个命名值（Regular 为 elided fallback）")


def rewrite_metrics(font: TTFont) -> None:
    os2 = font["OS/2"]
    os2.usWeightClass = 400
    # 清 ITALIC(0x1)、BOLD(0x20)，置 REGULAR(0x40)
    os2.fsSelection = (os2.fsSelection & ~0x21) | 0x40
    os2.achVendID = VENDOR_ID
    font["head"].macStyle = 0

    if "gasp" in font:
        del font["gasp"]
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x2}       # 2 = 灰度抗锯齿（汉字无 hinting）
    font["gasp"] = gasp
    log("OS/2 / head / gasp 已重写")


def finish(font: TTFont, out: Path, weights: Sequence[int]) -> None:
    # 顺序有讲究：STAT 先建好，fvar 再复用它的轴名 ID，避免轴名与实例名撞号
    rewrite_names(font)
    rewrite_metrics(font)
    rewrite_stat(font, weights)
    rewrite_fvar(font, weights)
    font["head"].fontRevision = float(VERSION)
    save(font, out)
    log(f"成品 → {out} ({out.stat().st_size:,} B)")


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    here = Path(__file__).resolve().parent.parent
    p = argparse.ArgumentParser(
        description="构建 Chordweave / 织弦黑体 可变字体",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--out", default=str(here / "fonts" / "Chordweave-VF.ttf"),
                   help="输出字体路径")
    p.add_argument("--build-dir", default=str(here / "build"),
                   help="中间产物目录（可随时删除）")
    p.add_argument("--source-dir", default=None,
                   help="已下载好的源字体目录，给了就不联网")
    p.add_argument("--charset", default=str(here / "data" / "chordweave-unicodes.txt"),
                   help="字符集文件；也可写 auto 或 gb2312")
    p.add_argument("--tgf-table", default=None,
                   help="《通用规范汉字表》字表（每行一个 U+XXXX），--charset auto 时使用")
    p.add_argument("--weights", default=",".join(str(w) for w in WEIGHTS),
                   help="要生成的档位，逗号分隔；varLib 用这些档做母版")
    p.add_argument("--keep-build", action="store_true", help="保留 build/ 下的中间文件")
    p.add_argument("--skip-download", action="store_true", help="只用已缓存的源字体")
    return p.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    here = Path(__file__).resolve().parent.parent
    build_dir = Path(args.build_dir).expanduser().resolve()
    src_dir = build_dir / "src"
    masters_dir = build_dir / "masters"
    out = Path(args.out).expanduser().resolve()
    weights = tuple(int(w) for w in args.weights.split(",") if w.strip())
    if DEFAULT_WEIGHT not in weights:
        log("警告：档位里没有 400，varLib 会用最小档当默认，字体行为可能不直觉")

    build_dir.mkdir(parents=True, exist_ok=True)
    masters_dir.mkdir(parents=True, exist_ok=True)

    log(f"Chordweave {VERSION} · 档位 {weights}")
    sources = fetch_sources(
        src_dir,
        Path(args.source_dir).expanduser().resolve() if args.source_dir else None,
        args.skip_download,
    )

    noto = load(sources["noto"])
    noto_cmap = set(noto.getBestCmap())
    log(f"Noto 源：{noto['maxp'].numGlyphs:,} 字形，UPM {noto['head'].unitsPerEm}")
    charset = resolve_charset(
        args.charset,
        Path(args.tgf_table).expanduser().resolve() if args.tgf_table else None,
        noto_cmap,
        build_dir,
        args.keep_build,
    )
    del noto

    noto_sub = subset_noto(sources["noto"], charset, build_dir / "NotoSansSC-subset.ttf", build_dir)
    noto_2048 = normalise_upem(noto_sub, build_dir / "NotoSansSC-subset-2048.ttf")
    # Inter 本身是 2048 UPM，仍然过一遍，防止上游换版本改了网格
    inter_2048 = normalise_upem(sources["inter"], build_dir / "InterVariable-2048.ttf")

    masters = make_masters(inter_2048, noto_2048, weights, masters_dir, build_dir)

    ds_path = build_dir / "chordweave.designspace"
    build_designspace(masters, weights, ds_path)
    vf = build_vf(ds_path, out)

    finish(vf, out, weights)

    if not args.keep_build:
        log("清理 build/（加 --keep-build 可保留母版）")
        shutil.rmtree(build_dir, ignore_errors=True)

    log(f"完成。自检：python3 {here / 'scripts' / 'check.py'} {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
