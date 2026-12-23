#!/usr/bin/env python3
"""Genera prototipo/index.html: la portada tipo periódico (modelo consultorsalud.com).

Los boletines salen de agentes/ediciones.json, así que una edición nueva entra sola
al volver a correr este script. La página del sistema VMI-CFN vive ahora en sistema.html.
"""
import json, html, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITIO = RAIZ / "prototipo"
ED = json.loads((RAIZ / "agentes" / "ediciones.json").read_text())["ediciones"]

WA_NUM = "573044038009"
WA = f"https://wa.me/{WA_NUM}?text=" + "Hola%20Dr.%20And%C3%ADa%2C%20le%20escribo%20desde%20la%20p%C3%A1gina%20de%20Observamed%20STAR."
YT_CANAL = "https://www.youtube.com/@observatoriodelmedicamento1539"

# Tema de cada edición: (etiqueta, clase de color). Titular corto para las tarjetas
# (los títulos del doctor son largos; el titular completo sigue en la página del boletín).
from archivo_boletines import (TEMA, FICHA, RESUMEN_TARJETA, counts,
    ordered, edition_number, VIEWER_CSS, MODAL, VIEWER_JS, write_index)

# Sintesis visuales existentes para las tarjetas. Se prioriza WebP por nitidez/peso;
# SVG queda como respaldo si no hay WebP. No se generan imagenes nuevas aqui.
PORTADAS = SITIO / "boletines" / "img" / "portadas"
IMAGEN = {
    ed["id"]: f'boletines/img/portadas/{ed["id"]}.{ext}'
    for ed in ED
    for ext in [next((ext for ext in ("webp", "svg") if (PORTADAS / f'{ed["id"]}.{ext}').exists()), None)]
    if ext
}

def e(s): return html.escape(str(s), quote=True)

def url(ed):
    u = ed["url"]
    return u[3:] if u.startswith("../") else "boletines/" + u

def num(ed):
    # "BisCoM 38 de 2026" -> ("38", "2026")
    et = ed["etiqueta"].replace("BisCoM", "").strip()
    n = et.split()[0]
    anio = ed["orden"][:4]
    return n, anio

def portada(ed, grande=False):
    """Imagen de la tarjeta: sintesis visual existente; respaldo de marca si falta."""
    tema, _ = FICHA[ed["id"]]
    et, cls = TEMA[tema]
    if ed["id"] in IMAGEN:
        return f'<div class="ph img"><img src="{IMAGEN[ed["id"]]}" alt="Infografía: {e(FICHA[ed["id"]][1])}" loading="lazy" decoding="async"/></div>'
    n, anio = num(ed)
    if ed.get("tipo") == "especial":
        cifra, pie = "$9,6 billones", "en antidiabéticos · 2016–2025"
    else:
        cifra = f"BisCoM {n}"
        pie = f'{ed["tablas"]} tablas · {ed["filas"]} filas' if ed.get("tablas") else anio
    return (f'<div class="ph cov {cls}{" xl" if grande else ""}"><span class="iso"><img src="img/marca-iso.svg" alt=""/></span>'
            f'<span class="ct">{e(et)}</span><b>{e(cifra)}</b><small>{e(pie)}</small></div>')

def tag(ed):
    tema, _ = FICHA[ed["id"]]
    et, cls = TEMA[tema]
    return f'<span class="tag {cls}">{e(et)}</span>'

def fecha_corta(ed):
    f = ed["fecha"]
    return f if len(f) < 34 else f.replace(" de 2026", "").replace(" de 2025", "") + " " + ed["orden"][:4]

CON_SINTESIS_EDITORIAL = {"biscom35de2026-24a30ago26", "biscom36de2026-31ago06sep26"}

vis = [x for x in ED if x["id"] in FICHA and
       (not x.get("oculta") or x["id"] in CON_SINTESIS_EDITORIAL)]
por_id = {x["id"]: x for x in vis}
def ord_key(x):
    return (x["orden"][:4], edition_number(x))
recientes = sorted([x for x in vis if x["id"] not in ("biscom22de2026", "biscom21de2026")], key=ord_key, reverse=True)

