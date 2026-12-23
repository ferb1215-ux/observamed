#!/usr/bin/env python3
"""Revista semanal en PDF + ventana emergente que la anuncia en el sitio.

Uso:
  python3 portada/hacer-revista.py                      # última semana aprobada (agentes/aprobados/)
  python3 portada/hacer-revista.py --borrador ARCHIVO   # vista previa desde un borrador, marcada BORRADOR
  python3 portada/hacer-revista.py --borrador ARCHIVO --sin-marca   # ese borrador ya aprobado, sin la marca
  python3 portada/hacer-revista.py --borrador ARCHIVO --sin-marca --especial "TÍTULO"
                                                        # edición especial (no reemplaza ninguna semana)
  python3 portada/hacer-revista.py --solo-aviso         # recalcula la fecha del material, el archivo y la ventana,
                                                        # sin volver a imprimir ningún PDF

Ventana emergente: muestra la edición (no borrador) cuyo MATERIAL de origen es el más reciente
("origen_fecha" en revistas.json), no la última semana. La fecha sale de la línea "Fecha del material: AAAA-MM-DD"
del archivo de notas o, si no está, de las ediciones del doctor en "Elaborado a partir de:"
(p. ej. BisCoM44de2023_30oct05nov23.htm → 2023-11-05; si hay varias, la más nueva). Sin nada de eso: la semana.

Qué hace:
  1. Lee las notas de la semana (## título / Tipo / Temas / texto / Grafico / Fuente).
  2. Arma una revista (portada tipo diario, sumario con cifras, notas con foto, gráficas verificadas de la edición,
     novedades de la sentencia y contraportada) y la imprime a PDF con Chrome.
     Fotos: banco fijo en prototipo/revista/fotos/ (prompts en agentes/revista/prompts-banco-fotos.md); sin foto
     sale un bloque de marca. Fuentes en portada/fuentes/.
  3. Guarda el PDF en prototipo/revista/, actualiza revista/revistas.json y el archivo revista/index.html.
  4. Inserta (o actualiza) la ventana emergente en las páginas de PAGINAS_CON_AVISO, entre marcadores
     <!--REVISTA--> ... <!--/REVISTA-->, así que se puede correr cuantas veces se quiera.
Nada se sube a Netlify desde aquí.
"""
import os, shutil  # Chrome path: CHROME_BIN or the usual Mac/Linux locations
import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITIO = RAIZ / "prototipo"
SALIDA = SITIO / "revista"
APROBADOS = RAIZ / "agentes" / "aprobados"
BORRADORES = RAIZ / "agentes" / "borradores"
SENTENCIA = RAIZ / "agentes" / "sentencia" / "sentencia.json"
CHROME = (os.environ.get("CHROME_BIN") or next((c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or "") if c and os.path.exists(c)), "google-chrome"))
PAGINAS_CON_AVISO = ["index.html", "sentencia.html"]
REVISTA_APAGADA = RAIZ / "agentes" / "revista-apagada"  # si existe, no se pone la ventana de la revista
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
COLOR_TIPO = {"Noticia": "#2A52C4", "Investigación": "#7C3AED", "Alerta": "#DC2626", "Regulación": "#D97706"}
FUENTES = RAIZ / "portada" / "fuentes"
FOTOS_DIR = SALIDA / "fotos"
GRAFICOS = RAIZ / "agentes" / "graficos"
GRAF_DIR = SITIO / "boletines"
# Dirección pública del sitio: los enlaces "Lea el análisis completo" del PDF apuntan aquí.
SITIO_URL = "https://jazzy-malasada-956fbc.netlify.app"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glosario_terminos  # noqa: E402  (portada/glosario_terminos.py)
PATRONES_GLOSARIO = glosario_terminos.patrones()
LOGOS = ["logo-fundacion.jpg", "logo-biscom.jpg", "salud-al-dia-banner.jpg", "monitor.png", "asmedas.jpg", "vcacelapss.jpg"]
# Fixed photo bank (prompts in agentes/revista/prompts-banco-fotos.md): file stem -> words that select it.
FOTOS = {
    "vih": ["vih", "sida", "dolutegravir", "antirretrovira", "tivicay"],
    "alto-costo": ["alto costo", "biotecnol", "vial", "spinraza", "hemlibra", "mabs", "nibs"],
    "ley": ["sentencia", "consejo de estado", "corte", "decreto", "resolución", "ley ", "artículo", "tutela"],
    "precios": ["precio", "recobro", "vmr", "valores máximos", "deuda", "glosa", "liquidez"],
    "eps": ["eps", "adres", "upc", "presupuestos máximos", "techos"],
    "gobierno": ["gobierno", "ministerio", "ministro", "minsalud", "afidro", "plan nacional", "conpes"],
    "laboratorio": ["laboratorio", "farmacéutic", "industria", "invima", "registro sanitario"],
    "farmacia": ["farmacia", "droguer", "dispensación"],
    "datos": ["sismed", "datos", "trazabilidad", "ventas", "mipres"],
    "medico": ["prescrip", "médico", "paciente"],
    "hospital": ["hospital", "ips", "clínica", "crisis"],
    "pastillas": ["medicamento", "tableta", "pastilla", "genérico"],
}

