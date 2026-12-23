#!/usr/bin/env python3
"""Arma la serie de Instagram "LA SENTENCIA · SEGUIMIENTO JUDICIAL" (1080x1350, formato 4:5).

Habla SOLO de la sentencia del Consejo de Estado del 17 de septiembre de 2026 sobre precios de
medicamentos (rad. 25000-23-41-000-2019-00763-02). Tiene su propio color (vino #8B1E3F / #4A0E22 con
oro #F4BC3F, el mismo de la página sentencia.html), distinto de los posts azules del boletín.

No inventa nada: todo sale de agentes/sentencia/sentencia.json, el mismo archivo que alimenta la
página. Si cambia el JSON, se vuelve a correr y los posts quedan al día:
  python3 portada/hacer-posts-sentencia.py

Deja en instagram/sentencia/:
  NN-<tema>.png + .txt                 la serie fija (01 a 13), siempre con el mismo número
  act-AAAA-MM-DD-<slug>.png + .txt     un post por cada entrada de "actualizaciones"; una novedad
                                       nueva agrega su archivo sin renumerar los demás
  serie.json                           manifiesto en orden de publicación para un publicador
                                       automático (conserva lo que él marque en "publicado")
  revisar.html                         hoja para que el doctor apruebe
El dibujo lo hace Chrome con HTML, igual que hacer-posts.py. Nada se publica desde aquí.
"""
import os, shutil  # Chrome path: CHROME_BIN or the usual Mac/Linux locations
import base64, hashlib, html, json, os, pathlib, re, subprocess, sys, tempfile, unicodedata
from datetime import date, datetime

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DATOS = RAIZ / "agentes" / "sentencia" / "sentencia.json"
SAL = RAIZ / "instagram" / "sentencia"
SITIO = RAIZ / "prototipo"
CH = (os.environ.get("CHROME_BIN") or next((c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or "") if c and os.path.exists(c)), "google-chrome"))
IG = "@observamedstar2026"
URL = "https://jazzy-malasada-956fbc.netlify.app/sentencia.html"
BASE_URL = "https://jazzy-malasada-956fbc.netlify.app/"
KICKER = "LA SENTENCIA · SEGUIMIENTO JUDICIAL"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
MES3 = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
ETIQUETAS = "#ConsejoDeEstado #SentenciaMedicamentos #preciosdemedicamentos #PoliticaFarmaceutica #saludpublica #Colombia #Observamed"

FUENTES = [("Oswald", RAIZ / "instagram" / "fuentes" / "Oswald.ttf", "normal", "200 700"),
           ("Playfair", RAIZ / "portada" / "fuentes" / "PlayfairDisplay.ttf", "normal", "400 900"),
           ("Playfair", RAIZ / "portada" / "fuentes" / "PlayfairDisplay-Italic.ttf", "italic", "400 900"),
           ("Serif4", RAIZ / "portada" / "fuentes" / "SourceSerif4.ttf", "normal", "200 900")]

def e(s): return html.escape(str(s).strip())

PAG = re.compile(r"\s*\((?:pp?\.|orden)[^)]*\)")
def sin_pag(s): return PAG.sub("", str(s)).strip()

def con_pag(s):
    """Escapa el texto y deja las citas de página (pp. 4-5) en letra pequeña y tenue."""
    t = e(s)
    return re.sub(r"(\((?:pp?\.|orden)[^)]*\))", r'<span class="pg">\1</span>', t)

def fecha_larga(iso):
    p = iso.split("-")
    if len(p) == 3: return f"{int(p[2])} de {MESES[int(p[1]) - 1]} de {p[0]}"
    if len(p) == 2: return f"{MESES[int(p[1]) - 1]} de {p[0]}"
    return p[0]

def fecha_corta(iso):
    p = iso.split("-")
    if len(p) == 3: return f"{int(p[2])} {MES3[int(p[1]) - 1]} {p[0]}"
    if len(p) == 2: return f"{MES3[int(p[1]) - 1]} {p[0]}"
    return p[0]

