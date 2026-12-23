#!/usr/bin/env python3
"""Arma los posts de Instagram (1080x1350, formato 4:5) a partir de las gráficas YA verificadas.

No inventa nada: cada post sale del manifiesto agentes/graficos/<slug>.json (titular, cifras, qué
significa y fuente, todo comprobado contra el tablas.json de la edición). El dibujo lo hace Chrome
con HTML, igual que obs-grafico — sin IA de imágenes, así las cifras no se pueden torcer.

Deja en instagram/posts/:  <slug>-gN.png  +  <slug>-gN.txt (texto del post)  +  revisar.html
(hoja para que el doctor apruebe). Se puede correr las veces que sea.
"""
import os, shutil  # Chrome path: CHROME_BIN or the usual Mac/Linux locations
import json, html, pathlib, re, subprocess, tempfile, importlib.machinery, importlib.util, base64, os, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MAN = RAIZ / "agentes" / "graficos"
SAL = RAIZ / "instagram" / "posts"
LOGO = RAIZ / "prototipo" / "img" / "logo-biscom.jpg"
CH = (os.environ.get("CHROME_BIN") or next((c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or "") if c and os.path.exists(c)), "google-chrome"))
IG = "@observamedstar2026"

# El dibujo de cada tipo de gráfica (cifra, barras, contra, linea) es el mismo de obs-grafico
_loader = importlib.machinery.SourceFileLoader("obsg", str(next((c for c in (RAIZ / "bin/obs-grafico", pathlib.Path.home() / ".local/bin/obs-grafico") if c.exists()), RAIZ / "bin/obs-grafico")))
G = importlib.util.module_from_spec(importlib.util.spec_from_loader("obsg", _loader))
_loader.exec_module(G)

CSS = G.CSS + """
html,body{width:1080px;height:1350px;overflow:hidden}
.p{width:1080px;height:1350px;display:flex;flex-direction:column;padding:56px 64px 46px;position:relative;
  background:radial-gradient(1000px 560px at 90% -10%,rgba(0,163,196,.13),transparent 62%),
             radial-gradient(900px 520px at -10% 110%,rgba(59,122,224,.12),transparent 62%),#F7FAFF}
.p::after{content:'';position:absolute;inset:0;pointer-events:none;opacity:.5;
  background-image:radial-gradient(rgba(42,82,196,.11) 1.2px,transparent 1.8px);background-size:30px 30px;
  -webkit-mask-image:linear-gradient(180deg,#000,transparent 60%)}
.cab{position:relative;display:flex;align-items:center;justify-content:space-between;gap:20px;margin-bottom:38px}
.cab img{height:92px;border-radius:12px;box-shadow:0 4px 16px rgba(17,24,39,.18)}
.cab .ed{font-size:22px;font-weight:900;color:#fff;background:linear-gradient(135deg,#2A52C4,#00A3C4);
  padding:14px 24px;border-radius:99px;white-space:nowrap}
.p .k{font-size:20px;margin-bottom:18px}
.p h1{font-size:60px;letter-spacing:-2px;line-height:1.08;margin-bottom:0}
.medio{position:relative;flex:1;display:flex;flex-direction:column;justify-content:center;padding:34px 0}
.p .lec{margin-top:0;font-size:27px;padding:22px 28px;border-left-width:6px}
.p .pie2{font-size:18px;margin-top:26px;padding-top:18px}
.cta{position:relative;margin-top:22px;display:flex;align-items:center;justify-content:space-between;gap:16px;
  background:#0B1220;color:#fff;border-radius:18px;padding:20px 26px;font-size:24px;font-weight:800}
.cta b{color:#5EE1F5}
/* gráficas, más grandes para el celular */
.p .cif b{font-size:190px;letter-spacing:-7px}
.p .cif p{font-size:32px;max-width:900px}
.p .co{grid-template-columns:1fr;gap:18px}
.p .co .lado{padding:30px;border-radius:24px}
.p .co .lado small{font-size:21px}
.p .co .lado b{font-size:78px;letter-spacing:-3px}
.p .co .vs{justify-self:center;font-size:24px;padding:12px 26px}
.p .br{gap:22px}
.p .br .fila{grid-template-columns:300px 1fr auto;gap:16px}
.p .br .et{font-size:23px}
.p .br .pista{height:34px}
.p .br .va{font-size:25px;white-space:nowrap}
.p .ln{gap:20px}
.p .ln .paso{grid-template-columns:270px 1fr;gap:22px}
.p .ln .fe{font-size:22px;padding:14px 10px}
.p .ln .tx{font-size:25px}
"""

