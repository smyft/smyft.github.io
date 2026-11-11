#!/usr/bin/env python3
"""Rebuild the static homepage and two one-page academic CVs.

Requires Python 3, reportlab and Pillow. Fonts default to the macOS system
Times New Roman and Songti collections; override their paths below if needed.
"""
from pathlib import Path
from string import Template
from html import escape
import json
import os
import shutil

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
DIST = SITE / "dist"
DATA = json.loads((SITE / "profile.json").read_text())
PDF_DIR = ROOT / "output" / "pdf"
PORTRAIT = DIST / "assets" / "mingyu-song.jpg"
INK = colors.HexColor("#20252a")
MUTED = colors.HexColor("#565f67")
LINK = "#205d78"


def link(url, label):
    return f'<a href="{escape(url, quote=True)}" color="{LINK}">{label}</a>'


def authors(paper):
    return ", ".join("<b>Mingyu Song</b>" if n == DATA["name"] else escape(n)
                     for n in paper["authors"])


def build_site():
    (DIST / "assets").mkdir(parents=True, exist_ok=True)
    (DIST / "cv").mkdir(parents=True, exist_ok=True)
    source_photo = ROOT / "images" / "宋铭宇.jpg"
    if source_photo.exists():
        shutil.copy2(source_photo, PORTRAIT)
    if not PORTRAIT.exists():
        raise FileNotFoundError("Add the portrait at dist/assets/mingyu-song.jpg")
    papers = []
    for p in DATA["publications"]:
        arxiv = escape(p["arxiv"])
        venue = escape(p["venue"])
        if p["distinction"]:
            venue += f' · <span class="distinction">{escape(p["distinction"])}</span>'
        papers.append(f'''<li class="publication">
          <article>
            <h3><a href="https://arxiv.org/abs/{arxiv}">{escape(p["title"])}</a></h3>
            <p class="authors">{authors(p).replace('<b>', '<strong>').replace('</b>', '</strong>')}</p>
            <p class="venue">{venue}</p>
            <p class="summary">{escape(p["summary"])}</p>
            <div class="paper-links"><a href="https://arxiv.org/abs/{arxiv}" aria-label="arXiv page for {escape(p["title"], quote=True)}">arXiv</a><a href="https://arxiv.org/pdf/{arxiv}" aria-label="Paper PDF for {escape(p["title"], quote=True)}">PDF</a></div>
          </article>
        </li>''')
    page = Template((SITE / "templates" / "index.html").read_text()).substitute(
        publications="\n".join(papers))
    (DIST / "index.html").write_text(page)