def media_boton(ed, grande=False):
    titulo = FICHA[ed["id"]][1]
    imagen = IMAGEN.get(ed["id"])
    boton = (f'<button class="cover-expand" type="button" data-image="{e(imagen)}" '
             f'data-title="{e(titulo)}" aria-label="Ampliar imagen: {e(titulo)}" title="Ampliar imagen">'
             '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 3h6v6M21 3l-7 7M3 15v6h6M3 21l7-7"/></svg><span>Ampliar</span></button>') if imagen else ''
    return f'<div class="post-image"><a href="{url(ed)}" aria-label="Abrir boletín: {e(titulo)}">{portada(ed, grande)}</a>{boton}</div>'

def card(ed, cls="card"):
    titulo = FICHA[ed["id"]][1]
    return (f'<article class="{cls}">{media_boton(ed)}<a class="card-copy" href="{url(ed)}">'
            f'<div class="meta"><span class="edition-label">{e(ed["etiqueta"])}</span>{tag(ed)}<time>{e(fecha_corta(ed))}</time></div>'
            f'<h3>{e(titulo)}</h3></a></article>')

def destacada(ed):
    titulo = FICHA[ed["id"]][1]
    resumen = RESUMEN_TARJETA.get(ed["id"], ed["resumen"][:170].rstrip(" .") + "...")
    return (f'<article class="dest">{media_boton(ed, True)}<a class="dest-tx" href="{url(ed)}">'
            f'<span class="lbl">Destacada</span><h2>{e(titulo)}</h2>'
            f'<p>{e(resumen)}</p>'
            f'<div class="by"><img src="img/andia.jpg" alt=""/><span>Dr. Óscar Andía</span><i>—</i><time>{e(ed["etiqueta"])}</time></div></a></article>')

def mini(ed):
    titulo = FICHA[ed["id"]][1]
    return (f'<article class="mini">{media_boton(ed)}<h3><a href="{url(ed)}">{e(titulo)}</a></h3></article>')

def item_serie(ed):
    return (f'<a class="op" href="{url(ed)}"><span class="ol {TEMA[FICHA[ed["id"]][0]][1]}">{e(TEMA[FICHA[ed["id"]][0]][0])}</span>'
            f'<b>{e(FICHA[ed["id"]][1])}</b><span class="by"><img src="img/andia.jpg" alt=""/>{e(ed["etiqueta"])}</span></a>')

D = por_id
top4 = [x for x in recientes if x["id"] != "biscom38de2026-14a20sep26"][:3]
dest = [D["biscom38de2026-14a20sep26"], D["biscom22de2026"]]
mas = [D["biscom24de2026-08a14jun26"], D["biscom22de2026-25a31may26"], D["biscom21de2026"]]
serie = [D["biscom35de2025-25a31ago25"], D["biscom24de2025-09a15jun25"], D["biscom23de2025-02a08jun25"]]
archivo = ordered(vis)

ticker = "".join(f'<a href="{url(x)}">{e(FICHA[x["id"]][1])}</a>' for x in recientes[:8])
buscable = json.dumps([{"t": FICHA[x["id"]][1], "s": x["etiqueta"] + " · " + x["fecha"], "u": url(x)} for x in archivo]
    + [{"t": "Buscador de precios de medicamentos", "s": "Herramienta", "u": "buscador.html"},
       {"t": "Sistema VMI-CFN: las 9 versiones", "s": "Herramienta", "u": "sistema.html"},
       {"t": "Glosario del boletín", "s": "Herramienta", "u": "glosario.html"},
       {"t": "Podcast Observamed", "s": "Audio", "u": "#podcast"}], ensure_ascii=False)

# ---------- Podcast: audios reales del doctor (alojados en sus portales) ----------
EPIS = [
    ("Análisis de precios de medicamentos en Colombia", "30 abr 2026",
     "https://www.med-informatica.com/4_AnalisisPreciosFarmaColombia_Audio_30abr26.mp4"),
    ("Circular 21 de 2026: los reportes a SISMED", "9 jun 2026",
     "https://www.observamed.org/PLUS/Transparencia_Activa/ASPEEC/RegulacionPreciosFarma/CNPM_Circular21_ReportesSismed_09jun26/CNPM_Circular21_ReportesSismedAudio_09jun26.mp4"),
    ("CONPES 4170: soberanía sanitaria", "30 oct 2025",
     "https://www.observamed.org/PLUS/Transparencia_Activa/ASPEEC/SoberaniaFarmaceuticaCol/DNP_CONPES4170de2025_SoberaniaSanitaria_Audio30oct25.mp4"),
]
epis = "".join(f'<button class="ep{" on" if i == 0 else ""}" type="button" data-src="{e(u)}" data-t="{e(t)}" data-f="{e(f)}">'
               f'<i>{i+1:02d}</i><span>{e(t)}<small>{e(f)}</small></span></button>' for i, (t, f, u) in enumerate(EPIS))

