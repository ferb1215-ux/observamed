#!/usr/bin/env python3
"""Build the two hub pages behind tiles 7 and 8 of the portada (doctor's request, 25 nov 2026):
"a partir de los espacios de 7 Med-Informática y 8 ASOPASIME poner todo tu trabajo realizado hasta la
fecha con la misma estructura y ojalá el mismo formato".

  boletines/tema-med-informatica.html  -> everything published so far (topic of the week, special reports,
                                          Foundation analyses, every BisCoM edition, the court ruling, tools)
  boletines/tema-asopasime.html        -> the metabolic-syndrome subset (antidiabetics, weight-loss drugs, GLP-1)

Same structure as the portada (general -> specific) and the same editorial format as the topic page.
Everything is read from the existing data (agentes/ediciones.json, temas.json, archivo_boletines FICHA /
RESUMEN_TARJETA, the existing cover images), so the hubs stay current when the site is regenerated.
File names start with "tema-" so estilo-editorial.py gives them the shared header and footer only.

Usage: python3 portada/hacer-ejes.py
"""
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITIO = RAIZ / "prototipo"
BOL = SITIO / "boletines"
sys.path.insert(0, str(Path(__file__).parent))
from archivo_boletines import FICHA, RESUMEN_TARJETA, TEMA, ordered, visible  # noqa: E402

DONANTE = BOL / "analisis-res2445de2026.html"  # logo strip, header and footer donor


def e(s):
    return html.escape(str(s), quote=True)


def imagen(ed_id):
    for ext in ("webp", "svg"):
        if (BOL / "img" / "portadas" / f"{ed_id}.{ext}").exists():
            return f"img/portadas/{ed_id}.{ext}"
    return ""


def tarjeta(titulo, kicker, texto, enlace, img="", fuera=False):
    destino = f' href="{e(enlace)}"' + (' target="_blank" rel="noopener"' if fuera else "")
    foto = f'<span class="h-img"><img src="{e(img)}" alt="" loading="lazy"/></span>' if img else '<span class="h-img h-sin"></span>'
    return (f'<a class="h-c"{destino}>{foto}<span class="h-k">{e(kicker)}</span>'
            f'<b>{e(titulo)}</b><span class="h-d">{e(texto)}</span></a>')


def de_edicion(ed):
    tema, titulo = FICHA.get(ed["id"], ("", ed.get("titulo", "")))
    et = TEMA.get(tema, ("", ""))[0]
    kicker = " · ".join(x for x in (et, ed.get("etiqueta", "")) if x)
    texto = RESUMEN_TARJETA.get(ed["id"]) or (ed.get("resumen") or "")[:180]
    return tarjeta(titulo, kicker, texto, ed["url"], imagen(ed["id"]))


def seccion(num, titulo, bajada, tarjetas):
    """num is ignored: sections are numbered in order of appearance by numerar(), skipping empty ones."""
    if not tarjetas:
        return ""
    return (f'<section class="cap"><div class="cap-h"><i>{{N}}</i><h2>{e(titulo)}</h2>'
            f'<p>{e(bajada)}</p></div><div class="h-g">{"".join(tarjetas)}</div></section>')