CSS = """
@font-face { font-family: "Playfair"; src: url("__F__/PlayfairDisplay.ttf"); font-weight: 400 900; }
@font-face { font-family: "Playfair"; src: url("__F__/PlayfairDisplay-Italic.ttf"); font-weight: 400 900; font-style: italic; }
@font-face { font-family: "SourceSerif"; src: url("__F__/SourceSerif4.ttf"); font-weight: 200 900; }
@font-face { font-family: "Oswald"; src: url("__F__/Oswald.ttf"); font-weight: 200 700; }
@page { size: Letter; margin: 17mm 15mm 16mm 15mm;
  @top-left { content: "OBSERVAMED STAR · REVISTA SEMANAL"; font: 500 7.5pt Oswald; letter-spacing: .14em; color: #2A52C4; }
  @top-right { content: "__SEMANA__"; font: 400 7.5pt Oswald; letter-spacing: .08em; color: #6B7280; text-transform: uppercase; }
  @bottom-left { content: "ISSN 0121-4675 · observamed.org"; font: 400 7pt Oswald; letter-spacing: .08em; color: #9CA3AF; }
  @bottom-right { content: counter(page); font: 600 9pt Oswald; color: #0F1E4A; } }
@page completa { margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: SourceSerif, Georgia, serif; color: #1F2937; font-size: 10.4pt; line-height: 1.52; margin: 0; }
a { color: #2A52C4; text-decoration: none; }
.kicker { font: 600 8pt Oswald; letter-spacing: .16em; text-transform: uppercase; }
.borrador { position: fixed; top: 42%; left: 0; right: 0; text-align: center; font: 700 80pt Oswald; letter-spacing: .1em;
  color: rgba(220, 38, 38, .13); transform: rotate(-24deg); z-index: 9; }

/* ---------- Cover: magazine, full-bleed photo with text on top ---------- */
.portada { page: completa; width: 215.9mm; height: 279.4mm; position: relative; overflow: hidden; break-after: page;
  background: #0F1E4A; color: #fff; display: flex; flex-direction: column; padding: 7mm 9mm 7mm; }
.p-fondo { position: absolute; inset: 0; z-index: 0; }
.p-fondo > img { width: 100%; height: 100%; object-fit: cover; display: block; }
.p-fondo::after { content: ""; position: absolute; inset: 0;
  background: linear-gradient(180deg, rgba(8,15,40,.9) 0%, rgba(8,15,40,.2) 32%, rgba(8,15,40,.2) 50%, rgba(8,15,40,.94) 100%),
    linear-gradient(90deg, rgba(8,15,40,.7) 0%, rgba(8,15,40,0) 62%); }
.portada > *:not(.p-fondo) { position: relative; z-index: 1; }
.p-cinta { background: #00A3C4; color: #fff; font: 600 9.6pt Oswald; letter-spacing: .06em; text-transform: uppercase;
  padding: 1.6mm 3mm; display: flex; gap: 2.5mm; align-items: center; white-space: nowrap; overflow: hidden; }
.p-cinta b { background: #8B1E3F; padding: .4mm 2mm; font-weight: 700; }
.p-cab { display: flex; justify-content: space-between; align-items: flex-start; margin-top: 3mm; }
.p-nombre { font: 900 54pt/0.9 Playfair; white-space: nowrap; letter-spacing: -.01em; }
.p-nombre em { font: italic 700 22pt Playfair; color: #F4BC3F; margin-left: 2mm; }
.p-lema { font: 500 8.4pt Oswald; letter-spacing: .3em; text-transform: uppercase; color: #BFDBFE; margin-top: 1.5mm; }
.p-numero { background: #fff; color: #0F1E4A; text-align: center; padding: 2mm 3mm; min-width: 21mm; }
.p-numero b { display: block; font: 700 24pt/1 Oswald; }
.p-numero i { display: block; font: 500 8pt Oswald; font-style: normal; letter-spacing: .1em; }
.p-numero span { display: block; font: 500 7pt Oswald; letter-spacing: .1em; text-transform: uppercase; margin-top: .8mm; }
.p-cuerpo { flex: 1; min-height: 0; display: grid; grid-template-columns: 1fr 52mm; gap: 7mm; margin-top: 8mm; }
.p-izq { display: flex; flex-direction: column; justify-content: space-between; min-height: 0; }
.p-tipo { font: italic 700 20pt Playfair; color: #fff; }
.p-h1 { font-family: Oswald; font-weight: 700; text-transform: uppercase; line-height: .98; color: #FFD54A; margin: 1mm 0 3mm;
  }
.p-deck { font: italic 400 11.5pt/1.4 SourceSerif; color: #F3F4F6; max-width: 120mm; margin: 0; }
.p-cifra { display: inline-block; background: #FFD54A; color: #111827; padding: 2.5mm 4mm; margin-top: 5mm; max-width: 95mm; }
.p-cifra .kicker { color: #8B1E3F; }
.p-cifra b { display: block; font: 700 26pt/1.05 Oswald; }
.p-cifra span { font-size: 8.8pt; line-height: 1.3; display: block; }
.p-mas div { font: 600 10.4pt/1.2 Oswald; text-transform: uppercase; margin-top: 2.6mm; display: flex; gap: 2.5mm; }
.p-mas div::before { content: "+"; color: #FFD54A; font-size: 17pt; line-height: .8; }
.p-mas small { display: block; color: #FFD54A; font-size: 7.6pt; letter-spacing: .1em; }
.p-der { display: flex; flex-direction: column; gap: 4mm; }
.p-tarj .mini { height: 30mm; border: 1.2mm solid #fff; overflow: hidden; position: relative; }
.p-tarj .mini > img, .p-tarj .mini .sinfoto { width: 100%; height: 100%; object-fit: cover; }
.p-tarj .eti { display: inline-block; font: 700 8pt Oswald; letter-spacing: .12em; text-transform: uppercase; color: #fff; padding: .6mm 2mm; margin-top: -1mm; position: relative; }
.p-tarj h3 { font: 600 11pt/1.15 Oswald; text-transform: uppercase; margin: 1.2mm 0 0; }
.p-tarj small { font: 500 7.4pt Oswald; letter-spacing: .1em; color: #FFD54A; }
.p-pie { display: flex; justify-content: space-between; margin-top: 4mm; padding-top: 2mm; border-top: 1px solid rgba(255,255,255,.35);
  font: 400 7.2pt Oswald; letter-spacing: .1em; text-transform: uppercase; color: #CBD5E1; }

.portada .sinfoto span { display: none; }

/* ---------- Photo fallback (brand block) ---------- */
.sinfoto { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; position: relative;
  background: radial-gradient(circle at 75% 20%, #00A3C4 0%, transparent 45%), linear-gradient(150deg, #0F1E4A 0%, #2A52C4 70%, #3B7AE0 100%); }
.sinfoto img { width: 34%; height: auto !important; opacity: .18; }
.sinfoto span { position: absolute; left: 6mm; top: 5mm; color: rgba(255,255,255,.75); }

/* ---------- Contents ---------- */
.sumario { break-after: page; display: grid; grid-template-columns: 1fr 58mm; gap: 8mm; }
.sumario h2 { font: 900 34pt/1 Playfair; color: #0F1E4A; margin: 0 0 1mm; }
.sumario .intro { font: italic 11pt SourceSerif; color: #4B5563; margin: 0 0 6mm; border-bottom: 1px solid #D1D5DB; padding-bottom: 4mm; }
.s-item { display: grid; grid-template-columns: 30mm 1fr; gap: 4mm; margin-bottom: 3.6mm; break-inside: avoid; }
.s-item .mini { height: 20mm; border-radius: 1mm; overflow: hidden; position: relative; }
.s-item .mini img { width: 100%; height: 100%; object-fit: cover; }
.s-item .n { position: absolute; left: 0; top: 0; background: #0F1E4A; color: #fff; font: 600 10pt Oswald; padding: .6mm 2mm; }
.s-item h3 { font: 700 11.6pt/1.16 Playfair; margin: .6mm 0 1mm; color: #111827; }
.s-item p { margin: 0; font-size: 8.6pt; line-height: 1.38; color: #4B5563; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.lado { background: #0F1E4A; color: #E5E7EB; padding: 6mm 5mm; border-radius: 1mm; align-self: start; }
.lado .kicker { color: #7DD3FC; }
.lado .cifra { border-top: 1px solid rgba(255,255,255,.18); padding: 3.5mm 0; }
.lado .cifra b { display: block; font: 800 20pt/1.05 Playfair; color: #fff; }
.lado .cifra span { display: block; font-size: 8.4pt; line-height: 1.35; margin-top: 1mm; }
.lado .origen { font-size: 8.4pt; margin-top: 3mm; border-top: 1px solid rgba(255,255,255,.18); padding-top: 3mm; }
.lado .origen a { color: #7DD3FC; }

/* ---------- Articles ---------- */
.nota { break-before: page; }
.n-foto { height: 64mm; margin: 0 0 4mm; position: relative; border-radius: 1mm; overflow: hidden; }
.n-foto > img { width: 100%; height: 100%; object-fit: cover; display: block; }
.n-foto .n-num { position: absolute; right: 0; bottom: 0; background: #FBF8F1; color: #0F1E4A; font: 700 26pt/1 Oswald; padding: 2mm 4mm 1mm; }
.nota h2 { font: 800 27pt/1.06 Playfair; color: #111827; margin: 1.5mm 0 3mm; }
.nota .deck { font: italic 400 11.6pt/1.4 SourceSerif; color: #374151; margin: 0 0 5mm; padding-bottom: 4mm; border-bottom: 1px solid #D1D5DB; }
.n-cuerpo { column-count: 2; column-gap: 8mm; column-rule: 1px solid #E5E7EB; text-align: justify; hyphens: auto; }
.n-cuerpo p { margin: 0 0 2.6mm; }
a.glos { color: inherit; text-decoration: underline dotted #2A52C4; text-decoration-thickness: 1.2px; text-underline-offset: 2px; }
.n-cuerpo p.capital::first-letter { float: left; font: 900 40pt/0.82 Playfair; color: #2A52C4; margin: 1.4mm 2mm 0 0; }
.cita { break-inside: avoid; margin: 3mm 0 4mm; padding: 3mm 0 3mm; border-top: 3px solid #111827; border-bottom: 1px solid #111827;
  font: italic 700 15pt/1.25 Playfair; color: #0F1E4A; text-align: left; column-span: none; }
.cita::before { content: "“"; display: block; font: 900 36pt/0.6 Playfair; color: #2A52C4; margin-top: 3mm; }
.n-pie { margin-top: 5mm; font-size: 8.2pt; color: #6B7280; border-top: 1px solid #E5E7EB; padding-top: 2mm; }
.n-pie b { font: 600 7.6pt Oswald; letter-spacing: .12em; text-transform: uppercase; color: #374151; }
.n-pie .mas { display: block; margin-top: 2mm; padding: 1.8mm 3.5mm; border-radius: 1.5mm;
  background: #EEF3FF; border-left: 1.2mm solid #2A52C4; text-decoration: none; break-inside: avoid; }
.n-pie .mas span { font: italic 8.8pt "Source Serif 4"; color: #374151; margin-right: 2mm; }
.n-pie .mas b { font: 600 9pt Oswald; letter-spacing: .04em; text-transform: none; color: #1E3A8A; }

/* ---------- Charts ---------- */
.graf { text-align: left; hyphens: manual; break-inside: avoid; margin: 3mm 0 3mm; background: #F3F6FC; border-top: 4px solid #2A52C4; padding: 4mm 5mm; }
.graf > .kicker { color: #2A52C4; display: block; margin-bottom: 2.5mm; }
.contra { display: grid; grid-template-columns: 1fr; gap: 3mm; }
.contra div { background: #fff; padding: 4mm; border-radius: 1mm; font-size: 9pt; color: #4B5563; }
.contra div:first-child b { color: #2A52C4; }
.contra div:nth-child(2) b { color: #DC2626; }
.contra b { display: block; font: 800 22pt/1.05 Playfair; margin-top: 1mm; }
.contra.una { grid-template-columns: 1fr; }
.contra.una b { color: #0F1E4A !important; font-size: 26pt; }
.graf .nota-g { font: italic 9.6pt SourceSerif; color: #374151; margin-top: 3mm; }
.barra { margin: 2.6mm 0; font-size: 9pt; }
.barra .lb { display: flex; justify-content: space-between; gap: 3mm; margin-bottom: 1mm; }
.barra .vl { font: 600 11pt Oswald; color: #0F1E4A; }
.barra .tr { background: #DCE3F2; height: 5mm; }
.barra .fl { display: block; height: 100%; background: linear-gradient(90deg, #2A52C4, #00A3C4); }
.linea { position: relative; padding-left: 7mm; }
.linea::before { content: ""; position: absolute; left: 2mm; top: 2mm; bottom: 2mm; width: 2px; background: #2A52C4; }
.linea div { position: relative; margin: 0 0 3mm; font-size: 9.4pt; }
.linea div::before { content: ""; position: absolute; left: -6.4mm; top: 1.4mm; width: 3mm; height: 3mm; border-radius: 50%; background: #fff; border: 2px solid #2A52C4; }
.linea b { display: block; font: 600 9pt Oswald; letter-spacing: .08em; text-transform: uppercase; color: #2A52C4; }

/* ---------- Charts page from the bulletin ---------- */
.graficas { break-before: page; }
.graficas h2, .sentencia h2 { font: 900 30pt/1.05 Playfair; color: #0F1E4A; margin: 0 0 2mm; }
.graficas .intro { font: italic 11pt SourceSerif; color: #4B5563; margin: 0 0 6mm; }
.g-rejilla { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm 6mm; }
.g-item { break-inside: avoid; }
/* the bulletin PNGs carry their own title and caption; the lower part is blank, so crop it */
.g-item img { width: 100%; aspect-ratio: 2000 / 1120; object-fit: cover; object-position: top; border: 1px solid #E5E7EB; display: block; }
.g-item h3 { font: 700 11.4pt/1.2 Playfair; margin: 2mm 0 1mm; }
.g-item p { margin: 0; font-size: 8.8pt; color: #4B5563; line-height: 1.4; }

/* ---------- Ruling ---------- */
.sentencia { break-before: page; }
.sentencia .banda { background: #8B1E3F; color: #fff; padding: 7mm 7mm 6mm; margin-bottom: 6mm; }
.sentencia .banda .kicker { color: #F4BC3F; }
.sentencia .banda h2 { color: #fff; margin-top: 2mm; }
.sentencia .banda p { margin: 0; font: italic 11pt SourceSerif; color: #FBE7EE; }
.s-act { border-left: 3px solid #8B1E3F; padding: 0 0 0 5mm; margin: 0 0 6mm; break-inside: avoid; }
.s-act .kicker { color: #8B1E3F; }
.s-act h3 { font: 700 15pt/1.2 Playfair; margin: 1mm 0 2mm; color: #4A0E22; }

/* ---------- Back cover ---------- */
.contraportada { page: completa; break-before: page; width: 215.9mm; height: 279.4mm; padding: 22mm 18mm 14mm; color: #E5E7EB;
  background: radial-gradient(circle at 85% 10%, rgba(0,163,196,.45) 0%, transparent 40%), linear-gradient(165deg, #0F1E4A 0%, #1E3A8A 60%, #2A52C4 100%);
  display: flex; flex-direction: column; }
.contraportada .marca { height: 18mm; align-self: flex-start; }
.contraportada h2 { font: 900 34pt/1.05 Playfair; color: #fff; margin: 14mm 0 5mm; }
.contraportada p { font-size: 11pt; line-height: 1.55; max-width: 150mm; margin: 0 0 4mm; }
.contraportada .logos { margin-top: auto; background: #fff; border-radius: 2mm; padding: 5mm 6mm; display: grid; grid-template-columns: repeat(6, 1fr); gap: 4mm; align-items: center; }
.contraportada .logos img { width: 100%; height: 14mm; object-fit: contain; }
.contraportada .contacto { display: flex; justify-content: space-between; margin-top: 5mm; font: 500 8.4pt Oswald; letter-spacing: .1em; text-transform: uppercase; color: #BFDBFE; }
.contraportada .legal { font-size: 7.6pt; color: #93A4C8; margin-top: 4mm; line-height: 1.45; }
"""


