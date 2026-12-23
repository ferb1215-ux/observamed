#!/usr/bin/env python3
"""Build the specific-topic page (boletines/tema-<id>.html) for each visible entry in agentes/temas.json.

The portada shows the general summary ("Tema de la semana"); this page is the specific treatment of the
topic inside our own site, with the same header (logo strip, judicial ribbon) as the other bulletin pages.

Every text block is copied verbatim from the team's source report (agentes/temas-fuente-<id>.html):
`verificar()` aborts if any string is not literally present in the source (whitespace-normalised).
Tables are extracted directly from the source HTML, so their cells are verbatim by construction.

Usage: python3 portada/hacer-tema.py
"""
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITIO = RAIZ / "prototipo"
TEMAS = RAIZ / "agentes" / "temas.json"
PLANTILLA = SITIO / "boletines" / "analisis-res2445de2026.html"  # header/strip/footer donor page


def e(s):
    return html.escape(str(s), quote=True)


def norm(s):
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s)
    return re.sub(r"\s+([.,;:)])", r"\1", s).strip()


def texto_fuente(src):
    t = re.sub(r"<(script|style|svg|canvas).*?</\1>", " ", src, flags=re.S)
    return norm(re.sub(r"<[^>]+>", " ", t))


def tablas(src):
    """Each <table> as rows of cells; each cell as a list of its text chunks (verbatim)."""
    out = []
    for t in re.findall(r"<table.*?</table>", src, re.S):
        filas = []
        for tr in re.findall(r"<tr.*?</tr>", t, re.S):
            celdas = []
            for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S):
                trozos = [norm(x) for x in re.split(r"<(?:div|p|span class=\"block|br)[^>]*>", c)]
                trozos = [norm(re.sub(r"<[^>]+>", " ", x)) for x in trozos]
                celdas.append([x for x in trozos if x])
            filas.append(celdas)
        out.append(filas)
    return out


def tabla_html(filas, primera_titulo=True):
    cab = "".join(f"<th>{e(' '.join(c))}</th>" for c in filas[0])
    cuerpo = ""
    for f in filas[1:]:
        tds = []
        for i, c in enumerate(f):
            if i == 0 and primera_titulo and len(c) > 1:
                tds.append(f'<td><b>{e(c[0])}</b><small>{e(" ".join(c[1:]))}</small></td>')
            elif i == 0:
                tds.append(f"<td><b>{e(' '.join(c))}</b></td>")
            else:
                tds.append(f"<td>{e(' '.join(c))}</td>")
        cuerpo += "<tr>" + "".join(tds) + "</tr>"
    return f'<div class="tabla"><table><thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table></div>'


