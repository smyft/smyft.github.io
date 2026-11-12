# Mingyu Song 个人网站与双语 CV

英文静态学术主页，保留中文姓名，包含简介、教育经历、论文、技能以及中英文 CV 下载。网站无需安装前端依赖；`dist` 目录可以直接交给静态托管服务。

## 主要文件

- `dist/index.html`：生成的网站首页，可直接用浏览器打开。
- `dist/assets/style.css`：网站样式与手机布局。
- `dist/assets/mingyu-song.jpg`：用户提供的原始照片副本。
- `dist/cv/Mingyu_Song_CV_EN.pdf`：一页英文 CV。
- `dist/cv/Mingyu_Song_CV_ZH.pdf`：一页中文 CV。
- `profile.json`：论文作者、发表状态、摘要和部分基本信息。
- `templates/index.html`：网站的简介、教育经历和页面结构。
- `scripts/build.py`：网站和两份 PDF 的生成源文件；双语 CV 正文在其中。
- `scripts/prepare_fonts.py`：下载并校验开源字体，为跨平台生成 CV 做准备。
- `scripts/check_build.py`：检查生成的网页资源、链接、PDF 页数与论文内容。
- `fonts/manifest.json`：固定字体版本、下载地址和 SHA-256；同目录保存字体许可。
- `.github/workflows/pages.yml`：GitHub Actions 构建检查和 GitHub Pages 发布流程。
- `.openai/hosting.json`：此 Sites 项目的身份与静态托管配置。

## 本地预览

在此目录运行：

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory dist
```

访问 `http://127.0.0.1:8765`。也可以直接打开 `dist/index.html`，相对路径、论文链接和 CV 下载均不依赖服务器。

## 更新网站与 CV