def slug(s, n=6):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    pal = [w for w in re.findall(r"[a-z0-9]+", s) if w not in {"el", "la", "los", "las", "de", "del", "y", "a", "en"}]
    return "-".join(pal[:n]) or "novedad"

# ---------------------------------------------------------------------------------------------
# Diseño propio de la serie: fondo vino, oro, títulos en Playfair (tono jurídico), texto en serif.
# ---------------------------------------------------------------------------------------------
OJO = ('<svg viewBox="0 0 64 64" width="58" height="58"><rect width="64" height="64" rx="15" fill="#F4BC3F"/>'
       '<path d="M8 32c5.5-8 14-12 24-12s18.5 4 24 12c-5.5 8-14 12-24 12S13.5 40 8 32z" fill="none" '
       'stroke="#4A0E22" stroke-width="3.6" stroke-linejoin="round"/>'
       '<path d="M32 21.5l3.3 8.3 8.3 3.3-8.3 3.3-3.3 8.3-3.3-8.3-8.3-3.3 8.3-3.3z" fill="#4A0E22"/></svg>')

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;overflow:hidden;background:#4A0E22}
.p{--s:1;width:1080px;height:1350px;display:flex;flex-direction:column;position:relative;color:#FBF1F4;
  padding:44px 64px 0;font-family:'Serif4',Georgia,serif;
  background:radial-gradient(900px 520px at 100% 0%,rgba(244,188,63,.16),transparent 62%),
             radial-gradient(800px 600px at -10% 105%,rgba(180,47,90,.55),transparent 65%),
             linear-gradient(160deg,#4A0E22 0%,#6E1631 45%,#8B1E3F 100%)}
.p::before{content:'';position:absolute;inset:0;pointer-events:none;opacity:.07;
  background-image:repeating-linear-gradient(135deg,#F4BC3F 0 2px,transparent 2px 26px)}
.p>*{position:relative}
.cab{display:flex;align-items:center;justify-content:space-between;gap:20px}
.marca{display:flex;align-items:center;gap:16px}
.marca b{display:block;font:600 36px/1 'Oswald';letter-spacing:.08em;color:#fff}
.marca small{display:block;font:400 19px/1.2 'Oswald';letter-spacing:.12em;color:#F4BC3F;margin-top:6px;text-transform:uppercase}
.num{font:600 30px/1 'Oswald';letter-spacing:.08em;color:#F4BC3F;border:2px solid rgba(244,188,63,.6);border-radius:8px;padding:10px 16px}
.num.act{background:#F4BC3F;color:#4A0E22;border-color:#F4BC3F}
.kick{align-self:flex-start;margin-top:34px;background:#F4BC3F;color:#4A0E22;font:600 25px/1 'Oswald';letter-spacing:.1em;
  padding:11px 18px 12px;border-radius:5px}
h1{margin-top:22px;font:800 64px/1.1 'Playfair';letter-spacing:-.5px;color:#fff}
h1 em{font-style:italic;color:#F4BC3F}
.raya{height:4px;width:150px;background:#F4BC3F;margin:26px 0 0;border-radius:2px;flex:none}
.medio{flex:1;min-height:0;overflow:hidden;display:flex;flex-direction:column;justify-content:center;padding:30px 0 40px}
.caja{font-size:calc(29px*var(--s));line-height:1.4}
.pg{font-size:.68em;color:rgba(251,241,244,.55);white-space:nowrap}
.pie{display:flex;justify-content:space-between;align-items:center;gap:20px;margin:0 -64px;padding:20px 64px 24px;
  background:rgba(20,3,9,.55);border-top:3px solid #F4BC3F;font:400 19px/1.35 'Oswald';letter-spacing:.04em;color:rgba(251,241,244,.8)}
.pie b{color:#F4BC3F;font-weight:600;white-space:nowrap;font-size:22px}
/* piezas de contenido */
.lead{font-size:1.06em}
.fecha{font:italic 800 calc(70px*min(var(--s),1.15))/1.05 'Playfair';color:#F4BC3F;margin-bottom:.45em}
.fila{display:grid;grid-template-columns:calc(250px*var(--s)) 1fr;gap:.7em;padding:.5em 0;border-top:1px solid rgba(244,188,63,.3);font-size:.88em}
.fila dt{font:600 .95em/1.35 'Oswald';letter-spacing:.06em;text-transform:uppercase;color:#F4BC3F}
.tarj{background:rgba(255,255,255,.07);border-left:5px solid #F4BC3F;border-radius:0 12px 12px 0;padding:.55em .8em;margin:.45em 0}
.tarj h3{font:700 1.08em/1.25 'Playfair';color:#fff;margin-bottom:.2em}
.sello{display:inline-block;font:600 .72em/1 'Oswald';letter-spacing:.1em;text-transform:uppercase;background:#F4BC3F;color:#4A0E22;
  padding:.3em .5em;border-radius:4px;margin-right:.45em;vertical-align:.15em}
.sello.no{background:rgba(255,255,255,.18);color:#fff}
.lista{list-style:none;counter-reset:n}
.lista li{counter-increment:n;display:grid;grid-template-columns:1.7em 1fr;gap:.5em;padding:.32em 0;border-top:1px solid rgba(244,188,63,.22)}
.lista li::before{content:counter(n);font:700 1em/1.35 'Oswald';color:#F4BC3F}
.lista.sin li::before{content:'•'}
.par{margin:.45em 0}
.par b{font:600 .85em 'Oswald';letter-spacing:.08em;text-transform:uppercase;color:#F4BC3F;display:block}
.aviso{background:#F4BC3F;color:#4A0E22;border-radius:10px;padding:.5em .75em;font-weight:700;font-size:.86em;margin-bottom:.8em}
.cifras{display:grid;grid-template-columns:1fr 1fr;gap:.7em}
.cif{background:rgba(255,255,255,.07);border-top:5px solid #F4BC3F;border-radius:0 0 12px 12px;padding:.6em .7em;overflow:hidden}
.cif .n{font:700 calc(84px*var(--s))/1.05 'Oswald';color:#F4BC3F;white-space:nowrap;display:block}
.cif p{font-size:.86em;margin-top:.3em}
.tl{position:relative}
.tl .h{display:grid;grid-template-columns:calc(215px*var(--s)) 1fr;gap:.7em;padding:.3em 0;font-size:.9em}
.tl .h>span{font:600 .95em/1.4 'Oswald';letter-spacing:.04em;color:#F4BC3F;text-transform:uppercase}
.tl .h.fin{background:rgba(244,188,63,.16);border-radius:4px;box-shadow:0 0 0 12px rgba(244,188,63,.16);margin:8px 0}
.via{display:grid;grid-template-columns:calc(250px*var(--s)) 1fr;gap:.8em;align-items:center;padding:.6em 0;border-top:1px solid rgba(244,188,63,.3)}
.via .t{font:600 1.05em/1.1 'Oswald';letter-spacing:.06em;text-transform:uppercase;color:#fff}
.via .nivel{display:inline-block;margin-top:.35em;font:700 1.1em/1 'Playfair';color:#4A0E22;background:#F4BC3F;border-radius:6px;padding:.2em .45em}
.dia{display:flex;align-items:center;gap:.5em;margin-bottom:.6em}
.dia b{font:700 calc(230px*min(var(--s),1.2))/.9 'Oswald';color:#F4BC3F;letter-spacing:-4px}
.dia span{font:italic 800 calc(64px*min(var(--s),1.2))/1.05 'Playfair';color:#fff;border-left:5px solid #F4BC3F;padding-left:.4em}
.pie .rad{white-space:nowrap}
.nota{margin-top:.8em;font-size:.82em;color:rgba(251,241,244,.75);font-style:italic}
.ver{margin-top:.9em;display:inline-block;font:600 .85em/1 'Oswald';letter-spacing:.06em;color:#4A0E22;background:#F4BC3F;border-radius:8px;padding:.5em .8em}
"""

# Achica el texto hasta que quepa (sin cortar nada) y deja marcado si aún desborda, para revisarlo.
AJUSTE = """<script>(function(){var p=document.querySelector('.p'),m=p.querySelector('.medio'),c=m.querySelector('.caja'),h=p.querySelector('h1'),s=1,k=0;
while(h.offsetHeight>300&&k<30){k++;h.style.fontSize=(parseFloat(getComputedStyle(h).fontSize)*0.95)+'px';}
var L=m.clientHeight-70;while(c.scrollHeight<L*0.8&&s<1.5){s+=0.02;p.style.setProperty('--s',s);}
while(c.scrollHeight>L&&s>0.6){s-=0.02;p.style.setProperty('--s',s);}
document.querySelectorAll('.cif .n').forEach(function(n){var j=0;while(n.scrollWidth>n.clientWidth&&j<40){j++;
 n.style.fontSize=(parseFloat(getComputedStyle(n).fontSize)*0.95)+'px';}});
var malo=c.scrollHeight>L?1:0;
document.querySelectorAll('.caja *').forEach(function(x){if(x.clientWidth&&x.scrollWidth>x.clientWidth+2)malo=1;});
if(document.querySelector('.pie').scrollHeight>100)malo=1;
document.body.setAttribute('data-escala',s.toFixed(2));document.body.setAttribute('data-desborde',malo);})();</script>"""

def css_fuentes():
    return "".join(
        f"@font-face{{font-family:'{n}';src:url(data:font/ttf;base64,{base64.b64encode(f.read_bytes()).decode()}) "
        f"format('truetype');font-style:{st};font-weight:{w}}}" for n, f, st, w in FUENTES)

def pie(t):
    """El número de radicado no se parte en dos renglones."""
    return re.sub(r"(Rad\. [\d-]+)", r'<span class="rad">\1</span>', e(t))

def gran_fecha(iso):
    """Fecha grande de las actualizaciones: el día enorme y al lado mes y año."""
    p = iso.split("-")
    if len(p) == 3:
        return f'<div class="dia"><b>{int(p[2])}</b><span>{MESES[int(p[1]) - 1]}<br>{p[0]}</span></div>'
    return f'<div class="fecha">{e(fecha_larga(iso))}</div>'

def pagina(post, total, fuentes):
    num = ('<span class="num act">ACTUALIZACIÓN</span>' if post["tipo"] == "actualizacion"
           else f'<span class="num">{post["n"]:02d} / {total:02d}</span>')
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{fuentes}{CSS}</style></head><body><div class="p">'
            f'<div class="cab"><span class="marca">{OJO}<span><b>OBSERVAMED STAR</b><small>Observatorio del Medicamento</small></span></span>{num}</div>'
            f'<span class="kick">{KICKER}</span><h1>{post["h1"]}</h1><div class="raya"></div>'
            f'<div class="medio"><div class="caja">{post["html"]}</div></div>'
            f'<div class="pie"><span>{pie(post["fuente"])}</span><b>{IG}</b></div>'
            f'</div>{AJUSTE}</body></html>')

# ---------------------------------------------------------------------------------------------
# Las piezas. Cada una toma sus datos tal cual del JSON; los textos propios son solo rótulos.
# ---------------------------------------------------------------------------------------------
def ficha(d, clave):
    return next((v for k, v in d["ficha"] if k == clave), "")

def construir(d):
    rad = sin_pag(ficha(d, "Radicación"))
    f_sent = sin_pag(ficha(d, "Fecha"))
    m = re.match(r"(\d+) de (\w+) de (\d{4})", f_sent)
    f_iso = f"{m.group(3)}-{MESES.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}" if m else ""
    F_SENT = f"Fuente: sentencia del Consejo de Estado, {fecha_corta(f_iso) if f_iso else f_sent} · Rad. {rad}"
    F_OBS = "Fuente: análisis de la Fundación Observamed STAR sobre la sentencia"
    posts = []

    def add(id_, tipo, h1, cuerpo, texto, fuente=F_SENT, **x):
        posts.append(dict(id=id_, tipo=tipo, h1=h1, html=cuerpo, texto=texto, fuente=fuente, **x))

    # 01 portada
    filas = "".join(f'<div class="fila"><dt>{e(k)}</dt><dd>{con_pag(ficha(d, k))}</dd></div>'
                    for k in ("Corporación", "Tipo de proceso", "Demandante"))
    add("01-portada", "portada", e(d["titulo"]),
        f'<div class="fecha">{e(f_sent)}</div><p class="lead par">{e(d["subtitulo"])}</p><dl>{filas}</dl>',
        f'{d["titulo"]}\n\nFecha: {f_sent} · Radicación {rad}\n\n{d["subtitulo"]}\n\n'
        + "\n".join(f"• {k}: {sin_pag(ficha(d, k))}" for k in ("Corporación", "Tipo de proceso", "Demandante")))

    # 02 en palabras simples
    rot = ["La demanda", "El Tribunal (primera instancia)", "El Consejo de Estado (segunda instancia)"]
    ps = d["palabras_simples"]
    add("02-palabras-simples", "palabras_simples", "La sentencia, <em>en palabras simples</em>",
        "".join(f'<p class="par"><b>{e(rot[i]) if i < len(rot) else ""}</b>{con_pag(t)}</p>' for i, t in enumerate(ps)),
        "La sentencia, en palabras simples\n\n" + "\n\n".join(ps))

    # 03 qué decidió
    add("03-que-decidio", "decisiones", "Qué decidió el <em>Consejo de Estado</em>",
        "".join(f'<div class="tarj"><h3><span class="sello">{e(x["sello"])}</span>{e(x["titulo"])}</h3>{con_pag(x["texto"])}</div>'
                for x in d["decisiones"]),
        "Qué decidió el Consejo de Estado\n\n" + "\n\n".join(f'{x["sello"].upper()} · {x["titulo"]}\n{x["texto"]}' for x in d["decisiones"]))

    # 04 órdenes que siguen en firme
    add("04-ordenes-vigentes", "ordenes_vigentes", "Las órdenes que <em>siguen en firme</em>",
        "".join(f'<div class="tarj"><h3>{e(q)}</h3>{con_pag(t)}</div>' for q, t in d["ordenes_vigentes"]),
        "Las órdenes que siguen en firme, entidad por entidad\n\n" + "\n\n".join(f"{q}\n{t}" for q, t in d["ordenes_vigentes"]))

    # 05 la mesa de trabajo
    n = len(d["mesa_puntos"])
    add("05-mesa-de-trabajo", "mesa_puntos", f"La mesa de trabajo: <em>los {n} temas</em> que debe estudiar",
        '<ol class="lista">' + "".join(f"<li><span>{con_pag(t)}</span></li>" for t in d["mesa_puntos"]) + "</ol>",
        f"La mesa de trabajo para la nueva política farmacéutica: los {n} temas que debe estudiar\n\n"
        + "\n".join(f"{i}. {t}" for i, t in enumerate(d["mesa_puntos"], 1)))

    # 06 cifras de la demanda
    c = d["cifras_demanda"]
    add("06-cifras-demanda", "cifras_demanda", "Lo que denunció <em>la Procuraduría</em>",
        f'<div class="aviso">⚠ {e(c["aviso"])}</div><div class="cifras">'
        + "".join(f'<div class="cif"><span class="n">{e(v)}</span><p>{con_pag(t)}</p></div>' for v, t in c["items"]) + "</div>",
        "Lo que denunció la Procuraduría en su demanda\n\n" + "\n".join(f"• {v} {t}" for v, t in c["items"])
        + f"\n\n⚠ {c['aviso']}",
        fuente=f"Fuente: demanda de la Procuraduría, citada en la sentencia · Rad. {rad}")

    # 07 línea de tiempo
    lt = d["linea_tiempo"]
    add("07-linea-de-tiempo", "linea_tiempo", "El camino del caso, <em>de 2012 a hoy</em>"
        if lt and lt[0][0].startswith("2012") else "El camino del caso",
        '<div class="tl">' + "".join(f'<div class="h{" fin" if i == len(lt) - 1 else ""}"><span>{e(fecha_corta(f))}</span><div>{con_pag(t)}</div></div>'
                                     for i, (f, t) in enumerate(lt)) + "</div>",
        "El camino del caso\n\n" + "\n".join(f"• {fecha_larga(f)}: {t}" for f, t in lt))

    # 08 apelaciones
    def resultado(t):
        m = re.search(r"((?:No prosperó|Prosperó)[^.]*(?:\([^)]*\))?\.?)\s*$", t)
        return (t[:m.start()].strip(), m.group(1)) if m else (t, "")
    filas = ""
    for q, t in d["apelaciones"]:
        arg, res = resultado(t)
        cls = "sello no" if res.startswith("No") else "sello"
        filas += (f'<div class="tarj"><h3>{e(q)}</h3>{con_pag(arg)}'
                  + (f'<div style="margin-top:.35em"><span class="{cls}">{e(sin_pag(res).rstrip("."))}</span>'
                     f'{"<span class=pg>" + e(res[len(sin_pag(res).rstrip(".")):].strip(" .")) + "</span>" if PAG.search(res) else ""}</div>' if res else "")
                  + "</div>")
    add("08-apelaciones", "apelaciones", "Quién apeló <em>y qué pasó</em>", filas,
        "Quién apeló y qué pasó\n\n" + "\n\n".join(f"{q}\n{t}" for q, t in d["apelaciones"]))

    # 09 por qué importa
    add("09-por-que-importa", "por_que_importa", "Por qué importa: <em>precios a la vista</em>",
        "".join(f'<div class="tarj"><h3>{e(x["titulo"])}</h3>{con_pag(x["texto"])}</div>' for x in d["por_que_importa"]),
        "Por qué importa\n\n" + "\n\n".join(f'{x["titulo"]}\n{x["texto"]}' for x in d["por_que_importa"]))

    # 10 y 11 la lectura del Observatorio
    lo = d["lectura_observatorio"]
    add("10-lo-que-hace-bien", "lectura_fortalezas", "Nuestra lectura: <em>lo que la sentencia hace bien</em>",
        "".join(f'<div class="tarj"><h3>✓ {e(a)}</h3>{e(b)}</div>' for a, b in lo["fortalezas"]),
        "Nuestra lectura de la sentencia: lo que hace bien\n\n" + "\n\n".join(f"✓ {a}\n{b}" for a, b in lo["fortalezas"]),
        fuente=F_OBS)
    add("11-riesgos", "lectura_riesgos", "Nuestra lectura: <em>los riesgos para que se cumpla</em>",
        "".join(f'<div class="tarj" style="border-left-color:#fff"><h3>! {e(a)}</h3>{e(b)}</div>' for a, b in lo["riesgos"]),
        "Nuestra lectura de la sentencia: los riesgos para que se cumpla\n\n" + "\n\n".join(f"! {a}\n{b}" for a, b in lo["riesgos"]),
        fuente=F_OBS)
    add("12-viabilidad", "viabilidad", "¿Se va a cumplir? <em>Nuestro pronóstico</em>",
        "".join(f'<div class="via"><div><div class="t">Viabilidad {e(a.lower())}</div><span class="nivel">{e(nv)}</span></div><div>{e(t)}</div></div>'
                for a, nv, t in lo["viabilidad"]),
        "¿Se va a cumplir? Pronóstico de viabilidad de la Fundación Observamed STAR\n\n"
        + "\n".join(f"• {a}: {nv}. {t}" for a, nv, t in lo["viabilidad"]),
        fuente=F_OBS)

    # 12 lo que sigue
    pend = d["pendientes"]
    nota = [t for t in pend if not PAG.search(t)]
    tareas = [t for t in pend if PAG.search(t)]
    add("13-lo-que-sigue", "pendientes", "Lo que sigue: <em>los pasos pendientes</em>",
        '<ol class="lista">' + "".join(f"<li><span>{con_pag(t)}</span></li>" for t in tareas) + "</ol>"
        + "".join(f'<p class="nota">{e(t)}</p>' for t in nota)
        + '<span class="ver">Aquí contaremos cada avance · enlace en la bio</span>',
        "Lo que sigue: los pasos pendientes\n\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(tareas, 1))
        + ("\n\n" + "\n".join(nota) if nota else "") + "\n\nAquí iremos contando cada avance.")

    total = len(posts)
    for i, p in enumerate(posts, 1): p["n"] = i

    # una por cada actualización, con clave fecha+slug: las nuevas se suman sin renumerar
    for a in sorted(d["actualizaciones"], key=lambda a: a["fecha"]):
        enl = a.get("enlace") or ""
        url_doc = BASE_URL + enl if enl and (SITIO / enl).exists() else ""
        add(f'act-{a["fecha"]}-{slug(a["titulo"])}', "actualizacion", e(a["titulo"]),
            gran_fecha(a["fecha"]) + f'<p class="lead par">{e(a["texto"])}</p>'
            + ('<span class="ver">Documento completo: enlace en la bio</span>' if url_doc else ""),
            f'ACTUALIZACIÓN · {fecha_larga(a["fecha"])}\n\n{a["titulo"]}\n\n{a["texto"]}'
            + (f"\n\n📎 Documento: {url_doc}" if url_doc else ""),
            fuente=(F_OBS if "observamed" in a["titulo"].lower() else F_SENT), fecha=a["fecha"])
    return posts, total

def leyenda(p):
    return (f'{p["texto"]}\n\n'
            f"📄 Toda la información de la sentencia y sus actualizaciones: {URL}\n\n"
            f"La sentencia · Seguimiento judicial · Observatorio del Medicamento · Fundación Observamed STAR\n\n"
            f"{ETIQUETAS}\n")

def chrome(htmltxt, salida=None):
    """Con salida: toma la foto. Sin salida: devuelve el DOM ya ajustado (para leer data-desborde)."""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(htmltxt); tmp = f.name
    base = [CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1080,1350",
            "--force-device-scale-factor=1"]
    out = ""
    for _ in range(3):                      # Chrome a veces se cuelga: máx 60 s y se reintenta
        try:
            r = subprocess.run(base + ([f"--screenshot={salida}"] if salida else ["--dump-dom"]) + [f"file://{tmp}"],
                               capture_output=True, text=True, timeout=60)
            out = r.stdout; break
        except subprocess.TimeoutExpired:
            subprocess.run(["pkill", "-f", tmp])
    os.unlink(tmp)
    return out

if __name__ == "__main__":
    d = json.loads(DATOS.read_text(encoding="utf-8"))
    SAL.mkdir(parents=True, exist_ok=True)
    posts, total = construir(d)
    fuentes = css_fuentes()
    man_ruta = SAL / "serie.json"
    previo = {}
    if man_ruta.exists():
        try: previo = {x["id"]: x for x in json.loads(man_ruta.read_text(encoding="utf-8")).get("posts", [])}
        except Exception: previo = {}
    hoy = date.today().isoformat()
    lista, avisos = [], []
    for orden, p in enumerate(posts, 1):
        h = pagina(p, total, fuentes)
        cap = leyenda(p)
        chrome(h, SAL / f'{p["id"]}.png')
        (SAL / f'{p["id"]}.txt').write_text(cap, encoding="utf-8")
        dom = chrome(h)
        m = re.search(r'data-escala="([\d.]+)" data-desborde="(\d)"', dom)
        if not m or m.group(2) == "1" or len(cap) > 2200:
            avisos.append(f'{p["id"]}: {"desborda" if m and m.group(2) == "1" else "sin medida" if not m else ""}'
                          f'{" leyenda de " + str(len(cap)) + " caracteres (máx. 2200)" if len(cap) > 2200 else ""}')
        huella = hashlib.sha256((h + cap).encode()).hexdigest()[:16]
        ant = previo.get(p["id"], {})
        item = {"orden": orden, "id": p["id"], "tipo": p["tipo"], "archivo": f'{p["id"]}.png', "texto": f'{p["id"]}.txt',
                "titular": re.sub(r"<[^>]+>", "", html.unescape(p["h1"])), "fecha": p.get("fecha"),
                "huella": huella, "creado": ant.get("creado", hoy), "publicado": ant.get("publicado")}
        if ant.get("publicado") and ant.get("huella") and ant["huella"] != huella:
            item["cambio_despues_de_publicar"] = True
        lista.append(item)
        print(f'  {p["id"]}  (escala {m.group(1) if m else "?"})', flush=True)
    # quita archivos de posts que ya no existen (por ejemplo una actualización borrada del JSON)
    vigentes = {x["id"] for x in lista}
    for f in SAL.glob("*"):
        if f.suffix in (".png", ".txt") and f.stem not in vigentes and re.match(r"^(\d\d-|act-)", f.stem):
            f.unlink(); print(f"  (borrado, ya no está en el JSON) {f.name}")
    man = {"serie": KICKER, "fuente": "agentes/sentencia/sentencia.json", "enlace": URL, "cuenta": IG,
           "generado": datetime.now().isoformat(timespec="seconds"),
           "como_publicar": ("Publicar en el campo 'orden'. Pendiente = 'publicado' en null; al publicar, el publicador "
                             "escribe ahí la fecha o el id del post y este script lo conserva al regenerar. "
                             "'cambio_despues_de_publicar' avisa que el contenido cambió tras salir."),
           "posts": lista}
    man_ruta.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    filas = "".join(
        f'<article><img src="{x["archivo"]}" loading="lazy"/><div><span>{x["orden"]}. {e(x["tipo"])}'
        f'{" · " + e(x["fecha"]) if x["fecha"] else ""}</span><pre>{e((SAL / x["texto"]).read_text(encoding="utf-8"))}</pre>'
        f'<label><input type="checkbox"/> Aprobado</label></div></article>' for x in lista)
    (SAL / "revisar.html").write_text(
        '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Serie La Sentencia</title><style>body{font-family:-apple-system,Arial,sans-serif;background:#FBF1F4;margin:0;padding:24px;color:#111827}'
        'h1{font-size:1.5rem;color:#4A0E22}p.s{color:#4B5563}article{display:grid;grid-template-columns:minmax(0,420px) 1fr;gap:22px;background:#fff;border-radius:14px;'
        'padding:16px;margin:16px 0;box-shadow:0 2px 10px rgba(0,0,0,.06)}article img{width:100%;border-radius:8px}'
        'span{font-weight:900;color:#8B1E3F}pre{white-space:pre-wrap;font:inherit;font-size:.95rem;line-height:1.5}'
        'label{font-weight:800}@media(max-width:760px){article{grid-template-columns:1fr}}</style></head><body>'
        f'<h1>Serie «La sentencia» para Instagram ({IG}) — {len(lista)} posts para revisar</h1>'
        '<p class="s">Todo sale de agentes/sentencia/sentencia.json, el mismo archivo de la página de la sentencia. '
        'Nada se publica sin el visto bueno del doctor.</p>' + filas + '</body></html>', encoding="utf-8")
    for a in avisos: print(f"  ⚠ {a}")
    print(f"✅ {len(lista)} posts en {SAL} ({total} de la serie + {len(lista) - total} actualizaciones)")