def fecha_larga(d):
    return "%d de %s de %d" % (d.day, MESES[d.month - 1], d.year)


def leer_notas(md):
    """Devuelve (título de la semana, notas). Cada nota: titulo, tipo, temas, texto, grafico, fuente."""
    texto = md.read_text(encoding="utf-8")
    titulo = re.search(r"^# (.+)$", texto, re.M).group(1).strip()
    notas = []
    for bloque in re.split(r"^## ", texto, flags=re.M)[1:]:
        lineas = bloque.strip().splitlines()
        nota = {"titulo": lineas[0].strip(), "tipo": "", "temas": "", "texto": [], "grafico": "", "fuente": ""}
        if nota["titulo"].lower().startswith("para vigilar"):
            continue
        for linea in lineas[1:]:
            for clave in ("Tipo", "Temas", "Grafico", "Fuente"):
                if linea.startswith(clave + ":"):
                    nota[clave.lower()] = linea.split(":", 1)[1].strip()
                    break
            else:
                if linea.strip():
                    nota["texto"].append(linea.strip())
        notas.append(nota)
    return titulo, notas


def leer_origen(md):
    """Edición del doctor de la que sale la semana: (nombre, url, slug de sus gráficas) o None."""
    m = re.search(r"Elaborado a partir de:\s*\[([^\]]+)\]\((https?://[^)]+)\)", md.read_text(encoding="utf-8"))
    if not m:
        return None
    edicion = re.sub(r"\.html?$", "", m.group(2).rsplit("/", 1)[-1])
    return m.group(1), m.group(2), edicion.lower().replace("_", "-")


