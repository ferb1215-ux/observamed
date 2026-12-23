#!/usr/bin/env python3
"""Genera prototipo/sentencia.html desde agentes/sentencia/sentencia.json.

La sección se actualiza editando el JSON: cada novedad nueva va al comienzo de "actualizaciones"
(fecha AAAA-MM-DD, titulo, texto y, si hay, enlace a un documento en prototipo/docs/). Luego:
  python3 portada/hacer-sentencia.py
Usa glosario.html como molde (cabeza, menú, franja de aliados y pie), para que la página
herede el mismo encabezado que el resto del sitio. Copia el PDF de la sentencia a prototipo/docs/.
Nada se sube a Netlify desde aquí.
"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITIO = RAIZ / "prototipo"
DATOS = RAIZ / "agentes" / "sentencia" / "sentencia.json"
PDF_ORIGINAL = RAIZ / "agentes" / "sentencia" / "sentencia-original.pdf"
MOLDE = SITIO / "glosario.html"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

CSS = """
<style>
.sen{--sen:#8B1E3F;--sen-2:#B42F5A;--sen-suave:#FBF1F4;--oro:#F4BC3F}
.sen-hero{background:linear-gradient(150deg,#4A0E22 0%,var(--sen) 55%,var(--sen-2) 120%);color:#fff;padding:44px 20px 36px}
.sen-hero .in{max-width:1080px;margin:0 auto}
.sen-hero .eye{display:inline-block;background:var(--oro);color:#4A0E22;font-weight:900;font-size:12px;letter-spacing:.1em;text-transform:uppercase;border-radius:4px;padding:4px 8px}
.sen-hero h1{font-size:clamp(28px,4.2vw,46px);line-height:1.05;margin:14px 0 12px;font-weight:900;max-width:880px}
.sen-hero p{font-size:clamp(15px,1.6vw,18px);max-width:820px;opacity:.94;margin:0 0 20px}
.sen-btns{display:flex;flex-wrap:wrap;gap:10px}
.sen-btns a{display:inline-block;border-radius:8px;padding:11px 16px;font-weight:800;text-decoration:none;font-size:15px}
.sen-btns .p{background:var(--oro);color:#4A0E22}.sen-btns .s{background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.4)}
.sen-main{max-width:1080px;margin:0 auto;padding:10px 20px 40px}
.sen h2{font-size:clamp(22px,2.6vw,30px);color:var(--sen);margin:38px 0 12px;font-weight:900}
.sen h2 small{display:block;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#6B7280;font-weight:700;margin-bottom:2px}
.sen p{line-height:1.6}.sen-main>p,.sen-card p,.sen-nov p{margin:0 0 12px}
.sen-nov{border-left:4px solid var(--sen);background:var(--sen-suave);border-radius:0 10px 10px 0;padding:14px 16px;margin:10px 0}
.sen-nov time{font-size:13px;font-weight:800;color:var(--sen);text-transform:uppercase;letter-spacing:.04em}
.sen-nov h3{margin:4px 0 6px;font-size:18px}
.sen-nov a{color:var(--sen);font-weight:700}
.sen-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.sen-card{background:#fff;border:1px solid #E4E7EC;border-radius:12px;padding:16px}
.sen-card h3{margin:8px 0 6px;font-size:17px}
.sen-sello{display:inline-block;font-size:12px;font-weight:900;text-transform:uppercase;letter-spacing:.08em;border-radius:4px;padding:3px 8px;color:#fff;background:var(--sen)}
.sen-sello.Confirma{background:#065F46}.sen-sello.Adiciona{background:#B45309}.sen-sello.Además{background:#4B5563}
.sen-puntos{counter-reset:p;list-style:none;padding:0;margin:0;display:grid;gap:8px}
.sen-puntos li{counter-increment:p;background:#fff;border:1px solid #E4E7EC;border-radius:10px;padding:12px 14px 12px 52px;position:relative}
.sen-puntos li::before{content:counter(p,lower-roman);position:absolute;left:12px;top:11px;width:28px;height:28px;border-radius:50%;background:var(--sen);color:#fff;font-weight:900;font-size:13px;display:flex;align-items:center;justify-content:center}
.sen-puntos li.dest{border-color:var(--oro);background:#FFFBEB}
.sen-cifras{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.sen-cifras div{background:#fff;border:1px solid #E4E7EC;border-radius:12px;padding:14px}
.sen-cifras b{display:block;font-size:26px;color:var(--sen);font-weight:900;line-height:1.1;margin-bottom:4px}
.sen-aviso{font-size:14px;color:#6B7280;margin:6px 0 10px}
.sen-tl{list-style:none;padding:0;margin:0;border-left:3px solid var(--sen);margin-left:8px}
.sen-tl li{position:relative;padding:0 0 14px 22px}
.sen-tl li::before{content:"";position:absolute;left:-9px;top:5px;width:15px;height:15px;border-radius:50%;background:#fff;border:3px solid var(--sen)}
.sen-tl li.clave::before{background:var(--oro);border-color:var(--sen)}
.sen-tl time{display:block;font-weight:800;color:var(--sen);font-size:14px}
.sen table{width:100%;border-collapse:collapse;background:#fff;border:1px solid #E4E7EC;border-radius:10px;overflow:hidden;font-size:15px}
.sen th{background:var(--sen);color:#fff;text-align:left;padding:10px 12px}
.sen td{padding:10px 12px;border-top:1px solid #E4E7EC;vertical-align:top}
.sen td:first-child{font-weight:700;width:30%}
.sen-hilo{list-style:none;counter-reset:h;padding:0;margin:0;max-width:680px}
.sen-hilo li{counter-increment:h;position:relative;background:#fff;border:1px solid #E4E7EC;border-radius:14px;padding:14px 16px 14px 58px;margin:0 0 10px}
.sen-hilo li::before{content:counter(h) "/" attr(data-n);position:absolute;left:12px;top:14px;font-weight:900;color:var(--sen);font-size:14px}
.sen-hilo li:not(:last-child)::after{content:"";position:absolute;left:26px;bottom:-11px;width:2px;height:10px;background:var(--sen)}
.sen-fig{margin:6px 0 4px}.sen-fig a{display:block;border:1px solid #E4E7EC;border-radius:12px;overflow:hidden;background:#fff}.sen-fig img{display:block;width:100%;height:auto}
.sen-fig figcaption{font-size:13px;color:#6B7280;margin-top:8px}
.sen-desc{display:inline-block;margin-top:8px;font-weight:700;color:var(--sen)}
.sen-via{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.sen-via div{background:#fff;border:1px solid #E4E7EC;border-radius:12px;padding:14px}
.sen-via b{display:block;font-size:13px;color:#6B7280;text-transform:uppercase;letter-spacing:.04em}
.sen-via strong{display:block;font-size:22px;color:var(--sen);margin:2px 0 6px}
.sen-nota{font-size:13px;color:#6B7280;border-top:1px solid #E4E7EC;padding-top:12px;margin-top:34px}
@media (max-width:640px){.sen td:first-child{width:auto}.sen table,.sen tbody,.sen tr,.sen td{display:block}.sen td{border-top:0;padding:6px 12px}.sen tr{border-top:1px solid #E4E7EC;padding:6px 0}.sen th{display:none}}
</style>
"""


def fecha_larga(texto):
    """'2026-09-17' → '17 de septiembre de 2026'; '2025-01' → 'enero de 2025'; '2021' → '2021'."""
    partes = texto.split("-")
    if len(partes) == 3:
        d = date.fromisoformat(texto)
        return "%d de %s de %d" % (d.day, MESES[d.month - 1], d.year)
    if len(partes) == 2:
        return "%s de %s" % (MESES[int(partes[1]) - 1], partes[0])
    return texto


def e(texto):
    return html.escape(texto)


def contenido(d):
    nov = "".join(
        '<article class="sen-nov"><time datetime="%s">%s</time><h3>%s</h3><p>%s</p>%s</article>' % (
            e(a["fecha"]), e(fecha_larga(a["fecha"])), e(a["titulo"]), e(a["texto"]),
            '<a href="%s">Ver documento →</a>' % e(a["enlace"]) if a.get("enlace") else "")
        for a in sorted(d["actualizaciones"], key=lambda a: a["fecha"], reverse=True))
    decisiones = "".join('<div class="sen-card"><span class="sen-sello %s">%s</span><h3>%s</h3><p>%s</p></div>' % (
        e(x["sello"]), e(x["sello"]), e(x["titulo"]), e(x["texto"])) for x in d["decisiones"])
    puntos = "".join('<li%s>%s</li>' % (' class="dest"' if "SISMED" in p else "", e(p)) for p in d["mesa_puntos"])
    importa = "".join('<div class="sen-card"><h3>%s</h3><p>%s</p></div>' % (e(x["titulo"]), e(x["texto"])) for x in d["por_que_importa"])
    cifras = "".join('<div><b>%s</b>%s</div>' % (e(n), e(t)) for n, t in d["cifras_demanda"]["items"])
    claves = {"2024-12-12", "2026-09-17"}
    tl = "".join('<li%s><time>%s</time>%s</li>' % (' class="clave"' if f in claves else "", e(fecha_larga(f)), e(t)) for f, t in d["linea_tiempo"])
    apel = "".join("<tr><td>%s</td><td>%s</td></tr>" % (e(a), e(b)) for a, b in d["apelaciones"])
    ficha = "".join("<tr><td>%s</td><td>%s</td></tr>" % (e(a), e(b)) for a, b in d["ficha"])
    glos = "".join("<tr><td>%s</td><td>%s</td></tr>" % (e(a), e(b)) for a, b in d["glosario"])
    hilo = "".join('<li data-n="%d">%s</li>' % (len(d.get("hilo", [])), e(m)) for m in d.get("hilo", []))
    inf, apdf = d.get("infografia"), d.get("analisis_pdf")
    figura = ('<figure class="sen-fig"><a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy" width="1024" height="572"></a><figcaption>%s</figcaption></figure>' % (
        e(inf["archivo"]), e(inf["archivo"]), e(inf["alt"]), e(inf["pie"]))) if inf else ""
    if apdf:
        figura += '<a class="sen-desc" href="%s" download>Descargar el análisis completo (PDF) →</a>' % e(apdf["archivo"])
    ordenes = "".join("<tr><td>%s</td><td>%s</td></tr>" % (e(a), e(b)) for a, b in d.get("ordenes_vigentes", []))
    lec = d.get("lectura_observatorio", {})
    fuertes = "".join('<div class="sen-card"><h3>%s</h3><p>%s</p></div>' % (e(a), e(b)) for a, b in lec.get("fortalezas", []))
    riesgos = "".join('<div class="sen-card"><h3>%s</h3><p>%s</p></div>' % (e(a), e(b)) for a, b in lec.get("riesgos", []))
    via = "".join('<div><b>%s</b><strong>%s</strong>%s</div>' % (e(a), e(n), e(t)) for a, n, t in lec.get("viabilidad", []))
    pend = "".join("<li>%s</li>" % e(p) for p in d["pendientes"])
    simple = "".join("<p>%s</p>" % e(p) for p in d["palabras_simples"])
    doc = d["documento"]
    return """<div class="sen">
<section class="sen-hero"><div class="in">
  <span class="eye">Seguimiento judicial · Consejo de Estado</span>
  <h1>%(titulo)s</h1>
  <p>%(sub)s</p>
  <div class="sen-btns"><a class="p" href="%(pdf)s" download>Descargar la sentencia (PDF)</a><a class="s" href="#novedades">Ver las novedades</a></div>
</div></section>
<main class="sen-main">
  <h2 id="novedades"><small>Bitácora del caso</small>Novedades</h2>%(nov)s
  <h2 id="hilo"><small>El caso en hilo</small>La tutela, mensaje a mensaje</h2><ol class="sen-hilo">%(hilo)s</ol>
  <h2><small>Para entenderla</small>La sentencia en palabras simples</h2>%(simple)s
  <h2><small>Segunda instancia, 17 de septiembre de 2026</small>Qué decidió el Consejo de Estado</h2><div class="sen-grid">%(decisiones)s</div>
  <h2><small>Siguen en firme</small>Las órdenes a cada entidad</h2><table><tr><th>Entidad</th><th>Qué debe hacer</th></tr>%(ordenes)s</table>
  <h2><small>Análisis de la Fundación Observamed STAR</small>La sentencia en una imagen</h2>%(figura)s
  <h2><small>Orden 2.1</small>Los nueve temas que debe estudiar la mesa de trabajo</h2><ol class="sen-puntos">%(puntos)s</ol>
  <h2><small>Por qué le importa al Observatorio</small>Precios, datos y transparencia</h2><div class="sen-grid">%(importa)s</div>
  <h2><small>El punto de partida</small>Lo que dijo la demanda</h2><p class="sen-aviso">%(aviso)s</p><div class="sen-cifras">%(cifras)s</div>
  <h2><small>Cómo llegamos aquí</small>Línea del tiempo</h2><ol class="sen-tl">%(tl)s</ol>
  <h2><small>Las apelaciones</small>Qué alegó cada entidad</h2><table><tr><th>Entidad</th><th>Qué alegó y qué pasó</th></tr>%(apel)s</table>
  <h2><small>Lectura del Observatorio</small>Lo que la sentencia hace bien</h2><div class="sen-grid">%(fuertes)s</div>
  <h2><small>Lectura del Observatorio</small>Los riesgos para que se cumpla</h2><div class="sen-grid">%(riesgos)s</div>
  <h2><small>Pronóstico Observamed STAR</small>¿Qué tan viable es?</h2><div class="sen-via">%(via)s</div>
  <h2><small>Lo que sigue</small>Qué falta por cumplir</h2><ul>%(pend)s</ul>
  <h2><small>Datos del proceso</small>Ficha</h2><table><tr><th>Dato</th><th>Detalle</th></tr>%(ficha)s</table>
  <h2><small>Palabras del caso</small>Glosario</h2><table><tr><th>Término</th><th>Qué significa</th></tr>%(glos)s</table>
  <p class="sen-nota">Resumen elaborado por el Observatorio del Medicamento a partir del texto de la sentencia. Las páginas entre paréntesis remiten al documento original, que puede descargarse completo: <a href="%(pdf)s" download>%(doctitulo)s</a>. Este resumen es informativo y no reemplaza la lectura del fallo ni constituye asesoría jurídica. Última actualización: %(ultima)s.</p>
</main></div>""" % {
        "titulo": e(d["titulo"]), "sub": e(d["subtitulo"]), "pdf": e(doc["archivo"]), "doctitulo": e(doc["titulo"]),
        "nov": nov, "hilo": hilo, "figura": figura, "ordenes": ordenes, "fuertes": fuertes, "riesgos": riesgos, "via": via, "simple": simple, "decisiones": decisiones, "puntos": puntos, "importa": importa,
        "aviso": e(d["cifras_demanda"]["aviso"]), "cifras": cifras, "tl": tl, "apel": apel, "pend": pend,
        "ficha": ficha, "glos": glos, "ultima": e(fecha_larga(max(a["fecha"] for a in d["actualizaciones"])))}


def main():
    d = json.loads(DATOS.read_text(encoding="utf-8"))
    molde = MOLDE.read_text(encoding="utf-8")
    inicio = molde.index("<header>")
    fin_main = molde.index("</main>") + len("</main>")
    cabeza, pie = molde[:inicio], molde[fin_main:]
    cabeza = re.sub(r"<title>.*?</title>", "<title>La sentencia del Consejo de Estado — Observamed STAR</title>", cabeza, count=1, flags=re.S)
    cabeza = re.sub(r'<meta name="description" content="[^"]*"/>',
                    '<meta name="description" content="%s"/>' % e(d["subtitulo"]), cabeza, count=1)
    # the page's own styles go right before </head> (the molde's head grows over time: franja, idioma, sitio...)
    if "</head>" not in cabeza:
        sys.exit("El molde no tiene </head>: no se pueden poner los estilos de la sentencia")
    cabeza = cabeza.replace("</head>", CSS + "</head>", 1)
    # marca la sección en el menú móvil sin depender del orden de los enlaces
    if 'href="sentencia.html"' not in cabeza:
        cabeza = cabeza.replace('<a href="glosario.html"', '<a href="sentencia.html" style="color:#8B1E3F">La sentencia<small>Consejo de Estado</small></a><a href="glosario.html"', 1)
    pagina = cabeza + contenido(d) + pie
    previa = SITIO / "sentencia.html"
    if previa.exists():  # conserva la ventana emergente de la revista si ya estaba puesta
        m = re.search(r"<!--REVISTA-->.*?<!--/REVISTA-->", previa.read_text(encoding="utf-8"), re.S)
        if m:
            pagina = pagina.replace("</body>", m.group(0) + "\n</body>", 1)
    previa.write_text(pagina, encoding="utf-8")
    docs = SITIO / "docs"
    docs.mkdir(exist_ok=True)
    destino = SITIO / d["documento"]["archivo"]
    if PDF_ORIGINAL.exists() and not destino.exists():
        shutil.copy2(PDF_ORIGINAL, destino)
    if not destino.exists():
        sys.exit("Falta el PDF de la sentencia en %s" % PDF_ORIGINAL)
    print("Página: %s (%d novedades)" % (previa, len(d["actualizaciones"])))
    print("PDF: %s" % destino)


if __name__ == "__main__":
    main()
