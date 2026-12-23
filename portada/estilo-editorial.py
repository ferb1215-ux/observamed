#!/usr/bin/env python3
"""Give every inner page of the site the same frame and the editorial look.

For each page it does, idempotently (everything lives between markers, so a re-run replaces, never duplicates):
  1. <!--SITIO-->      links the serif font and css/sitio.css (shared header and footer styles).
  2. <!--EDITORIAL-->  bulletin pages only (boletines/): links css/editorial.css (newspaper layout).
  3. <!--CABECERA-->    replaces the page's own top bar with the one shared header.
  4. <!--PIE-->         replaces the page's own footer with the one shared footer.
  5. Bulletin pages: tags over-long titles (data-largo) so the stylesheet sizes them down, turns the
     raw edition code in .mig into a readable label, splits the one-block intro (.lead) into its
     paragraphs and its numbered "Temario" list, and drops the "Las 0 tablas" heading.
Text is never reworded: only wrappers, line breaks and labels derived from the edition code change.

The portada (index.html) keeps its own masthead and footer. Topic pages (boletines/tema-*.html) get
the shared header and footer but not editorial.css (they carry their own editorial design).

Usage: python3 portada/estilo-editorial.py
"""
import html
import re
from pathlib import Path

SITIO = Path(__file__).resolve().parent.parent / "prototipo"
FUENTE = ('<link rel="preconnect" href="https://fonts.googleapis.com"/>'
          '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>'
          '<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;'
          '0,8..60,600;0,8..60,700;1,8..60,400&display=swap" rel="stylesheet"/>')
WA = "https://wa.me/573044038009"
PAGINAS_SUELTAS = ["boletin-22.html", "boletin.html", "buscador.html", "glosario.html", "sentencia.html", "sistema.html"]

NAV = [("boletines/index.html", "Boletines", ""), ("boletin-22.html", "Informes especiales", ""),
       ("sentencia.html", "La sentencia", "sc-vino"), ("buscador.html", "Buscador de precios", ""),
       ("sistema.html", "Sistema VMI-CFN", ""), ("glosario.html", "Glosario", "")]


def marcar(nombre, salto=True):
    """Marked block; head blocks own their trailing newline, body blocks (header/footer) do not."""
    return re.compile(rf"<!--{nombre}-->.*?<!--/{nombre}-->" + (r"\n?" if salto else ""), re.S)


def cabecera(p, actual):
    enlaces = ""
    for href, texto, cls in NAV:
        clases = " ".join(c for c in (cls, "sc-on" if href == actual else "") if c)
        enlaces += f'<a href="{p}{href}"{f" class=\"{clases}\"" if clases else ""}>{texto}</a>'
    return (f'<!--CABECERA--><div class="sc-cab"><div class="sc-in">'
            f'<a class="sc-logo" href="{p}index.html"><img src="{p}img/marca.svg" alt="Observamed STAR · Observatorio del Medicamento"/></a>'
            f'<div class="sc-nav" role="navigation" aria-label="Principal">{enlaces}</div>'
            f'<a class="sc-plat" href="https://med-informatica.com/" target="_blank" rel="noopener">Plataforma</a>'
            f'</div></div><!--/CABECERA-->')


def pie(p):
    return (f'<!--PIE--><div class="sc-pie" role="contentinfo"><div class="sc-in">'
            f'<div><img src="{p}img/marca-blanco.svg" alt="Observamed STAR"/><p>Observatorio del Medicamento<br/>'
            f'ISSN 0121-4675 · Res. Min. Gobierno 0036/91<br/>Año 36 · 1991–2026</p></div>'
            f'<div><h4>Contenido</h4><a href="{p}boletines/index.html">Boletines</a><a href="{p}boletin-22.html">Informes especiales</a>'
            f'<a href="{p}sentencia.html">La sentencia</a><a href="{p}index.html#podcast">Podcast</a><a href="{p}glosario.html">Glosario</a></div>'
            f'<div><h4>Herramientas</h4><a href="{p}buscador.html">Buscador de precios</a><a href="{p}sistema.html">Sistema VMI-CFN</a>'
            f'<a href="https://med-informatica.com/" target="_blank" rel="noopener">Ingreso a Plataforma</a></div>'
            f'<div><h4>Contacto</h4><p style="margin-top:0">Cra. 47A No. 114A-39, Bogotá<br/>Tel. 601 213 2421<br/>Cel. 304 403 8009</p>'
            f'<a class="sc-wa" href="{WA}" target="_blank" rel="noopener">WhatsApp →</a></div>'
            f'</div><div class="sc-legal"><b>Exoneración de responsabilidad.</b> La información que aquí se publica se presenta '
            f'como un servicio a los profesionales de la salud y sus pacientes. En ningún caso pretende sugerir tratamientos ni '
            f'suplantar la relación médico-paciente. Ningún funcionario de la Fundación Observamed STAR, Med-Informática Editores '
            f'S.A.S. ni Medicentro AR S.A.S. puede asumir responsabilidad alguna por la utilización inadecuada de la información '
            f'publicada en estas páginas.<div class="sc-dedic">Observatorio del Medicamento «Samay Tatiana Andia Rey»</div></div>'
            f'</div><!--/PIE-->')


