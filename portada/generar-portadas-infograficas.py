#!/usr/bin/env python3
"""Genera portadas SVG tipo infografia para las ediciones BisCoM.

Las portadas son livianas, locales y reutilizables: la portada principal y la
pagina interna apuntan al mismo archivo SVG.
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import textwrap

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITIO = RAIZ / "prototipo"
EDICIONES = json.loads((RAIZ / "agentes" / "ediciones.json").read_text(encoding="utf-8"))["ediciones"]
OUT = SITIO / "boletines" / "img" / "portadas"

PALETAS = {
    "precios": ("#103A72", "#2A72C4", "#DFF1FF", "#F7B731"),
    "sismed": ("#075E6E", "#00A3C4", "#E2F8FC", "#F4BC3F"),
    "diabetes": ("#4C1D95", "#8B5CF6", "#F2ECFF", "#36B37E"),
    "soberania": ("#075B48", "#2BB695", "#E8F8F3", "#F4BC3F"),
    "venas": ("#7C2D12", "#EA580C", "#FFF2E8", "#3B7AE0"),
    "especial": ("#4C1D95", "#2A52C4", "#F2ECFF", "#F4BC3F"),
}

SPECS = {
    "biscom22de2026": {
        "tema": "especial",
        "titulo": "Antidiabeticos: ventas que no cuadran",
        "sub": "$9,6 billones reportados a SISMED frente a entregas MiPres",
        "focos": ["2016-2025", "dos fuentes oficiales", "brecha de control"],
    },
    "biscom21de2026": {
        "tema": "soberania",
        "titulo": "Soberania farmaceutica en Colombia",
        "sub": "Ley 2386, CONPES 4170 y el reto de producir medicamentos esenciales",
        "focos": ["70% importados", "$1,37 billones", "2026-2035"],
    },
    "biscom21de2026-18a24may26": {
        "tema": "soberania",
        "titulo": "Soberania farmaceutica en tablas",
        "sub": "Ley 2386 y CONPES 4170, con datos liberados del boletin",
        "focos": ["16 tablas", "119 filas", "CONPES 4170"],
    },
    "biscom22de2025-26may01jun25": {
        "tema": "sismed",
        "titulo": "SISMED 2024: ventas y precios",
        "sub": "Reportes de laboratorios, mayoristas y transacciones finales",
        "focos": ["13 tablas", "161 filas", "mercado farmaceutico"],
    },
    "biscom22de2026-25a31may26": {
        "tema": "diabetes",
        "titulo": "Antidiabeticos y antiobesidad",
        "sub": "Ventas multimillonarias, prescripciones MiPres y resultados discutibles",
        "focos": ["62 tablas", "$9,6 billones", "SISMED vs MiPres"],
    },
    "biscom23de2025-02a08jun25": {
        "tema": "venas",
        "titulo": "Anticuerpos monoclonales",
        "sub": "Los biotecnologicos mas vendidos segun SISMED 2015-2024",
        "focos": ["6 tablas", "$4,3 billones", "2015-2024"],
    },
    "biscom23de2026-01a07jun26": {
        "tema": "diabetes",
        "titulo": "Resultados en salud: diabetes y obesidad",
        "sub": "Cuenta de Alto Costo, MiPres y ventas de medicamentos nuevos",
        "focos": ["5 tablas", "CAC", "fuentes y usos"],
    },
    "biscom24de2025-09a15jun25": {
        "tema": "diabetes",
        "titulo": "Antidiabeticos y adelgazantes",
        "sub": "Del exito terapeutico relativo al desastre economico",
        "focos": ["10 tablas", "2015-2024", "gliflozinas y glutidas"],
    },
    "biscom24de2026-08a14jun26": {
        "tema": "sismed",
        "titulo": "Circular 21: nuevo reporte SISMED",
        "sub": "Unidad minima, actores, archivos planos y trazabilidad de precios",
        "focos": ["17 tablas", "UMD", "reporte tecnico"],
    },
    "biscom25de2026-15a21jun26": {
        "tema": "precios",
        "titulo": "Circular 22: precios maximos",
        "sub": "Actualizacion del regimen de control directo de medicamentos",
        "focos": ["16 tablas", "PMV", "control directo"],
    },
    "biscom29de2026-13a19jul26": {
        "tema": "soberania",
        "titulo": "Ley 2386 y CONPES 4170",
        "sub": "Hoja de ruta, inversion y brechas de soberania farmaceutica",
        "focos": ["17 tablas", "$1,37 billones", "produccion nacional"],
    },
    "biscom31de2026-27jul02ago26": {
        "tema": "venas",
        "titulo": "Venas abiertas: monoclonales",
        "sub": "Una lectura de la crisis desde medicamentos de alto impacto",
        "focos": ["7 tablas", "oncologia", "alto costo"],
    },
    "biscom32de2026-03a09ago26": {
        "tema": "precios",
        "titulo": "Circular 22: regimen de control",
        "sub": "Trazabilidad, agrupaciones terapeuticas y precio maximo de venta",
        "focos": ["15 tablas", "74 filas", "PMV"],
    },
    "biscom35de2025-25a31ago25": {
        "tema": "venas",
        "titulo": "Desabastecimiento de medicamentos",
        "sub": "Factores estructurales y coyunturales de la crisis",
        "focos": ["10 tablas", "110 filas", "venas abiertas"],
    },
    "biscom35de2026-24a30ago26": {
        "tema": "precios",
        "titulo": "Inconsistencias en precios regulados",
        "sub": "Nuevo listado de la CNPMyDM bajo revision",
        "focos": ["en revision", "CNPMyDM", "datos por cerrar"],
    },
    "biscom36de2026-31ago06sep26": {
        "tema": "venas",
        "titulo": "30 dias de MinSalud",
        "sub": "Seguimiento defensor de la salud y pacientes",
        "focos": ["seguimiento", "pacientes", "gestion publica"],
    },
    "biscom38de2026-14a20sep26": {
        "tema": "precios",
        "titulo": "Errores multimillonarios en precios",
        "sub": "CUMs, muestras medicas y transacciones con precio regulado",
        "focos": ["9 tablas", "119 precios > $100 millones", "33 muestras medicas"],
    },
}


def esc(txt: str) -> str:
    return html.escape(str(txt), quote=True)


def lines(txt: str, width: int, limit: int) -> list[str]:
    out = textwrap.wrap(str(txt), width=width, break_long_words=False)
    return out[:limit]


def text_block(items: list[str], x: int, y: int, size: int, weight: int, fill: str, width: int, limit: int, lh: int) -> str:
    ys = []
    n = 0
    for item in items:
        for line in lines(item, width, limit - n):
            ys.append(f'<text x="{x}" y="{y + n * lh}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(line)}</text>')
            n += 1
            if n >= limit:
                return "\n".join(ys)
    return "\n".join(ys)


def icons(tema: str, c1: str, c2: str, accent: str) -> str:
    if tema in ("precios",):
        return f"""
