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

PDF 采用 Times New Roman 与宋体，默认使用 macOS 系统字体。更换机器时，可用 `CV_LATIN_FONT_DIR` 和 `CV_CJK_FONT_PATH` 指定字体位置；中文当前使用 Songti 集合的第 6 和第 1 个字形组。网站使用系统字体，无远程字体依赖。

## 内容依据

- 个人资料与照片来自用户填写的资料模板；未填写的经历、奖项和项目栏目未展示。
- 论文标题、作者顺序和一句话简介依据 [Calibration without Ground Truth](https://arxiv.org/abs/2601.19862) 和 [Robust Aggregation of Quantile Statistics: from Median to Interval](https://arxiv.org/abs/2611.04860) 的 arXiv 页面，核对日期为 2026-11-11。
- NeurIPS 2026 Spotlight 状态由用户提供，并与 [Yuqing Kong 的主页](https://yuqkong-1844.github.io/)及 [Yifan Wu 的论文页](https://yifanwu.me/papers/)交叉核对。展示的 1% 沿用用户提供的近似比例；导师主页列为 0.95%。
- 网站布局和 CV 的单栏学术排版参考 [Yuxuan Lu 的网站](https://luy.me/)及其 CV。没有复用对方的照片、经历或成果。
- 网站以邮箱作为联系方式；电话放在可下载的 CV 内。
- 当前资料截至 2026 年 11 月；以后应同步更新博士年级、论文状态、教育时间和页脚日期。

## 托管与访问

此项目已配置 Sites 身份，默认访问权限为仅本人可见。在线地址需在部署成功后才能使用。对外求职或学术分享前，需要开放网站访问，或将 `dist/` 部署到你选定的公共静态托管平台。无需重写网页。
