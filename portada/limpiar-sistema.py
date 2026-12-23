#!/usr/bin/env python3
"""Limpia prototipo/sistema.html (6 oct 2026): de 13 secciones a 7, con el encabezado de la portada.
Se corre UNA vez sobre el respaldo original (respaldos/sistema-antes-limpieza-*.html)."""
import re, sys, pathlib
src = pathlib.Path(sys.argv[1]); dst = pathlib.Path(sys.argv[2])
t = src.read_text()
def cut(a, b, new='', inclusive_b=True):
    global t
    i = t.index(a); j = t.index(b, i) + (len(b) if inclusive_b else 0)
    t = t[:i] + new + t[j:]
WA = "https://wa.me/573044038009?text=Hola%20Dr.%20And%C3%ADa%2C%20le%20escribo%20desde%20la%20p%C3%A1gina%20de%20Observamed%20STAR."
WASVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.7c-2 0-4-.6-5.7-1.6l-.4-.2-3.9 1 1-3.8-.3-.4A10.7 10.7 0 1 1 16 26.7zm5.9-8c-.3-.2-1.9-1-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.8 8.8 0 0 1-4.4-3.8c-.3-.6.3-.5 1-1.7.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.1 2.7 6.4 6.4 0 0 0 1.3 3.4c.2.2 2.2 3.4 5.4 4.8 2 .9 2.8.9 3.8.8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5-.3-.2-.6-.4z"/></svg>'
FLIP = '<svg viewBox="0 0 24 24"><path d="M3.5 9a8.5 8.5 0 0 1 14.9-3.4L21 8"/><path d="M21 3v5h-5"/><path d="M20.5 15a8.5 8.5 0 0 1-14.9 3.4L3 16"/><path d="M3 21v-5h5"/></svg>'

# 1) Encabezado compacto como la portada; se conserva la franja "En alianza con"
BAR = f'''<div class="px-bar"><div class="px-in">
  <button class="px-hamb" type="button" onclick="pxMenu(true)" aria-label="Abrir menú"><i><b></b><b></b><b></b></i>Menú</button>
  <a class="px-logo" href="index.html"><img src="img/marca.svg" alt="Observamed STAR"/></a>
  <nav class="px-links"><a href="index.html">Inicio</a><a href="boletines/index.html">Boletines</a><a href="boletin-22.html">Informes especiales</a><a href="buscador.html">Buscador</a><a class="on" href="sistema.html">Sistema VMI-CFN</a></nav>
  <a class="px-oro" href="https://med-informatica.com/" target="_blank" rel="noopener">PLATAFORMA</a>
</div></div>
'''
DRAWER = f'''<div class="px-velo" onclick="pxMenu(false)"></div>
<aside class="px-cajon" aria-label="Menú">
  <button class="px-x" type="button" onclick="pxMenu(false)" aria-label="Cerrar menú">×</button>
  <p class="px-lema">Transparencia en medicamentos <b>desde 1991</b></p>
  <a class="px-cj oro" href="https://med-informatica.com/" target="_blank" rel="noopener">¡Suscríbase gratis!</a><hr/>
  <a class="px-cj" href="index.html">Inicio</a><a class="px-cj" href="boletines/index.html">Boletines BisCoM</a><a class="px-cj" href="boletin-22.html">Informes especiales</a><a class="px-cj" href="buscador.html">Buscador de precios</a><a class="px-cj" href="index.html#podcast">Podcast</a><a class="px-cj" href="glosario.html">Glosario</a>
  <a class="px-cj oro" href="https://med-informatica.com/" target="_blank" rel="noopener">Ingreso a Plataforma</a><hr/>
  <a class="px-cj sin" href="{WA}" target="_blank" rel="noopener">{WASVG}Servicio al cliente</a>
</aside>
<a class="px-wa" href="{WA}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp" title="Escríbanos por WhatsApp">{WASVG}</a>
'''
cut('<nav>', '<div class="alianzas">', BAR + '<div class="alianzas">')
cut('<div class="cred">', '<div class="centro">', '')   # sellos, 9 versiones, tira, índice, columna izquierda

# 2) Sin etiquetas sobrantes en la portada del producto
cut('<div class="masthead">', '<span class="eyebrow">Sistema VMI-CFN', '<span class="eyebrow">Sistema VMI-CFN')

# 3) "Qué es" + "Quiénes somos" + "Para qué sirve" -> un solo bloque
i = t.index('<section id="que">'); j = t.index('<section id="dos">')
que = t[i:j]
lista = re.search(r'<ul>.*?</ul>', que, re.S).group(0)
props = re.search(r'<section id="para-que">.*?<div class="dos">(.*?)</div>\s*</div>\s*</section>', que, re.S).group(1)
t = t[:i] + f'''<section id="que">
  <div class="ancho">
    <span class="eyebrow">Qué es y para qué sirve</span>
    <h2>El sistema, en pocas palabras</h2>
    <div class="px-que">
      <div class="resumen">{lista}</div>
      <div class="px-props">{props}</div>
    </div>
  </div>
</section>

''' + t[j:]