# Verbatim content of the 100-day report, grouped like its four tabs. Order: (heading, [blocks]).
# Block kinds: ("p", text) · ("dato", value, text) · ("items", [(title, text)]) · ("tabla", n) · ("lista", [text])
CONTENIDO = {
    "plan-de-choque-100-dias": [
        ("1. Plan de Choque (100 Días)", [
            ("h3", "Diagnóstico de los Primeros 100 Días: Contención Logística vs. Parálisis Financiera"),
            ("p", 'El denominado "Plan de Choque" logró destrabar entregas puntuales mediante compras centralizadas '
                  "(ej. antirretrovirales bajo Circular 033 de 2026) y mesas de seguimiento a 1,6 millones de usuarios; "
                  "sin embargo, no resolvió las causas estructurales del desabastecimiento: la iliquidez de los gestores "
                  "farmacéuticos por mora de las EPS y la ausencia de desembolsos en las líneas extraordinarias de crédito "
                  "durante los primeros 90 días."),
            ("dato", "42%", "Índice de Cumplimiento Estructural"),
            ("p", "Obsérvese la brecha crítica entre los días 1 y 90: mientras la dispensación administrativa alcanzó el 78% "
                  "de la meta de contingencia, la inyección real de liquidez permaneció en 0% hasta la reglamentación "
                  "tardía del día 92."),
            ("versus", "Avances Operativos Verificados", [
                ("16,1 millones de unidades dispensadas:", "Priorización en moléculas de mantenimiento cardiovascular, "
                 "diabetes y salud mental mediante acuerdos directos con operadores logísticos."),
                ("Compra centralizada en VIH (Circular 033 de 2026):", "Reducción del 41% en el costo unitario de esquemas "
                 "basados en Dolutegravir mediante negociación conjunta OPS/MinSalud."),
                ("Trazabilidad a 1,6 millones de pacientes:", "Tablero de alertas tempranas por pendientes > 48 horas en "
                 "EPS intervenidas por la Supersalud."),
            ], "Incumplimientos y Vacíos Estructurales", [
                ("Parálisis de líneas de liquidez (Días 1-90):", "Cero desembolsos efectivos de créditos blandos "
                 "Findeter/Bancóldex para sanear cartera vencida con gestores farmacéuticos."),
                ("Persistencia de desabastecimiento crítico:", "48 principios activos en estado de desabastecimiento "
                 "declarado (inmunoglobulinas, insulinas análogas, oncológicos pediátricos)."),
                ("Gobernanza jurídica reactiva:", "Incumplimiento de órdenes de la Corte Constitucional (Auto 007 / "
                 "seguimiento Sentencia T-760) sobre suficiencia de Presupuestos Máximos."),
            ]),
            ("h3", "Matriz Técnica de Puntos Fuertes y Débiles (Evaluación Observamed STAR)"),
            ("tabla", 0),
        ]),
        ("2. Precios, VMR y Mi-Pres", [
            ("h3", "Fallo del Consejo de Estado sobre Control Directo"),
            ("p", "En octubre de 2026 quedó en firme la providencia que advierte deficiencias estructurales de cobertura y "
                  "oportunidad en la Comisión Nacional de Precios de Medicamentos y Dispositivos Médicos (CNPMDM). El fallo "
                  "ordena corregir la exclusión injustificada de mercados relevantes monopólicos y subsanar las asimetrías "
                  "de información en el reporte trimestral del SISMED."),
            ("h3", "Alcance de la Circular 022 de 2026 (Alto Costo)"),
            ("p", "Fija precios máximos de venta para moléculas oncológicas de última generación y terapias huérfanas. "
                  "Aunque reduce el precio techo teórico en un 18% promedio, la falta de liquidez de las EPS y la ausencia "
                  "de acuerdos de riesgo compartido (Managed Entry Agreements) han impedido que el ahorro fiscal se traduzca "
                  "en entrega oportuna al paciente."),
            ("h3", "Modelo Centralizado (Circular 033 de 2026)"),
            ("p", "Establece el mecanismo de adquisición centralizada y distribución directa para esquemas prioritarios en "
                  "VIH/SIDA. Demuestra que la agregación de demanda nacional elimina la intermediación financiera y "
                  "neutraliza la distorsión del VMR, siendo el principal acierto técnico de los primeros 100 días."),
            ("h3", "Hallazgos Críticos en Presupuestos Máximos y Mi-Pres"),
            ("hallazgos", [
                ("-22,4% subfinanciación", "1. Desfase en Reconocimiento de Presupuestos Máximos",
                 "El techo asignado ex-ante por el Ministerio no incorpora la tasa real de ingreso de nuevas tecnologías "
                 "aprobadas por INVIMA ni la inflación cambiaria (TRM) de insumos importados, generando glosas automáticas "
                 "en el cierre de cuentas ADRES."),
                ("19,3% inconsistencia", "2. Silos de Información (SISMED vs. Mi-Pres vs. RIPS)",
                 "La falta de interoperabilidad en tiempo real entre el reporte de suministro de Mi-Pres y las transacciones "
                 "reportadas al SISMED permite que persistan recobros con precios por encima del VMR cuando se fraccionan "
                 "dosis hospitalarias."),
                ("18,4 días promedio", "3. Barreras Administrativas en Direccionamiento",
                 "Aunque el médico prescribe en línea en Mi-Pres, el direccionamiento por parte de la EPS hacia el gestor "
                 "farmacéutico tarda en promedio 6,2 días, y la dispensación efectiva otros 12,2 días por suspensión de "
                 "crédito comercial."),
            ]),
        ]),
        ("3. Deudas EPS y Ajuste UPC", [
            ("h3", "Evolución de la Cartera de EPS con IPS y Gestores (Billones COP)"),
            ("dato", "+31,5%", "mora desde 2024"),
            ("p", "Impacto en cadena de suministro: De los $28,4 billones adeudados al corte de noviembre de 2026, $7,9 "
                  "billones corresponden directamente a gestores farmacéuticos y operadores logísticos, forzando el cierre "
                  "de puntos de dispensación y la exigencia de pago anticipado por parte de laboratorios multinacionales."),
            ("h3", "Anatomía de la Brecha Estructural UPC ($14,0 Billones COP)"),
            ("bajada", "Factores actuariales no reconocidos en el cálculo oficial de la prima pura"),
            ("barras", [
                "Subestimación frecuencias de uso post-pandemia: $4,8 Bill. (34,3%)",
                "Inclusiones PBS sin fondeo actuarial suficiente: $4,1 Bill. (29,3%)",
                "Inflación médica/farmacéutica vs. IPC general: $3,2 Bill. (22,8%)",
                "Transición demográfica y carga crónica/oncológica: $1,9 Bill. (13,6%)",
            ]),
        ]),
        ("4. Regímenes", [
            ("h3", "Comparativa Técnica por Regímenes del SGSSS (Corte Noviembre 2026)"),
            ("bajada", "Asimetrías en prima UPC, acceso a medicamentos de Alto Costo, operación Mi-Pres y cartera vencida"),
            ("tabla", 1),
        ]),
    ]
}

