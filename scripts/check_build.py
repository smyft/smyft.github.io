#!/usr/bin/env python3
"""Check the exact directory uploaded to Pages, including its downloadable CVs."""
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from pypdf import PdfReader

SITE = Path(__file__).resolve().parents[1]
DIST = SITE / "dist"


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.references = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.references.append(attrs[key])


def normalize(text):
    return re.sub(r"\s+", "", text)


def check_build():
    data = json.loads((SITE / "profile.json").read_text(encoding="utf-8"))
    html = (DIST / "index.html").read_text(encoding="utf-8")
    require("$publications" not in html, "Unexpanded publication template")
    page = Page()
    page.feed(html)
    require(len(page.ids) == len(set(page.ids)), "Duplicate HTML IDs")
    for reference in page.references:
        url = urlsplit(reference)
        if url.scheme or url.netloc:
            continue
        if url.path:
            target = (DIST / unquote(url.path).lstrip("/")).resolve()
            require(target.is_relative_to(DIST.resolve()), f"Link leaves dist: {reference}")
            require(target.is_file(), f"Missing local file: {reference}")
        if url.fragment and not url.path:
            require(url.fragment in page.ids, f"Missing anchor: {reference}")
    for paper in data["publications"]:
        for field in ("title", "summary"):
            require(escape(paper[field]) in html, f"Missing website {field}: {paper['title']}")

    for language in ("EN", "ZH"):
        path = DIST / "cv" / f"Mingyu_Song_CV_{language}.pdf"
        require(f"cv/{path.name}" in page.references, f"CV is not linked: {language}")
        pdf = PdfReader(path, strict=True)
        require(len(pdf.pages) == 1, f"{language} CV must remain one page")
        font_names = {
            str(font.get_object().get("/BaseFont", "")).split("+")[-1]
            for font in pdf.pages[0]["/Resources"]["/Font"].values()
        }
        if language == "ZH" and any("NotoSerifSC" in name for name in font_names):
            require({"NotoSerifSC-Regular", "NotoSerifSC-Bold"} <= font_names,
                    "Chinese CV must embed distinct regular and bold fonts")
        text = normalize(pdf.pages[0].extract_text())
        require("\ufffd" not in text, f"{language} CV contains replacement characters")
        require(data["email"] in text, f"{language} CV is missing contact details")
        for paper in data["publications"]:
            for field in ("title", "summary_zh" if language == "ZH" else "summary"):
                require(normalize(paper[field]) in text,
                        f"Missing {language} CV {field}: {paper['title']}")
        print(f"{language} CV: one page, current publication text and contact details verified")
    print("Website: local assets, CV links, anchor targets and publication text verified")


if __name__ == "__main__":
    check_build()
