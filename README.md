# Chordweave · 织弦黑体

**Four variable fonts, one weight axis, Latin and Han that finally breathe together.**
Inter for the Latin, Noto Sans SC / TC / JP (Source Han Sans lineage) for the Han, merged and rebuilt as real variable fonts with a single `wght` axis from 100 to 900.

| 文件 / File | 家族 / Family | 汉字底 / Han source | 怎么写 / Glyph standard | 体积 / Size |
| --- | --- | --- | --- | --- |
| [`fonts/Chordweave-VF.ttf`](fonts/Chordweave-VF.ttf) | `Chordweave` / 织弦黑体 | Noto Sans SC（SC → TC → JP 补缺） | 简体优先的超集，繁日字的写法不做区分 | **27,423,248 B** (26.2 MB) |
| [`fonts/ChordweaveSC-VF.ttf`](fonts/ChordweaveSC-VF.ttf) | `Chordweave` / 织弦黑体 | Noto Sans SC | 简体标准（= v1.101 原文件，二进制未动） | **18,374,928 B** (17.5 MB) |
| [`fonts/ChordweaveTC-VF.ttf`](fonts/ChordweaveTC-VF.ttf) | `Chordweave TC` / 织弦黑体 繁体 | Noto Sans TC | 台湾标准繁体 | **13,454,488 B** (12.8 MB) |
| [`fonts/ChordweaveJP-VF.ttf`](fonts/ChordweaveJP-VF.ttf) | `Chordweave JP` / 织弦黑体 日文 | Noto Sans JP | 日文标准（含全套假名） | **15,335,056 B** (14.6 MB) |

四份都是单一 `wght` 轴 100–900、默认 400、九个命名实例（中英双语）、`STAT` 齐全、`glyf` + `gvar`（无 CFF2）、UPM 2048。

![Chordweave superset sample](docs/Chordweave-superset-sample.png)

## v1.300：七档静态字重 + 可变版

四个家族（超集 Chordweave、Chordweave SC、Chordweave TC、Chordweave JP）现在每个都提供 **7 个静态字重 + 1 个可变版**：

| 字重 | usWeightClass | 文件后缀 |
| --- | --- | --- |
| Thin 极细 | 100 | `-Thin.ttf` |
| ExtraLight | 200 | `-ExtraLight.ttf` |
| Light | 300 | `-Light.ttf` |
| Regular | 400 | `-Regular.ttf` |
| Medium | 500 | `-Medium.ttf` |
| Bold | 700 | `-Bold.ttf` |
| Black 极粗 | 900 | `-Black.ttf` |

可变版保持单一 `wght` 轴 **100–900**，默认 400，与静态档一一对应。

对照更纱黑体（Sarasa Gothic）：它也是「多个命名字重 + 可变版」的发布形态。本版采用上述 7 档，并按需求明确补上极细 Thin 100 与极粗 Black 900，不是只改名称，100 与 900 都是从可变母版真实实例化出来的轮廓。

### 静态版已去重叠，修复 WPS 渐变空心

v1.200 及更早版本保留了 Noto 源字形的重叠轮廓（横和竖是两条独立的框）。正常非零环绕填充看不出来，但 **WPS 给文字上渐变时会换填充规则，交叠处就被镂空**；描边、阴影、布尔运算、激光切割也会踩同一个坑。

v1.300 的 **全部 28 个静态实例**都用 pathops `removeOverlaps` 合并了相交轮廓，并做了去重叠后的幂等复查与逐字重墨水面积检查。

**可变版保留原始轮廓**：去重叠会改变各母版的点数与点序，破坏 `gvar` 插值对齐，目前没有安全的逐母版对齐方案，所以可变版不做这件事，以免交付插值散架的字体。**要在 WPS 里用渐变，请装静态版。**

### 下载

每个家族一个压缩包，内含 7 个静态字重；可变版单独提供。