CSS = """
:root{--papel:#FBFAF7;--tinta:#16181D;--gris:#5B6170;--claro:#8A909C;--regla:#D9D6CE;--azul:#1E3A8A;--azul2:#2A52C4;
 --serif:"Source Serif 4",Georgia,"Times New Roman",serif;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI","Helvetica Neue",Arial,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--papel);color:var(--tinta);font-family:var(--serif);-webkit-font-smoothing:antialiased}
.w{max-width:1240px;margin:0 auto;padding:0 20px}
.cinta-w{max-width:1240px;margin:18px auto 0;padding:0 20px}
.cab{padding:44px 0 6px;max-width:820px}
.kicker{font-family:var(--sans);font-size:.74rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--azul2)}
.kicker a{color:inherit;text-decoration:none}
h1{font-size:clamp(2rem,4.4vw,3rem);line-height:1.08;font-weight:700;letter-spacing:-.015em;margin:14px 0 16px}
.dek{font-size:clamp(1.1rem,1.9vw,1.3rem);line-height:1.5;color:var(--gris)}
.firma{display:flex;flex-wrap:wrap;gap:6px 18px;margin:24px 0 0;padding:12px 0;border-top:1px solid var(--tinta);border-bottom:1px solid var(--regla);font-family:var(--sans);font-size:.8rem;color:var(--gris)}
.firma b{color:var(--tinta)}
.lider{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:30px 40px;margin:40px 0 0;padding-top:16px;border-top:3px solid var(--tinta);text-decoration:none;color:inherit}
.lider .lk{font-family:var(--sans);font-size:.72rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--azul2)}
.lider h2{font-size:clamp(1.6rem,2.8vw,2.3rem);line-height:1.12;font-weight:700;margin:12px 0}
.lider p{font-size:1.06rem;line-height:1.6;color:#3A3F4A}
.lider .lv{display:inline-block;margin-top:16px;background:var(--tinta);color:#fff;font-family:var(--sans);font-weight:800;font-size:.9rem;padding:11px 18px}
.lider img{width:100%;height:auto;display:block}
.lider:hover h2{color:var(--azul2)}
.cap{margin-top:56px}
.cap-h{border-top:3px solid var(--tinta);padding-top:12px;margin-bottom:22px;display:grid;grid-template-columns:auto 1fr;column-gap:14px;align-items:baseline}
.cap-h i{font-style:normal;font-family:var(--sans);font-size:.78rem;font-weight:800;color:var(--azul2);letter-spacing:.1em}
.cap-h h2{font-size:clamp(1.4rem,2.4vw,1.8rem);font-weight:700}
.cap-h p{grid-column:2;font-family:var(--sans);font-size:.88rem;color:var(--gris);margin-top:4px}
.h-g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px 26px}
.h-c{display:flex;flex-direction:column;gap:6px;padding-bottom:18px;border-bottom:1px solid var(--regla);text-decoration:none;color:inherit}
.h-img{display:block;height:160px;background:#fff;border:1px solid var(--regla);margin-bottom:6px;overflow:hidden}
.h-img img{display:block;width:100%;height:100%;object-fit:cover;object-position:top}
.h-sin{background:linear-gradient(135deg,#1E3A8A,#2A52C4)}
.h-k{font-family:var(--sans);font-size:.66rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:var(--azul2)}
.h-c b{font-size:1.14rem;line-height:1.25;font-weight:700}
.h-c:hover b{color:var(--azul2)}
.h-d{font-size:.93rem;line-height:1.45;color:#4A4F5A;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.pie-f{font-family:var(--sans);font-size:.8rem;color:var(--claro);margin:40px 0 0}
@media(max-width:1060px){.h-g{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:820px){.h-g{grid-template-columns:repeat(2,minmax(0,1fr))}.lider{grid-template-columns:1fr}.lider figure{order:-1}}
@media(max-width:440px){.h-g{grid-template-columns:1fr}.h-img{height:190px}}
"""


