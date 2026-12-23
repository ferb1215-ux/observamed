#!/usr/bin/env python3
"""Pone las gráficas de cada edición, en grande y con zoom, arriba en la página del boletín.

Lee agentes/graficos/<slug>.json (gráficas hechas con obs-grafico y datos verificados del tablas.json)
y, si la edición trae infografías originales del doctor, también las muestra. Se puede correr las veces
que sea: reemplaza lo que hay entre <!--GRAFS--> y <!--/GRAFS-->.
"""
import json, html, pathlib, re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BOL = RAIZ / "prototipo" / "boletines"
MAN = RAIZ / "agentes" / "graficos"

# Infografías originales que el doctor publica en la edición (archivos ya en prototipo/img)
ORIGINALES = {
    "biscom29de2026-13a19jul26": [
        ("../img/infog-ley2386-hd.webp", "Infografía de Misión Salud sobre la Ley 2386 de 2024: autonomía sanitaria en Colombia"),
        ("../img/infog-conpes-hd.webp", "Infografía del CONPES 4170 de 2025: soberanía sanitaria, hoja de ruta 2026–2035"),
    ],
    "biscom21de2026-18a24may26": [
        ("../img/infog-ley2386-hd.webp", "Infografía de Misión Salud sobre la Ley 2386 de 2024: autonomía sanitaria en Colombia"),
        ("../img/infog-conpes-hd.webp", "Infografía del CONPES 4170 de 2025: soberanía sanitaria, hoja de ruta 2026–2035"),
    ],
}

CSS = """<style id="grafs-css">
.grafs{margin:30px 0 34px}
.grafs h2{font-size:1.35rem;font-weight:900;letter-spacing:0;margin-bottom:4px}
.grafs .gs{color:#6B7280;font-size:.92rem;margin-bottom:16px}
.grafs .gg{display:grid;gap:18px}
.grafs figure{margin:0;background:#fff;border:1px solid #E4E7EC;border-radius:8px;overflow:hidden}
.grafs figure button{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in}
.grafs figure img{display:block;width:100%;height:auto}
.grafs figcaption{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:10px 16px;font-size:.84rem;color:#4B5563;border-top:1px solid #EEF1F5}
.grafs figcaption a{font-weight:800;color:#2A52C4;white-space:nowrap}
.grafs h3{font-size:.78rem;letter-spacing:0;text-transform:uppercase;color:#2A52C4;margin:26px 0 12px}
.zoom{position:fixed;inset:0;background:rgba(11,18,32,.92);z-index:999;display:none;overflow:auto;cursor:zoom-out;padding:24px}
.zoom.on{display:block}
.zoom img{display:block;margin:0 auto;max-width:none;width:min(1800px,100%);height:auto;border-radius:8px;background:#fff}
.zoom .zx{position:fixed;top:12px;right:18px;color:#fff;font-size:2.2rem;background:none;border:0;cursor:pointer}
.zoom.grande img{width:max(1800px,100%);max-width:none}
</style>"""
JS = """<script id="grafs-js">
(function(){var z=document.createElement('div');z.className='zoom';z.innerHTML='<button class="zx" aria-label="Cerrar">×</button><img alt=""/>';
document.body.appendChild(z);var im=z.querySelector('img');
document.querySelectorAll('.grafs figure button').forEach(function(b){b.addEventListener('click',function(){
 im.src=b.querySelector('img').src;im.alt=b.querySelector('img').alt;z.classList.remove('grande');z.classList.add('on');document.body.style.overflow='hidden';});});
im.addEventListener('click',function(e){e.stopPropagation();z.classList.toggle('grande');});
function cerrar(){z.classList.remove('on');document.body.style.overflow='';}
z.addEventListener('click',cerrar);addEventListener('keydown',function(e){if(e.key==='Escape')cerrar();});})();
</script>"""

def e(s): return html.escape(str(s), quote=True)

def ligera(rel):
    """Sirve WebP en vez de PNG: pesa ~4 veces menos y en Netlify el ancho de banda cuesta créditos."""
    svg = (BOL / rel).with_suffix('.svg')
    if svg.exists(): return str(pathlib.Path(rel).with_suffix('.svg'))
    if not rel.endswith(".png"): return rel
    png = BOL / rel; webp = png.with_suffix(".webp")
    if png.exists() and (not webp.exists() or webp.stat().st_mtime < png.stat().st_mtime):
        from PIL import Image
        Image.open(png).convert("RGB").save(webp, "WEBP", quality=82, method=6)
    return rel[:-4] + ".webp" if webp.exists() else rel

def figura(src, alt, pie):
    return (f'<figure><button type="button" aria-label="Ampliar: {e(alt)}"><img src="{e(src)}" alt="{e(alt)}" loading="lazy"/></button>'
            f'<figcaption><span>{e(pie)}</span><a href="{e(src)}" target="_blank" rel="noopener">Ver en grande ↗</a></figcaption></figure>')

def bloque(slug):
    partes = []
    m = MAN / f"{slug}.json"
    if m.exists():
        gs = [g for g in json.loads(m.read_text()).get("graficos", []) if (BOL / g["archivo"]).exists()]
        if gs:
            partes.append('<h2>Lo más importante, en gráficas</h2>')
            partes.append('<div class="gg">' + "".join(figura(ligera(g["archivo"]), g["titular"], f"Gráfica {i+1} de {len(gs)}") for i, g in enumerate(gs)) + '</div>')
    if slug in ORIGINALES:
        partes.append('<h3>Las MedInfo<em>Grafías</em> originales de esta edición</h3>' if partes else
                      '<h2>Las MedInfo<em>Grafías</em> de esta edición</h2>')
        partes.append('<div class="gg dos">' + "".join(figura(s, a, a) for s, a in ORIGINALES[slug]) + '</div>')
    return ('<!--GRAFS--><section class="grafs">' + "".join(partes) + '</section><!--/GRAFS-->') if partes else ''

hechas = 0
for pag in sorted(BOL.glob("biscom*.html")):
    slug = pag.stem
    if re.search(r"-\d+$", slug): continue          # solo la página de la edición, no las de cada tabla
    t = pag.read_text()
    t = re.sub(r"<!--GRAFS-->.*?<!--/GRAFS-->", "", t, flags=re.S)
    t = re.sub(r'<style id="grafs-css">.*?</style>', "", t, flags=re.S)
    t = re.sub(r'<script id="grafs-js">.*?</script>', "", t, flags=re.S)
    b = bloque(slug)
    if b:
        m = re.search(r'<p class="lead">.*?</p>', t, re.S)
        if not m: print("  sin lead:", slug); continue
        t = t[:m.end()] + "\n" + b + t[m.end():]
        t = t.replace("</head>", CSS + "</head>", 1).replace("</body>", JS + "</body>", 1)
        hechas += 1
    pag.write_text(t)
print(f"gráficas puestas en {hechas} ediciones")