<g transform="translate(660 185)">
  <rect x="0" y="0" width="370" height="270" rx="28" fill="#fff" stroke="{c1}" stroke-width="4"/>
  <rect x="28" y="35" width="314" height="36" rx="18" fill="{c2}" opacity=".16"/>
  <rect x="28" y="95" width="314" height="34" rx="17" fill="{accent}" opacity=".28"/>
  <rect x="28" y="155" width="314" height="34" rx="17" fill="{c2}" opacity=".16"/>
  <path d="M55 228h245" stroke="{c1}" stroke-width="9" stroke-linecap="round"/>
  <path d="M55 228h125" stroke="{accent}" stroke-width="9" stroke-linecap="round"/>
  <path d="M295 120l34 58h-68z" fill="{accent}" stroke="{c1}" stroke-width="4"/>
  <text x="286" y="162" font-size="42" font-weight="900" fill="{c1}">!</text>
</g>"""
    if tema in ("sismed",):
        return f"""
<g transform="translate(650 170)">
  <ellipse cx="190" cy="45" rx="150" ry="42" fill="#fff" stroke="{c1}" stroke-width="4"/>
  <path d="M40 45v205c0 23 67 42 150 42s150-19 150-42V45" fill="#fff" stroke="{c1}" stroke-width="4"/>
  <ellipse cx="190" cy="250" rx="150" ry="42" fill="{c2}" opacity=".13" stroke="{c1}" stroke-width="4"/>
  <path d="M72 112h236M72 174h236" stroke="{c1}" stroke-width="3" opacity=".35"/>
  <circle cx="84" cy="112" r="14" fill="{accent}"/>
  <circle cx="296" cy="174" r="14" fill="{accent}"/>
  <path d="M-10 145h-105m105 0-28-24m28 24-28 24M390 145h105m-105 0 28-24m-28 24 28 24" stroke="{c2}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
</g>"""
    if tema in ("diabetes", "especial"):
        return f"""
<g transform="translate(650 160)">
  <rect x="0" y="220" width="58" height="86" rx="14" fill="{c2}" opacity=".85"/>
  <rect x="80" y="160" width="58" height="146" rx="14" fill="{accent}" opacity=".86"/>
  <rect x="160" y="96" width="58" height="210" rx="14" fill="{c1}" opacity=".88"/>
  <rect x="240" y="40" width="58" height="266" rx="14" fill="{c2}" opacity=".92"/>
  <path d="M-20 306h355" stroke="{c1}" stroke-width="5" stroke-linecap="round"/>
  <circle cx="390" cy="86" r="45" fill="#fff" stroke="{c1}" stroke-width="5"/>
  <circle cx="390" cy="86" r="17" fill="{accent}"/>
  <path d="M350 178c45-42 81-42 126 0" fill="none" stroke="{c2}" stroke-width="16" stroke-linecap="round"/>
  <path d="M350 178c45 42 81 42 126 0" fill="none" stroke="{c1}" stroke-width="16" stroke-linecap="round"/>
