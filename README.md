# Mingyu Song — Personal Website

个人学术主页与中英文 CV。

网站：[https://smyft.github.io](https://smyft.github.io)

## 构建与预览

推荐使用 Python 3.12。在仓库根目录运行：

```sh
python3 -m pip install -r requirements.txt
python3 scripts/prepare_fonts.py
CV_FONT_PROFILE=portable python3 scripts/build.py
python3 scripts/check_build.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory dist
```

在浏览器打开 <http://127.0.0.1:8765>。首次构建需联网下载字体。

网页与可下载的双语 CV 生成于 `dist/`。GitHub Actions 在推送到 `main` 后自动构建、检查并发布到 GitHub Pages。

PDF 使用 Tinos 和 Noto Serif SC 开源字体，字体清单及许可见 `fonts/`。生成的 HTML、PDF 和字体缓存不纳入版本控制。