| 家族 | 静态字重包 | 可变版 |
| --- | --- | --- |
| 超集 Chordweave | `Chordweave-static-v1.300.zip` | `Chordweave-VF.ttf` |
| 简体 SC | `ChordweaveSC-static-v1.300.zip` | `ChordweaveSC-VF.ttf` |
| 繁体 TC | `ChordweaveTC-static-v1.300.zip` | `ChordweaveTC-VF.ttf` |
| 日文 JP | `ChordweaveJP-static-v1.300.zip` | `ChordweaveJP-VF.ttf` |

文件命名示例：超集 `Chordweave-Thin.ttf`，简体 `ChordweaveSC-Black.ttf`，繁体 `ChordweaveTC-Medium.ttf`，日文 `ChordweaveJP-Light.ttf`。

**静态版与可变版不要同家族混装**：两者家族名相同，同时安装会让部分应用的字体列表和字重匹配变乱。要用可变就装可变，要用 WPS 渐变就装该家族的 7 个静态。

### 安装后怎么选字重

支持完整字重列表的应用（WPS、Word、Photoshop、Figma、CSS）里直接选 Thin / Black 等名称；CSS 用 `font-weight: 100` 到 `900`。只支持「常规 / 加粗」两档的老应用会按 legacy 家族名显示成 `Chordweave Thin`、`Chordweave Light` 这样的独立条目，这是正常的 legacy 命名回退。

字形覆盖与简繁日写法局限与 v1.200 相同，见下方说明和 `docs/日文与繁体覆盖核查.md`。

---

## 四份怎么选

- **只排简体中文** → `Chordweave-VF.ttf`（超集，字符最多）或 `ChordweaveSC-VF.ttf`（体积小 9 MB，字符集正好是简体常用范围）。两个文件同族名、同 PS 名，**只能装一个**。
- **要排繁体中文** → `ChordweaveTC-VF.ttf`。Big5 常用 5,401 字全中，`裡臺灣們個這麼說來時開關後髮乾鬥麗龍龜鬱` 全是台湾标准写法。
- **要排日文** → `ChordweaveJP-VF.ttf`。JIS X 0208 汉字 6,356 字全中，平假名 / 片假名 / ー / ゝゞヽヾ / ㇰ–ㇿ 共 204 个全中，假名字形与日文版一致。
- **简繁日混排、就想要一份不掉字** → 超集。代价见下。

### 局限（直说）

- **超集（以及简体版）的繁体和日文会沿用简体写法。** 一个码位只能挂一个字形，所以超集里 Big5 常用的 3,185 / 5,401 字（59.0%）、JIS 汉字的 5,621 / 6,356 字（88.4%）是简体轮廓。扫一眼能看出来（`骨` 的框内开口方向、`直` 的竖、`今` 的末笔），**不适合当纯繁体或纯日文字体交付**。超集只解决「有没有字」。
- **TC / JP 版是独立家族**，与简体版并列安装、各自单独选字，不能靠一个字族名自动切换写法。
- **三份都不含丝韩文**，也没有竖排 `vert`、比例标点 `palt`/`halt`、地区字形 `locl`；汉字之间无额外字距。
- 三份都没有斜体，`opsz` 轴已丢弃（固定在 14）。
- 共同缺的 14 个码位：`U+2E9A`、`U+2EF4–U+2EFF`（部首补充，三份源都没有）、`U+2252 ≒`。

完整核查（含 96 px 逐字字形差异统计、fontTools 原始输出）见 [`docs/日文与繁体覆盖核查.md`](docs/日文与繁体覆盖核查.md)。

## 四份样张

| 简体 SC | 繁体 TC |
| --- | --- |
| ![SC](docs/Chordweave-sc-sample.png) | ![TC](docs/Chordweave-tc-sample.png) |

| 日文 JP | 超集 |
| --- | --- |
| ![JP](docs/Chordweave-jp-sample.png) | ![Superset](docs/Chordweave-superset-sample.png) |

## 仓库内容 / Repo layout

