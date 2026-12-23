#!/usr/bin/env python3
"""Pone en los encabezados de TODOS los boletines la misma franja de logos con enlace de la portada.

Pedido del doctor (8 oct 2026): "Los encabezamientos de los Boletines deben tener los logos con sus enlaces
como la página de entrada", con el escudo del CMCB cambiado por el logo de Salud al Día.

- En prototipo/boletines/*.html quita el "En alianza con" de la barra (CMCB + Monitor) y la banda vieja de
  aliados, y pone arriba la franja: 1 Fundación · 2 Boletín · 3 Salud al Día · 4 Monitor · 5 ASMEDAS · 6 VCACELAPSS.
- En las páginas sueltas (sistema, buscador, glosario, boletin, boletin-22) cambia el escudo del CMCB de su
  franja por el logo de Salud al Día.
Se puede correr las veces que sea (reemplaza lo que hay entre <!--FRANJA--> y <!--/FRANJA-->).
obs-publicador lo corre solo después de insertar las gráficas.
"""
import pathlib, re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PROTO = RAIZ / "prototipo"
SALUD = "https://www.colmedcundibogota.com/boletin-salud-al-dia-no-36/"
T_SALUD = "Boletín Salud al Día · Colegio Médico de Cundinamarca y Bogotá"
COLEGIO = "https://www.colmedcundibogota.com/"
T_CMCB = "Colegio Médico de Cundinamarca y Bogotá"


A_SALUD = "Boletín Salud al Día No. 36 · Colegio Médico de Cundinamarca y Bogotá · Federación Médica Colombiana"
# Corrección del doctor (23 oct 2026): Salud al Día y los escudos son UN solo logo (el banner oficial del
# Boletín No. 36), con el enlace a ese boletín. El escudo suelto del 22 oct se retira.

# Pedido del doctor (25 nov 2026, urgente): se retira el microbanner del Boletín BisCoM de los encabezados y
# el orden queda: 1 Observamed, 2 CVCS, 3 CMCB (banner Salud al Día), 4 Monitor, 5 Colhemofílicos, 6 VCACELAPSS,
# 7 ASMEDAS (cambio del 25 nov 2026, 3:12 p. m.). Una sola lista para todas las páginas (boletines y páginas del menú); la portada usa la
# misma en hacer-portada.py.
LOGOS = [
    # Pedido del doctor (22 dic 2026): banner de observamed.com (con el trío), enlazado a https://www.observamed.com/ (corrección del 23 dic 2026: "y no a Arteria").
    ("https://www.observamed.com/", "banner-observamed.svg", "Observamed · observamed.com",
     "Observamed · Observatorio Médico · STAR", "pro"),
    ("https://www.somosveedoresensalud.org/", "cvcs-banner.jpg", "Comité de Veeduría y Cooperación en Salud (CVCS)",
     "CVCS · Comité de Veeduría y Cooperación en Salud", ""),
    (SALUD, "salud-al-dia-banner.jpg", T_SALUD, A_SALUD, ""),
    ("https://fundacionelmonitordelasalud.org/", "monitor.png", "Fundación El Monitor de la Salud",
     "Fundación El Monitor de la Salud", ""),
    ("https://colhemofilicos.org.co/", "colhemofilicos-banner.svg", "Colhemofílicos", "Colhemofílicos", ""),
    ("https://www.med-informatica.net/VCACELAPSS/Inicio.htm", "vcacelapss.jpg", "Veeduría Ciudadana VCACELAPSS",
     "Veeduría Ciudadana VCACELAPSS", ""),
    ("https://www.med-informatica.net/ASMEDASnacional/1PedroAContrerasRivera_SistemaDeSaludCo.html", "asmedas-limpio.jpg",
     "ASMEDAS · Asociación Médica Sindical Colombiana", "ASMEDAS · Asociación Médica Sindical Colombiana", ""),
]


def logos(prefijo):
    """The 7 logo boxes, with image paths relative to the page (prefijo = '' or '../')."""
    return "".join(f'<a{f" class=\"{c}\"" if c else ""} href="{u}" target="_blank" rel="noopener" title="{t}">'
                   f'<img src="{prefijo}img/{i}" alt="{a}"/></a>' for u, i, t, a, c in LOGOS)


FRANJA = '<!--FRANJA--><div class="franja">' + logos("../") + '</div><!--/FRANJA-->'


