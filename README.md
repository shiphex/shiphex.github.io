# Personal Homepage

「Embedded Systems · AI Systems · Edge Intelligence（嵌入式系统、AI 系统与端侧智能）」个人作品集：真实工程项目、技术文档与踩坑复盘。

当前技术栈：**[Hugo](https://gohugo.io/) + [PaperMod](https://github.com/adityatelange/hugo-PaperMod)**，纯静态生成，部署到 GitHub Pages。不再依赖 Python、MkDocs、uv 或 `gh-pages` 分支。

- 首页：左侧粘性 Profile 名片 + 右侧长期定位、技术方向与核心交付卡片
- 顶部导航：首页 / 专栏 / 项目 / 文章 / 时间轴归档 / 搜索
- 专栏：用 `columns` taxonomy 把项目与文章组成合集（类似 B 站合集 / 知乎专栏）
- 深浅色：跟随系统自动切换，保留手动切换按钮
- 代码块：Chroma 语法高亮 + 一键复制
- 内容系统：专栏、标签、分类、按年月归档、Fuse.js 全文搜索
- 分页：列表/专栏页提供上一页、下一页与 1…n 页码直达

---

## 1. 环境要求

- Windows 11（当前项目环境）
- Git
- Hugo **Extended** ≥ 0.158.0（本仓库在 0.171.0 上验证）

### 安装 Hugo Extended（Windows 11）

```powershell
winget install --id Hugo.Hugo.Extended -e --accept-package-agreements --accept-source-agreements
```

安装后**新开一个终端**，确认命令可用：

```powershell
hugo version
# 例如：hugo v0.171.0 windows/amd64 BuildDate=...
# winget 的 Hugo.Hugo.Extended 包安装的就是 Extended 版本。
```

其他系统：

```bash
# macOS
brew install hugo

# Ubuntu / Debian（优先使用官方 extended 包）
# 从 https://github.com/gohugoio/hugo/releases 下载 hugo_extended_*_linux-amd64.deb
sudo dpkg -i hugo_extended_*_linux-amd64.deb
```

> PaperMod 当前要求 Hugo ≥ 0.158.0。不要使用过旧的发行版仓库版本。

---

## 2. 从旧 MkDocs 项目迁移

### 2.1 清理旧文件

在项目根目录执行（PowerShell）：

```powershell
# 旧构建产物、Python 虚拟环境、MkDocs 源码目录
Remove-Item -Recurse -Force .venv, site, docs -ErrorAction SilentlyContinue

# 旧配置与 uv 依赖文件
Remove-Item -Force mkdocs.yml, pyproject.toml, uv.lock, .python-version -ErrorAction SilentlyContinue

# 可选：清理 uv 缓存
uv cache clean
```

Git Bash / macOS / Linux：

```bash
rm -rf .venv site docs
rm -f mkdocs.yml pyproject.toml uv.lock .python-version
uv cache clean   # 可选
```

> 本仓库已经完成上述清理。`docs/` 中的内容已迁移到 `content/`，图片已迁移到 `static/` 或文章自己的 Page Bundle 中。
> 文章 URL 仍保持 `/demos/<slug>/` 与 `/notes/<slug>/`，旧站内链接不需要额外重定向。

### 2.2 初始化 Hugo 与主题

如果从空仓库开始：

```bash
hugo new site . --force
```

引入 PaperMod（使用 Git submodule，不需要 Go）：

```bash
git submodule add https://github.com/adityatelange/hugo-PaperMod.git themes/PaperMod
git submodule update --init --recursive
```

本仓库已经包含：

- `themes/PaperMod`：submodule
- `.gitmodules`：记录主题来源
- `hugo.toml`：站点配置

克隆仓库时记得带 submodule：

```bash
git clone --recurse-submodules <repo-url>
# 已经克隆过的话：
git submodule update --init --recursive
```

更新主题：

```bash
git submodule update --remote themes/PaperMod
```

> 主题版本由 submodule 指向的 commit 固定，CI 构建可复现。升级后本地先跑一遍 `hugo server` 检查。

---

## 3. 本地开发

```bash
# 启动实时预览：http://localhost:1313/
hugo server -D

# 只构建到 public/
hugo --gc --minify
```

`hugo server` 会自动覆盖 `baseURL` 为本地地址；`hugo.toml` 里的 `baseURL` 只是本地构建 / 兜底值，GitHub Actions 会在部署时注入真实地址。

### 目录结构

```text
.
├── hugo.toml                    # 站点配置：导航、Profile、搜索、高亮、分类法
├── content/
│   ├── _index.md                # 首页正文（Profile 首屏之后展示）
│   ├── search.md                # 搜索页（layout: search）
│   ├── archives.md              # 时间轴归档页（layout: archives）
│   ├── demos/
│   │   ├── _index.md            # 项目栏目说明
│   │   └── demo-02/
│   │       └── index.md         # 项目正文
│   ├── notes/
│   │   ├── _index.md
│   │   └── minimind/            # 从 00_Note 自动同步（git 忽略，构建前生成）
│   ├── columns/
│   │   ├── _index.md            # 专栏总览页
│   │   └── minimind/_index.md   # 单个专栏的标题/简介/排序
│   ├── tags/_index.md           # 标签索引页（中文标题）
│   └── categories/_index.md     # 分类索引页（中文标题）
├── scripts/
│   └── import_minimind_notes.py # 把 minimind_reproduce/00_Note 同步为「文章」
├── static/
│   ├── images/avatar.jpg        # Profile 头像
│   └── favicon.*                # 站点图标
├── assets/css/extended/
│   └── custom.css               # 首页卡片、提示框、归档样式
├── layouts/
│   ├── home.html                # 左侧 Profile + 右侧正文
│   ├── taxonomy.html            # 专栏总览（卡片）；其他 taxonomy 保持标签云
│   ├── term.html                # 专栏/标签详情：项目与文章卡片
│   ├── _partials/
│   │   ├── extend_post_content.html  # 文末「收录于专栏」
│   │   └── header.html          # 自定义顶栏：导航 + 主题切换，不显示姓名
│   └── _shortcodes/
│       ├── alert.html           # MkDocs admonition 的替代
│       └── home-cards.html      # 首页核心交付卡片
├── archetypes/default.md        # hugo new 的文章模板
├── themes/PaperMod/             # Git submodule
└── .github/workflows/hugo.yml   # GitHub Pages 自动部署
```

---

## 4. 新增内容

### 项目 / 文章

```bash
hugo new content demos/demo-02/index.md
hugo new content notes/note-02/index.md
```

把图片放进同一目录，正文中用相对文件名引用：

```markdown
![实机演示](demo-02-demo.gif)
```

Hugo 会把它输出为带 `baseURL` 的地址，例如：

```text
https://<user>.github.io/<repo>/demos/demo-02/demo-02-demo.gif
```

### 同步 minimind 的 00_Note 笔记

「文章」中的 minimind 笔记不手工维护，构建前从
[shiphex/minimind_reproduce](https://github.com/shiphex/minimind_reproduce) 的 `00_Note/` 生成：

```bash
git clone https://github.com/shiphex/minimind_reproduce.git external/minimind_reproduce
python scripts/import_minimind_notes.py   # 输出 content/notes/minimind/
```

- 脚本会为每篇笔记补齐 front matter（标题、首提交日期、标签、摘要）、去掉正文首个一级标题、
  把相对图片路径改写为 GitHub raw 链接。
- `external/minimind_reproduce/` 与 `content/notes/minimind/` 都被 `.gitignore` 忽略，
  不需要提交生成结果；`python scripts/import_minimind_notes.py` 会整体重建该目录。
- 生成的笔记使用 `math: true` 加载 KaTeX，`homeCard: false` 避免首页卡片被刷屏。
- CI 每次构建都会重新克隆笔记仓库；工作流还配置了每日定时构建，仓库更新后文章会自动跟进。
- 新增笔记若需要更友好的标题 / 标签 / slug，在脚本的 `META` 字典中补一条即可。

### 专栏

「专栏」用 Hugo 的 taxonomy 实现，类似 B 站合集 / 知乎专栏：内容加上
`columns: ["专栏标识"]` 就会自动汇入对应专栏，不需要手工维护列表。

```yaml
# 任意项目或文章
columns: ["minimind"]
```

- 新增专栏：在 `content/columns/<标识>/_index.md` 里设置 `title`、`description`、`weight`，
  正文可写专栏导语；专栏页会按 `weight` 排序并展示收录内容。
- 目前已有 `minimind`（minimind 复现）专栏，系列笔记由同步脚本自动打上
  `columns: ["minimind"]`；新增专栏时同步添加 `content/columns/<标识>/_index.md`。
- 项目与文章页会在文末显示「收录于专栏」入口；专栏页先列项目、再列文章。

### 标准 Front Matter

```yaml
---
title: "ESP32 语音唤醒：从麦克风到关键词识别"
date: 2026-12-03T21:00:00+08:00
draft: false
weight: 10
tags: ["ESP32", "端侧 AI", "TFLite Micro", "I2S"]
categories: ["项目"]
summary: "一句话说明交付内容、硬件平台与实测结论。"
description: "用于 SEO 和列表摘要的补充描述。"
ShowToc: true
TocOpen: false
ShowReadingTime: true
ShowCodeCopyButtons: true
---
```

- `weight` 越小越靠前（首页卡片、同日期文章排序）。
- `draft: true` 的文章默认不发布；本地 `hugo server -D` 可预览。
- `tags` 会自动生成 `/tags/<tag>/` 页面；`categories` 同理。索引页标题在 `content/tags/_index.md` 和 `content/categories/_index.md` 中维护。
- 不要再在正文写一级标题 `# ...`，标题由 Front Matter 的 `title` 渲染。

---

## 5. MkDocs 语法迁移对照

| MkDocs / Material | Hugo + PaperMod 写法 |
| --- | --- |
| `# 一级标题` | 删除，写进 Front Matter `title` |
| `!!! warning "接线注意"` + 缩进内容 | `{{</* alert type="warning" title="接线注意" */>}}` 内容 `{{</* /alert */>}}` |
| `!!! note` / `tip` / `danger` | `alert` 短代码的 `type="note" / "tip" / "danger"` |
| `??? note "折叠"` | `<details><summary>折叠</summary>...</details>` |
| `=== "Tab 1"` | Hugo 无内置 tabs；改用小标题，或 `<details>` / 自定义 shortcode |
| `attr_list`：`{ .class }` | Goldmark 不支持；改用原生 HTML 或 shortcode |
| `md_in_html` | 改用 shortcode；`hugo.toml` 已开启 `unsafe = true` 允许少量 HTML |
| `- [ ] 任务` | 直接保留，`taskList = true` 会渲染成 checkbox |
| `:octicons-arrow-right-24:` | 删除，或使用 `enableEmoji = true` 后的 emoji |
| Mermaid 代码块 | PaperMod 不内置 Mermaid；需额外引入 Mermaid JS，或提前导出 SVG/PNG |
| `docs/assets/images/...` | `static/images/...`，或放进文章 Page Bundle |

### 提示框示例

旧写法：

```markdown
!!! warning "接线注意"
    INMP441 为 3.3 V 器件，切勿接 5 V。
```

新写法：

```markdown
{{</* alert type="warning" title="接线注意" */>}}
INMP441 为 3.3 V 器件，切勿接 5 V。
{{</* /alert */>}}
```

实际文件里不要写 `/* */`（这里只是为了在 Markdown 中展示短代码），直接写：

```markdown
{{< alert type="warning" title="接线注意" >}}
INMP441 为 3.3 V 器件，切勿接 5 V。
{{< /alert >}}
```

内置类型：`note`、`tip`、`warning`、`danger`、`info`。

### 图片路径原则

- **文章配图**：使用 Page Bundle（`content/<section>/<slug>/index.md` + 图片同目录），正文写 `![alt](image.gif)`。
- **站点级素材**：头像、favicon、全局背景等放 `static/`，引用 `/images/avatar.jpg` 或由配置读取。
- **不要**继续使用 `../assets/images/...`：Hugo 页面 URL 带尾斜杠，相对路径解析规则和 MkDocs 不同，容易 404。
- **不要**在 Markdown 里写死 `/images/...` 作为项目站图片路径：项目部署在 `https://<user>.github.io/<repo>/` 时，根路径会指向域名根目录。Page Bundle 或 `relURL` 才能自动带上前缀。

---

## 6. 配置说明（`hugo.toml`）

关键配置已经按原 `mkdocs.yml` 的导航与风格映射：

| 需求 | 配置 |
| --- | --- |
| 个人名片首屏 | `[params.profileMode]` + `enabled = true` |
| 顶部导航 | `[[menu.main]]` 五条：首页 / 项目 / 文章 / 时间轴归档 / 搜索 |
| 深浅色自动切换 | `defaultTheme = "auto"`，`disableThemeToggle = false` |
| 代码高亮 + 复制 | `[markup.highlight]` + `ShowCodeCopyButtons = true` |
| 搜索 | `[outputs] home = [..., "JSON"]` + `content/search.md` |
| 标签 / 分类 | `[taxonomies]` + Front Matter `tags` / `categories` |
| 时间轴归档 | `content/archives.md` + `layout: "archives"` |
| 首页正文 | `layouts/home.html`：左侧粘性 Profile 侧边栏，右侧渲染 `_index.md` 正文 |
| 首页交付卡片 | `layouts/_shortcodes/home-cards.html` |

PaperMod 默认的 Profile Mode 只显示名片、不显示首页正文。这里用 `layouts/home.html` 做了一个覆盖：Profile 变成左侧粘性侧边栏，右侧继续渲染 `content/_index.md`，所以技能表、核心交付卡片和联系方式都保留了下来。顶部导航使用 `layouts/_partials/header.html`，只输出菜单和主题切换按钮，不输出姓名。

---

## 7. 部署到 GitHub Pages

1. 在 GitHub 创建仓库（例如 `Personal_Homepage`），推送源码：

   ```bash
   git add .
   git commit -m "chore: migrate portfolio from MkDocs to Hugo + PaperMod"
   git branch -M main
   git remote add origin https://github.com/shiphex/Personal_Homepage.git
   git push -u origin main
   ```

2. 打开仓库 **Settings → Pages**，把 **Build and deployment → Source** 设为 **GitHub Actions**。

3. 之后每次推送到 `main`，`.github/workflows/hugo.yml` 会自动：

   - 拉取源码和 `themes/PaperMod` submodule
   - 安装 Hugo Extended
   - 用 `actions/configure-pages` 计算真实 `baseURL`
   - 执行 `hugo --gc --minify --baseURL ...`
   - 上传 `public/` 并发布

4. 站点地址：

   - 用户主页仓库：`https://<user>.github.io/`
   - 项目主页仓库：`https://<user>.github.io/<repo>/`

工作流会自动处理这两种情况，不需要手改 `baseURL`。

### 旧的 `gh-pages` 分支

迁移后不再需要 `mkdocs gh-deploy` 和 `gh-pages` 分支。确认新站点正常后可以删除：

```bash
git push origin --delete gh-pages
```

如果 GitHub Pages 仍然指向 `gh-pages`，请把 Source 改回 **GitHub Actions**。

---

## 8. 当前资料与待替换内容

个人资料已填写：

- 姓名：`Hao Zhou`
- 邮箱：`zhmsolone@outlook.com`
- GitHub：`https://github.com/shiphex`
- 头像：`static/images/avatar.jpg`

如需修改，主要改 `hugo.toml` 和 `content/_index.md`。

仍然需要替换的示例内容：

| 位置 | 内容 |
| --- | --- |
| `hugo.toml` → `params.profileMode.subtitle` | 个人定位文案 |
| `hugo.toml` → `baseURL` | 本地回退地址，CI 会覆盖 |

---

## 9. 常用命令

```bash
# 本地预览（含草稿）
hugo server -D

# 生产构建
hugo --gc --minify

# 检查构建是否有警告 / 错误
hugo --gc --minify --logLevel info

# 更新主题 submodule
git submodule update --remote themes/PaperMod

# 新建文章
hugo new content demos/demo-02/index.md
hugo new content notes/note-02/index.md
```