MESES_CORTOS = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fuentes_origen(md):
    """Todas las fuentes de la línea "Elaborado a partir de:": lista de (nombre, url)."""
    m = re.search(r"^>?\s*Elaborado a partir de:(.*)$", md.read_text(encoding="utf-8"), re.M)
    if not m:
        return []
    linea, fuentes = m.group(1), []
    for n, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", linea):
        fuentes.append((n.strip(), u))
    for u in re.findall(r"(?<!\]\()(https?://[^)\s]+)", linea):
        if u not in [x[1] for x in fuentes]:
            fuentes.append(("", u))
    return fuentes


def fecha_de_url(url):
    """Fecha final del rango en el nombre de una edición del doctor: ..._30oct05nov23.htm → 2023-11-05."""
    nombre = re.sub(r"\.html?$", "", url.rsplit("/", 1)[-1]).lower()
    m = re.search(r"_\w*?(\d{1,2})(%s)(\d{2})$" % "|".join(MESES_CORTOS), nombre)
    if not m:
        return None
    try:
        return date(2000 + int(m.group(3)), MESES_CORTOS.index(m.group(2)) + 1, int(m.group(1))).isoformat()
    except ValueError:
        return None


def fecha_origen(md, respaldo):
    """Fecha del material del que sale la edición: "Fecha del material:" manda; si no, la edición del doctor
    más nueva de "Elaborado a partir de:"; si nada se puede leer, `respaldo` (la semana)."""
    m = re.search(r"Fecha del material:\s*(\d{4}-\d{2}-\d{2})", md.read_text(encoding="utf-8"))
    if m:
        return m.group(1)
    fechas = [f for f in (fecha_de_url(u) for _, u in fuentes_origen(md)) if f]
    return max(fechas) if fechas else respaldo


def md_de_semana(fecha):
    """Archivo de notas de una semana: el aprobado o, si no está, el borrador."""
    for carpeta in (APROBADOS, BORRADORES):
        ruta = carpeta / ("boletin-%s.md" % fecha)
        if ruta.exists():
            return ruta
    return None


def edicion_aviso(ediciones):
    """La que va en la ventana: la de material más reciente (empate: la semana más nueva). Nunca un borrador ni una oculta."""
    candidatas = [e for e in ediciones if not e.get("borrador") and not e.get("oculta")]
    if not candidatas:
        return None
    return max(candidatas, key=lambda e: (e.get("origen_fecha") or e["fecha"], e["fecha"]))


VACIAS = set("de la el los las del y en a por para con un una que se su sus al lo como más o es".split())


def palabras(texto):
    return {w for w in re.findall(r"[a-záéíóúñ0-9]{3,}", texto.lower()) if w not in VACIAS}


def boletin_de(nota, slug):
    """Página del boletín en el sitio de donde sale la nota: la tabla que mejor coincide con la nota
    (título y temas) o, si ninguna coincide, la página principal de la edición. None si no está en el sitio."""
    if not slug:
        return None
    principal = SITIO / "boletines" / (slug + ".html")
    clave = palabras(nota["titulo"] + " " + nota["temas"])
    mejor, puntos = None, 1
    for pagina in sorted((SITIO / "boletines").glob(slug + "-*.html")):
        m = re.search(r"<title>(.*?)</title>", pagina.read_text(encoding="utf-8"), re.S)
        coincide = len(clave & palabras(html.unescape(m.group(1)) if m else ""))
        if coincide > puntos:
            mejor, puntos = pagina, coincide
    pagina = mejor or (principal if principal.exists() else None)
    return "%s/boletines/%s" % (SITIO_URL, pagina.name) if pagina else None