# 4) El ejemplo real va pegado a "Dos precios"; buscar + ficha se juntan
ej_i = t.index('<section id="ejemplo">'); ej_j = t.index('</section>', ej_i) + len('</section>')
ejemplo = t[ej_i:ej_j].replace('<section id="ejemplo">', '<section id="ejemplo" class="franja">')
t = t[:ej_i] + t[ej_j:]
fi_i = t.index('<section class="franja" id="ficha">'); fi_j = t.index('</section>', fi_i) + len('</section>')
ficha = re.search(r'<div class="rejilla">.*?</div>\s*(?=</div>\s*</section>)', t[fi_i:fi_j], re.S).group(0)
t = t[:fi_i] + t[fi_j:]
d_end = t.index('</section>', t.index('<section id="dos">')) + len('</section>')
t = t[:d_end] + '\n\n' + ejemplo + t[d_end:]
b_i = t.index('<section id="buscar">'); b_close = t.index('</section>', b_i)
anc_close = t.rindex('</div>', b_i, b_close)
t = t[:anc_close] + '\n    <h3 class="px-h3">Y en cada ficha, no solo precios</h3>\n    ' + ficha.strip() + '\n  ' + t[anc_close:]
t = t.replace('<h2>Cinco formas de buscar lo mismo</h2>', '<h2>Cómo se busca y qué trae la ficha</h2>')

# 5) Las 9 versiones en una tabla
v_i = t.index('<div class="rejilla">', t.index('id="versiones"')); v_j = t.index('<p class="sub" style="margin-top:22px', v_i)
filas = [("01","Básica Internet","Solo información farmacológica, para profesionales de la salud.","Gratuita","g"),
 ("02","Básica APP-I","Análisis de precios de transacciones primarias y finales reportadas a SISMED. Es la de la Operación Transparencia Farmacéutica.","Gratis el primer mes","a"),
 ("03","Dorada Internet","Aplicativo prescriptor en internet y plataforma de historias clínicas para COMAPRE.","",""),
 ("04","Platino Internet","Últimos precios y ventas de transacciones primarias, secundarias y finales.","",""),
 ("05","Price Internet","Para IPS de baja complejidad. Permite descargar el contenido de las pantallas en tablas.","",""),
 ("06","PIMEF Internet","Lo anterior más la tabla global de reportes a SISMED del último trimestre. Mediana complejidad.","",""),
 ("07","PIMEF-PLUS Internet","Más la tabla global del último año móvil. Para actores de alta complejidad.","",""),
 ("08","PIMEF CD-BD","Aplicativo focalizado en 4 grupos terapéuticos a nivel ATC-5 y tablas de Excel de 3 años.","",""),
 ("09","PIMEF-PLUS CD-BD","Aplicativo focalizado a nivel ATC-4 y tablas de Excel de 5 años.","","")]
TAB = '<div class="px-tabla"><table><thead><tr><th>#</th><th>Versión</th><th>Qué incluye</th></tr></thead><tbody>' + ''.join(
  f'<tr class="{c}"><td class="n">{n}</td><td class="v"><b>{v}</b>{f"<span>{x}</span>" if x else ""}</td><td>{q}</td></tr>' for n,v,q,x,c in filas) + '</tbody></table></div>\n\n    '
t = t[:v_i] + TAB + t[v_j:]

# 6) Inconsistencias + fuentes -> un bloque plegable
e_i = t.index('<section class="franja" id="errores">'); f_j = t.index('</section>', t.index('<section id="fuentes">')) + len('</section>')
blk = t[e_i:f_j]
pat = r'<div class="rejilla">.*?</div>\s*(?=</div>\s*</section>)'
r_err = re.search(pat, blk, re.S).group(0)
r_fu = re.search(pat, blk[blk.index('<section id="fuentes">'):], re.S).group(0)
t = t[:e_i] + f'''<section id="transparencia">
  <div class="ancho">
    <span class="eyebrow">Transparencia</span>
    <h2>Errores que deja ver y de dónde sale cada dato</h2>
    <p class="sub">Toque cada bloque para abrirlo.</p>
    <details class="px-det"><summary>Qué inconsistencias de SISMED deja ver</summary>{r_err}</details>
    <details class="px-det"><summary>De dónde sale cada dato</summary>{r_fu}</details>
  </div>
</section>''' + t[f_j:]

# 7) Fuera el teaser de boletines, "Todo esto es Observamed", "Alianzas" y el índice derecho
s_i = t.index('<section style="padding-top:0">')
c_j = t.index('</aside>', t.index('<aside class="toc"')) + len('</aside>')
t = t[:s_i] + t[c_j:]
k = t.index('<footer>'); antes = t[:k].rstrip()
assert antes.endswith('</div>'), antes[-80:]          # cierre de .marco
t = antes[:-6].rstrip() + '\n\n' + t[k:]

# 8) WhatsApp en "Cómo empezar", menú lateral y botón flotante
viejo = '<a class="btn btn-white" href="https://med-informatica.com/" target="_blank" rel="noopener">Ir a med-informatica.com <svg class="ic2"><use href="#i-flecha"/></svg></a>'
assert viejo in t
t = t.replace(viejo, '<div style="display:flex;gap:10px;flex-wrap:wrap">' + viejo +
  f'<a class="px-bwa" href="{WA}" target="_blank" rel="noopener">{WASVG}Preguntar por WhatsApp</a></div>')
t = t.replace('<footer>', DRAWER + '<footer>', 1)

CSS = (pathlib.Path(__file__).parent / 'sistema-extra.css').read_text()
t = t.replace('</style>', CSS + '</style>', 1)
t = t.replace('</body>', '''<script>
function pxMenu(on){document.body.classList.toggle('px-on',on);}
addEventListener('keydown',function(e){if(e.key==='Escape')pxMenu(false);});
</script>
</body>''', 1)
t = t.replace("var b = document.querySelector('.btn-flip');",
  "document.querySelectorAll('.px-flip').forEach(function(x){x.classList.toggle('on',activo);});\n  var b = document.querySelector('.btn-flip');")
dst.write_text(t)
print('ok', len(t))
