#!/usr/bin/env python3
"""Build the site logo SVGs (img/marca.svg, marca-blanco.svg, marca-iso.svg).

Doctor's request (16 Dec 2026): unify observamed.com and med-informatica.net only in
the logo. Use observamed.com's mark and name, and replace "Observatorio Médico" with
"STAR Samay Tatiana Andia Rey" in blue. Text is converted to outlines with Plus Jakarta
Sans (observamed.com's font), so it looks the same on every device without the font.

Needs fontTools: python3 hacer-logo.py  (writes into ../../prototipo/img/)
"""
import pathlib, re
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

AQUI = pathlib.Path(__file__).parent
IMG = AQUI.parent.parent / "prototipo" / "img"
FONT = AQUI / "PlusJakartaSans-wght.ttf"

NAME, STAR, REST = "Observamed", "STAR", " Samay Tatiana Andia Rey"
MARK = 56          # mark height in px (viewBox is 64 tall)
X0 = MARK + 12     # where the text starts


def instance(weight):
    return instancer.instantiateVariableFont(TTFont(FONT), {"wght": weight})


FONTS = {w: instance(w) for w in (500, 600, 800)}


def text_path(text, weight, size, x, baseline, tracking=0.0):
    """Outline `text` and return (svg path data, end x)."""
    font = FONTS[weight]
    gs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(gs)
    for ch in text:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
        x += hmtx[g][0] * scale + tracking
    return pen.getCommands(), x


def mark_paths():
    svg = (AQUI / "signo-observamed-com.svg").read_text(encoding="utf-8")
    paths = re.findall(r'<path\s+id="[^"]*"\s+style="([^"]*)"\s+d="([^"]*)"', svg)
    fills = [re.search(r"fill:(#[0-9a-fA-F]{6})", st).group(1) for st, _ in paths]
    return [(f, d) for f, (_, d) in zip(fills, paths)]


def build(name_color, sub_color, mark_light, mark_dark):
    s = MARK / 320
    name_d, end1 = text_path(NAME, 800, 31, X0, 31, tracking=-0.4)
    star_d, x = text_path(STAR, 800, 14.2, X0 + 1, 52, tracking=0.9)
    rest_d, end2 = text_path(REST, 600, 14.2, x, 52, tracking=0.15)
    width = round(max(end1, end2) + 2)
    (_, d1), (_, d2) = mark_paths()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 64" role="img" '
            f'aria-label="Observamed · STAR Samay Tatiana Andia Rey">'
            f'<g transform="translate(0,4) scale({s:.5f})"><path fill="{mark_light}" fill-rule="evenodd" d="{d1}"/>'
            f'<path fill="{mark_dark}" fill-rule="evenodd" d="{d2}"/></g>'
            f'<path fill="{name_color}" d="{name_d}"/>'
            f'<path fill="{sub_color}" d="{star_d}"/><path fill="{sub_color}" d="{rest_d}"/></svg>\n')


def build_iso():
    (_, d1), (_, d2) = mark_paths()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 320" role="img" aria-label="Observamed">'
            f'<path fill="#82b1ff" fill-rule="evenodd" d="{d1}"/><path fill="#0d47a1" fill-rule="evenodd" d="{d2}"/></svg>\n')


def build_banner():
    """Top-strip micro-banner, a copy of observamed.com's header (doctor, 22 Dec 2026):
    dark background, the trio, "Observamed" and "Observatorio Médico · STAR"."""
    W, H, M = 340, 136, 76            # canvas and mark height
    s = M / 320
    x0 = 22 + 320 * s + 14
    name_d, e1 = text_path("Observamed", 800, 38, x0, 66, tracking=-0.5)
    sub_d, x = text_path("Observatorio Médico · ", 500, 15.5, x0 + 1, 92)
    star_d, e2 = text_path("STAR", 500, 12.7, x, 92, tracking=1.3)
    w = max(e1, e2)
    dx = (W - (w - 22)) / 2 - 22      # center the lockup horizontally
    (_, d1), (_, d2) = mark_paths()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="Observamed · Observatorio Médico · STAR">'
            f'<rect width="{W}" height="{H}" rx="14" fill="#0f1115"/><g transform="translate({dx:.1f},0)">'
            f'<g transform="translate(22,{(H - M) / 2:.1f}) scale({s:.5f})"><path fill="#82b1ff" fill-rule="evenodd" d="{d1}"/>'
            f'<path fill="#0d47a1" fill-rule="evenodd" d="{d2}"/></g>'
            f'<path fill="#b0c6ff" d="{name_d}"/><path fill="#c4c6d0" d="{sub_d}"/><path fill="#c4c6d0" d="{star_d}"/></g></svg>\n')


def build_favicon():
    """Favicon: the trio, told apart from observamed.com's by the site's gold (doctor, 22 Dec 2026)."""
    (_, d1), (_, d2) = mark_paths()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 340 340">'
            f'<path fill="#F4BC3F" fill-rule="evenodd" d="{d1}"/><path fill="#0B2A6B" fill-rule="evenodd" d="{d2}"/></svg>\n')


if __name__ == "__main__":
    (IMG / "marca.svg").write_text(build("#0d47a1", "#1e63c4", "#82b1ff", "#0d47a1"), encoding="utf-8")
    (IMG / "marca-blanco.svg").write_text(build("#9cc2ff", "#cfe0ff", "#82b1ff", "#1e5fc0"), encoding="utf-8")
    (IMG / "marca-iso.svg").write_text(build_iso(), encoding="utf-8")
    (IMG / "banner-observamed.svg").write_text(build_banner(), encoding="utf-8")
    (IMG / "favicon.svg").write_text(build_favicon(), encoding="utf-8")
    print("ok: marca.svg, marca-blanco.svg, marca-iso.svg, banner-observamed.svg, favicon.svg")
