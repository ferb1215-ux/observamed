"""Glossary terms shared by the glossary page (obs-glosario) and the magazine (hacer-revista.py).

Each term in agentes/glosario.json gets a stable anchor (glosario.html#t-<slug>) and the list of
spellings that mark it in a text ("buscar"; the acronym itself when the list is empty).
"""
import html
import json
import pathlib
import re
import unicodedata

GLOSARIO = pathlib.Path(__file__).resolve().parents[1] / "agentes" / "glosario.json"


def slug(texto):
    texto = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode().lower()
    return "t-" + (re.sub(r"[^a-z0-9]+", "-", texto).strip("-") or "termino")


def terminos():
    datos = json.loads(GLOSARIO.read_text(encoding="utf-8"))
    return [t for g in datos["grupos"] for t in g["terminos"]]


def patrones():
    """[(compiled regex, anchor, term name)], longest spelling first so 'Techos o Presupuestos Máximos' wins over 'Presupuestos Máximos'."""
    lista = []
    for t in terminos():
        for forma in t.get("buscar") or [t["sigla"]]:
            # acronyms and brand names (two or more capitals) match exactly; ordinary words ignore case
            sensible = sum(c.isupper() for c in forma) >= 2
            regex = re.compile(r"(?<![\w-])%s(?![\w-])" % re.escape(html.escape(forma)), 0 if sensible else re.I)
            lista.append((len(forma), regex, slug(t["sigla"]), t["nombre"]))
    lista.sort(key=lambda x: -x[0])
    return [(r, a, n) for _, r, a, n in lista]


def enlazar(texto_html, base, usados, patrones_):
    """Links the first appearance of each glossary term in already-escaped text (no tags inside).

    usados: set of anchors already linked in this note, so each term is linked once per note."""
    tramos = [(0, len(texto_html), None)]   # (start, end, anchor or None = still free text)
    for regex, ancla, nombre in patrones_:
        if ancla in usados:
            continue
        for i, (a, b, marca) in enumerate(tramos):
            if marca is not None:
                continue
            m = regex.search(texto_html, a, b)
            if m:
                tramos[i:i + 1] = [(a, m.start(), None), (m.start(), m.end(), (ancla, nombre)), (m.end(), b, None)]
                usados.add(ancla)
                break
    salida = []
    for a, b, marca in tramos:
        trozo = texto_html[a:b]
        if marca:
            trozo = '<a class="glos" href="%sglosario.html#%s" title="%s">%s</a>' % (
                base, marca[0], html.escape("Glosario: " + marca[1], quote=True), trozo)
        salida.append(trozo)
    return "".join(salida)