def fin_div(s, inicio):
    """Index just after the </div> that closes the <div ...> starting at `inicio` (balanced)."""
    nivel = 0
    for m in re.finditer(r"<div\b|</div>", s[inicio:]):
        nivel += 1 if m.group(0) != "</div>" else -1
        if nivel == 0:
            return inicio + m.end()
    return -1


def quitar_div(s, apertura):
    """Remove the whole balanced <div> that starts with `apertura` (if present)."""
    i = s.find(apertura)
    if i < 0:
        return s
    j = fin_div(s, i)
    return s if j < 0 else s[:i] + s[j:]


def bajo_los_logos(s):
    """The shared header always sits right under the logo strip, as on the portada."""
    c = marcar("CABECERA", False).search(s)
    if not c:
        return s
    for apertura in ('<div class="alianzas',):
        i = s.find(apertura)
        if i > c.start():
            j = fin_div(s, i)
            if j > 0:
                bloque = c.group(0)
                s = s[:c.start()] + s[c.end():]
                j -= len(bloque)
                return s[:j] + bloque + s[j:]
    return s


def poner_cabecera(s, bloque):
    s = quitar_div(s, '<div class="px-bar">')  # sistema.html: old bar (menu button, logo, links, rebranding)
    if "<!--CABECERA-->" in s:
        return bajo_los_logos(marcar("CABECERA", False).sub(lambda m: bloque, s, count=1))
    for patron in (r'<header class="archive-mast">.*?</header>',                  # bulletin archive
                   r"<nav\b[^>]*>.*?</nav>"):                                    # every other page
        m = re.search(patron, s, re.S)
        if m:
            franja = re.search(r"<!--FRANJA-->.*?<!--/FRANJA-->", m.group(0), re.S)  # keep the logo strip
            antes = franja.group(0) if franja else ""
            return bajo_los_logos(s[:m.start()] + antes + bloque + s[m.end():])
    return bajo_los_logos(s.replace("<body>", "<body>" + bloque, 1)) if "<body>" in s else s


def poner_pie(s, bloque):
    if "<!--PIE-->" in s:
        return marcar("PIE", False).sub(lambda m: bloque, s, count=1)
    m = re.search(r"<footer\b.*?</footer>", s, re.S)
    if m:
        return s[:m.start()] + bloque + s[m.end():]
    return s.replace("</body>", bloque + "</body>", 1)


H1 = re.compile(r"<h1(?P<attrs>[^>]*)>(?P<txt>.*?)</h1>", re.S)


def marcar_largo(m):
    """Tag over-long titles so the stylesheet can size them down (text untouched)."""
    attrs = re.sub(r'\s*data-largo="[^"]*"', "", m.group("attrs"))
    n = len(re.sub(r"<[^>]+>", "", m.group("txt")).strip())
    largo = ' data-largo="xl"' if n > 200 else ' data-largo="l"' if n > 110 else ""
    return f"<h1{attrs}{largo}>{m.group('txt')}</h1>"


MES = {"ene": "enero", "feb": "febrero", "mar": "marzo", "abr": "abril", "may": "mayo", "jun": "junio",
       "jul": "julio", "ago": "agosto", "sep": "septiembre", "oct": "octubre", "nov": "noviembre", "dic": "diciembre"}