| 路径 / Path | 说明 / What |
| --- | --- |
| `fonts/*.ttf` | 四份成品可变字体 · the four shipping variable fonts |
| `docs/Chordweave-*-sample.png` | 四份样张 · per-variant weight samples |
| `docs/preview.html` | 带字重滑杆的网页预览 · live weight-slider demo |
| `docs/日文与繁体覆盖核查.md` | 假名 / JIS / Big5 覆盖与字形差异核查 · kana, JIS and Big5 audit |
| `docs/字符覆盖核查.md` | 简体字符集逐码位核查（SC 版）· codepoint audit for the SC build |
| `data/chordweave-unicodes.txt` | 简体版字符集，11,823 个码位 · SC charset |
| `data/tgf-8105.txt` | 《通用规范汉字表》8,105 字码位表 · TGF table |
| `scripts/build.py` | 从源字体重建的完整脚本 · rebuild script |
| `scripts/check.py` · `scripts/coverage.py` | 成品自检与覆盖核查 · sanity checks and coverage audit |
| `LICENSES/` | Inter、Noto Sans SC/TC/JP 的上游授权全文 · upstream OFL texts |
| `CHANGELOG.md` | 版本历史 · changelog |

预览页需要本地起一个静态服务（`file://` 下字体多半加载不出来）：

```bash
python3 -m http.server 8000
# 打开 http://localhost:8000/docs/preview.html
```

---

## English

### What it is

Chordweave is a CJK + Latin variable typeface family built by merging variable sources:

