# 发布到 GitHub

这份说明只管一件事：把当前目录（`chordweave/`）推上 GitHub。
**包里没有配置任何 git remote，也没有任何账号信息**，推送目标由你自己选。

目录结构先确认一下：

```
chordweave/
├── README.md                  # 中英双语说明
├── LICENSE                    # OFL 1.1 全文
├── CHANGELOG.md
├── 发布到GitHub.md            # 本文件
├── fonts/Chordweave-VF.ttf    # 17.5 MB 成品
├── docs/Chordweave-VF-sample.png
├── docs/preview.html          # 可拖字重滑杆的预览页
├── LICENSES/                  # 两份上游授权原文
├── data/chordweave-unicodes.txt
├── scripts/build.py
├── scripts/check.py
├── requirements.txt
└── .gitignore
```

---

## 路径 A：先建仓库，再用命令行推送（推荐）

适合想保留提交历史、以后继续改字体的人。需要本机装好 git。

### 1. 在网页上建一个空仓库

打开 <https://github.com/new>：

- **Repository name**：`chordweave`
- **Description**：`Inter + Noto Sans SC merged into one variable font · 织弦黑体`
- **Public**
- **不要**勾选 “Add a README file”“Add .gitignore”“Choose a license”，否则远端会先有一个提交，push 时要先 pull，容易卡住。

### 2. 本地初始化并提交

```bash
cd chordweave

git init
git add .
git commit -m "Chordweave v1.101: coverage audit, corrected Han count (8,230)"
git branch -M main
```

确认提交里没有多余东西（`build/`、`*.woff2` 应该被忽略）：

```bash
git status --short          # 应该是空的
git ls-files | wc -l        # 大约 12 个文件
```

### 3. 关联远端并推送

把 `<你的GitHub用户名>` 换成你自己的：

```bash
git remote add origin https://github.com/<你的GitHub用户名>/chordweave.git
git push -u origin main
```

认证方式三选一：

- **HTTPS + PAT**：密码栏填 Personal Access Token（`repo` 权限），不是账号密码。
- **SSH**：`git remote set-url origin git@github.com:<用户名>/chordweave.git`，前提是已经上传过公钥。
- **GitHub CLI**：`gh repo create chordweave --public --source=. --push`，一条命令搞定建仓加推送。

> 不要用 `git config --global user.name` 里带真实姓名的方式提交，除非你本来就打算公开。
> 提交邮箱建议用 GitHub 提供的 `@users.noreply.github.com` 地址。

---

## 路径 B：纯网页上传（不装 git）

适合只想把文件放上去的人。

1. 建仓库同上（这次可以勾 “Add a README file”，也可以不勾）。
2. 进入仓库，点 **Add file → Upload files**。
3. 把 `chordweave/` 里的文件拖进去。**目录结构要手动保留**：先在网页上建 `fonts/`、`docs/`、`scripts/`、`data/`、`LICENSES/` 这几个文件夹，或者直接拖整个文件夹（Chrome / Edge 支持拖文件夹）。
4. 提交信息写 `Chordweave v1.101`，点 **Commit changes**。

限制：网页上传单个文件上限 **25 MB**，`Chordweave-VF.ttf` 是 17.5 MB，能传；
但如果以后字体涨到 25 MB 以上，就得走命令行或 Git LFS。

---

## 大文件说明（17.5 MB 会不会有问题）

不会有问题：

| 限制 | 数值 | 这个仓库 |
| --- | --- | --- |
| 单文件硬上限 | 100 MB | 17.5 MB，远低于 |
| 单文件警告线 | 50 MB | 未触及 |
| 仓库建议体积 | < 1 GB | 约 18 MB |

**现在不需要 Git LFS。** 以后如果字体涨过 100 MB（比如加进全套繁体、日文、韩文），再迁到 LFS：

```bash
git lfs install
git lfs track "*.ttf"
git add .gitattributes
git add fonts/Chordweave-VF.ttf
git commit -m "Track fonts with Git LFS"
git push
```