CSS = """
:root{--papel:#FBFAF7;--tinta:#16181D;--gris:#5B6170;--claro:#8A909C;--regla:#D9D6CE;--azul:#1E3A8A;--azul2:#2A52C4;
 --verde:#0F7B5F;--rojo:#B42318;--ambar:#B45309;--serif:"Source Serif 4",Georgia,"Times New Roman",serif;
 --sans:-apple-system,BlinkMacSystemFont,"Segoe UI","Helvetica Neue",Arial,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--papel);color:var(--tinta);font-family:var(--serif);-webkit-font-smoothing:antialiased}
body>nav{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 24px;background:#fff;border-bottom:1px solid var(--regla);font-family:var(--sans)}
body>nav img{height:40px;display:block}body>nav a{color:var(--gris);text-decoration:none;font-weight:700;font-size:.88rem}
.cinta-w{max-width:1040px;margin:18px auto 0;padding:0 20px}
.art{max-width:700px;margin:0 auto;padding:0 20px}
.ancho{max-width:1040px;margin-left:auto;margin-right:auto;padding:0 20px}
.cab{padding-top:46px;padding-bottom:8px}
.kicker{font-family:var(--sans);font-size:.74rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--azul2)}
.kicker a{color:inherit;text-decoration:none}
h1{font-size:clamp(2rem,4.6vw,3.15rem);line-height:1.08;font-weight:700;letter-spacing:-.015em;margin:14px 0 18px}
.dek{font-size:clamp(1.15rem,2vw,1.35rem);line-height:1.5;color:var(--gris);font-weight:400}
.firma{display:flex;flex-wrap:wrap;gap:6px 18px;margin:26px 0 0;padding:12px 0;border-top:1px solid var(--tinta);border-bottom:1px solid var(--regla);font-family:var(--sans);font-size:.8rem;color:var(--gris)}
.firma b{color:var(--tinta)}
.metod{font-family:var(--sans);font-size:.78rem;color:var(--claro);font-style:italic;margin:10px 0 0}
figure.foto{margin:34px auto 6px}
figure.foto img{width:100%;height:auto;display:block}
figure.foto figcaption{font-family:var(--sans);font-size:.78rem;color:var(--gris);margin-top:8px;padding-top:8px;border-top:1px solid var(--regla)}
.sumario{margin:38px auto 0}.sumario>div{border-top:1px solid var(--tinta);border-bottom:1px solid var(--regla);padding:14px 0}
.sumario span{display:block;font-family:var(--sans);font-size:.7rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--claro);margin-bottom:8px}
.sumario ol{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.sumario a{display:block;text-decoration:none;color:var(--tinta);font-size:.98rem;line-height:1.3}
.sumario a i{display:block;font-style:normal;font-family:var(--sans);font-size:.7rem;font-weight:800;color:var(--azul2);letter-spacing:.1em;margin-bottom:2px}
.sumario a:hover{color:var(--azul2)}
section.cap{margin-top:64px;scroll-margin-top:20px}
.cap-h{border-top:3px solid var(--tinta);padding-top:12px;margin-bottom:22px}
.cap-h i{display:block;font-style:normal;font-family:var(--sans);font-size:.72rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--azul2)}
.cap-h h2{font-size:clamp(1.6rem,3vw,2.1rem);line-height:1.15;font-weight:700;margin-top:6px}
h3{font-size:1.28rem;line-height:1.3;font-weight:700;margin:34px 0 10px}
.art p{font-size:1.14rem;line-height:1.72;margin:0 0 18px;color:#23262D}
.art p.capitular::first-letter{float:left;font-size:4.1rem;line-height:.86;font-weight:700;margin:6px 10px 0 0;color:var(--azul)}
.art p.bajada{font-family:var(--sans);font-size:.95rem;color:var(--gris);margin-top:-4px}
.dato{margin:30px 0;padding:18px 0;border-top:1px solid var(--regla);border-bottom:1px solid var(--regla);text-align:center}
.dato b{display:block;font-size:clamp(3rem,7vw,4.4rem);line-height:1;font-weight:700;color:var(--azul)}
.dato span{display:block;margin-top:8px;font-family:var(--sans);font-size:.78rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--gris)}
.versus{display:grid;grid-template-columns:1fr 1fr;gap:40px;margin:40px auto}
.versus>div{border-top:3px solid var(--verde);padding-top:12px}
.versus>div.mal{border-color:var(--rojo)}
.versus h4{font-family:var(--sans);font-size:.74rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--verde);margin-bottom:6px}
.versus .mal h4{color:var(--rojo)}
.versus li{list-style:none;padding:14px 0;border-bottom:1px solid var(--regla);font-size:1.02rem;line-height:1.55;color:#23262D}
.versus li:last-child{border-bottom:0}
.versus li b{display:block;font-weight:700;color:var(--tinta);margin-bottom:2px}
.cifras3{display:grid;grid-template-columns:repeat(3,1fr);gap:36px;margin:26px auto 34px}
.cifras3>div{border-top:1px solid var(--tinta);padding-top:12px}
.cifras3 b{display:block;font-size:2.6rem;line-height:1;font-weight:700;color:var(--ambar)}
.cifras3 b small{display:block;font-family:var(--sans);font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--ambar);margin-top:6px}
.cifras3 i{display:block;font-style:normal;font-family:var(--sans);font-size:.8rem;font-weight:800;margin:8px 0 6px;color:var(--tinta)}
.cifras3 p{font-size:.98rem;line-height:1.55;color:#3A3F4A}
.barras{list-style:none;margin:8px 0 26px}
.barras li{padding:10px 0;border-bottom:1px solid var(--regla);font-size:1.02rem;line-height:1.45}
.barras .b{height:8px;background:#E9E6DE;margin-top:8px}
.barras .b span{display:block;height:100%;background:var(--azul2)}
.tabla{margin:20px auto 30px;overflow-x:auto}
.tabla table{width:100%;min-width:680px;border-collapse:collapse;font-family:var(--sans);font-size:.9rem;line-height:1.5}
.tabla th{text-align:left;font-size:.7rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--gris);padding:10px 14px 10px 0;border-bottom:2px solid var(--tinta);vertical-align:bottom}
.tabla td{padding:16px 14px 16px 0;border-bottom:1px solid var(--regla);vertical-align:top;color:#2E323B}
.tabla td:first-child{width:22%}
.tabla td b{display:block;font-family:var(--serif);font-size:1.02rem;color:var(--tinta)}
.tabla td small{display:block;color:var(--claro);font-size:.72rem;margin-top:4px;letter-spacing:.04em}
.cierre{margin:60px auto 0;padding-top:22px;padding-bottom:22px;border-top:3px solid var(--tinta);display:flex;flex-wrap:wrap;gap:14px 26px;align-items:center;font-family:var(--sans)}
.cierre a{font-weight:800;font-size:.95rem;color:var(--azul2);text-decoration:none}
.cierre a.prin{background:var(--azul);color:#fff;padding:12px 20px}
.refs{margin:34px auto 0;font-family:var(--sans)}
.refs h2{font-size:.74rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--gris);padding-bottom:8px;border-bottom:1px solid var(--regla)}
.refs ol{margin:12px 0 0 18px}.refs li{font-size:.84rem;line-height:1.55;color:var(--gris);margin:8px 0}
.refs a{color:var(--azul2);word-break:break-all}
.pie-f{font-family:var(--sans);font-size:.78rem;color:var(--claro);margin:26px auto 60px}
footer{text-align:center;font-family:var(--sans);color:var(--claro);font-size:.78rem;padding:24px;border-top:1px solid var(--regla)}
@media(max-width:820px){.sumario ol{grid-template-columns:1fr 1fr}.versus,.cifras3{grid-template-columns:1fr;gap:22px}}
@media(max-width:520px){body>nav{padding:12px 16px}.cab{padding-top:30px}.art p{font-size:1.06rem}.sumario ol{grid-template-columns:1fr}}
"""