# Posts que repiten otro (mismo dato en dos ediciones). Revisado a ojo el 7 oct 2026; se queda el primero.
REPETIDOS = {
    "biscom29de2026-13a19jul26-g1": "biscom21de2026-18a24may26-g1",   # 7 de cada 10 importados
    "biscom29de2026-13a19jul26-g2": "biscom21de2026-18a24may26-g2",   # EUR 3.448 vs 415 millones
    "biscom29de2026-13a19jul26-g3": "biscom21de2026-18a24may26-g4",   # 12 de 6.090 registros
    "biscom29de2026-13a19jul26-g4": "biscom21de2026-18a24may26-g3",   # 0,31% del PIB en I+D
    "biscom23de2026-01a07jun26-g1": "biscom22de2026-25a31may26-g1",   # antidiabéticos nuevos x17
    "biscom23de2026-01a07jun26-g2": "biscom22de2026-25a31may26-g3",   # metformina $68.091 millones
    "biscom25de2026-15a21jun26-g2": "biscom25de2026-15a21jun26-g1",   # 528 / 33 / 22 mercados
    "biscom32de2026-03a09ago26-g2": "biscom25de2026-15a21jun26-g1",
    "biscom31de2026-27jul02ago26-g3": "biscom25de2026-15a21jun26-g3", # +9,6% y -7,43%
    "biscom35de2025-25a31ago25-g4": "biscom24de2025-09a15jun25-g1",   # hipoglicemiantes 2015-2024
}

def e(s): return html.escape(str(s).strip())

def edicion(slug):
    m = re.match(r"biscom(\d+)de(\d{4})", slug)
    return f"BisCoM {m.group(1)} · {m.group(2)}" if m else "BisCoM"

def cuerpo(spec):
    """Saca solo la gráfica (sin título ni pie) del HTML que arma obs-grafico."""
    t = G.render(spec, "x")
    if not t: return None
    return re.search(r'<div class="wrap">(.*)</div><div class="pie2">', t, re.S).group(1)

def pagina(g, slug, logo64):
    tema = g["antetitulo"].split("·", 1)[-1].strip()
    fuente = re.sub(r"^Fuente:\s*", "", g["fuente"])
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="p">'
            f'<div class="cab"><img src="data:image/jpeg;base64,{logo64}" alt=""/><span class="ed">{e(edicion(slug))}</span></div>'
            f'<div class="k">{e(tema)}</div><h1>{e(g["titular"])}</h1>'
            f'<div class="medio"><div class="wrap">{cuerpo(g["spec"])}</div></div>'
            f'<div class="lec"><b>Qué significa:</b> {e(g["que_significa"])}</div>'
            f'<div class="pie2"><span>Fuente: {e(fuente)}</span><span>OBSERVAMED STAR</span></div>'
            f'<div class="cta"><span>Boletín completo: <b>enlace en la bio</b></span><span>{IG}</span></div>'
            f'</div>{AJUSTE}</body></html>')

# Si un titular o una gráfica largos no caben en 1350 px, achica la letra poco a poco (sin cortar nada)
AJUSTE = """<script>(function(){var p=document.querySelector('.p'),h=p.querySelector('h1'),w=p.querySelector('.medio'),n=0;
p.style.height='auto';
while(p.scrollHeight>1350&&n<40){n++;
 h.style.fontSize=(parseFloat(getComputedStyle(h).fontSize)*0.95)+'px';
 w.style.zoom=Math.max(0.6,(parseFloat(w.style.zoom||1)-0.03));}
p.style.height='1350px';})();</script>"""

# ---------------------------------------------------------------------------------------------
# FORMATO "ÚLTIMA HORA" (7 oct 2026, pedido del usuario, como @ultimahoracol): franja blanca con la
# sección en pastilla y la marca a la derecha, titular grande en letra condensada, y abajo — donde
# ellos ponen la foto — la gráfica verificada sobre fondo oscuro.
# ---------------------------------------------------------------------------------------------
OSWALD = RAIZ / "instagram" / "fuentes" / "Oswald.ttf"
SECCIONES = [("circular", "PRECIOS MÁXIMOS"), ("listado", "PRECIOS MÁXIMOS"), ("antidiab", "DIABETES"),
             ("anticuerpo", "BIOTECNOLÓGICOS"), ("soberan", "SOBERANÍA"), ("financiamiento", "SISTEMA DE SALUD"),
             ("ventas", "MERCADO")]
def seccion(tema):
    t = tema.lower()
    return next((v for k, v in SECCIONES if k in t), "MEDICAMENTOS")