def enlaces(texto, glosario=None):
    """[texto](url) → enlace HTML; el resto se escapa.

    glosario: set of terms already linked in this note; when given, the first appearance of each
    glossary term (siglas, marcas, palabras técnicas) links to its card in glosario.html."""
    libre = (lambda t: glosario_terminos.enlazar(html.escape(t), SITIO_URL + "/", glosario, PATRONES_GLOSARIO)) \
        if glosario is not None else html.escape
    partes, pos = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\((https?://[^)]+)\)", texto):
        partes.append(libre(texto[pos:m.start()]))
        partes.append('<a href="%s">%s</a>' % (html.escape(m.group(2), quote=True), html.escape(m.group(1))))
        pos = m.end()
    partes.append(libre(texto[pos:]))
    return "".join(partes)


def numero(valor):
    limpio = re.sub(r"[^\d,.-]", "", valor).replace(".", "").replace(",", ".")
    try:
        return float(limpio)
    except ValueError:
        return None


def partes_grafico(spec):
    if not spec or "|" not in spec:
        return None, []
    forma, resto = [p.strip() for p in spec.split("|", 1)]
    return forma, [[x.strip() for x in parte.split("::")] for parte in resto.split("||")]


def grafico_html(spec):
    """Gráficas del borrador: 'barras', 'contra', 'cifra' y 'linea'. Otros formatos se omiten."""
    forma, items = partes_grafico(spec)
    if forma == "barras":
        valores = [(i[0], numero(i[1])) for i in items if len(i) >= 2 and numero(i[1]) is not None]
        if not valores:
            return ""
        tope = max(v for _, v in valores) or 1
        filas = "".join('<div class="barra"><div class="lb"><span>%s</span><span class="vl">%s</span></div>'
                        '<div class="tr"><span class="fl" style="width:%d%%"></span></div></div>'
                        % (html.escape(n), format(int(v), ",").replace(",", "."), round(100 * v / tope)) for n, v in valores)
        return '<div class="graf"><span class="kicker">En cifras</span>%s</div>' % filas
    if forma == "contra" and len(items) >= 2:
        nota = items[1][2] if len(items[1]) > 2 else ""
        cajas = "".join("<div>%s<b>%s</b></div>" % (html.escape(i[0]), html.escape(i[1])) for i in items[:2] if len(i) >= 2)
        return '<div class="graf"><span class="kicker">Frente a frente</span><div class="contra">%s</div>%s</div>' % (
            cajas, '<div class="nota-g">%s</div>' % html.escape(nota) if nota else "")
    if forma == "cifra" and items and len(items[0]) >= 2:  # "cifra | valor :: qué es"
        return '<div class="graf"><span class="kicker">La cifra</span><div class="contra una"><div><b>%s</b>%s</div></div></div>' % (
            html.escape(items[0][0]), html.escape(items[0][1]))
    if forma == "linea":
        hitos = "".join("<div><b>%s</b>%s</div>" % (html.escape(i[0]), html.escape(i[1])) for i in items if len(i) >= 2)
        return '<div class="graf"><span class="kicker">Línea de tiempo</span><div class="linea">%s</div></div>' % hitos if hitos else ""
    return ""


def cifras_semana(notas):
    """Las cifras grandes de la semana, tomadas tal cual de las gráficas 'contra' y 'cifra' de las notas."""
    cifras = []
    for n in notas:
        forma, items = partes_grafico(n["grafico"])
        if forma == "cifra" and items and len(items[0]) >= 2:
            cifras.append((items[0][0], items[0][1]))
        elif forma == "contra" and len(items) >= 2 and len(items[1]) >= 2:
            cifras.append((items[1][1], items[1][0]))
    return cifras[:4]


def frases(parrafo):
    """Separa la primera oración (para el sumario) del resto."""
    partes = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿“\"])", parrafo, maxsplit=1)
    return partes[0], (partes[1] if len(partes) > 1 else "")


def cita(texto):
    """Una frase entre comillas del propio texto, para destacarla. Nunca se inventa."""
    candidatas = re.findall(r"[\"“]([^\"”]{18,170})[\"”]", " ".join(texto))
    return max(candidatas, key=len) if candidatas else ""


def archivo_foto(nombre):
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        ruta = FOTOS_DIR / (nombre + ext)
        if ruta.exists():
            return ruta
    return None


def foto_semana(fecha, i):
    """Foto generada para la nota i de esa semana (obs-fotos-revista → fotos/semana/<fecha>-<i>.jpg)."""
    for ext in (".jpg", ".png"):
        ruta = FOTOS_DIR / "semana" / ("%s-%d%s" % (fecha, i, ext))
        if fecha and ruta.exists():
            return ruta
    return None


def elegir_fotos(notas, fecha=None):
    """Foto propia de la semana si existe; si no, la del banco según título y temas, sin repetir mientras haya otra."""
    usadas, elegidas = set(), []
    for i, n in enumerate(notas, 1):
        propia = foto_semana(fecha, i)
        if propia:
            elegidas.append(propia)
            continue
        titulo, temas = n["titulo"].lower(), (n["temas"] + " " + " ".join(n["texto"])).lower()
        puntaje = {}
        for nombre, palabras in FOTOS.items():
            puntos = sum(3 * (p in titulo) + (p in temas) for p in palabras)
            if puntos and archivo_foto(nombre):
                puntaje[nombre] = puntos
        orden = sorted(puntaje, key=lambda k: -puntaje[k])
        libre = [k for k in orden if k not in usadas]
        nombre = (libre or orden or [None])[0]
        if nombre:
            usadas.add(nombre)
        elegidas.append(archivo_foto(nombre) if nombre else None)
    return elegidas


def foto_html(ruta, rotulo=""):
    if ruta:
        return '<img src="%s" alt="">' % ruta.as_uri()
    return '<div class="sinfoto"><img src="%s" alt=""><span class="kicker">%s</span></div>' % (
        (SITIO / "img" / "marca-blanco.svg").as_uri(), html.escape(rotulo))


def graficas_edicion(slug):
    """Gráficas verificadas de la edición del doctor (agentes/graficos/<slug>.json), si existen."""
    manifiesto = GRAFICOS / (slug + ".json")
    if not manifiesto.exists():
        return []
    datos = json.loads(manifiesto.read_text(encoding="utf-8"))
    return [g for g in datos.get("graficos", []) if (GRAF_DIR / g["archivo"]).exists()][:4]


def novedades_sentencia(desde, hasta):
    """Actualizaciones de la sentencia fechadas dentro de la semana (si el archivo de datos existe)."""
    if not SENTENCIA.exists():
        return []
    datos = json.loads(SENTENCIA.read_text(encoding="utf-8"))
    return [a for a in datos.get("actualizaciones", []) if desde <= a.get("fecha", "") <= hasta]


def mas_info(nota, origen):
    """Invitación al boletín de la nota, con enlace (pedido del usuario, 23 oct 2026)."""
    url = boletin_de(nota, origen[2] if origen else None)
    if not url:
        return ""
    return ('<a class="mas" href="%s"><span>¿Quiere el detalle?</span>'
            '<b>Lea el análisis completo en el Boletín BisCoM →</b></a>' % html.escape(url, quote=True))


def armar_html(titulo, notas, fecha, borrador, novedades, origen=None, especial=None, fuentes=None):
    """especial: título de una edición especial (cambia rótulos de semana por "Edición especial · …").
    La edición semanal (especial=None) sale exactamente igual que antes."""
    semana = "Semana del " + fecha_larga(fecha)
    fin = date.fromordinal(fecha.toordinal() + 6)
    rango = "Semana del %d de %s al %s" % (fecha.day, MESES[fecha.month - 1], fecha_larga(fin)) if fin.month != fecha.month \
        else "Semana del %d al %s" % (fecha.day, fecha_larga(fin))
    if especial:
        semana = rango = "Edición especial · " + especial
    fotos = elegir_fotos(notas, "especial-" + fecha.isoformat() if especial else fecha.isoformat())
    img = lambda nombre: (SITIO / "img" / nombre).as_uri()
    tipo = lambda n, extra="": '<span class="kicker" style="color:%s%s">%s</span>' % (
        COLOR_TIPO.get(n["tipo"], "#374151"), extra, html.escape(n["tipo"] or "Nota"))

    # Cover: full-bleed photo of note 1, notes 2-4 as side cards, 5-7 as "+" lines (like a news magazine)
    principal = notas[0]
    deck_p, _ = frases(principal["texto"][0]) if principal["texto"] else ("", "")
    largo = len(principal["titulo"])
    tam_h1 = 50 if largo <= 45 else 42 if largo <= 65 else 35
    tarjetas = "".join(
        '<div class="p-tarj"><div class="mini">%s</div><span class="eti" style="background:%s">%s</span><h3>%s</h3><small>NOTA %02d</small></div>'
        % (foto_html(f), COLOR_TIPO.get(n["tipo"], "#374151"), html.escape(n["tipo"] or "Nota"), html.escape(n["titulo"]), i)
        for i, (n, f) in enumerate(zip(notas, fotos), 1) if 2 <= i <= 4)
    mas = "".join('<div><span><small>NOTA %02d</small>%s</span></div>' % (i, html.escape(n["titulo"]))
                  for i, n in enumerate(notas, 1) if 5 <= i <= 7)
    cifras = cifras_semana(notas)
    cifra = ('<div class="p-cifra"><span class="kicker">La cifra</span><b>%s</b><span>%s</span></div>'
             % (html.escape(cifras[0][0]), html.escape(cifras[0][1]))) if cifras else ""
    if especial:
        cinta = "<b>Edición especial</b>%s" % html.escape(especial)
    elif novedades:
        cinta = "<b>La sentencia</b>%s" % html.escape(novedades[-1]["titulo"])
    else:
        cinta = "<b>Datos verificados</b>Tablas del boletín transcritas y verificadas fila por fila"
    portada = """<section class="portada">
  <div class="p-fondo">%(foto)s</div>
  <div class="p-cinta">%(cinta)s</div>
  <div class="p-cab"><div><div class="p-nombre">OBSERVAMED<em>STAR</em></div>
    <div class="p-lema">%(lema)s</div></div>
    <div class="p-numero"><i>%(edi)s</i><b>%(ed)s</b><span>%(mes)s %(anio)d</span><span>Gratuita</span></div></div>
  <div class="p-cuerpo">
    <div class="p-izq"><div><div class="p-tipo">%(tipo)s</div><h1 class="p-h1" style="font-size:%(tam)dpt">%(h1)s</h1>
      <p class="p-deck">%(deck)s</p>%(cifra)s</div><div class="p-mas">%(mas)s</div></div>
    <div class="p-der">%(tarjetas)s</div>
  </div>
  <div class="p-pie"><span>%(rango)s</span><span>ISSN 0121-4675 · Res. Min. 0036/91</span><span>observamed.org</span></div>
</section>""" % {"foto": foto_html(fotos[0], principal["tipo"]), "cinta": cinta, "ed": "ESP." if especial else "%d" % fecha.isocalendar()[1],
                 "edi": "EDICIÓN" if especial else "EDICIÓN N.º",
                 "lema": "Edición especial del Observatorio del Medicamento" if especial
                 else "Revista semanal del Observatorio del Medicamento",
                 "mes": MESES[fecha.month - 1][:3], "anio": fecha.year, "tipo": html.escape(principal["tipo"] or "Tema central"),
                 "tam": tam_h1, "h1": html.escape(principal["titulo"]), "deck": html.escape(deck_p), "cifra": cifra,
                 "mas": mas, "tarjetas": tarjetas, "rango": html.escape(rango)}

    # Contents
    items = []
    for i, (n, f) in enumerate(zip(notas, fotos), 1):
        primera, _ = frases(n["texto"][0]) if n["texto"] else ("", "")
        items.append('<div class="s-item"><div class="mini">%s<span class="n">%02d</span></div><div>%s<h3>%s</h3><p>%s</p></div></div>'
                     % (foto_html(f), i, tipo(n), html.escape(n["titulo"]), html.escape(primera)))
    cifras = "".join('<div class="cifra"><b>%s</b><span>%s</span></div>' % (html.escape(v), html.escape(t)) for v, t in cifras_semana(notas))
    origen_html = ('<div class="origen">Esta edición se elaboró a partir de <a href="%s">%s</a>, del Observatorio del Medicamento.</div>'
                   % (html.escape(origen[1], quote=True), html.escape(origen[0]))) if origen else ""
    if especial and fuentes:   # edición especial: todas las fuentes de "Elaborado a partir de:"
        origen_html = '<div class="origen">Esta edición especial se elaboró a partir de: %s.</div>' % "; ".join(
            '<a href="%s">%s</a>' % (html.escape(u, quote=True), html.escape(n or u)) for n, u in fuentes)
    sumario = """<section class="sumario"><div><h2>En esta edición</h2><p class="intro">%s · %d notas. Las palabras con subrayado punteado llevan a su explicación en el <a class="glos" href="%s/glosario.html">Glosario</a>.</p>%s</div>
<aside class="lado"><span class="kicker">%s</span>%s%s</aside></section>""" % (
        html.escape(rango), len(notas), SITIO_URL, "".join(items), "En cifras" if especial else "La semana en cifras",
        cifras, origen_html)

    # Articles
    cuerpo = []
    for i, (n, f) in enumerate(zip(notas, fotos), 1):
        parrafos = n["texto"] or [""]
        deck, resto = frases(parrafos[0])
        texto = ([resto] if resto else []) + parrafos[1:]
        destacada = cita(n["texto"])
        glosados = set()   # each glossary term is linked once per note: in the deck or else in the body
        html_deck = enlaces(deck, glosados)
        html_texto = "".join('<p%s>%s</p>' % (' class="capital"' if k == 0 else "", enlaces(p, glosados)) for k, p in enumerate(texto))
        if destacada:
            html_texto += '<div class="cita">%s</div>' % html.escape(destacada)
        cuerpo.append("""<article class="nota"><figure class="n-foto">%s<span class="n-num">%02d</span></figure>
%s<h2>%s</h2><p class="deck">%s</p><div class="n-cuerpo">%s%s</div><div class="n-pie">%s%s</div></article>""" % (
            foto_html(f, n["tipo"]), i, tipo(n), html.escape(n["titulo"]),
            html_deck, html_texto, grafico_html(n["grafico"]),
            "<b>Fuente</b> · %s" % enlaces(n["fuente"]) if n["fuente"] else "",
            mas_info(n, origen)))

    # Charts from the doctor's bulletin
    graficas = ""
    lista = graficas_edicion(origen[2]) if origen else []
    if lista:
        graficas = """<section class="graficas"><span class="kicker" style="color:#2A52C4">Datos verificados</span><h2>La semana en gráficas</h2>
<p class="intro">Tomadas de las tablas de %s, transcritas y verificadas fila por fila.</p><div class="g-rejilla">%s</div></section>""" % (
            html.escape(origen[0]), "".join('<div class="g-item"><img src="%s" alt="%s"></div>' % (
                (GRAF_DIR / g["archivo"]).as_uri(), html.escape(g.get("titular", ""), quote=True)) for g in lista))

    # Ruling
    sentencia = ""
    if novedades:
        sentencia = """<section class="sentencia"><div class="banda"><span class="kicker">Seguimiento especial</span><h2>La sentencia</h2>
<p>Consejo de Estado · Lo nuevo de esta semana sobre el fallo de precios de medicamentos.</p></div>%s</section>""" % "".join(
            '<div class="s-act"><span class="kicker">%s</span><h3>%s</h3><p>%s</p></div>' % (
                html.escape(a.get("fecha", "")), html.escape(a["titulo"]), enlaces(a["texto"])) for a in novedades)

    contraportada = """<section class="contraportada"><img class="marca" src="%(marca)s" alt="Observamed STAR">
<h2>Información independiente sobre medicamentos, precios y política de salud.</h2>
<p>La Fundación Observamed STAR y el Observatorio del Medicamento publican el Boletín BisCoM desde hace 36 años. Esta revista reúne, cada semana, lo esencial en un formato para leer y compartir.</p>
<p>Las tablas del boletín se transcriben y verifican fila por fila; todo el contenido sale de los boletines del Dr. Óscar Andía y cada nota enlaza a su fuente original.</p>
<div class="logos">%(logos)s</div>
<div class="contacto"><span>observamed.org</span><span>WhatsApp +57 304 403 8009</span><span>ISSN 0121-4675</span></div>
<p class="legal">Resúmenes propios elaborados a partir de las publicaciones del Observatorio del Medicamento y de las fuentes citadas;
los derechos de cada documento pertenecen a sus autores. Este material es informativo y no sustituye la relación médico-paciente.</p>
</section>""" % {"marca": img("marca-blanco.svg"), "logos": "".join('<img src="%s" alt="">' % img(l) for l in LOGOS if (SITIO / "img" / l).exists())}

    return """<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Revista Observamed STAR · %(semana)s</title>
<style>%(css)s</style></head><body>%(borrador)s
%(portada)s
%(sumario)s
%(cuerpo)s
%(graficas)s
%(sentencia)s
%(contraportada)s
</body></html>""" % {"semana": html.escape(semana), "css": CSS.replace("__SEMANA__", semana).replace("__F__", FUENTES.as_uri())
                     .replace("OBSERVAMED STAR · REVISTA SEMANAL", "OBSERVAMED STAR · EDICIÓN ESPECIAL" if especial
                              else "OBSERVAMED STAR · REVISTA SEMANAL"),
                     "borrador": '<div class="borrador">BORRADOR</div>' if borrador else "", "portada": portada,
                     "sumario": sumario, "cuerpo": "".join(cuerpo), "graficas": graficas, "sentencia": sentencia,
                     "contraportada": contraportada}


def imprimir(html_path, pdf_path):
    # Own profile: sharing the user's open Chrome profile makes headless printing hang.
    with tempfile.TemporaryDirectory() as perfil:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                        "--user-data-dir=%s" % perfil, "--print-to-pdf=%s" % pdf_path, html_path.as_uri()],
                       check=True, capture_output=True, timeout=180)
    paginas = len(re.findall(rb"/Type\s*/Page[^s]", pdf_path.read_bytes()))
    if paginas == 0:
        raise RuntimeError("Chrome no generó el PDF")
    return paginas