def register_fonts():
    font_dir = Path(os.environ.get("CV_LATIN_FONT_DIR", "/System/Library/Fonts/Supplemental"))
    for name, filename in (("CVSerif", "Times New Roman.ttf"),
                           ("CVSerifBold", "Times New Roman Bold.ttf"),
                           ("CVSerifItalic", "Times New Roman Italic.ttf"),
                           ("CVSerifBoldItalic", "Times New Roman Bold Italic.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
    pdfmetrics.registerFontFamily("CVSerif", normal="CVSerif", bold="CVSerifBold",
                                  italic="CVSerifItalic", boldItalic="CVSerifBoldItalic")
    cjk = os.environ.get("CV_CJK_FONT_PATH", "/System/Library/Fonts/Supplemental/Songti.ttc")
    pdfmetrics.registerFont(TTFont("CVChinese", cjk, subfontIndex=6))
    pdfmetrics.registerFont(TTFont("CVChineseBold", cjk, subfontIndex=1))
    pdfmetrics.registerFontFamily("CVChinese", normal="CVChinese", bold="CVChineseBold",
                                  italic="CVChinese", boldItalic="CVChineseBold")


class AcademicCV:
    def __init__(self, language):
        self.zh = language == "ZH"
        self.language = language
        self.path = PDF_DIR / f"Mingyu_Song_CV_{language}.pdf"
        self.width, self.height = A4
        self.left = 42
        self.right = self.width - 42
        self.column = self.right - self.left
        self.y = self.height - 40
        self.font = "CVChinese" if self.zh else "CVSerif"
        self.bold = "CVChineseBold" if self.zh else "CVSerifBold"
        self.c = canvas.Canvas(str(self.path), pagesize=A4, pageCompression=1)
        self.c.setTitle("宋铭宇 | 中文学术简历" if self.zh else "Mingyu Song | Academic CV")
        self.c.setAuthor("Mingyu Song")
        self.c.setSubject("LLMs, economics and computation, information elicitation and aggregation")
        self.c.setCreator("Mingyu Song academic CV")

    def text(self, text, size=11, leading=15.2, font=None, indent=0, after=4, width=None, color=INK):
        style = ParagraphStyle("line", fontName=font or self.font, fontSize=size,
                               leading=leading, textColor=color, wordWrap="CJK" if self.zh else None)
        p = Paragraph(text, style)
        _, h = p.wrap(width or self.column - indent, 1000)
        if self.y - h < 48:
            raise ValueError(f"{self.language} CV exceeds one page at {text[:60]}")
        p.drawOn(self.c, self.left + indent, self.y - h)
        self.y -= h + after

    def section(self, title):
        self.y -= 12
        self.text(title, size=14, leading=19, font=self.bold, after=8)

    def dated(self, label, date):
        self.c.setFont(self.font, 10.3)
        self.c.setFillColor(MUTED)
        dw = pdfmetrics.stringWidth(date, self.font, 10.3)
        self.c.drawRightString(self.right, self.y - 11.6, date)
        self.text(label, size=11.2, leading=16, font=self.bold, width=self.column-dw-15, after=2)

    def header(self):
        top = self.y
        self.c.drawImage(str(PORTRAIT), self.right - 65, top - 90,
                         width=65, height=90, preserveAspectRatio=True, mask="auto")
        if self.zh:
            self.text('宋铭宇 <font name="CVSerif" size="20">Mingyu Song</font>', size=26,
                      leading=31, font=self.bold, width=self.column-90, after=7)
            self.text("北京大学 · 计算机学院 · 博士研究生", size=11, leading=16, after=4)
        else:
            self.text('Mingyu Song <font name="CVChinese" size="17">宋铭宇</font>', size=26,
                      leading=31, font=self.bold, width=self.column-90, after=7)
            self.text("Ph.D. Student · Peking University", size=11, leading=16, after=4)
        self.text(link("mailto:"+DATA["email"], DATA["email"])+"  |  "+DATA["phone"],
                  size=10, leading=14, font="CVSerif", after=3)
        self.text(("中国北京" if self.zh else DATA["location"])+"  |  "+
                  link(DATA["github"], "GitHub")+"  |  "+link(DATA["orcid"], "ORCID")+
                  "  |  "+link(DATA["linkedin"], "LinkedIn"), size=10, leading=14, after=0)
        self.y = min(self.y, top-97)
        self.c.setStrokeColor(INK)
        self.c.setLineWidth(.65)
        self.c.line(self.left, self.y, self.right, self.y)
        self.y -= 2

    def content(self):
        self.header()
        self.section("个人简介" if self.zh else "Personal Statement")
        if self.zh:
            self.text("北京大学三年级博士研究生，研究兴趣为大语言模型（LLMs）与经济学和计算（EC）的交叉领域。借鉴 EC 中的思想，对大语言模型进行理论建模并改进其表现。重点关注信息获取与聚合及其在大语言模型中的应用，以及大语言模型的校准与对齐。欢迎开展学术合作。", leading=17)
        else:
            self.text("I am a third-year Ph.D. student at Peking University, working at the intersection of large language models (LLMs) and economics and computation (EC). I draw on ideas from EC to develop theoretical models and methods for improving LLMs. My interests include information elicitation and aggregation, their applications to LLMs, and LLM calibration and alignment. I welcome academic collaborations.")

        self.section("教育背景" if self.zh else "Education")
        if self.zh:
            self.dated("北京大学 · 计算机学院", "2024 - 2029（预计）")
            self.text("博士研究生，前沿计算研究中心（CFCS）", indent=10, after=2)
            self.text("导师："+link("https://yuqkong-1844.github.io/", "孔雨晴")+"、"+
                      link("https://cfcs.pku.edu.cn/wangyizhou/", "王亦洲"), indent=10, after=11)
            self.dated("北京大学 · 信息科学技术学院", "2020 - 2024")
            self.text("理学学士", indent=10, after=10)
            self.text("<b>早期教育：</b>入选北京市第八中学第 21 届少年班，五年完成小学五年级至高中三年级课程，15 岁进入大学。", size=10.5, leading=15.5, color=MUTED)
        else:
            self.dated("Peking University, School of Computer Science", "2024 - 2029 (expected)")
            self.text("Ph.D. student, Center on Frontiers of Computing Studies (CFCS)", indent=10, after=2)
            self.text("Advisors: "+link("https://yuqkong-1844.github.io/", "Prof. Yuqing Kong")+" and "+
                      link("https://cfcs.pku.edu.cn/wangyizhou/", "Prof. Yizhou Wang"), indent=10, after=11)
            self.dated("Peking University", "2020 - 2024")
            self.text("Bachelor of Science, School of Electronics Engineering and Computer Science", indent=10, after=10)
            self.text("<b>Earlier education:</b> Selected for the 21st Experimental Class for Gifted Children at Beijing No. 8 Middle School; completed the grades 5-12 curriculum in five years and entered university at age 15.", size=10.3, leading=14, color=MUTED)

        self.section("论文与预印本" if self.zh else "Publications &amp; Preprints")
        for i, p in enumerate(DATA["publications"], 1):
            arxiv_url = "https://arxiv.org/abs/" + p["arxiv"]
            self.text(f'{i}. '+link(arxiv_url, "<b>"+escape(p["title"])+"</b>"),
                      size=11.2, leading=15.5, font="CVSerif", after=3)
            self.text(authors(p), size=10.3, leading=14, font="CVSerif", indent=12, after=3)
            venue = ("arXiv 预印本，2026" if self.zh and not p["distinction"] else p["venue"])
            if p["distinction"]:
                venue += " · <b>" + p["distinction"] + "</b>"
            venue += "  |  " + link(arxiv_url, "arXiv:"+p["arxiv"])
            self.text(venue, size=10.3, leading=14, indent=12, after=4)
            self.text(p["summary_zh"] if self.zh else p["summary"], size=10.6,
                      leading=15.2, indent=12, after=12 if i == 1 else 2)

        self.section("专业技能" if self.zh else "Skills")
        if self.zh:
            self.text("<b>编程语言：</b>熟练使用 Python、C、C++。", after=4)
            self.text("<b>AI 编程工具：</b>熟悉 AI 编程工具，并在项目中广泛使用。")
        else:
            self.text("<b>Programming:</b> Proficient in Python, C, and C++.", after=4)
            self.text("<b>AI tools:</b> Familiar with AI coding tools and use them extensively in projects.")

    def finish(self):
        self.c.setStrokeColor(colors.HexColor("#d6dbe0"))
        self.c.setLineWidth(.4)
        self.c.line(self.left, 41, self.right, 41)
        self.c.setFont(self.font, 8)
        self.c.setFillColor(MUTED)
        self.c.drawString(self.left, 28, "更新于 2026 年 11 月" if self.zh else "Updated November 2026")
        self.c.drawRightString(self.right, 28, "1 / 1")
        self.c.save()
        shutil.copy2(self.path, DIST / "cv" / self.path.name)
        print(f"Created {self.path} (content ends at {self.y:.1f} pt)")


if __name__ == "__main__":
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    build_site()
    register_fonts()
    for lang in ("EN", "ZH"):
        doc = AcademicCV(lang)
        doc.content()
        doc.finish()
    print(f"Created {DIST / 'index.html'}")