def pct(texto):
    m = re.search(r"\((\d+(?:,\d+)?)%\)", texto)
    return float(m.group(1).replace(",", ".")) if m else 0


def bloque_html(b, tabs, primero=False):
    """Returns (html, wide): wide blocks are placed outside the 700px reading column."""
    k = b[0]
    if k == "h3":
        return f"<h3>{e(b[1])}</h3>", False
    if k == "p":
        clase = ' class="capitular"' if primero else ""
        return f"<p{clase}>{e(b[1])}</p>", False
    if k == "bajada":
        return f'<p class="bajada">{e(b[1])}</p>', False
    if k == "dato":
        return f'<div class="dato"><b>{e(b[1])}</b><span>{e(b[2])}</span></div>', False
    if k == "versus":
        def col(cls, titulo, items):
            lis = "".join(f"<li><b>{e(t)}</b>{e(x)}</li>" for t, x in items)
            return f'<div class="{cls}"><h4>{e(titulo)}</h4><ul>{lis}</ul></div>'
        return f'<div class="versus">{col("ok", b[1], b[2])}{col("mal", b[3], b[4])}</div>', True
    if k == "hallazgos":
        def valor(v):  # "-22,4% subfinanciación" -> big number + small unit (same words, same order)
            n, _, resto = v.partition(" ")
            return f"<b>{e(n)}<small>{e(resto)}</small></b>"
        return '<div class="cifras3">' + "".join(f"<div>{valor(v)}<i>{e(t)}</i><p>{e(x)}</p></div>" for v, t, x in b[1]) + "</div>", True
    if k == "barras":
        return '<ul class="barras">' + "".join(
            f'<li>{e(x)}<div class="b"><span style="width:{pct(x):.1f}%"></span></div></li>' for x in b[1]) + "</ul>", False
    if k == "tabla":
        return tabla_html(tabs[b[1]]), True
    raise ValueError(k)