| Script | Source | Version |
| --- | --- | --- |
| Latin, Greek, Cyrillic, symbols | [Inter](https://github.com/rsms/inter) Variable (`InterVariable.ttf`) | 4.001 (git-9221beed3) |
| Han (superset, SC) | [Noto Sans SC](https://github.com/notofonts/noto-cjk) Variable | 2.004 |
| Han (traditional) | [Noto Sans TC](https://github.com/notofonts/noto-cjk) Variable | 2.004 |
| Han (Japanese) | [Noto Sans JP](https://github.com/notofonts/noto-cjk) Variable | 2.004 |

Nine masters (100, 200, … 900) are instantiated from each source, merged weight by weight, and rebuilt into a variable font with `fontTools.varLib`. The weight slider drives outlines, not a switch between static instances.

### Which file to pick

- **Simplified Chinese only**: `Chordweave-VF.ttf` (superset) or `ChordweaveSC-VF.ttf` (9 MB smaller, SC charset only). Both carry the same family and PostScript name, so install one, not both.
- **Traditional Chinese**: `ChordweaveTC-VF.ttf`. Taiwan standard glyphs, all 5,401 common Big5 characters.
- **Japanese**: `ChordweaveJP-VF.ttf`. All 6,356 JIS X 0208 Han characters and 204 kana, with Japanese glyph shapes.
- **Mixed SC/TC/JP without dropped characters**: the superset, with the caveat below.

### The one caveat that matters

A codepoint can only map to one glyph, so in the superset (and in the v1.101 SC build) traditional and Japanese text renders with **simplified shapes**: 3,185 of 5,401 common Big5 characters (59.0%) and 5,621 of 6,356 JIS characters (88.4%) differ from the TC/JP sources. The superset solves *presence*, not *shape*. For publication-grade traditional or Japanese typography use the TC / JP cuts.

### Character coverage

| File | Codepoints in `cmap` | Han / kana target | Missing | Glyphs |
| --- | --- | --- | --- | --- |
| Superset | 15,329 | SC ∪ TC ∪ JP | 0 | 16,214 |
| SC | 11,823 | TGF 8,105 ∪ GB2312 (8,912 codepoints) | 0 | 11,908 |
| TC | 8,977 | 5,853 (Big5 common 5,401 + 常用國字標準字體表) | 0 | 8,978 |
| JP | 10,150 | 7,211 (JIS X 0208 6,879 + kana 204 + radicals) | 0 | 10,323 |

Shared limits: 14 codepoints absent from every Noto source (`U+2E9A`, `U+2EF4–U+2EFF`, `U+2252 ≒`); no Hangul; no italic; `opsz` dropped.

### Install

- **Windows**: double-click the TTF and choose *Install*. TC and JP appear as separate families (`Chordweave TC`, `Chordweave JP`).
- **macOS**: add in Font Book.
- **Linux**: copy to `~/.local/share/fonts/` and run `fc-cache -fv`; check with `fc-list | grep -i chordweave`.
- **Android**: import with a font manager or your ROM's font settings.

### Web usage

```css
@font-face {
  font-family: "Chordweave TC";
  src: url("/fonts/ChordweaveTC-VF.ttf") format("truetype-variations");
  font-weight: 100 900;   /* required: declare the whole range or the axis is ignored */
  font-display: swap;
}

body:lang(zh-Hant) { font-family: "Chordweave TC", system-ui, sans-serif; }
body:lang(zh-Hans) { font-family: "Chordweave", system-ui, sans-serif; }
```

For production, compress to WOFF2 first:

```bash
python3 -m fontTools.ttLib.woff2 compress fonts/ChordweaveTC-VF.ttf
```

### Variable-axis accuracy

Instantiating each font at `wght=700` and comparing every outline point against the m700 master used to build it (UPM 2048):

| File | Max deviation | Glyphs over 0.8 units |
| --- | --- | --- |
| Superset | 0.508 | 0 |
| TC | 0.507 | 0 |
| JP | 0.507 | 0 |

The three new builds are produced with `varLib.build(optimize=False)`; the default gvar optimisation rounded intermediate deltas and had pushed the worst glyph to 1.464 units. The 0.8 threshold was not relaxed.

### Build from source

Requirements: Python 3.9+, `fonttools` (validated on 4.69.1), `brotli` for WOFF2.

```bash
python3 -m venv .venv && . .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python3 scripts/build.py            # download → masters → merge → varLib → name/STAT → fonts/
python3 scripts/check.py            # read the result back
python3 scripts/coverage.py         # codepoint-by-codepoint audit
```

The TC and JP cuts use the same pipeline with `NotoSansTC[wght].ttf` / `NotoSansJP[wght].ttf` as the Han source and their own charset files; `varLib.build(optimize=False)` keeps the 700 instantiation within 0.51 units of the master.

### License

- Inter: SIL OFL 1.1, Copyright 2016 The Inter Project Authors.
- Noto Sans SC / TC / JP (Source Han Sans lineage): SIL OFL 1.1, Copyright 2014-2021 Adobe, with Reserved Font Name 'Source'. Noto is a trademark of Google.
- **These fonts are Modified Versions** and are released under SIL OFL 1.1. Upstream license texts are kept verbatim in [`LICENSES/`](LICENSES): `LICENSE-Inter.txt`, `LICENSE-Noto-Sans-SC.txt`, `LICENSE-Noto-Sans-TC.txt`, `LICENSE-Noto-Sans-JP.txt`.
- Per OFL's Reserved Font Name clause the modified versions are renamed **Chordweave / 织弦黑体**, **Chordweave TC / 织弦黑体 繁体**, **Chordweave JP / 织弦黑体 日文**, and do not use the reserved name 'Source'. Upstream copyright notices are retained unchanged in the `name` table (IDs 0 and 13) and in `LICENSE`.
- **The font files may not be sold on their own.** They can be bundled, embedded and redistributed with software; derivatives must stay under OFL 1.1.
- Not affiliated with, endorsed by, or sponsored by the Inter project, Google, or Adobe.

---

## 简体中文

### 这是什么

织弦黑体（Chordweave）是一组中英混排的可变字体，由多个可变源字体合并重建而来：

| 用途 | 源字体 | 版本 |
| --- | --- | --- |
| 拉丁、希腊、西里尔、符号 | [Inter](https://github.com/rsms/inter) Variable | 4.001 |
| 汉字（简体 / 超集） | [Noto Sans SC](https://github.com/notofonts/noto-cjk) Variable | 2.004 |
| 汉字（繁体） | [Noto Sans TC](https://github.com/notofonts/noto-cjk) Variable | 2.004 |
| 汉字（日文） | [Noto Sans JP](https://github.com/notofonts/noto-cjk) Variable | 2.004 |

每个源各取九档静态母版（100、200……900），逐档合并后用 `fontTools.varLib` 重建成只有 `wght` 轴（100–900）的可变字体。拖动字重滑杆会连续驱动轮廓，不是静态字重之间的切换。

### 字符覆盖

| 文件 | `cmap` 码位 | 汉字 / 假名目标 | 缺 | 字形数 |
| --- | --- | --- | --- | --- |
| 超集 | 15,329 | 简 ∪ 繁 ∪ 日 | 0 | 16,214 |
| 简体 | 11,823 | 通规 8,105 ∪ GB2312（8,912 码位） | 0 | 11,908 |
| 繁体 | 8,977 | 5,853（Big5 常用 5,401 + 常用國字標準字體表） | 0 | 8,978 |
| 日文 | 10,150 | 7,211（JIS X 0208 6,879 + 假名 204 + 部首） | 0 | 10,323 |

- 假名：平假名 86、片假名 90、ー、ゝゞヽヾ、ㇰ–ㇿ，共 204 个全中；与日文版逐字光栅比对只有 1 个形状不同。
- 繁体：Big5 常用 5,401 全中，19 个典型繁体字（裡臺灣們個這麼說來時開關後髮乾鬥麗龍龜鬱）全在。
- 日文：JIS X 0208 汉字 6,356 全中。
- 共同缺 14 个码位：`U+2E9A`、`U+2EF4–U+2EFF`、`U+2252 ≒`。
- 不含韩文；无斜体；`opsz` 已丢弃。

### 安装

- **Windows**：双击 TTF 后点「安装」。TC / JP 以独立家族出现（`Chordweave TC`、`Chordweave JP`）。
- **macOS**：双击用「字体册」安装。
- **Linux**：放进 `~/.local/share/fonts/`，执行 `fc-cache -fv`，用 `fc-list | grep -i chordweave` 确认。
- **Android**：用字体管理器导入，或走系统的字体设置。

### 网页用法

```css
@font-face {
  font-family: "Chordweave TC";
  src: url("/fonts/ChordweaveTC-VF.ttf") format("truetype-variations");
  font-weight: 100 900;   /* 关键：声明整个区间，浏览器才会用可变轴 */
  font-display: swap;
}

h1 { font-weight: 700; }   /* 直接写字重，不用再加载别的文件 */
```

上线前建议转成 WOFF2：

```bash
python3 -m fontTools.ttLib.woff2 compress fonts/ChordweaveTC-VF.ttf
```

### 与更纱黑体的关系

**织弦黑体不是更纱黑体的可变版**，而是独立重制，只是恰好沿用了同一种搭配思路。整个项目没有使用更纱黑体的任何文件、字形轮廓、名称表或构建产物。更纱黑体里西文用 Inter 的只有 Sarasa Gothic 与 Sarasa UI（等宽支系用 Iosevka），上游从未发布可变字重的更纱黑体。

### 授权

- Inter：SIL OFL 1.1，Copyright 2016 The Inter Project Authors。
- Noto Sans SC / TC / JP（思源黑体同源）：SIL OFL 1.1，Copyright 2014-2021 Adobe，保留字体名 'Source'；Noto 是 Google 的商标。
- **本字体是以上源字体的修改版**，同样以 SIL OFL 1.1 发布。四份上游授权全文原样保存在 [`LICENSES/`](LICENSES)：`LICENSE-Inter.txt`、`LICENSE-Noto-Sans-SC.txt`、`LICENSE-Noto-Sans-TC.txt`、`LICENSE-Noto-Sans-JP.txt`。
- 按 OFL 的保留字体名条款，修改版改名为 **Chordweave / 织弦黑体**、**Chordweave TC / 织弦黑体 繁体**、**Chordweave JP / 织弦黑体 日文**，未沿用 'Source' 等保留名。所有上游版权声明原样保留在字体 `name` 表（ID 0、13）与 `LICENSE` 中。
- **不得单独售卖字体文件**；可以随软件打包、嵌入和再分发，衍生物必须继续使用 OFL 1.1。
- 与 Inter 项目、Google、Adobe 均无隶属或背书关系。