AVISO = """<!--REVISTA-->
<style>
.rev-velo{position:fixed;inset:0;background:rgba(17,24,39,.55);display:none;align-items:center;justify-content:center;z-index:9999;padding:16px}
.rev-velo.abierta{display:flex}
.rev-caja{background:#fff;border-radius:14px;max-width:420px;width:100%%;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.3);font-family:inherit}
.rev-cab{background:linear-gradient(160deg,#1E3A8A,#2A52C4 60%%,#00A3C4);color:#fff;padding:18px 20px}
.rev-cab small{display:block;letter-spacing:.08em;text-transform:uppercase;font-size:11px;opacity:.85}
.rev-cab b{display:block;font-size:22px;line-height:1.15;margin-top:4px}
.rev-cuerpo{padding:16px 20px 20px;color:#374151;font-size:14px;line-height:1.5}
.rev-cuerpo ul{margin:8px 0 14px 18px;padding:0}
.rev-btns{display:flex;gap:8px;flex-wrap:wrap}
.rev-btns a,.rev-btns button{flex:1;min-width:130px;text-align:center;border-radius:8px;padding:10px 12px;font-weight:700;font-size:14px;cursor:pointer;text-decoration:none;border:0}
.rev-btns a{background:#2A52C4;color:#fff}
.rev-btns button{background:#F3F4F6;color:#374151}
.rev-abrir{position:fixed;left:14px;bottom:14px;z-index:9998;background:#1E3A8A;color:#fff;border:0;border-radius:999px;padding:10px 14px;font-weight:700;font-size:13px;box-shadow:0 6px 18px rgba(0,0,0,.2);cursor:pointer}
</style>
<button class="rev-abrir" type="button" onclick="document.getElementById('rev-velo').classList.add('abierta')">%(boton)s</button>
<div class="rev-velo" id="rev-velo" role="dialog" aria-modal="true" aria-labelledby="rev-titulo">
  <div class="rev-caja">
    <div class="rev-cab"><small>%(etiqueta)s</small><b id="rev-titulo">%(titulo)s</b></div>
    <div class="rev-cuerpo">%(intro)s<ul>%(items)s</ul>
      <div class="rev-btns"><a href="%(pdf)s" download>Descargar PDF</a><button type="button" id="rev-cerrar">Ahora no</button></div>
      <p style="margin:12px 0 0;font-size:12px"><a href="%(archivo)s" style="color:#2A52C4">Ver todas las ediciones</a></p>
    </div>
  </div>
</div>
<script>
(function(){var k="revista-vista-%(clave)s",v=document.getElementById("rev-velo");
function cerrar(){v.classList.remove("abierta");try{localStorage.setItem(k,"1")}catch(e){}}
document.getElementById("rev-cerrar").onclick=cerrar;v.onclick=function(e){if(e.target===v)cerrar()};
document.addEventListener("keydown",function(e){if(e.key==="Escape")cerrar()});
var visto=false;try{visto=localStorage.getItem(k)==="1"}catch(e){}
if(!visto)setTimeout(function(){v.classList.add("abierta")},1500);})();
</script>
<!--/REVISTA-->"""