CSS_UH = G.CSS + """
html,body{width:1080px;height:1350px;overflow:hidden;background:#fff}
.u{width:1080px;height:1350px;display:flex;flex-direction:column;font-family:-apple-system,Arial,sans-serif}
.top{display:flex;justify-content:space-between;align-items:center;padding:26px 30px 0}
.sec{display:inline-flex;align-items:center;gap:10px;background:#2A52C4;color:#fff;font:600 31px/1 'Oswald';
  letter-spacing:.06em;padding:9px 16px 10px 12px;border-radius:6px}
.sec i{width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:inset 0 0 0 5px #5EE1F5}
.marca{font:600 34px/1 'Oswald';letter-spacing:.08em;color:#2A52C4;text-align:right}
.marca small{display:block;font:500 20px/1.3 'Oswald';letter-spacing:.1em;color:#6B7280;margin-top:4px}
.tit{height:400px;display:flex;align-items:center;justify-content:center;padding:6px 34px 14px}
.tit h2{font:600 74px/1.16 'Oswald';color:#0B1220;text-align:center;letter-spacing:-.3px}
.raya{height:9px;background:linear-gradient(90deg,#2A52C4,#00A3C4,#5EE1F5,#F59E0B)}
.foto{flex:1;position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:center;padding:40px 56px 70px;
  background:radial-gradient(700px 420px at 85% 0%,rgba(0,163,196,.35),transparent 65%),
             radial-gradient(700px 460px at 0% 100%,rgba(59,122,224,.35),transparent 65%),#0B1530}
.foto::after{content:'';position:absolute;inset:0;pointer-events:none;opacity:.35;
  background-image:radial-gradient(rgba(255,255,255,.14) 1.2px,transparent 1.8px);background-size:30px 30px}
.foto .wrap{position:relative;z-index:1;transform-origin:center}
.pie{position:absolute;left:56px;right:56px;bottom:24px;z-index:1;display:flex;justify-content:space-between;gap:24px;
  font-size:19px;font-weight:700;color:rgba(255,255,255,.62)}
.pie b{color:#5EE1F5;white-space:nowrap}
/* gráficas en versión oscura y grandes */
.u .cif b{font-size:230px;letter-spacing:-7px;background:linear-gradient(120deg,#5EE1F5,#fff);-webkit-background-clip:text;background-clip:text}
.u .cif p{font-size:40px;line-height:1.35;color:#DCE6F7;max-width:900px}
.u .co{grid-template-columns:1fr;gap:16px}
.u .co .lado{padding:34px 24px;border-radius:24px;border:0}
.u .co .lado small{font-size:25px}
.u .co .lado b{font-size:100px;letter-spacing:-4px}
.u .co .vs{justify-self:center;font-size:30px;padding:14px 30px}
.u .br{gap:30px}
.u .br .fila{grid-template-columns:330px 1fr auto;gap:18px}
.u .br .et{font-size:29px;color:#fff}
.u .br .pista{height:44px;background:rgba(255,255,255,.14)}
.u .br .llena{background:linear-gradient(90deg,#3B7AE0,#5EE1F5)}
.u .br .va{font-size:31px;color:#5EE1F5;white-space:nowrap}
.u .ln{gap:30px}
.u .ln .paso{grid-template-columns:300px 1fr;gap:26px}
.u .ln .fe{font-size:28px;padding:18px 12px;background:linear-gradient(135deg,#3B7AE0,#00A3C4)}
.u .ln .tx{font-size:33px;font-weight:700;color:#E5ECF8;line-height:1.3}
"""

# Titular: achica la letra hasta que quepa en su franja. Gráfica: la encoge hasta que quepa en la "foto".
AJUSTE_UH = """<script>(function(){var t=document.querySelector('.tit'),h=t.querySelector('h2'),n=0;
while(h.scrollHeight>t.clientHeight-20&&n<40){n++;h.style.fontSize=(parseFloat(getComputedStyle(h).fontSize)*0.95)+'px';}
var c=document.querySelector('.cif b'),m=0;
while(c&&c.scrollWidth>c.clientWidth&&m<40){m++;c.style.fontSize=(parseFloat(getComputedStyle(c).fontSize)*0.94)+'px';}
var f=document.querySelector('.foto'),w=f.querySelector('.wrap'),z=1;
while(w.scrollHeight*z>f.clientHeight-110&&z>0.5){z-=0.03;}
w.style.zoom=z;})();</script>"""

def pagina_uh(g, slug):
    tema = g["antetitulo"].split("·", 1)[-1].strip()
    fuente = re.sub(r"^Fuente:\s*", "", g["fuente"])
    if "BisCoM" not in fuente: fuente += f" · {edicion(slug)}"
    fuente_css = f"@font-face{{font-family:'Oswald';src:url(data:font/ttf;base64,{base64.b64encode(OSWALD.read_bytes()).decode()}) format('truetype');font-weight:200 700}}"
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{fuente_css}{CSS_UH}</style></head><body><div class="u">'
            f'<div class="top"><span class="sec"><i></i>{e(seccion(tema))}</span>'
            f'<span class="marca">BOLETÍN BisCoM<small>OBSERVAMED STAR · {e(edicion(slug))}</small></span></div>'
            f'<div class="tit"><h2>{e(g["titular"])}</h2></div><div class="raya"></div>'
            f'<div class="foto"><div class="wrap">{cuerpo(g["spec"])}</div>'
            f'<div class="pie"><span>Fuente: {e(fuente)}</span><b>{IG}</b></div></div>'
            f'</div>{AJUSTE_UH}</body></html>')