def textos(bloques):
    for b in bloques:
        if b[0] in ("h3", "p", "bajada"):
            yield b[1]
        elif b[0] == "dato":
            yield b[1]; yield b[2]
        elif b[0] == "versus":
            yield b[1]; yield b[3]
            for t, x in b[2] + b[4]:
                yield t; yield x
        elif b[0] == "hallazgos":
            for v, t, x in b[1]:
                yield v; yield t; yield x
        elif b[0] == "barras":
            yield from b[1]


def verificar(secciones, fuente):
    faltan = [t for _, bl in secciones for t in textos(bl) if norm(t) not in fuente]
    if faltan:
        sys.exit("❌ textos que no están literales en el informe:\n  - " + "\n  - ".join(faltan))
    return sum(1 for _, bl in secciones for _ in textos(bl))


DEK = {"plan-de-choque-100-dias": 'Análisis técnico para médicos, farmacólogos, economistas de la salud y especialistas del SGSSS '
        'sobre la ejecución operativa del "Plan Milagro", control de precios (CNPMDM/VMR/SISMED), trazabilidad en '
        'Mi-Pres, cartera EPS-IPS y brecha estructural de la UPC.'}


def armar(t):
    src = (RAIZ / "agentes" / f"temas-fuente-{t['id']}.html").read_text(encoding="utf-8")
    fuente, tabs = texto_fuente(src), tablas(src)
    secciones = CONTENIDO[t["id"]]
    dek = DEK[t["id"]]
    n = verificar(secciones + [("", [("p", dek)])], fuente)

    donor = PLANTILLA.read_text(encoding="utf-8")
    franja = re.search(r"<style id=\"franja-css\">.*?</style>", donor, re.S).group(0)
    tira = re.search(r"<!--FRANJA-->.*?<!--/FRANJA-->", donor, re.S).group(0)
    # shared header/footer (estilo-editorial.py) if the donor already has them, else its own nav/footer
    nav = (re.search(r"<!--CABECERA-->.*?<!--/CABECERA-->", donor, re.S) or re.search(r"<nav>.*?</nav>", donor, re.S)).group(0)
    cinta = re.search(r'<a class="sen-cinta".*?</a>', donor, re.S).group(0)
    pie = (re.search(r"<!--PIE-->.*?<!--/PIE-->", donor, re.S) or re.search(r"<footer>.*?</footer>", donor, re.S)).group(0)

    mi = t.get("medinfografia") or {}
    img = "../" + mi["imagen"] if mi else ""
    fig = (f'<figure class="foto ancho"><a href="{e(img)}" target="_blank" rel="noopener"><img src="{e(img)}" '
           f'alt="MedInfoGrafía: {e(mi["titulo"])}"/></a><figcaption>{e(mi["credito"]).replace("MedInfoGrafía", "MedInfo<em>Grafía</em>")}</figcaption></figure>') if mi else ""

    def titulo_cap(h):
        m = re.match(r"(\d+)\.\s*(.*)", h)
        return (m.group(1), m.group(2)) if m else ("", h)

    sumario = "".join(f'<li><a href="#c{i}"><i>{titulo_cap(h)[0].zfill(2)}</i>{e(titulo_cap(h)[1])}</a></li>'
                      for i, (h, _) in enumerate(secciones, 1))
    caps = ""
    for i, (h, bl) in enumerate(secciones, 1):
        num, nombre = titulo_cap(h)
        partes, abierto, primero = [], False, (i == 1)
        for b in bl:
            html_b, ancho = bloque_html(b, tabs, primero and b[0] == "p")
            if b[0] == "p":
                primero = False
            if ancho:
                if abierto:
                    partes.append("</div>"); abierto = False
                partes.append(f'<div class="ancho">{html_b}</div>')
            else:
                if not abierto:
                    partes.append('<div class="art">'); abierto = True
                partes.append(html_b)
        if abierto:
            partes.append("</div>")
        caps += (f'<section class="cap" id="c{i}"><div class="art"><div class="cap-h"><i>Capítulo {num}</i>'
                 f'<h2>{e(nombre)}</h2></div></div>{"".join(partes)}</section>')
    refs = "".join(f'<li>{e(x).replace("MedInfoGrafía", "MedInfo<em>Grafía</em>")} <a href="{e(u)}" target="_blank" rel="noopener">{e(u)}</a></li>' for x, u in t["referencias"])
    pagina = f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<meta name="robots" content="noindex"/>