# ---------- Videos reales del doctor en YouTube ----------
VIDEOS = [
    ("zKqAQHm0S_w", "Verdades incómodas en la Universidad Nacional", "El rol de la sociedad civil en el seguimiento a los precios de medicamentos"),
    ("zqPFR3w4c64", "Premio FEDESALUD", "Reconocimiento a Observamed"),
    ("OGXDcB6jkfc", "Medalla César Uribe Piedrahita", "Colegio Médico de Cundinamarca y Bogotá"),
    ("7NknetpLGt8", "Entrevista al Dr. Germán Fernández", "Colegio Médico de Cundinamarca y Bogotá"),
]
videos = "".join(f'<div class="reel" data-yt="{v}"><img src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="" loading="lazy"/>'
                 f'<span class="iso"><img src="img/marca-iso.svg" alt=""/></span><button type="button" class="play" aria-label="Reproducir: {e(t)}"></button>'
                 f'<div class="rt"><span>Video</span><b>{e(t)}</b><small>{e(s)}</small></div></div>' for v, t, s in VIDEOS)

# ---------- A quienes respaldamos ----------
# Pedido del doctor (16 dic 2026): en lugar de la definición, una microreseña de la publicación más importante de cada organización.
def logo(img, rb, alt):
    return (f'<span class="giro"><span class="cara a"><img src="img/{img}" alt="{e(alt)}"/></span>'
            f'<span class="cara b"><img src="img/rebrand/{rb}" alt="{e(alt)} — propuesta"/></span></span>')