def etiqueta_bonita(codigo):
    """'BisCoM35de2026_24a30ago26' -> 'BisCoM 35 de 2026 · 24 al 30 de agosto de 2026'; anything else unchanged."""
    m = re.fullmatch(r"(BisCoM|BisBcm)(\d+)de(\d{4})_(.+)", codigo.strip(), re.I)
    if not m:
        return None
    serie, num, anio, resto = m.groups()
    a = re.fullmatch(r"(\d{1,2})a(\d{1,2})([a-z]{3})\d{2}", resto, re.I)
    b = re.fullmatch(r"(\d{1,2})([a-z]{3})(\d{1,2})([a-z]{3})\d{2}", resto, re.I)
    if a:
        fechas = f"{int(a[1])} al {int(a[2])} de {MES.get(a[3].lower(), a[3])} de {anio}"
    elif b:
        fechas = f"{int(b[1])} de {MES.get(b[2].lower(), b[2])} al {int(b[3])} de {MES.get(b[4].lower(), b[4])} de {anio}"
    else:
        return f"{serie} {int(num)} de {anio}"
    return f"{serie} {int(num)} de {anio} · {fechas}"


def mig_bonita(m):
    bonita = etiqueta_bonita(html.unescape(m.group(2)))
    return f'{m.group(1)}{html.escape(bonita)}</div>' if bonita else m.group(0)


def partir_lead(m):
    """Split the one-block intro into its paragraphs (" — " separators) and the numbered Temario list."""
    texto = m.group(1)
    trozos = [t.strip() for t in texto.split(" — ") if t.strip()]
    if len(trozos) < 2 and not texto.startswith("Temario:"):
        return m.group(0)
    partes = []
    for t in trozos:
        if t.startswith("Temario:"):
            items = [x.strip() for x in re.split(r"\s(?=\d{1,2}\.\s)", t[len("Temario:"):].strip()) if x.strip()]
            lis = "".join(f"<li>{re.sub(r'^\d{1,2}\.\s*', '', x)}</li>" for x in items)
            partes.append(f'<div class="temario"><span>Temario</span><ol>{lis}</ol></div>')
        else:
            partes.append(f"<p>{t}</p>")
    return '<div class="lead lead-ed">' + "".join(partes) + "</div>"


def aplicar(pagina, prefijo, editorial, actual=""):
    s0 = pagina.read_text(encoding="utf-8")
    if "</head>" not in s0:
        return False
    s = marcar("SITIO").sub("", s0)
    s = marcar("EDITORIAL").sub("", s)
    cabeza = f'<!--SITIO-->{FUENTE}<link rel="stylesheet" href="{prefijo}css/sitio.css"/><!--/SITIO-->\n'
    if editorial:
        cabeza += f'<!--EDITORIAL--><link rel="stylesheet" href="{prefijo}css/editorial.css"/><!--/EDITORIAL-->\n'
    s = s.replace("</head>", cabeza + "</head>", 1)
    s = poner_cabecera(s, cabecera(prefijo, actual))
    s = poner_pie(s, pie(prefijo))
    if prefijo == "../":
        s = H1.sub(marcar_largo, s)
        s = re.sub(r'(<div class="mig">)([^<]+)</div>', mig_bonita, s)
        s = re.sub(r'<p class="lead">(.*?)</p>', partir_lead, s, flags=re.S)
        s = re.sub(r'<h2[^>]*>Las 0 tablas de esta edición · 0 filas en total</h2>\n?', "", s)
    if s != s0:
        pagina.write_text(s, encoding="utf-8")
        return True
    return False


def main():
    n = 0
    for nombre in PAGINAS_SUELTAS:
        p = SITIO / nombre
        if p.exists():
            n += aplicar(p, "", editorial=False, actual=nombre)
    for p in sorted((SITIO / "boletines").glob("*.html")):
        actual = "boletines/index.html"
        n += aplicar(p, "../", editorial=not p.name.startswith("tema-"), actual=actual)
    # English pages: only the editorial stylesheet for now (their header/footer text is translated by obs-ingles)
    for p in sorted((SITIO / "en" / "boletines").glob("*.html")) if (SITIO / "en" / "boletines").exists() else []:
        s0 = p.read_text(encoding="utf-8")
        s = marcar("EDITORIAL").sub("", s0).replace(
            "</head>", f'<!--EDITORIAL-->{FUENTE}<link rel="stylesheet" href="../../css/editorial.css"/><!--/EDITORIAL-->\n</head>', 1)
        if s != s0:
            p.write_text(s, encoding="utf-8"); n += 1
    print(f"estilo editorial: {n} páginas actualizadas")


if __name__ == "__main__":
    main()