1. 修改 `profile.json` 中的论文信息；网站和双语 CV 会共享这些记录。
2. 修改 `templates/index.html` 中的网站个人介绍和教育信息。
3. 如修改 CV 的个人简介或教育经历，同步更新 `scripts/build.py` 中的双语正文。
4. 运行生成脚本，重新检查两份 PDF 的分页与排版。

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build.py
```

生成脚本会更新 `dist/index.html`、`dist/cv/`，并将两份 PDF 同时写入项目根目录下的 `output/pdf/`。照片源文件不存在时，会使用 `dist/assets/` 中已保存的副本。

本机已提供包含所需依赖的 Python，可直接运行：

```sh
/Users/songmingyu/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 scripts/build.py
```

### CV 字体与跨平台构建

GitHub Actions 使用 Ubuntu、Python 3.12，以及开源 **Tinos + Noto Serif SC（思源宋体风格）** 字体。Tinos 用于英文，Noto Serif SC 用于中文，均有常规和粗体；英文另有斜体和粗斜体。字体由官方仓库按固定提交下载，并验证 SHA-256；Noto Serif SC 的可变字体转换为 ReportLab 支持的静态 TrueType 字体。许可保存在 `fonts/`，下载和转换的字体放在已忽略的 `.cache/fonts/`，不会上传到源码仓库。

本机默认仍自动使用已有的 Times New Roman 与宋体。没有这组系统字体的机器会选择开源字体；首次使用需先运行字体准备脚本。开源字体与原字体略有字形和间距差异，如需预览与线上一致的 PDF，在仓库目录执行：

```sh
python3 -m pip install -r requirements.txt
python3 scripts/prepare_fonts.py
CV_FONT_PROFILE=portable python3 scripts/build.py
python3 scripts/check_build.py
```

首次字体下载需要联网，之后会校验并复用缓存。`CV_FONT_PROFILE` 支持 `auto`（默认）、`portable`、`system`；`system` 模式支持原有的 `CV_LATIN_FONT_DIR` 和 `CV_CJK_FONT_PATH` 配置，宋体集合索引仍使用常规 6、粗体 1。网站继续使用系统字体，不会在访客打开页面时下载这些 PDF 字体。

字体来源：[Tinos](https://github.com/googlefonts/tinos)、[Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc)。

## 内容依据

- 个人资料与照片来自用户填写的资料模板；未填写的经历、奖项和项目栏目未展示。
- 论文标题、作者顺序和一句话简介依据 [Calibration without Ground Truth](https://arxiv.org/abs/2601.19862) 和 [Robust Aggregation of Quantile Statistics: from Median to Interval](https://arxiv.org/abs/2611.04860) 的 arXiv 页面，核对日期为 2026-11-11。
- NeurIPS 2026 Spotlight 状态由用户提供，并与 [Yuqing Kong 的主页](https://yuqkong-1844.github.io/)及 [Yifan Wu 的论文页](https://yifanwu.me/papers/)交叉核对。展示的 1% 沿用用户提供的近似比例；导师主页列为 0.95%。
- 网站布局和 CV 的单栏学术排版参考 [Yuxuan Lu 的网站](https://luy.me/)及其 CV。没有复用对方的照片、经历或成果。
- 网站以邮箱作为联系方式；电话放在可下载的 CV 内。
- 当前资料截至 2026 年 11 月；以后应同步更新博士年级、论文状态、教育时间和页脚日期。

## 托管与访问

目标公开地址为 **https://smyft.github.io/**。使用 GitHub Pages 默认域名，不需要购买域名、配置 DNS 或添加 `CNAME` 文件。部署成功前，这只是目标地址。

### 首次发布

1. 在 GitHub 的 `smyft` 账号下创建 **`smyft.github.io`** 仓库。使用 GitHub Free 时选择 **Public**。保持仓库为空，不勾选初始化 README、`.gitignore` 或许可证，以便推送现有历史。如果同名仓库已经存在，先确认其用途，不要覆盖现有历史。
2. 本地 Git 仓库是项目中的 **`site/` 目录**，不是包含资料模板和输出文件的上一级目录。提交发布配置后，把此仓库推送至 GitHub。目前尚未配置远程，可执行：

   ```sh
   cd /Users/songmingyu/Desktop/projects/PersonalWebsite/site
   git add .github/workflows/pages.yml scripts/build.py scripts/prepare_fonts.py scripts/check_build.py fonts requirements.txt .gitignore README.md
   git diff --cached --check
   git diff --cached --stat
   git commit -m "Configure GitHub Pages deployment with portable CV fonts"
   git remote add origin https://github.com/smyft/smyft.github.io.git
   git push -u origin main
   ```

   GitHub 推送需要正常登录认证；无需给工作流添加个人访问令牌。已有 `origin` 时先运行 `git remote -v` 核对地址，不要重复添加。
3. 在仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**。**Custom domain 留空**。默认情况下无需修改 Actions 的权限设置或添加 Secrets；工作流已声明所需权限。
4. 打开 **Actions → Build and deploy personal website → Run workflow**，选择 `main` 并运行。首次推送可能早于 Pages 启用而失败，完成上一步后重新运行即可。等待 `build` 和 `deploy` 均成功，再访问 **https://smyft.github.io/**。如果账号或组织限制了 Actions，请允许工作流中使用的官方 `actions/*` 操作。

### 日常更新与检查

- 推送到 `main`：准备字体 → 生成网页和双语 CV → 检查产物 → 上传 `dist/` → 发布。
- 提交 Pull Request 到 `main`：只运行构建检查，不部署。也支持在 Actions 页手动运行；只有 `main` 可以部署。
- 不需要提交 HTML 或 PDF，也不需要 `gh-pages` 分支。`.gitignore` 继续排除生成文件，Actions 会从源码重新生成并作为 Pages 产物上传。
- 构建会在 CV 超过一页、必要文件缺失、页内链接失效或论文内容没有完整写入 PDF 时失败，防止发布不完整版本。修改排版后仍应进行人工视觉检查。
- 上传的 Pages 产物仅来自 `dist/`，包括网站照片和可下载的双语 CV。当前 CV 含电话；部署后这些成品可被公开访问。使用公开仓库时，已提交的源码及 Git 历史也公开。

旧的 `.openai/hosting.json` 仅保留 Sites 项目标识，GitHub Pages 工作流不会使用它。

官方说明：[个人主页仓库命名](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)、[GitHub Actions 发布工作流](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)。