# Pedido del doctor (25 nov 2026): 8 aliados en 4 columnas y 2 líneas, todos del mismo tamaño y en este orden:
# arriba CVCS, CMCB, Monitor y Colhemofílicos; abajo VCACELAPSS, ASMEDAS, ASOPASIME y COMAPRE.
INST = [
    ("https://www.somosveedoresensalud.org/", "cvcs-banner.jpg", "cvcs.svg", "CVCS", False,
     "«Entendamos el reporte del UNHLP»: serie de cinco entregas que explica el reporte del Panel de Alto Nivel de la ONU sobre acceso a medicamentos (innovación, propiedad intelectual, incentivos a la I+D y gobernanza) para aplicar sus recomendaciones en Colombia.",
     "Defiende el acceso de la población a los medicamentos y tecnologías que necesita."),
    ("https://www.colmedcundibogota.com/boletin-salud-al-dia-no-36/", "cmcb.png", "cmcb.svg", "Colegio Médico de Cundinamarca y Bogotá", True,
     "«Boletín Salud al Día No. 36»: recoge la asamblea general del Colegio y la elección de su junta 2022–2024, con artículos sobre la responsabilidad ético-disciplinaria del médico gerente de IPS y la medicina defensiva.",
     "Que el gremio médico de la región acompañe este observatorio le da respaldo profesional a lo que aquí se publica."),
    ("https://fundacionelmonitordelasalud.org/", "monitor.png", "monitor.svg", "Fundación El Monitor de la Salud", False,
     "«Medicamentos y crisis del sistema de salud»: columna de Óscar Andía sobre el peso de los medicamentos en la crisis del sistema: ventas billonarias de anticuerpos monoclonales entre 2015 y 2024, dependencia de importaciones y fallas en la distribución.",
     "Lleva los hallazgos del observatorio a más lectores, con el mismo rigor."),
    ("https://colhemofilicos.org.co/", "colhemofilicos-banner.svg", "colhemofilicos.svg", "Colhemofílicos", False,
     "«Guías para el diagnóstico y tratamiento de la enfermedad de Von Willebrand 2021»: recomendaciones basadas en pruebas científicas para diagnosticar y tratar esta enfermedad, identificar con precisión a los pacientes y evitar el sobrediagnóstico.",
     "Sus pacientes dependen de medicamentos de alto costo: su voz es indispensable cuando se habla de precios."),
    # Pedido del doctor (9 nov 2026): el logo de ASMEDAS Nacional y el de VCACELAPSS enlazan a sus paginas en med-informatica.net.
    ("https://www.med-informatica.net/VCACELAPSS/Inicio.htm", "vcacelapss.jpg", "vcacelapss.svg", "Veeduría Ciudadana VCACELAPSS", False,
     "«Arquitectura jurídica y financiera del aseguramiento en salud en Colombia»: informe interactivo de 2026 que compara el aseguramiento del SGSSS con la medicina prepagada y las pólizas: marco jurídico, crisis financiera de las EPS, primas, coberturas y gasto de bolsillo.",
     "La transparencia en precios necesita ojos ciudadanos, no solo técnicos."),
    ("https://www.med-informatica.net/ASMEDASnacional/1PedroAContrerasRivera_SistemaDeSaludCo.html", "asmedas-limpio.jpg", "asmedas.svg", "ASMEDAS", False,
     "«Sistema de Salud en Colombia»: informe interactivo de Pedro A. Contreras Rivera, presidente de ASMEDAS, que recorre la historia del sistema (1886–2018), contrasta los supuestos de la Ley 100 con la realidad y explica la T-760 y la Ley 1751.",
     "Suma la voz de los médicos que viven a diario las consecuencias de los precios y del desabastecimiento."),
    ("https://www.med-informatica.net/ASOPASIME/Inicio.htm", "asopasime.jpg", "asopasime.svg", "ASOPASIME", False,
     "«Antidiabéticos-2 y adelgazantes: del éxito terapéutico relativo al desastre económico»: con reportes a SISMED 2015–2024, muestra el auge en ventas de empagliflozina, dapagliflozina, liraglutida y semaglutida sin una mejoría proporcional en salud.",
     "Reúne a quienes viven con enfermedades crónicas como la diabetes, que dependen de sus medicamentos todos los días."),
    ("https://www.med-informatica.net/COMAPRE/Inicio.htm", "comapre.jpg", "comapre.svg", "COMAPRE", False,
     "«Siete postulados de la Atención Primaria Resolutiva»: propuesta (libre elección, respuesta las 24 horas, solución en la primera consulta) para una medicina general de calidad, oportuna y costoeficiente.",
     "La atención primaria es la puerta de entrada del sistema, donde empieza el uso racional de los medicamentos."),
]
def pub(q):
    t, _, r = q.partition('»: ')
    return f'<span>Publicación destacada</span><i>{e(t)}»</i> {e(r)}' if r else e(q)

def institucion(partner):
    u, i, r, n, c, q, p = partner
    wrapper = "a" if u else "div"
    cls = "inst" if u else "inst partner-static"
    attrs = f' href="{u}" target="_blank" rel="noopener"' if u else ""
    visit = '<span class="ir">Visitar sitio →</span>' if u else ""
    return (f'<{wrapper} class="{cls}" data-partner="{"asmedas" if n == "ASMEDAS" else "aliado"}"{attrs}>'
            f'<div class="il{" cuad doble" if c else ""}">{logo(i, r, n)}'
            f'{"<img class=\"sad\" src=\"img/salud-al-dia.jpg\" alt=\"Boletín Salud al Día\"/>" if c else ""}</div>'
            f'<b>{e(n)}</b><p class="pub">{pub(q)}</p><p class="pq"><span>Por qué importa</span>{e(p)}</p>{visit}</{wrapper}>')

inst = "".join(institucion(partner) for partner in INST)

OTRAS = [("https://www.med-informatica.net/ASOPASIME/Inicio.htm", "asopasime.jpg", "asopasime.svg", "ASOPASIME"),
         ("https://www.med-informatica.net/COMAPRE/Inicio.htm", "comapre.jpg", "comapre.svg", "COMAPRE"),
         ("https://www.somosveedoresensalud.org/", "cvcs.jpg", "cvcs.svg", "CVCS — Veeduría Ciudadana y Cooperación en Salud"),
         ("https://colhemofilicos.org.co/", "colhemofilicos.jpg", "colhemofilicos.svg", "Colhemofílicos")]