FORMATO = "clasico" if "--clasico" in sys.argv else "uh"

def foto(htmltxt, salida):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(htmltxt); tmp = f.name
    for _ in range(3):                      # Chrome a veces se cuelga: máx 60 s y se reintenta
        try:
            subprocess.run([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1080,1350",
                            "--force-device-scale-factor=1", f"--screenshot={salida}", f"file://{tmp}"],
                           capture_output=True, timeout=60)
            break
        except subprocess.TimeoutExpired:
            subprocess.run(["pkill", "-f", tmp])
    os.unlink(tmp)

def texto_post(g, slug):
    tema = g["antetitulo"].split("·", 1)[-1].strip()
    fuente = re.sub(r"^Fuente:\s*", "", g["fuente"])
    return (f"{g['titular']}\n\n{g['que_significa']}\n\n"
            f"📊 Fuente: {fuente}" + ("" if "BisCoM" in fuente else f" · {edicion(slug)}") + "\n"
            f"📖 El boletín completo, con todas las tablas, está en el enlace de la bio.\n\n"
            f"Boletín BisCoM · Observatorio del Medicamento · Fundación Observamed STAR · desde 1991\n\n"
            f"#medicamentos #saludpublica #Colombia #preciosdemedicamentos #transparencia "
            f"{etiqueta(tema)} #Observamed\n")

ETIQUETAS = [("circular", "#preciosmaximos #regulacion"), ("listado", "#preciosmaximos #CNPMDM"),
             ("antidiab", "#diabetes #antidiabeticos"), ("anticuerpo", "#biotecnologicos #oncologia"),
             ("soberan", "#soberaniafarmaceutica"), ("financiamiento", "#sistemadesalud #UPC"),
             ("ventas", "#SISMED #mercadofarmaceutico")]
def etiqueta(tema):
    t = tema.lower()
    return next((v for k, v in ETIQUETAS if k in t), "#SISMED")

if __name__ == "__main__":
    SAL.mkdir(parents=True, exist_ok=True)
    logo64 = base64.b64encode(LOGO.read_bytes()).decode()
    hechos = []
    for m in sorted(MAN.glob("*.json")):
        slug = m.stem
        for i, g in enumerate(json.loads(m.read_text()).get("graficos", []), 1):
            if cuerpo(g["spec"]) is None: continue
            nombre = pathlib.Path(g["archivo"]).stem
            if nombre in REPETIDOS:
                print(f"  (repetido, no va) {nombre} = {REPETIDOS[nombre]}"); continue
            nombre = pathlib.Path(g["archivo"]).stem
            h = pagina(g, slug, logo64) if FORMATO == "clasico" else pagina_uh(g, slug)
            foto(h, SAL / f"{nombre}.png")
            (SAL / f"{nombre}.txt").write_text(texto_post(g, slug), encoding="utf-8")
            hechos.append((nombre, g, slug))
            print(f"  {nombre}", flush=True)
    # hoja de revisión para el doctor: cada post con su texto y una casilla
    filas = "".join(
        f'<article><img src="{n}.png" loading="lazy"/><div><span>{i}. {e(edicion(s))}</span>'
        f'<pre>{e(texto_post(g, s))}</pre><label><input type="checkbox"/> Aprobado</label></div></article>'
        for i, (n, g, s) in enumerate(hechos, 1))
    (SAL / "revisar.html").write_text(
        '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Posts Instagram</title><style>body{font-family:-apple-system,Arial,sans-serif;background:#EEF2F8;margin:0;padding:24px;color:#111827}'
        'h1{font-size:1.5rem}p.s{color:#4B5563}article{display:grid;grid-template-columns:minmax(0,420px) 1fr;gap:22px;background:#fff;border-radius:14px;'
        'padding:16px;margin:16px 0;box-shadow:0 2px 10px rgba(0,0,0,.06)}article img{width:100%;border-radius:8px}'
        'span{font-weight:900;color:#2A52C4}pre{white-space:pre-wrap;font:inherit;font-size:.95rem;line-height:1.5}'
        'label{font-weight:800}@media(max-width:760px){article{grid-template-columns:1fr}}</style></head><body>'
        f'<h1>Posts para Instagram ({IG}) — {len(hechos)} para revisar</h1>'
        '<p class="s">Cada imagen sale de una gráfica ya verificada contra las tablas del boletín. '
        'Nada se publica sin el visto bueno del doctor.</p>' + filas + '</body></html>', encoding="utf-8")
    print(f"✅ {len(hechos)} posts en {SAL}")
