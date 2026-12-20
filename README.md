# Chordweave · 织弦黑体

**One variable font, one weight axis, Latin and Han that finally breathe together.**
Inter for the Latin, Noto Sans SC (Source Han Sans lineage) for the Han, merged and rebuilt as a real variable font with a single `wght` axis from 100 to 900.

![Chordweave weight sample](docs/Chordweave-VF-sample.png)

- **Family**: `Chordweave` / `织弦黑体`
- **File**: [`fonts/Chordweave-VF.ttf`](fonts/Chordweave-VF.ttf) · 17.5 MB · TrueType (`glyf` + `gvar`)
- **PostScript name**: `ChordweaveVF`
- **Version**: 1.101 (repository/docs); the font binary itself is still `1.100` — no glyph was touched in 1.101, see [CHANGELOG](CHANGELOG.md)
- **Axes**: `wght` 100–900 (default 400), 9 named instances, no other axes
- **License**: SIL Open Font License 1.1

[English](#english) · [简体中文](#简体中文)

## 仓库内容 / Repo layout

| 路径 / Path | 说明 / What |
| --- | --- |
| `fonts/Chordweave-VF.ttf` | 成品可变字体，17.5 MB · the shipping variable font |
| `docs/Chordweave-VF-sample.png` | 100/400/700/900 四档对比样张 · weight sample |
| `docs/preview.html` | 带字重滑杆的网页预览 · live weight-slider demo |
| `data/chordweave-unicodes.txt` | 精确字符集，11,823 个码位 · exact charset |
| `data/tgf-8105.txt` | 《通用规范汉字表》8,105 字码位表 · TGF codepoint table |
| `docs/字符覆盖核查.md` | 逐码位覆盖核查报告 · coverage audit |
| `scripts/build.py` | 从源字体重建的完整脚本 · full rebuild script |
| `scripts/check.py` | 成品自检 · sanity checks |
| `scripts/coverage.py` | 字符覆盖核查（目标 / 源 / 成品三方比对）· coverage audit script |
| `LICENSES/` | Inter 与 Noto Sans SC 的上游授权全文 · upstream OFL texts |
| `CHANGELOG.md` | 版本历史，含改名记录 · changelog incl. the rename |
| `发布到GitHub.md` | 发布步骤说明（中文）· publishing guide (Chinese) |

预览页需要本地起一个静态服务（`file://` 下字体多半加载不出来）：

```bash
python3 -m http.server 8000
# 打开 http://localhost:8000/docs/preview.html
```

---

## English

### What it is

Chordweave is a CJK + Latin variable typeface built by merging two variable sources:

| Script | Source | Version |
| --- | --- | --- |
| Latin, Greek, Cyrillic, symbols | [Inter](https://github.com/rsms/inter) Variable (`InterVariable.ttf`) | 4.001 (git-9221beed3) |
| Han, CJK punctuation | [Noto Sans SC](https://github.com/notofonts/noto-cjk) Variable (`NotoSansSC[wght].ttf`) | 2.004-H2 |

Both sources are variable fonts themselves. Nine static masters (100, 200, … 900) were generated from each, merged weight by weight, and then rebuilt into a single variable font with `fontTools.varLib`. The result is a genuine variable font: the weight slider drives outlines, not a switch between static instances.

Typical use: UI and body text where Chinese and Latin sit in the same line at any weight, from hairline headings to heavy posters, all from one ~17.5 MB file.

### Relationship to Sarasa Gothic

**Chordweave is not a variable version of Sarasa Gothic.** It is an independent rebuild that happens to use the same kind of pairing. No Sarasa file, glyph outline, name table, or build artifact was used.

For the record, Sarasa Gothic's Latin is **Inter** only in Sarasa Gothic and Sarasa UI; the monospaced branches (**Sarasa Mono, Term, Fixed**) use **Iosevka**. Upstream has never shipped a variable-weight Sarasa. So Chordweave is closer to "the variable axis Sarasa never had", built from the two upstream variable fonts directly.

### Character coverage

- **8,230 Han ideographs** — 7,957 in the URO, 77 in Ext-A, 36 in Ext-B, 44 in Ext-C, 8 in Ext-D, 108 in Ext-E — plus the 3 marks 々 〇 〻 (8,233 faces in total). That is exactly the union of 《通用规范汉字表》 (Table of General Standard Chinese Characters, 8,105 characters) and GB2312 (6,763 Han, 7,445 codepoints with symbols): 8,912 codepoints all present, **0 missing**. The source is Noto Sans SC Variable 2.004 (`NotoSansSC[wght].ttf`, cmap 30,890 codepoints) and every one of the 8,105 TGF characters has a non-empty outline in the shipped font. Verify any time with `python3 scripts/coverage.py`; the full audit is in [`docs/字符覆盖核查.md`](docs/字符覆盖核查.md).
- **CJK punctuation and fullwidth forms**: U+3000–303F, U+FE10–FE19, U+FE30–FE4F, U+FF00–FFEF, plus box drawing U+2500–257F.
- **Latin, Greek, Cyrillic, arrows, math and symbols**: Inter's full set (2,852 codepoints), including `cv01`–`cv14` character variants.
- **Duplicate codepoints** (681 of them, mostly ASCII and Western punctuation) always take the **Inter** glyph, so Latin keeps Inter's metrics and kerning.
- Total: **11,823 codepoints**, with both `cmap` format 4 and format 12 (the extension-B characters need the latter).
- Simplified Chinese only: no Traditional-only characters and no Japanese layout support. Noto Sans SC brings 170 kana along; they are not a supported Japanese set.

Exact charset: [`data/chordweave-unicodes.txt`](data/chordweave-unicodes.txt) (one `U+XXXX` per line, exported from the shipping cmap).

### Known limitations

- **`opsz` is gone**, pinned at 14. There is no Display optical size for poster-scale headlines; Inter's optical sizing axis was dropped during the merge.
- **No italic.** Neither source has a real Han italic, so no oblique was faked.
- **The CJK side has no OpenType layout tables.** No vertical `vert`, no proportional punctuation `palt`/`halt`, no `locl` regional variants. Inter's `GSUB`/`GPOS` are kept, so Latin kerning is intact; there is no extra kerning between Han characters.
- **No missing TGF characters.** An earlier draft of this document claimed 16 rare characters were absent from the source font; that was a counting error and is retracted. All 8,105 characters are covered — see [`docs/字符覆盖核查.md`](docs/字符覆盖核查.md).
- **Han hinting was stripped** (Inter never had hinting). Windows GDI may look slightly soft at small sizes; a `gasp` table asks for grayscale antialiasing instead.

### Install

- **Windows**: double-click the TTF, then *Install*. The family appears as `Chordweave` (Chinese systems show 织弦黑体) with a 100–900 weight slider.
- **macOS**: double-click and add it in Font Book. Family `Chordweave`, weights Thin…Black.
- **Linux**: copy to `~/.local/share/fonts/` and run `fc-cache -fv`; verify with `fc-list | grep -i chordweave`.
- **Android**: import through a font manager or your ROM's font settings.

### Web usage

```css
@font-face {
  font-family: "Chordweave";
  src: url("/fonts/Chordweave-VF.ttf") format("truetype-variations");
  font-weight: 100 900;   /* required: declare the whole range or the axis is ignored */
  font-style: normal;
  font-display: swap;
}

body {
  font-family: "Chordweave", "织弦黑体", system-ui, sans-serif;
}

h1 { font-weight: 700; }   /* no second file needed */
```

For production, compress to WOFF2 (about 7–8 MB):

```bash
python3 -m fontTools.ttLib.woff2 compress fonts/Chordweave-VF.ttf
```

Converted WOFF2 files are build output and are gitignored; attach them to a release instead of committing them.

### Build from source

Requirements: Python 3.9+, `fonttools` (validated on 4.69.1), `brotli` for WOFF2.

```bash
python3 -m venv .venv && . .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python3 scripts/build.py            # download → masters → merge → varLib → name/STAT → fonts/
python3 scripts/check.py            # read the result back and print a report
python3 scripts/coverage.py         # target vs source vs product, codepoint by codepoint
```

`build.py` is re-runnable and parameterised:

```bash
python3 scripts/build.py --help
python3 scripts/build.py --charset data/chordweave-unicodes.txt --out fonts/Chordweave-VF.ttf
python3 scripts/build.py --weights 100,400,900 --keep-build   # quick 3-master experiment
```

Pipeline, in order:

1. **Download** `InterVariable.ttf` (4.001) and `NotoSansSC[wght].ttf` (2.004) into `build/src/`, cached between runs. `--source-dir` points at a local folder instead.
2. **Subset Noto** to the charset, keep `wght` + `gvar`, drop hinting and the CJK layout tables (`GSUB`/`GPOS`/`GDEF`/`BASE`/`vhea`/`vmtx`), then scale UPM 1000 → 2048 so both sources share one em grid.
3. **Instance** both sources at 100/200/…/900. Inter's `opsz` is pinned at 14 first, then dropped.
4. **Merge** each weight with `fontTools.merge` → `build/masters/m100.ttf` … `m900.ttf`. Every master ends up with the same 11,908 glyphs in the same order, which `varLib` requires.
5. **Rebuild** with `varLib.build` over a generated designspace with nine sources on one `wght` axis → 100–900, default 400.
6. **Rewrite metadata**: bilingual `name` table, nine `fvar` instances, a `STAT` table with the weight axis and named values, `OS/2` (`usWeightClass` 400, `fsSelection` REGULAR, vendor `CHWV`), `head.macStyle = 0`, and a `gasp` table.
7. **Write** `fonts/Chordweave-VF.ttf`. Size breakdown: `gvar` ≈ 14.4 MB, `glyf` ≈ 2.8 MB, the rest is tables.

The full build takes roughly ten to twenty minutes and several GB of scratch space; `--keep-build` keeps the masters for inspection. `scripts/check.py` prints the axis, instances, name fields, glyph count and scans for retired names, and exits non-zero if any old name survives.

### License

- Inter: SIL OFL 1.1, Copyright 2016 The Inter Project Authors.
- Noto Sans SC / Source Han Sans: SIL OFL 1.1, Copyright 2014-2021 Adobe, with Reserved Font Name 'Source'. Noto is a trademark of Google.
- **This font is a Modified Version** of both and is released under SIL OFL 1.1 as well. The full upstream license texts are kept verbatim in [`LICENSES/LICENSE-Inter.txt`](LICENSES/LICENSE-Inter.txt) and [`LICENSES/LICENSE-Noto-Sans-SC.txt`](LICENSES/LICENSE-Noto-Sans-SC.txt); the repository-wide [`LICENSE`](LICENSE) carries the same OFL 1.1 text.
- Per OFL's Reserved Font Name clause, the modified version is renamed **Chordweave / 织弦黑体** and does not use the reserved name 'Source'. All upstream copyright notices are retained unchanged in the `name` table (IDs 0 and 13) and in `LICENSE`.
- **The font files may not be sold on their own.** They can be bundled, embedded and redistributed with software, and any derivative must stay under OFL 1.1.
- Not affiliated with, endorsed by, or sponsored by the Inter project, Google, or Adobe.

---

## 简体中文

### 这是什么

织弦黑体（Chordweave）是一款中英混排的可变字体，由两个可变源字体合并重建而来：

| 用途 | 源字体 | 版本 |
| --- | --- | --- |
| 拉丁、希腊、西里尔、符号 | [Inter](https://github.com/rsms/inter) Variable（`InterVariable.ttf`） | 4.001 (git-9221beed3) |
| 汉字、中文标点 | [Noto Sans SC](https://github.com/notofonts/noto-cjk) Variable（`NotoSansSC[wght].ttf`，与思源黑体同源） | 2.004-H2 |

两个源本身就是可变字体。各取九档静态母版（100、200……900），逐档合并后用 `fontTools.varLib` 重建成一个只有 `wght` 轴（100–900）的可变字体。它是真正的可变字体：拖动字重滑杆会连续驱动轮廓，不是几个静态字重之间的切换。

适用场景：中英同行的界面和正文，从极细的标题到极粗的海报，一个约 17.5 MB 的文件全部搞定。

### 与更纱黑体的关系

**织弦黑体不是更纱黑体的可变版**，而是独立重制，只是恰好沿用了同一种搭配思路。整个项目没有使用更纱黑体的任何文件、字形轮廓、名称表或构建产物。

顺带澄清一个常见误解：更纱黑体里西文用 **Inter** 的只有 **Sarasa Gothic** 和 **Sarasa UI**；等宽的 **Sarasa Mono / Term / Fixed** 用的是 **Iosevka**。上游从未发布过可变字重的更纱黑体。所以织弦黑体更准确的说法是「更纱黑体从未有过的可变轴」，直接由两个上游可变字体合成。

### 字符覆盖

- **汉字 8,230 个**：基本区 7,957、扩展 A 区 77、扩展 B 区 36、扩展 C 区 44、扩展 D 区 8、扩展 E 区 108，另含 々 〇 〻 三个记号（合计 8,233 个字面）。这正是《通用规范汉字表》（8,105 字）与 GB2312（6,763 汉字，含符号共 7,445 码位）的并集：8,912 个码位**全部命中，缺 0**。源字体是 Noto Sans SC 可变版 2.004（`NotoSansSC[wght].ttf`，cmap 30,890 个码位），通规那 8,105 个字在成品里每个都有非空轮廓。随时可用 `python3 scripts/coverage.py` 复核，完整核查见 [`docs/字符覆盖核查.md`](docs/字符覆盖核查.md)。
- **中文标点与全角符号**：U+3000–303F、U+FE10–FE19、U+FE30–FE4F、U+FF00–FFEF，另加制表符 U+2500–257F。
- **拉丁、希腊、西里尔、箭头、数学符号**：Inter 全量字符集（2,852 个码位），含 `cv01`–`cv14` 字符变体。
- **重复码位**（681 个，主要是 ASCII 和西文标点）一律取 **Inter** 的字形，保证西文的步进和字距与 Inter 一致。
- 合计 **11,823 个码位**，`cmap` 同时有 format 4 与 format 12（扩展 B 区汉字靠后者）。
- 仅简体覆盖，不含繁体专用字，也没有日文排版支持；随 Noto 源带入 170 个假名，但不构成日文字符集。

精确字符表见 [`data/chordweave-unicodes.txt`](data/chordweave-unicodes.txt)（每行一个 `U+XXXX`，由成品 cmap 导出）。

### 已知局限

- **`opsz` 轴已丢弃**，固定在 14。想要海报级大字的 Inter Display 光学尺寸就没有了。
- **没有斜体**。两个源里都没有真正的汉字斜体，也没有用倾斜来伪造。
- **中文侧没有 OpenType 排版表**：没有竖排 `vert`，没有 `palt` / `halt` 比例标点，也没有 `locl` 地区变体。Inter 的 `GSUB` / `GPOS` 保留，西文字距正常；汉字之间没有额外字距（汉字本来就等宽，影响很小）。
- **没有缺字。** 早先版本文档里写的「源字体缺 16 个罕见字」是统计错误，已撤回：通规 8,105 字一个不缺，扩展 B 区那 36 字也全在，详见 [`docs/字符覆盖核查.md`](docs/字符覆盖核查.md)。
- **汉字去掉了 hinting**（Inter 本来也没有），Windows GDI 下小字号可能略软，字体里写了 `gasp` 让系统走灰度抗锯齿。

### 安装

- **Windows**：双击 TTF 后点「安装」，字体列表里是 `Chordweave`（中文系统显示「织弦黑体」），字重 100–900 连续可调。
- **macOS**：双击用「字体册」安装，族名 `Chordweave`，字重下拉是 Thin…Black。
- **Linux**：放进 `~/.local/share/fonts/`，执行 `fc-cache -fv`，用 `fc-list | grep -i chordweave` 确认。
- **Android**：用字体管理器导入，或走系统的字体设置。

### 网页用法

```css
@font-face {
  font-family: "Chordweave";
  src: url("/fonts/Chordweave-VF.ttf") format("truetype-variations");
  font-weight: 100 900;   /* 关键：声明整个区间，浏览器才会用可变轴 */
  font-style: normal;
  font-display: swap;
}

body {
  font-family: "Chordweave", "织弦黑体", system-ui, sans-serif;
}

h1 { font-weight: 700; }   /* 直接写字重，不用再加载别的文件 */
```

上线前建议转成 WOFF2（约 7–8 MB）：

```bash
python3 -m fontTools.ttLib.woff2 compress fonts/Chordweave-VF.ttf
```

WOFF2 属于构建产物，已在 `.gitignore` 里；需要分发就挂到 Release，别提交进仓库。

### 从源码构建

需要 Python 3.9+、`fonttools`（在 4.69.1 上验证）、转 WOFF2 时另需 `brotli`。

```bash
python3 -m venv .venv && . .venv/bin/activate    # Windows 用 .venv\Scripts\activate
pip install -r requirements.txt

python3 scripts/build.py            # 下载 → 母版 → 合并 → varLib → 名称/STAT → fonts/
python3 scripts/check.py            # 读回成品，打印自检报告
python3 scripts/coverage.py         # 目标 / 源 / 成品三方逐码位核查
```

`build.py` 可重复运行，参数可改：

```bash
python3 scripts/build.py --help
python3 scripts/build.py --charset data/chordweave-unicodes.txt --out fonts/Chordweave-VF.ttf
python3 scripts/build.py --weights 100,400,900 --keep-build   # 三档快速试验
```

构建流程：

1. **下载** `InterVariable.ttf`（4.001）与 `NotoSansSC[wght].ttf`（2.004）到 `build/src/`，已有就复用；也可以 `--source-dir` 指向本地目录。
2. **子集化 Noto**：按字符表裁剪，保留 `wght` 与 `gvar`，去掉 hinting 和中文侧排版表（`GSUB`/`GPOS`/`GDEF`/`BASE`/`vhea`/`vmtx`），再把 UPM 从 1000 放大到 2048，与 Inter 共用同一 em 网格。
3. **实例化**两个源，各出 100/200/…/900 九档；Inter 先把 `opsz` 固定在 14，随后丢弃该轴。
4. **合并**：每档用 `fontTools.merge` 合成一个静态母版，得到 `build/masters/m100.ttf` … `m900.ttf`，各 11,908 字形、字形顺序完全一致（`varLib` 的硬性要求）。
5. **重建**：生成只含 `wght` 轴的 designspace（九档母版，默认 400），用 `varLib.build` 输出 100–900 的可变字体。
6. **重写元数据**：双语 `name` 表、九个 `fvar` 实例、`STAT`（字重轴与九个命名值）、`OS/2`（`usWeightClass` 400、`fsSelection` REGULAR、厂商码 `CHWV`）、`head.macStyle = 0`，并写入 `gasp`。
7. **输出** `fonts/Chordweave-VF.ttf`。体积构成：`gvar` 约 14.4 MB，`glyf` 约 2.8 MB，其余是表结构。

完整构建大约十几分钟，需要几个 GB 临时空间；加 `--keep-build` 可保留母版用于比对。`scripts/check.py` 会打印轴与范围、实例名、name 关键字段、字形数量，并扫描旧名，发现残留会以非零状态退出。

### 授权

- Inter：SIL OFL 1.1，Copyright 2016 The Inter Project Authors。
- Noto Sans SC / 思源黑体：SIL OFL 1.1，Copyright 2014-2021 Adobe，保留字体名 'Source'；Noto 是 Google 的商标。
- **本字体是两者的修改版**，同样以 SIL OFL 1.1 发布。两份上游授权全文原样保存在 [`LICENSES/LICENSE-Inter.txt`](LICENSES/LICENSE-Inter.txt) 与 [`LICENSES/LICENSE-Noto-Sans-SC.txt`](LICENSES/LICENSE-Noto-Sans-SC.txt)，仓库级 [`LICENSE`](LICENSE) 也是同一份 OFL 1.1 全文。
- 按 OFL 的保留字体名条款，修改版改名为 **Chordweave / 织弦黑体**，未沿用 'Source' 等保留名。所有上游版权声明原样保留在字体 `name` 表（ID 0、13）与 `LICENSE` 中。
- **不得单独售卖字体文件**；可以随软件打包、嵌入和再分发，衍生物必须继续使用 OFL 1.1。
- 与 Inter 项目、Google、Adobe 均无隶属或背书关系。