# mismas medidas que la franja de la portada (portada/plantilla.html, .alianzas)
CSS = """<style id="franja-css">
.franja{--w:min(196px,calc((100vw - 120px)/7));--h:min(86px,calc(var(--w)*.44));display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;padding:14px 16px;background:#F4F6FA;border-bottom:4px solid #2A52C4}
.franja>a,.franja>span{width:var(--w);height:var(--h);flex-shrink:0;display:flex;align-items:center;justify-content:center;background:#fff;border:1px solid #E5E7EB;border-radius:8px;padding:6px;box-sizing:border-box;overflow:hidden;transition:.2s}
.franja>a:hover{border-color:#2A52C4;box-shadow:0 4px 14px rgba(42,82,196,.15)}
.franja>a.pro{padding:0;border:0;background:transparent}
.franja>a.pro img{max-width:100%;max-height:100%;object-fit:contain;border-radius:6px;box-shadow:0 2px 10px rgba(11,18,32,.15)}
.franja img{max-width:100%;max-height:calc(var(--h) - 12px);width:auto;height:auto;display:block;object-fit:contain}
@media (max-width:1060px){.franja{--w:150px;--h:66px}}
@media (max-width:760px){.franja{--w:47%;--h:62px;gap:8px;padding:10px 8px}}
</style>"""

COED = re.compile(r'\s*<span class="sep-nav"></span>\s*<div class="coed">.*?</div></div>', re.S)
CSS_VIEJO = re.compile(r'<style id="franja-css">.*?</style>\n?', re.S)
ANCHO = "--w:196px;--h:86px;"   # 6 logos; con el escudo son 7, mismas medidas que la portada
ANCHO_7 = "--w:min(196px,calc((100vw - 120px)/7));--h:min(86px,calc(var(--w)*.44));"
BANDA = re.compile(r'<div class="alianzas">.*?</div>\n?', re.S)
VIEJA = re.compile(r'<!--FRANJA-->.*?<!--/FRANJA-->\n?', re.S)
CMCB_MARCA = re.compile(r'<!--CMCB-->.*?<!--/CMCB-->', re.S)
SALUD_IMG = re.compile(r'<img src="img/salud-al-dia\.jpg" alt="[^"]*"/>')
CMCB_SUELTO = re.compile(r'<a href="' + re.escape(SALUD) + r'"[^>]*>(?:(?!</a>).)*?cmcb\.png(?:(?!</a>).)*?</a>', re.S)


def boletin(path):
    s = path.read_text(encoding="utf-8")
    nuevo = VIEJA.sub("", s)
    nuevo = COED.sub("", nuevo)
    nuevo = BANDA.sub("", nuevo)
    ancla = next((x for x in ("<!--CABECERA-->", "<nav>", '<header class="archive-mast"') if x in nuevo), "")
    if not ancla:
        return False
    nuevo = nuevo.replace(ancla, FRANJA + "\n" + ancla, 1)
    nuevo = CSS_VIEJO.sub("", nuevo)
    # before the shared-site block if present (estilo-editorial.py keeps that one last), so neither script moves the other
    ancla_css = "<!--SITIO-->" if "<!--SITIO-->" in nuevo else "</head>"
    nuevo = nuevo.replace(ancla_css, CSS + "\n" + ancla_css, 1)
    if nuevo != s:
        path.write_text(nuevo, encoding="utf-8")
        return True
    return False


def fin_div(s, inicio):
    nivel = 0
    for m in re.finditer(r"<div\b|</div>", s[inicio:]):
        nivel += 1 if m.group(0) != "</div>" else -1
        if nivel == 0:
            return inicio + m.end()
    return -1


def suelta(path):
    s = path.read_text(encoding="utf-8")
    i = s.find('<div class="alianzas')
    if i >= 0:
        apertura = s[i:s.index(">", i) + 1]
        j = fin_div(s, i)
        if j > 0:
            s = s[:i] + apertura + logos("") + "</div>" + s[j:]
    s0 = path.read_text(encoding="utf-8")
    nuevo = CMCB_SUELTO.sub(f'<a href="{SALUD}" target="_blank" rel="noopener" title="{T_SALUD}">'
                            f'<img src="img/salud-al-dia-banner.jpg" alt="{A_SALUD}"/></a>', s)
    nuevo = nuevo.replace(ANCHO, ANCHO_7)
    nuevo = CMCB_MARCA.sub("", nuevo)
    nuevo = SALUD_IMG.sub(f'<img src="img/salud-al-dia-banner.jpg" alt="{A_SALUD}"/>', nuevo, count=1)
    if nuevo != s0:
        path.write_text(nuevo, encoding="utf-8")
        return True
    return False


if __name__ == "__main__":
    b = sum(boletin(p) for p in sorted((PROTO / "boletines").glob("*.html")))
    p = sum(suelta(PROTO / n) for n in ("sistema.html", "buscador.html", "glosario.html", "boletin.html", "boletin-22.html", "sentencia.html")
            if (PROTO / n).exists())
    print(f"franja de logos: {b} boletines actualizados · {p} páginas sueltas con banner Salud al Día")
