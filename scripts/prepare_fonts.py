#!/usr/bin/env python3
"""Download pinned OFL fonts and produce static Chinese TTFs for ReportLab."""
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

import fontTools
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SITE = Path(__file__).resolve().parents[1]
CACHE = SITE / ".cache" / "fonts"
MANIFEST = SITE / "fonts" / "manifest.json"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def download_font(entry):
    path = CACHE / entry["filename"]
    if path.is_file() and digest(path) == entry["sha256"]:
        return path
    print(f"Downloading {entry['filename']}", flush=True)
    with urlopen(entry["url"], timeout=60) as response:
        data = response.read()
    if sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError(f"Font checksum mismatch: {entry['filename']}")
    temporary = path.with_suffix(".download")
    temporary.write_bytes(data)
    temporary.replace(path)
    return path


def prepare_fonts():
    CACHE.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        download_font(entry)

    # ReportLab needs static TrueType outlines, not a CFF-flavored OTF or VF.
    source = CACHE / "NotoSerifSC-Variable.ttf"
    recipe = {"source_sha256": digest(source), "fonttools": fontTools.__version__,
              "builder_sha256": digest(Path(__file__))}
    stamp_path = CACHE / "instances.json"
    stamp = json.loads(stamp_path.read_text()) if stamp_path.is_file() else {}
    outputs = ("NotoSerifSC-Regular.ttf", "NotoSerifSC-Bold.ttf")
    if stamp.get("recipe") == recipe and all(
        (CACHE / name).is_file()
        and stamp.get("outputs", {}).get(name) == digest(CACHE / name)
        for name in outputs
    ):
        print("Portable CV fonts are ready (verified cache).")
        return

    for style, weight in (("Regular", 400), ("Bold", 700)):
        path = CACHE / f"NotoSerifSC-{style}.ttf"
        print(f"Preparing Noto Serif SC {style}", flush=True)
        with TTFont(source) as variable:
            # Distinct PostScript names prevent ReportLab treating both weights
            # as the same font and silently losing Chinese bold text.
            static = instantiateVariableFont(variable, {"wght": weight}, inplace=True,
                                             updateFontNames=True)
            if "fvar" in static or "glyf" not in static:
                raise ValueError("Expected a static TrueType font")
            temporary = path.with_suffix(".tmp")
            static.save(temporary)
            temporary.replace(path)
    stamp_path.write_text(json.dumps({
        "recipe": recipe,
        "outputs": {name: digest(CACHE / name) for name in outputs},
    }, indent=2) + "\n", encoding="utf-8")
    print("Portable CV fonts are ready.")


if __name__ == "__main__":
    prepare_fonts()