def pagina(titulo, kicker, dek, firma, lider, secciones):
    secciones = [x for x in secciones if x]
    secciones = [x.replace("{N}", f"{i:02d}", 1) for i, x in enumerate(secciones, 1)]
    donor = DONANTE.read_text(encoding="utf-8")
    franja_css = re.search(r'<style id="franja-css">.*?</style>', donor, re.S).group(0)
    tira = re.search(r"<!--FRANJA-->.*?<!--/FRANJA-->", donor, re.S).group(0)
    cab = (re.search(r"<!--CABECERA-->.*?<!--/CABECERA-->", donor, re.S) or re.search(r"<nav>.*?</nav>", donor, re.S)).group(0)
    cinta = re.search(r'<a class="sen-cinta".*?</a>', donor, re.S).group(0)
    pie = (re.search(r"<!--PIE-->.*?<!--/PIE-->", donor, re.S) or re.search(r"<footer>.*?</footer>", donor, re.S)).group(0)
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{e(titulo)} — Observamed STAR</title>
<meta name="description" content="{e(dek)}"/>
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml"/>
<style>{CSS}</style>
{franja_css}
</head><body>
{tira}
{cab}
<div class="cinta-w">{cinta}</div>
<main class="w">
<header class="cab"><div class="kicker"><a href="../index.html#temas">Temas</a> · {e(kicker)}</div>
<h1>{e(titulo)}</h1><p class="dek">{e(dek)}</p><div class="firma">{firma}</div></header>
{lider}
{"".join(secciones)}
<p class="pie-f">Todo el material de esta página sale de los boletines BisCoM, los informes especiales y los análisis de la Fundación Observamed STAR, del Dr. Óscar Iván Andía Salazar.</p>
</main>
{pie}
</body></html>"""


def lider_de(enlace, kicker, titulo, texto, img, boton):
    fig = f'<figure><img src="{e(img)}" alt=""/></figure>' if img else ""
    return (f'<a class="lider" href="{e(enlace)}"><div><span class="lk">{e(kicker)}</span><h2>{e(titulo)}</h2>'
            f'<p>{e(texto)}</p><span class="lv">{e(boton)} →</span></div>{fig}</a>')


HERRAMIENTAS = [
    # the Buscador (buscador.html) is a design prototype with invented prices: not offered as a tool here
    tarjeta("Sistema VMI-CFN", "Plataforma", "Vademécum MED-INFORMATICA y Catálogo Farmacéutico Nacional: precios reportados, encuestados y regulados.", "https://med-informatica.com/", fuera=True),
    tarjeta("Glosario", "Herramienta", "Las palabras del observatorio, explicadas: siglas, normas, entidades y términos técnicos.", "../glosario.html"),
]


def main():
    eds = ordered(visible(json.loads((RAIZ / "agentes" / "ediciones.json").read_text(encoding="utf-8"))["ediciones"], SITIO))
    eds = [x for x in eds if x["id"] in FICHA or x["id"].startswith("analisis-")]
    especiales = [x for x in eds if x.get("tipo") == "legado" or x["id"] in ("biscom22de2026", "biscom21de2026")]
    analisis = [x for x in eds if x["id"].startswith("analisis-")]
    boletines = [x for x in eds if x not in especiales and x not in analisis]
    es_metab = lambda x: FICHA.get(x["id"], ("",))[0] == "diabetes" or "glp1" in x["id"]

    # topic of the week (temas.json) leads the Med-Informática hub
    t = next((x for x in json.loads((RAIZ / "agentes" / "temas.json").read_text(encoding="utf-8"))["temas"] if x.get("visible")), None)
    lider_mi = lider_de(Path(t["pagina"]).name, "Tema de la semana · " + t["fecha"], t["titulo"], t["resumen"],
                        "../" + t["medinfografia"]["imagen"], "Leer el tema completo") if t else ""
    sentencia = tarjeta("La sentencia del Consejo de Estado sobre precios de medicamentos", "Seguimiento judicial",
                        "Qué ordena el fallo, quién debe cumplir y cómo avanza su cumplimiento.", "../sentencia.html",
                        "../img/sentencia/infografia-analisis-observamed.jpg" if (SITIO / "img/sentencia/infografia-analisis-observamed.jpg").exists() else "")
    n_bol = len(boletines)
    paginas = {
        "tema-med-informatica.html": pagina(
            "Med-Informática: medicamentos, precios y sistema de salud", "Med-Informática",
            "Todo el trabajo publicado hasta hoy: el tema de la semana, los informes especiales, los análisis de la Fundación, "
            "cada edición del Boletín BisCoM con sus tablas, el seguimiento judicial y las herramientas.",
            f"<span><b>Fundación Observamed STAR</b></span><span>{len(especiales)} informes especiales</span>"
            f"<span>{len(analisis)} análisis</span><span>{n_bol} ediciones del BisCoM</span>",
            lider_mi,
            [seccion(1, "Informes especiales", "Los temas tratados a fondo, con sus MedInfoGrafías.", [de_edicion(x) for x in especiales]),
             seccion(2, "Análisis de la Fundación", "Lecturas de las normas y decisiones recientes.", [de_edicion(x) for x in analisis]),
             seccion(3, "Seguimiento judicial", "El caso que la Fundación sigue paso a paso.", [sentencia]),
             seccion(4, "Boletines BisCoM", "Cada edición, con sus tablas verificadas fila por fila.", [de_edicion(x) for x in boletines]),
             seccion(5, "Herramientas", "Precios reales en la plataforma y los términos explicados.", HERRAMIENTAS)]),
    }
    metab_esp = [x for x in especiales if es_metab(x)]
    metab_an = [x for x in analisis if es_metab(x)]
    metab_bol = [x for x in boletines if es_metab(x)]
    lider_as = ""
    primero = (metab_an or metab_esp or metab_bol or [None])[0]
    if primero:
        tema, titulo = FICHA.get(primero["id"], ("", primero.get("titulo", "")))
        lider_as = lider_de(primero["url"], "Lo más reciente · " + primero.get("etiqueta", ""), titulo,
                            RESUMEN_TARJETA.get(primero["id"]) or (primero.get("resumen") or "")[:220],
                            imagen(primero["id"]), "Leer")
        metab_esp, metab_an, metab_bol = ([x for x in l if x is not primero] for l in (metab_esp, metab_an, metab_bol))
    paginas["tema-asopasime.html"] = pagina(
        "ASOPASIME: síndrome metabólico", "ASOPASIME",
        "Lo publicado sobre los medicamentos del síndrome metabólico: antidiabéticos, adelgazantes y agonistas GLP-1, "
        "con las cifras de ventas, precios y prescripciones.",
        "<span><b>Asociación de Pacientes con Síndrome Metabólico</b></span><span>Fundación Observamed STAR</span>",
        lider_as,
        [seccion(1, "Informe especial", "El tema tratado a fondo.", [de_edicion(x) for x in metab_esp]),
         seccion(2, "Análisis de la Fundación", "Alertas y lecturas recientes.", [de_edicion(x) for x in metab_an]),
         seccion(3, "Boletines BisCoM", "Las ediciones sobre antidiabéticos y antiobesidad.", [de_edicion(x) for x in metab_bol]),
         seccion(4, "Herramientas", "Precios reales en la plataforma y los términos explicados.", HERRAMIENTAS)])
    for nombre, contenido in paginas.items():
        (BOL / nombre).write_text(contenido, encoding="utf-8")
        print(f"boletines/{nombre} listo · {contenido.count('class=\"h-c\"')} tarjetas")


if __name__ == "__main__":
    main()