注意 LFS 有免费额度（1 GB 存储 / 1 GB 月流量），公开仓库的克隆会消耗流量。

---

## 仓库设置建议

**名称**：`chordweave`（和字体英文名一致，好记、好搜；中文名放描述里）

**描述**（英文优先，中文跟在后面）：

```
Inter + Noto Sans SC merged into a single variable font (wght 100–900) · 织弦黑体，中英混排可变字体
```

**Topics**（复制粘贴，逗号分隔）：

```
font, typeface, variable-font, variable-fonts, cjk, chinese-font, chinese-typography,
inter, noto-sans-sc, source-han-sans, typography, webfont, ttf, fonttools, sil-ofl
```

**其他开关**：

- **Releases**：挂字体文件，见下一节。
- **Pages**：如果要在线预览，Settings → Pages → Source 选 `main` / `/docs`，访问 `https://<用户名>.github.io/chordweave/preview.html`。
- **License**：GitHub 会自动识别根目录的 `LICENSE` 为 SIL OFL 1.1。
- **Discussions**：字体项目挺适合开，收缺字报告和特性请求。

---

## 发一个 Release 挂上 TTF

仓库页面右侧 **Releases → Create a new release**：

- **Tag**：`v1.101`，target 选 `main`
- **Title**：`Chordweave v1.101 · 织弦黑体`
- **Describe**：

```markdown
First public release.

- `Chordweave-VF.ttf` — 17.5 MB, TrueType variable font, single `wght` axis 100–900
- 8,261 Han characters (通用规范汉字表 8105 ∪ GB2312), full CJK punctuation
- Inter 4.001 + Noto Sans SC 2.004, renamed per OFL Reserved Font Name
- License: SIL OFL 1.1

SHA-256: a33421ac09674a1ae1d0b1b5a5a58fce3275718aad4e5433892b951d310e2c67
```

- **Attach binaries**：把 `fonts/Chordweave-VF.ttf` 拖进去。
  想再方便网页用户，可以本地压一份 WOFF2 一起挂（不要提交进仓库）：

  ```bash
  pip install brotli
  python3 -m fontTools.ttLib.woff2 compress fonts/Chordweave-VF.ttf
  # 产出 fonts/Chordweave-VF.woff2，约 7–8 MB
  ```

- 勾 **Set as the latest release**，发布。

Release 附件和仓库里的文件是两份独立存储：仓库给源码和版本控制，Release 给“下载就用”的人。

---

## 发布前自检清单

```bash
# 1. 字体元数据对不对（轴、实例、名称、旧名残留）
python3 scripts/check.py

# 2. 文件里有没有个人路径或账号信息
grep -rInE "Users\\\\[A-Za-z]|/home/[a-z]" . --exclude-dir=.git || echo "没有个人路径"

# 3. 授权文件齐全
ls LICENSE LICENSES/

# 4. 体积
du -sh . fonts/Chordweave-VF.ttf
```

`check.py` 通过时会打印「通过」并以 0 退出；发现旧名残留会以 1 退出。

---

## 常见问题

**push 被拒：`failed to fetch` / `rejected (fetch first)`**
远端建仓时勾了 README，远端已有提交。先 `git pull --rebase origin main` 再 push，或者直接删掉远端仓库重建一个空的。

**`remote: Support for password authentication was removed`**
GitHub 不接受账号密码。改用 PAT 或 SSH。

**中文文件名 `发布到GitHub.md` 会不会有问题**
不会，GitHub 支持 UTF-8 文件名。如果要更保险，可以改成 `PUBLISHING.md` 并在 README 里指过去。

**推上去之后 README 里的图片不显示**
图片用的是相对路径 `docs/Chordweave-VF-sample.png`，只要 `docs/` 目录跟着上传就会正常显示。检查大小写是否一致。

**想改字体名或版本号再发**
改 `scripts/build.py` 顶部的 `VERSION` / `FAMILY_EN` / `FAMILY_ZH` / `PS_NAME`，重跑构建，再跑 `check.py`。
