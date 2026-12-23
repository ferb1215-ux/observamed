#!/usr/bin/env python3
"""MedInfoGrafía for the "Venas Abiertas" series, report 1 (5 high-impact medicines, SISMED 1T21-2T26).

Data: datos.py, transcribed from the doctor's table; every column matches the printed totals.
Usage: python3 hacer-medinfografia.py  -> medinfografia.html (render it with headless Chrome).
"""
import base64, pathlib
from datos import T, U, V, UT, VT

AQUI = pathlib.Path(__file__).parent

PRODUCTOS = [  # same order as the table columns
    ("Kisqali", "ribociclib", "Novartis", "#C2185B"),
    ("Zavicefta", "ceftazidima + avibactam", "Pfizer", "#1E6FD9"),
    ("Jardiance", "empagliflozina", "Boehringer Ingelheim", "#E09B12"),
    ("Keytruda", "pembrolizumab", "Merck & Co · MSD", "#2E9E5B"),
    ("Dupixent", "dupilumab", "Sanofi", "#8B1E3F"),
]


def miles(n):
    return f"{n:,.0f}".replace(",", ".")


def dec(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def b64(nombre):
    ext = "png" if nombre.endswith(".png") else "jpeg"
    return f"data:image/{ext};base64," + base64.b64encode((AQUI / nombre).read_bytes()).decode()


total_v = sum(VT)
total_u = sum(UT)
por_trim_u = [sum(col[q] for col in U) for q in range(len(T))]
idx_2t22 = T.index("2T22")
otros = [u for q, u in enumerate(por_trim_u) if q != idx_2t22]
prom_otros = sum(otros) / len(otros)
veces = por_trim_u[idx_2t22] / prom_otros

anios = {}
for q, t in enumerate(T):
    anios.setdefault("20" + t[2:], 0)
    anios["20" + t[2:]] += sum(col[q] for col in V)

# --- product bars ---
filas = []
vmax = max(VT)
for i, (marca, molecula, lab, color) in enumerate(PRODUCTOS):
    ancho = VT[i] / vmax * 100
    filas.append(f"""
    <div class="p">
      <div class="p-nom"><b>{marca}</b> <span>{molecula}</span><i>{lab}</i></div>
      <div class="p-barra"><div style="width:{ancho:.2f}%;background:{color}"></div></div>
      <div class="p-cif"><b>${dec(VT[i]/1e12, 2)} billones</b><span>{dec(UT[i]/1e6)} millones de unidades · {dec(VT[i]/total_v*100)} %</span></div>
    </div>""")

# --- quarterly units chart (SVG) ---
W, H, pad_b, pad_t = 640, 300, 34, 26
n = len(T)
paso = W / n
umax = max(por_trim_u)
barras = []
for q, u in enumerate(por_trim_u):
    h = u / umax * (H - pad_b - pad_t)
    x = q * paso + paso * 0.18
    y = H - pad_b - h
    rojo = q == idx_2t22
    barras.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{paso*0.64:.1f}" height="{h:.1f}" fill="{"#C62828" if rojo else "#9AA3B2"}"/>')
    if q % 2 == 1 or rojo:
        etiqueta = T[q]
        peso = "800" if rojo else "500"
        col = "#C62828" if rojo else "#5B6170"
        barras.append(f'<text x="{x+paso*0.32:.1f}" y="{H-pad_b+18}" text-anchor="middle" font-size="12" font-weight="{peso}" fill="{col}">{etiqueta}</text>')
y_prom = H - pad_b - prom_otros / umax * (H - pad_b - pad_t)
barras.append(f'<line x1="0" x2="{W}" y1="{y_prom:.1f}" y2="{y_prom:.1f}" stroke="#16181D" stroke-dasharray="4 4" stroke-width="1.2"/>')
barras.append(f'<text x="{W}" y="{y_prom-6:.1f}" text-anchor="end" font-size="12.5" fill="#16181D">promedio de los otros 21 trimestres: {dec(prom_otros/1e6)} millones</text>')
x2 = idx_2t22 * paso + paso
barras.append(f'<text x="{x2+8:.1f}" y="{pad_t+14}" font-size="15" font-weight="800" fill="#C62828">{dec(por_trim_u[idx_2t22]/1e6)} millones de unidades</text>')
barras.append(f'<text x="{x2+8:.1f}" y="{pad_t+33}" font-size="13" fill="#C62828">en un solo trimestre: {dec(veces)} veces el promedio</text>')
svg_trim = f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="-apple-system,Segoe UI,Arial,sans-serif">{"".join(barras)}</svg>'

# --- yearly value bars ---
amax = max(anios.values())
anios_html = []
for a, v in anios.items():
    nota = "*" if a == "2026" else ""
    anios_html.append(f'<div class="a"><span class="a-v">${dec(v/1e12, 2)}</span><div class="a-b" style="height:{v/amax*120:.1f}px"></div><span class="a-n">{a}{nota}</span></div>')

PETICIONES = [
    ("ADRES", "¿Cuánto se pagó realmente por estos 5 medicamentos, por régimen?"),
    ("Regulación", "¿Qué se hizo para que cumplieran los precios regulados?"),
    ("MiPres", "¿Qué gestiones hubo sobre sus prescripciones?"),
    ("Territorios", "¿Cuánto pagó cada región y a qué precio?"),
    ("SIC", "¿Qué inconsistencias detectó en sus reportes a SISMED y qué sanciones impuso?"),
    ("Supersalud", "¿Qué quejas (PQRD) hay por estos medicamentos, por EPS y región?"),
    ("MedColSTAT", "¿Para qué sirve hoy, cuánto cuesta y qué planes tiene para 2027?"),
]
pet_html = "".join(f'<li><b>{k}</b>{t}</li>' for k, t in PETICIONES)

HTML = f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"/>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700;8..60,800&display=swap" rel="stylesheet"/>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1600px;height:1130px;background:#FBFAF7;color:#16181D;font-family:-apple-system,"Segoe UI",Arial,sans-serif;overflow:hidden}}
.serif{{font-family:"Source Serif 4",Georgia,serif}}
.cab{{background:#16181D;color:#fff;padding:30px 48px 26px;display:flex;justify-content:space-between;align-items:flex-end;border-bottom:6px solid #C62828}}
.k{{font-size:15px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:#E8B04A}}
h1{{font-family:"Source Serif 4",Georgia,serif;font-size:64px;line-height:1.02;font-weight:800;margin:10px 0 10px;letter-spacing:-.01em}}
h1 em{{font-style:normal;color:#FF6B5E}}
.dek{{font-size:20px;line-height:1.4;color:#C9CDD6;max-width:980px}}
.logos{{display:flex;gap:14px;align-items:center}}
.logos img{{background:#fff;padding:8px;height:92px;border-radius:2px}}
.cuerpo{{display:grid;grid-template-columns:800px 1fr;gap:48px;padding:28px 48px 0}}
h2{{font-family:"Source Serif 4",Georgia,serif;font-size:27px;font-weight:700;border-top:3px solid #16181D;padding-top:10px;margin-bottom:6px}}
.sub{{font-size:14.5px;color:#5B6170;margin-bottom:14px}}
.p{{display:grid;grid-template-columns:250px 1fr;grid-template-rows:auto auto;column-gap:18px;padding:11px 0;border-bottom:1px solid #D9D6CE}}
.p-nom{{grid-row:1/3;display:flex;flex-direction:column;justify-content:center}}
.p-nom b{{font-family:"Source Serif 4",Georgia,serif;font-size:27px;line-height:1.05}}
.p-nom span{{font-size:14px;color:#5B6170}}
.p-nom i{{font-style:normal;font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#8A909C;margin-top:3px}}
.p-barra{{height:26px;background:#ECEAE4;align-self:end}}
.p-barra div{{height:100%}}
.p-cif{{display:flex;justify-content:space-between;align-items:baseline;margin-top:6px}}
.p-cif b{{font-size:22px}}
.p-cif span{{font-size:14px;color:#5B6170}}
.anios{{display:flex;gap:18px;align-items:flex-end;margin-top:8px;height:160px}}
.a{{display:flex;flex-direction:column;align-items:center;width:78px}}
.a-b{{width:52px;background:#16181D}}
.a-v{{font-size:14px;font-weight:700;margin-bottom:4px}}
.a-n{{font-size:14px;color:#5B6170;margin-top:5px}}
.der h2+.sub{{margin-bottom:4px}}
.pet{{margin:22px 48px 0;border-top:3px solid #C62828;padding-top:12px}}
.pet h2{{border:0;padding:0;font-size:24px}}
.pet ol{{list-style:none;display:grid;grid-template-columns:repeat(7,1fr);gap:14px;margin-top:10px;counter-reset:n}}
.pet li{{font-size:13.5px;line-height:1.35;color:#23262D;counter-increment:n}}
.pet li b{{display:block;font-size:13px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#C62828;margin-bottom:3px}}
.pet li b::before{{content:counter(n) ". "}}
.pie{{margin:22px 48px 0;gap:30px;display:flex;justify-content:space-between;font-size:12.5px;color:#5B6170;border-top:1px solid #D9D6CE;padding-top:8px}}
.pie b{{color:#16181D}}
.pie span:last-child{{white-space:nowrap}}
</style></head><body>
<div class="cab">
  <div>
    <div class="k">Serie Venas Abiertas del Sistema de Salud · Informe 1</div>
    <h1>5 medicamentos, <em>${dec(total_v/1e12)} billones</em></h1>
    <div class="dek">Lo que cinco farmacéuticas líderes reportaron a SISMED como ventas de un producto cada una, del primer trimestre de 2021 al segundo de 2026 (pesos corrientes).</div>
  </div>
  <div class="logos"><img src="{b64('logo-fundacion.jpg')}" alt=""/><img src="{b64('cmcb.png')}" alt=""/></div>
</div>
<div class="cuerpo">
  <div>
    <h2>¿Cuánto reportó cada uno?</h2>
    <div class="sub">Ventas acumuladas en 22 trimestres · {dec(total_u/1e6)} millones de unidades en total</div>
    {"".join(filas)}
  </div>
  <div class="der">
    <h2>El trimestre que no cuadra: 2T22</h2>
    <div class="sub">Unidades reportadas por trimestre, los 5 medicamentos juntos</div>
    {svg_trim}
    <h2 style="margin-top:14px">Ventas por año</h2>
    <div class="sub">Billones de pesos corrientes · *2026: solo el primer semestre</div>
    <div class="anios">{"".join(anios_html)}</div>
  </div>
</div>
<div class="pet">
  <h2>Lo que el Colegio Médico de Cundinamarca y Bogotá le pregunta a la ministra de Salud</h2>
  <ol>{pet_html}</ol>
</div>
<div class="pie">
  <span><b>Fuente:</b> SISMED, transacciones primarias institucionales y comerciales, 1T21 a 2T26. Tabla de Med-Informática Editores para la Fundación Observamed STAR y el CMCB. Derecho de petición del CMCB, 1 de diciembre de 2026.</span>
  <span><b>MedInfo<em>Grafía</em></b> · Fundación Observamed STAR</span>
</div>
</body></html>"""

(AQUI / "medinfografia.html").write_text(HTML, encoding="utf-8")
print("ok", dec(total_v / 1e12, 3), dec(veces, 2), {a: dec(v / 1e12, 2) for a, v in anios.items()})