# Pedido del doctor (20 oct 2026): "ES FUNDAMENTAL poner todos los LOGOS DE LOS aliados" → mismo tamaño y con nombre.
otras = "".join(f'<a href="{u}" target="_blank" rel="noopener" title="{e(n)}"><span class="lg">{logo(i, r, n)}</span><span class="nm">{e(n)}</span></a>'
                for u, i, r, n in OTRAS)

# Franja superior (en lugar de la publicidad, pedido del doctor 6 oct 2026):
# primero los logos de la Fundación y del Boletín —"deben ser éstos, hasta que decidamos cambiarlos"—,
# luego los aliados, todos a la misma altura.
# Pedido del doctor (22 dic 2026): el microbanner de Observamed del extremo superior izquierdo es el de
# observamed.com (con el trío) y enlaza a https://www.observamed.com/ (corrección del doctor, 23 dic 2026: "y no a Arteria").
PROPIOS = ('<a class="pro" href="https://www.observamed.com/" target="_blank" rel="noopener" title="Observamed · observamed.com"><img src="img/banner-observamed.svg" alt="Observamed · Observatorio Médico · STAR"/></a>'
           '<a class="pro" href="boletines/index.html" title="Boletín BisCoM"><img src="img/logo-biscom.jpg" alt="Boletín Informática y Salud · Boletín BisCoM y del Consumidor de Medicamentos"/></a>')
def aliado(u, i, r, n):
    # Pedido del doctor (8 oct 2026): en la franja va el logo del Boletín Salud al Día (sin volteo),
    # no el escudo del Colegio Médico. El enlace sigue siendo el del Boletín Salud al Día No. 36.
    # Pedido del doctor (20 oct 2026): "Es necesario que esté tanto el logo de salud al día con el del colegio".
    # Corrección del doctor (23 oct 2026): "Los logos de Salud al Día y FMC van unidos, hacen parte del mismo logo
    # (dije juntos y se entendió mal) y el enlace estaba bien" → una sola casilla con el banner oficial del Boletín No. 36.
    if i == "cmcb.png":
        return (f'<a class="sad-banner" href="{u}" target="_blank" rel="noopener" title="Boletín Salud al Día · Colegio Médico de Cundinamarca y Bogotá">'
                f'<img src="img/salud-al-dia-banner.jpg" alt="Boletín Salud al Día No. 36 · Colegio Médico de Cundinamarca y Bogotá · Federación Médica Colombiana"/></a>')
    if u:
        return f'<a href="{u}" target="_blank" rel="noopener" title="{e(n)}">{logo(i, r, n)}</a>'
    return f'<span class="partner-static" title="{e(n)}">{logo(i, r, n)}</span>'

# Pedido del doctor (25 nov 2026): sin el Boletín BisCoM y con CVCS y Colhemofílicos, en el orden de
# portada/franja-boletines.py (LOGOS): una sola lista para la portada y todas las páginas.
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("franja_boletines", pathlib.Path(__file__).parent / "franja-boletines.py")
_franja = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_franja)
ALIANZAS = _franja.logos("")

# ---------- Iconos ----------
ICO = {
 "fb": '<path d="M14 8.5V6.8c0-.8.2-1.3 1.4-1.3H17V2.6c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.4-4 4.1v1.9H8v3.2h2.6v8.3H14v-8.3h2.6l.4-3.2z"/>',
 "ig": '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.2"/>',
 "in": '<path d="M4.5 9h3v10.5h-3zM6 4.2a1.75 1.75 0 1 1 0 3.5 1.75 1.75 0 0 1 0-3.5zM10 9h2.9v1.5c.4-.8 1.5-1.7 3.1-1.7 3.2 0 3.8 2.1 3.8 4.8v5.9h-3v-5.2c0-1.3 0-2.9-1.8-2.9s-2 1.4-2 2.8v5.3H10z"/>',
 "yt": '<path d="M21.6 7.2a2.6 2.6 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.6 2.6 0 0 0 2.4 7.2 27 27 0 0 0 2 12a27 27 0 0 0 .4 4.8 2.6 2.6 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.6 2.6 0 0 0 1.8-1.8A27 27 0 0 0 22 12a27 27 0 0 0-.4-4.8zM10 15V9l5.2 3z"/>',
 "x": '<path d="M17.5 3h3.1l-6.8 7.8 8 10.2h-6.3l-4.9-6.4L5 21H1.9l7.3-8.3L1.6 3h6.4l4.4 5.9zm-1.1 16.2h1.7L7.1 4.7H5.3z"/>',
}
IG = "https://www.instagram.com/observamedstar2026/"
REDES = [("ig", "Instagram", IG), ("yt", "YouTube", YT_CANAL), ("fb", "Facebook", None), ("in", "LinkedIn", None), ("x", "X", None)]
def redes(cls="redes"):
    out = []
    for k, n, u in REDES:
        svg = f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICO[k]}</svg>'
        if u: out.append(f'<a href="{u}" target="_blank" rel="noopener" title="{n}" aria-label="{n}">{svg}</a>')
        else: out.append(f'<a class="pronto" href="javascript:void(0)" title="{n} — muy pronto" aria-label="{n} (muy pronto)">{svg}</a>')
    return f'<div class="{cls}">' + "".join(out) + '</div>'
WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.7c-2 0-4-.6-5.7-1.6l-.4-.2-3.9 1 1-3.8-.3-.4A10.7 10.7 0 1 1 16 26.7zm5.9-8c-.3-.2-1.9-1-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.8 8.8 0 0 1-4.4-3.8c-.3-.6.3-.5 1-1.7.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.1 2.7 6.4 6.4 0 0 0 1.3 3.4c.2.2 2.2 3.4 5.4 4.8 2 .9 2.8.9 3.8.8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5-.3-.2-.6-.4z"/></svg>'
LUPA = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>'
FLIP = '<svg viewBox="0 0 24 24"><path d="M3.5 9a8.5 8.5 0 0 1 14.9-3.4L21 8"/><path d="M21 3v5h-5"/><path d="M20.5 15a8.5 8.5 0 0 1-14.9 3.4L3 16"/><path d="M3 21v-5h5"/></svg>'

stats = counts(archivo)
n_ed = stats["with_tables"]
n_tab = sum(x.get("tablas") or 0 for x in vis if x["id"] != "biscom21de2026")
n_fil = sum(x.get("filas") or 0 for x in vis if x["id"] != "biscom21de2026")

def mil(n): return f"{n:,}".replace(",", ".")


# Tema de la semana: material de un solo asunto que manda el equipo del doctor (agentes/temas.json).
def tema_semana():
    f = RAIZ / "agentes" / "temas.json"
    if not f.exists():
        return ""
    temas = [t for t in json.loads(f.read_text(encoding="utf-8")).get("temas", []) if t.get("visible")]
    if not temas:
        return ""
    t = temas[0]
    mi = t.get("medinfografia")
    fig = ""
    if mi:
        fig = (f'<figure class="ts-fig"><div class="ts-media"><a href="{e(mi["imagen"])}" target="_blank" rel="noopener">'
               f'<img src="{e(mi["imagen"])}" alt="MedInfoGrafía: {e(mi["titulo"])}" loading="lazy"/></a>'
               f'<button class="cover-expand" type="button" data-image="{e(mi["imagen"])}" data-title="{e(mi["titulo"])}" '
               f'aria-label="Ampliar MedInfoGrafía" title="Ampliar">'
               '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 3h6v6M21 3l-7 7M3 15v6h6M3 21l7-7"/></svg><span>Ampliar</span></button></div>'
               f'<figcaption>{e(mi["credito"]).replace("MedInfoGrafía", "MedInfo<em>Grafía</em>")}</figcaption></figure>')
    destino = t.get("pagina") or t["enlace"]  # our specific-topic page; the team's page if there is none
    fuera = "" if t.get("pagina") else ' target="_blank" rel="noopener"'
    cifras = "".join(f'<div class="ts-c"><b>{e(n)}</b><span>{e(d)}</span></div>' for n, d in t.get("cifras", []))
    refs = "".join(f'<li>{e(txt).replace("MedInfoGrafía", "MedInfo<em>Grafía</em>")}'
                   + (f' <a href="{e(u)}" target="_blank" rel="noopener">{e(u)}</a>' if u else "") + '</li>'
                   for txt, u in t.get("referencias", []))
    # optional second button (pedido del doctor, 30 nov 2026: la nota de VIH va "junto a una invitación al evento")
    b2 = t.get("boton2")
    boton2 = f'<a class="ts-btn ts-btn2" href="{e(b2[1])}">{e(b2[0])} →</a>' if b2 else ""
    return (f'<section class="ts" id="tema-semana"><div class="ts-tx"><span class="ts-k">Tema de la semana</span>'
            f'<span class="ts-ante">{e(t["antetitulo"])} · {e(t["fecha"])}</span>'
            f'<h2><a href="{e(destino)}"{fuera}>{e(t["titulo"])}</a></h2>'
            f'<p>{e(t["resumen"])}</p><div class="ts-cif">{cifras}</div></div>'
            # pedido del doctor (25 nov 2026): "Leer el tema completo" y "Referencias" van a la derecha, bajo la MedInfoGrafía
            f'<div class="ts-lado">{fig}<a class="ts-btn" href="{e(destino)}"{fuera}>{e(t.get("enlace_texto", "Leer más"))} →</a>{boton2}'
            f'<details class="ts-ref"><summary>Referencias</summary><ol>{refs}</ol></details></div></section>')