</g>"""
    if tema in ("soberania",):
        return f"""
<g transform="translate(615 150)">
  <rect x="60" y="168" width="410" height="120" rx="16" fill="#fff" stroke="{c1}" stroke-width="4"/>
  <rect x="100" y="102" width="82" height="66" rx="14" fill="{accent}" opacity=".45" stroke="{c1}" stroke-width="4"/>
  <rect x="224" y="70" width="118" height="98" rx="14" fill="{c2}" opacity=".25" stroke="{c1}" stroke-width="4"/>
  <rect x="382" y="120" width="70" height="48" rx="12" fill="{accent}" opacity=".55" stroke="{c1}" stroke-width="4"/>
  <path d="M88 168V92l42 36 42-36v76M244 70V28l38 30 38-30v42M405 120V82l30 24 30-24v86" fill="none" stroke="{c1}" stroke-width="4" stroke-linejoin="round"/>
  <path d="M120 222h290M120 252h210" stroke="{c1}" stroke-width="12" stroke-linecap="round" opacity=".22"/>
  <circle cx="95" cy="330" r="22" fill="{accent}"/><circle cx="265" cy="330" r="22" fill="{c2}"/><circle cx="435" cy="330" r="22" fill="{accent}"/>
  <path d="M117 330h126M287 330h126" stroke="{c1}" stroke-width="7" stroke-linecap="round"/>
</g>"""
    return f"""
<g transform="translate(650 155)">
  <path d="M190 8c92 0 166 74 166 166s-74 166-166 166S24 266 24 174 98 8 190 8z" fill="#fff" stroke="{c1}" stroke-width="5"/>
  <path d="M190 58v232M74 174h232" stroke="{c2}" stroke-width="34" stroke-linecap="round"/>
  <path d="M34 322c95-76 208-76 313 0" fill="none" stroke="{accent}" stroke-width="17" stroke-linecap="round"/>
  <path d="M390 62h100M390 112h150M390 162h118M390 212h138" stroke="{c1}" stroke-width="10" stroke-linecap="round" opacity=".55"/>
</g>"""


def svg_for(ed: dict) -> str:
    spec = SPECS.get(ed["id"], {})
    tema = spec.get("tema", "precios")
    c1, c2, bg, accent = PALETAS[tema]
    title = spec.get("titulo", ed["titulo"])
    sub = spec.get("sub", ed.get("resumen", ""))
    focos = spec.get("focos", ed.get("datos", []))[:3]
    etiqueta = ed["etiqueta"].replace(" · ", "  |  ")
    fecha = ed.get("fecha", "")
    chip_y = 500
    chip_svg = []
    chip_x = 64
    for foco in focos:
        w = max(185, min(300, 16 * len(foco) + 46))
        chip_svg.append(f'<rect x="{chip_x}" y="{chip_y}" width="{w}" height="54" rx="27" fill="#fff" stroke="{c2}" stroke-width="2"/>')
        chip_svg.append(f'<text x="{chip_x + 24}" y="{chip_y + 35}" font-size="22" font-weight="900" fill="{c1}">{esc(foco)}</text>')
        chip_x += w + 18
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675" role="img" aria-label="{esc(title)}">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{bg}"/>
    <stop offset=".62" stop-color="#fff"/>
    <stop offset="1" stop-color="{bg}"/>
  </linearGradient>
  <pattern id="grid" width="44" height="44" patternUnits="userSpaceOnUse">
    <path d="M44 0H0V44" fill="none" stroke="{c1}" stroke-opacity=".07" stroke-width="2"/>
  </pattern>
</defs>
<rect width="1200" height="675" fill="url(#g)"/>
<rect width="1200" height="675" fill="url(#grid)"/>
<rect x="0" y="0" width="1200" height="74" fill="{c1}"/>
<text x="64" y="46" font-size="25" font-weight="900" fill="#fff">{esc(etiqueta)}</text>
<text x="1136" y="46" text-anchor="end" font-size="18" font-weight="800" fill="#DDEBFF">{esc(fecha)}</text>
<rect x="64" y="112" width="476" height="54" rx="27" fill="{c2}" opacity=".13"/>
<text x="91" y="147" font-size="22" font-weight="900" fill="{c1}">Observamed STAR</text>
{text_block([title], 64, 232, 54, 900, "#101827", 23, 3, 60)}
{text_block([sub], 66, 405, 28, 750, "#374151", 40, 3, 36)}
{"".join(chip_svg)}
{icons(tema, c1, c2, accent)}
<path d="M64 606h1015" stroke="{c1}" stroke-opacity=".18" stroke-width="2"/>
<text x="64" y="638" font-size="18" font-weight="800" fill="#5D6B7B">Boletin BisCoM convertido a tablas e imagenes legibles</text>
<text x="1136" y="638" text-anchor="end" font-size="18" font-weight="900" fill="{c1}">Observatorio del Medicamento</text>
</svg>
"""