def insertar_aviso(edicion, base=""):
    if REVISTA_APAGADA.exists():
        # revista apagada (pedido del doctor 20 nov 2026: va para después): solo se quita la ventana
        for nombre in PAGINAS_CON_AVISO:
            pagina = SITIO / nombre
            if pagina.exists():
                texto = pagina.read_text(encoding="utf-8")
                pagina.write_text(re.sub(r"<!--REVISTA-->.*?<!--/REVISTA-->\n?", "", texto, flags=re.S), encoding="utf-8")
        return []
    items = "".join("<li>%s</li>" % html.escape(t) for t in edicion["temario"][:4])
    if len(edicion["temario"]) > 4:
        items += "<li>y %d notas más</li>" % (len(edicion["temario"]) - 4)
    especial = edicion.get("especial")
    bloque = AVISO % {"titulo": html.escape(edicion["titulo"]), "items": items, "pdf": base + "revista/" + edicion["archivo"],
                      "archivo": base + "revista/index.html", "clave": edicion["clave"],
                      "boton": "Revista: edición especial" if especial else "Revista de la semana",
                      "etiqueta": "Edición especial · revista" if especial else "Nueva edición · revista semanal",
                      "intro": "Descargue en PDF esta edición especial:" if especial
                      else "Descargue en PDF todo lo nuevo de esta semana:"}
    cambiadas = []
    for nombre in PAGINAS_CON_AVISO:
        pagina = SITIO / nombre
        if not pagina.exists():
            continue
        texto = pagina.read_text(encoding="utf-8")
        texto = re.sub(r"<!--REVISTA-->.*?<!--/REVISTA-->\n?", "", texto, flags=re.S)
        texto = texto.replace("</body>", bloque + "\n</body>", 1)
        pagina.write_text(texto, encoding="utf-8")
        cambiadas.append(nombre)
    return cambiadas