# Los 8 títulos temáticos (agentes/temas-portada.json): 2 filas de 4 bajo el Tema de la semana.
def temas_portada():
    f = RAIZ / "agentes" / "temas-portada.json"
    if not f.exists():
        return ""
    d = json.loads(f.read_text(encoding="utf-8"))
    if not d.get("visible", True):
        return ""
    tarjetas = "".join(
        f'<a class="tt-c" href="{e(x["enlace"])}"{" target=\"_blank\" rel=\"noopener\"" if x["enlace"].startswith("http") else ""}>'
        f'<span class="tt-img"><img src="{e(x["imagen"])}" alt="{e(x["nombre"])}" loading="lazy"/></span>'
        f'<span class="tt-k">{e(x["nombre"])}</span><b>{e(x["titulo"])}</b><span class="tt-d">{e(x["descripcion"])}</span></a>'
        for x in d.get("temas", []))
    return f'<section class="tt" id="temas"><h2 class="h-mini">{e(d.get("titulo", "Temas"))}</h2><div class="tt-g">{tarjetas}</div></section>' 

PAGINA = (pathlib.Path(__file__).parent / "plantilla.html").read_text()
for k, v in {
    "{{TEMA_SEMANA}}": tema_semana() + temas_portada(), "{{TICKER}}": ticker, "{{TOP4}}": "".join(card(x) for x in top4),
    "{{DEST}}": "".join(destacada(x) for x in dest), "{{MAS}}": "".join(mini(x) for x in mas),
    "{{SERIE}}": "".join(item_serie(x) for x in serie),
    "{{EPIS}}": epis, "{{EP0}}": e(EPIS[0][2]), "{{EP0T}}": e(EPIS[0][0]), "{{EP0F}}": e(EPIS[0][1]),
    "{{VIDEOS}}": videos, "{{INST}}": inst, "{{OTRAS}}": otras, "{{ALIANZAS}}": ALIANZAS,
    "{{REDES}}": redes(), "{{REDES_C}}": redes("redes color"), "{{REDES_M}}": redes("redes menu"),
    "{{WA}}": WA, "{{WA_SVG}}": WA_SVG, "{{LUPA}}": LUPA, "{{FLIP}}": FLIP, "{{BUSCABLE}}": buscable,
    "{{VIEWER_CSS}}": VIEWER_CSS,
    "{{IMAGE_MODAL}}": MODAL, "{{VIEWER_JS}}": VIEWER_JS,
    "{{ESPECIAL}}": url(D["biscom22de2026"]), "{{YT}}": YT_CANAL,
}.items():
    PAGINA = PAGINA.replace(k, v)
assert "{{" not in PAGINA, PAGINA[PAGINA.index("{{"):PAGINA.index("{{") + 40]
(SITIO / "index.html").write_text(PAGINA)
print(f"index.html listo · {len(archivo)} ediciones en el archivo · {n_ed} ediciones con tablas · {n_tab} tablas · {n_fil} filas")

write_index(RAIZ)
print("boletines/index.html listo · archivo cronológico completo")