def write_svgs() -> dict[str, str]:
    OUT.mkdir(parents=True, exist_ok=True)
    paths = {}
    for ed in EDICIONES:
        if ed["id"] not in SPECS:
            continue
        p = OUT / f'{ed["id"]}.svg'
        p.write_text(svg_for(ed), encoding="utf-8")
        paths[ed["id"]] = f'boletines/img/portadas/{ed["id"]}.svg'
    return paths


def patch_generated_pages() -> int:
    css = """.ed-cover{margin:0 0 26px;background:#fff;border:0;border-radius:0;padding:0;box-shadow:none;overflow:visible}.ed-cover a{display:block;cursor:zoom-in}.ed-cover a:focus-visible{outline:3px solid #087d85;outline-offset:4px}.ed-cover img{display:block;width:100%;height:auto;border-radius:0}"""
    changed = 0
    for ed in EDICIONES:
        if ed["id"] not in SPECS:
            continue
        url = ed.get("url", "")
        if url.startswith("../"):
            continue
        path = SITIO / "boletines" / url
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if ".ed-cover{" not in text:
            text = text.replace("</style>", css + "\n</style>", 1)
        else:
            text = re.sub(r'\.ed-cover\{[^}]*\}(?:\.ed-cover[^{}]*\{[^}]*\})*', css, text, count=1)
        ext = "webp" if (OUT / f'{ed["id"]}.webp').exists() else "svg"
        src = f'img/portadas/{ed["id"]}.{ext}'
        figure = f'<figure class="ed-cover"><a href="{src}" target="_blank" rel="noopener" aria-label="Ampliar la síntesis visual de {esc(ed["etiqueta"])}"><img src="{src}" alt="Síntesis visual: {esc(ed["titulo"])}" loading="eager" decoding="async"/></a></figure>'
        text = re.sub(r'<figure class="ed-cover">.*?</figure>\n?', "", text, flags=re.S)
        text = re.sub(r'(<div class="autor">.*?</div>\n)', r"\1" + figure + "\n", text, count=1, flags=re.S)
        path.write_text(text, encoding="utf-8")
        changed += 1
    return changed


def patch_legacy_page(filename: str, ed_id: str) -> bool:
    path = SITIO / filename
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    css = """.ed-cover{margin:22px 0 0;background:#fff;border:0;border-radius:0;padding:0;box-shadow:none;overflow:visible}.ed-cover a{display:block;cursor:zoom-in}.ed-cover a:focus-visible{outline:3px solid #087d85;outline-offset:4px}.ed-cover img{display:block;width:100%;height:auto;border-radius:0}"""
    if ".ed-cover{" not in text:
        text = text.replace("</style>", css + "\n</style>", 1)
    else:
        text = re.sub(r'\.ed-cover\{[^}]*\}(?:\.ed-cover[^{}]*\{[^}]*\})*', css, text, count=1)
    ext = "webp" if (OUT / f'{ed_id}.webp').exists() else "svg"
    src = f'boletines/img/portadas/{ed_id}.{ext}'
    figure = f'<figure class="ed-cover"><a href="{src}" target="_blank" rel="noopener" aria-label="Ampliar la síntesis visual"><img src="{src}" alt="Síntesis visual: {esc(SPECS[ed_id]["titulo"])}" loading="eager" decoding="async"/></a></figure>'
    text = re.sub(r'<figure class="ed-cover">.*?</figure>\n?', "", text, flags=re.S)
    if '<div class="firma">' in text:
        text = text.replace('<div class="firma">', figure + "\n    " + '<div class="firma">', 1)
    else:
        text = re.sub(r'(</h1>\n)', r"\1" + figure + "\n", text, count=1)
    path.write_text(text, encoding="utf-8")
    return True


def main() -> None:
    paths = write_svgs()
    pages = patch_generated_pages()
    legacy = sum([patch_legacy_page("boletin.html", "biscom21de2026"), patch_legacy_page("boletin-22.html", "biscom22de2026")])
    print(f"{len(paths)} portadas SVG generadas en {OUT}")
    print(f"{pages} paginas de boletin actualizadas + {legacy} paginas hechas a mano")


if __name__ == "__main__":
    main()