def archivo_html(ediciones):
    filas = "".join('<li><a href="%s" download>%s</a> <span>· %d notas%s</span></li>' % (
        html.escape(e["archivo"]), html.escape(e["titulo"]), len(e["temario"]), " · BORRADOR" if e.get("borrador") else "")
        for e in ediciones if not e.get("oculta"))
    return """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Revista semanal · Observamed STAR</title>
<style>body{font-family:-apple-system,Arial,sans-serif;max-width:760px;margin:0 auto;padding:24px 16px;color:#1F2937;background:#F5F7FA}
h1{color:#1E3A8A}li{background:#fff;border:1px solid #E4E7EC;border-radius:8px;padding:12px 14px;margin:8px 0;list-style:none}
ul{padding:0}a{color:#2A52C4;font-weight:700}span{color:#6B7280;font-size:14px}</style></head><body>
<p><a href="../index.html">← Volver al inicio</a></p><h1>Revista semanal</h1>
<p>Cada semana, todo lo nuevo del Observatorio del Medicamento en un PDF para descargar y compartir.</p>
<ul>%s</ul></body></html>""" % filas


def completar_origen(ediciones):
    """Pone "origen_fecha" a las ediciones que no la tienen (desde su archivo de notas; si no hay, la semana).
    Devuelve las que completó."""
    completadas = []
    for e in ediciones:
        if not e.get("origen_fecha"):
            md = md_de_semana(e["fecha"])
            e["origen_fecha"] = fecha_origen(md, e["fecha"]) if md else e["fecha"]
            completadas.append(e)
    return completadas


def solo_aviso():
    """Sin imprimir PDFs: completa "origen_fecha" de cada edición desde su archivo de notas, rehace el archivo
    revista/index.html (mismo orden por semana) y pone en la ventana la edición de material más reciente."""
    registro = SALIDA / "revistas.json"
    ediciones = json.loads(registro.read_text(encoding="utf-8")) if registro.exists() else []
    for e in completar_origen(ediciones):
        print("  %s ← material del %s" % (e["clave"], e["origen_fecha"]))
    registro.write_text(json.dumps(ediciones, ensure_ascii=False, indent=1), encoding="utf-8")
    (SALIDA / "index.html").write_text(archivo_html(ediciones), encoding="utf-8")
    aviso = edicion_aviso(ediciones)
    paginas_aviso = insertar_aviso(aviso) if aviso else []
    print("Ventana emergente: %s, en: %s" % (aviso["titulo"] if aviso else "ninguna", ", ".join(paginas_aviso)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--borrador", help="usar este borrador (vista previa, sale marcado BORRADOR)")
    parser.add_argument("--sin-marca", action="store_true", help="con --borrador: edición aprobada, sin la marca BORRADOR")
    parser.add_argument("--especial", metavar="TITULO",
                        help="con --borrador: edición especial (clave especial-<fecha del material>); no reemplaza semanas")
    parser.add_argument("--solo-aviso", action="store_true",
                        help="no imprime nada: completa la fecha del material, rehace el archivo y la ventana emergente")
    args = parser.parse_args(argv)
    if args.solo_aviso:
        return solo_aviso()
    if args.especial and not args.borrador:
        sys.exit("--especial necesita --borrador ARCHIVO.")
    if args.borrador:
        md, borrador = Path(args.borrador), not args.sin_marca
    else:
        aprobados = sorted(APROBADOS.glob("boletin-*.md"))
        if not aprobados:
            sys.exit("No hay notas aprobadas en agentes/aprobados/.")
        md, borrador = aprobados[-1], False
    if args.especial:
        origen_fecha = fecha_origen(md, None)
        if not origen_fecha:
            sys.exit('La edición especial necesita "Fecha del material: AAAA-MM-DD" en el archivo de notas.')
        fecha = date.fromisoformat(origen_fecha)
    else:
        fecha = date.fromisoformat(re.search(r"(\d{4}-\d{2}-\d{2})", md.name).group(1))
        origen_fecha = fecha_origen(md, fecha.isoformat())
    titulo, notas = leer_notas(md)
    if not notas:
        sys.exit("El archivo no tiene notas (## ...).")
    semana = "Edición especial · " + args.especial if args.especial else "Semana del " + fecha_larga(fecha)
    fin = date.fromordinal(fecha.toordinal() + 6).isoformat()
    novedades = [] if args.especial else novedades_sentencia(fecha.isoformat(), fin)
    SALIDA.mkdir(parents=True, exist_ok=True)
    clave = ("especial-" if args.especial else "") + fecha.isoformat() + ("-borrador" if borrador else "")
    html_path = SALIDA / ("revista-%s.html" % clave)
    pdf_path = SALIDA / ("revista-%s.pdf" % clave)
    if args.especial:
        html_path.write_text(armar_html(titulo, notas, fecha, borrador, novedades, None, args.especial, fuentes_origen(md)),
                             encoding="utf-8")
    else:
        html_path.write_text(armar_html(titulo, notas, fecha, borrador, novedades, leer_origen(md)), encoding="utf-8")
    paginas = imprimir(html_path, pdf_path)
    html_path.unlink()
    registro = SALIDA / "revistas.json"
    ediciones = json.loads(registro.read_text(encoding="utf-8")) if registro.exists() else []
    completar_origen(ediciones)
    if args.especial:
        # la especial aprobada reemplaza a su borrador; nunca toca una semana
        ediciones = [e for e in ediciones if e["clave"] != clave and not (not borrador and e["clave"] == clave + "-borrador")]
    else:
        # la edición aprobada reemplaza a su borrador
        ediciones = [e for e in ediciones if e["clave"] != clave
                     and not (not borrador and not e.get("especial") and e["fecha"] == fecha.isoformat())]
    edicion = {"clave": clave, "fecha": fecha.isoformat(), "titulo": semana, "archivo": pdf_path.name,
               "temario": [n["titulo"] for n in notas], "paginas": paginas, "borrador": borrador,
               "origen_fecha": origen_fecha}
    if args.especial:
        edicion["especial"] = True
    ediciones.insert(0, edicion)
    ediciones.sort(key=lambda e: e["fecha"], reverse=True)
    registro.write_text(json.dumps(ediciones, ensure_ascii=False, indent=1), encoding="utf-8")
    (SALIDA / "index.html").write_text(archivo_html(ediciones), encoding="utf-8")
    aviso = edicion_aviso(ediciones)
    paginas_aviso = insertar_aviso(aviso) if aviso else []
    print("Revista: %s (%d páginas, %d notas%s)" % (pdf_path, paginas, len(notas), ", BORRADOR" if borrador else ""))
    print("Novedades de la sentencia incluidas: %d" % len(novedades))
    print("Ventana emergente en: %s" % ", ".join(paginas_aviso))


if __name__ == "__main__":
    main()