<title>{e(t['titulo'])} — Observamed STAR</title>
<meta name="description" content="{e(dek[:160])}"/>
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;1,8..60,400&display=swap" rel="stylesheet"/>
<style>{CSS}</style>
{franja}
</head><body>
{tira}
{nav}
<div class="cinta-w">{cinta}</div>
<header class="art cab">
<div class="kicker"><a href="../index.html">Portada</a> · Tema de la semana · {e(t['antetitulo'])}</div>
<h1>{e(t['titulo'])}</h1>
<p class="dek">{e(dek)}</p>
<div class="firma"><span><b>Fundación Observamed STAR</b></span><span>Corte: {e(t['fecha'])}</span><span>Día 100 de gestión ministerial</span></div>
<p class="metod">Nota metodológica del informe: síntesis analítica asistida por IA sobre fuentes regulatorias (SISMED, ADRES, Consejo de Estado, Circulares 022 y 033/2026).</p>
</header>
{fig}
<div class="sumario art" role="navigation" aria-label="En este informe"><div><span>En este informe</span><ol>{sumario}</ol></div></div>
{caps}
<div class="art cierre"><a class="prin" href="{e(t['enlace'])}" target="_blank" rel="noopener">Ver la versión interactiva del informe →</a><a href="../index.html">← Volver a la portada</a></div>
<section class="art refs"><h2>Referencias</h2><ol>{refs}</ol></section>
<p class="art pie-f">Fuente: Fundación Observamed STAR — Observatorio del Medicamento y Sistema de Salud. Fecha de corte: 19/11/2026. Textos y cifras tomados del informe original.</p>
{pie}
</body></html>"""
    destino = SITIO / t["pagina"]
    destino.write_text(pagina, encoding="utf-8")
    print(f"{t['pagina']} listo · {n} textos verificados literalmente contra el informe · {len(tabs)} tablas")


if __name__ == "__main__":
    for tema in json.loads(TEMAS.read_text(encoding="utf-8"))["temas"]:
        if tema.get("visible") and tema.get("pagina") and tema["id"] in CONTENIDO:
            armar(tema)
