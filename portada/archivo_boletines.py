from datetime import date
import html
import json
import pathlib
import re

TEMA = {
    "precios": ("Precios regulados", "t-precios"),
    "sismed": ("SISMED", "t-sismed"),
    "diabetes": ("Antidiabéticos", "t-diabetes"),
    "soberania": ("Soberanía farmacéutica", "t-soberania"),
    "venas": ("Venas abiertas", "t-venas"),
}

FICHA = {
    "biscom36de2026-31ago06sep26": ("venas", "Plan de choque de MinSalud: el seguimiento llega al día 30"),
    "biscom35de2026-24a30ago26": ("soberania", "Precios bajo revisión y soberanía farmacéutica por construir"),
    "biscom38de2026-14a20sep26": ("precios", "De la Circular 22/2026 a un listado de la CNPMyDM con errores multimillonarios"),
    "biscom32de2026-03a09ago26": ("precios", "Circular 22/2026: los precios máximos de venta del régimen de control directo"),
    "biscom31de2026-27jul02ago26": ("venas", "Anticuerpos monoclonales: una de las venas abiertas que explican la crisis"),
    "biscom29de2026-13a19jul26": ("soberania", "Ley 2386 y CONPES 4170: la hoja de ruta de la soberanía farmacéutica"),
    "biscom25de2026-15a21jun26": ("precios", "Circular 22/2026: se actualiza el precio máximo de venta de los medicamentos regulados"),
    "biscom24de2026-08a14jun26": ("sismed", "Circular 21 de 2026: las nuevas reglas para reportar precios a SISMED"),
    "biscom23de2026-01a07jun26": ("diabetes", "Antidiabéticos y antiobesidad: resultados en salud pobres o discutibles"),
    "biscom22de2026-25a31may26": ("diabetes", "Antidiabéticos y antiobesidad: gastos multimillonarios y sin control"),
    "biscom21de2026": ("soberania", "Soberanía farmacéutica: buen diagnóstico, implementación a medias"),
    "biscom21de2026-18a24may26": ("soberania", "Ley 2386 y CONPES 4170: las tablas de la soberanía farmacéutica"),
    "biscom35de2025-25a31ago25": ("venas", "Desabastecimiento de medicamentos: lo estructural y lo coyuntural de la crisis"),
    "biscom24de2025-09a15jun25": ("diabetes", "Antidiabéticos y adelgazantes: del éxito terapéutico al desastre económico"),
    "biscom23de2025-02a08jun25": ("venas", "Anticuerpos monoclonales: los más vendidos según SISMED, 2015 a 2024"),
    "biscom22de2025-26may01jun25": ("sismed", "Ventas y precios reportados a SISMED en 2024: ¿se evidencia la crisis?"),
    "biscom22de2026": ("diabetes", "$9,6 billones en antidiabéticos: las ventas que no cuadran"),
}

RESUMEN_TARJETA = {
    "biscom38de2026-14a20sep26": "Una revisión del listado de precios regulados: identificadores incompletos, muestras médicas con precio y valores que requieren verificación.",
    "biscom36de2026-31ago06sep26": "Seguimiento a los primeros 30 de 100 días del Plan de Choque de MinSalud. El texto disponible no detalla indicadores de avance.",
    "biscom35de2026-24a30ago26": "Precios bajo revisión y marco legal para desarrollar producción nacional, investigación y tecnologías sanitarias.",
    "biscom32de2026-03a09ago26": "Cómo se define el precio máximo de venta, qué unidades se usan y en qué canales aplica la Circular 22 de 2026.",
    "biscom31de2026-27jul02ago26": "El doctor relaciona la crisis del sistema con la información disponible, las tecnologías de alto costo y el control de precios.",
    "biscom29de2026-13a19jul26": "El diagnóstico de dependencia farmacéutica, la Ley 2386 y la inversión prevista en el CONPES 4170.",
    "biscom25de2026-15a21jun26": "Los mercados incorporados, modificados y actualizados por la Circular 22, con su metodología y calendario de aplicación.",
    "biscom24de2026-08a14jun26": "Los actores, formatos, plazos y controles del nuevo reporte de precios a SISMED.",
    "biscom23de2026-01a07jun26": "El boletín pregunta si el crecimiento del gasto se traduce en mejores resultados en salud y examina las fuentes disponibles.",
    "biscom22de2026-25a31may26": "Ventas de antidiabéticos y tratamientos para la obesidad, evolución de la metformina y diferencias entre SISMED y MiPres.",
    "biscom21de2026-18a24may26": "Producción nacional, investigación y autonomía farmacéutica: el marco de la Ley 2386 y el CONPES 4170, y sus retos de implementación.",
    "biscom35de2025-25a31ago25": "El desabastecimiento desde el acceso de los pacientes, la financiación y la información sobre ventas de medicamentos.",
    "biscom24de2025-09a15jun25": "La evolución de ventas de nuevos antidiabéticos y adelgazantes frente a la metformina, según los reportes a SISMED.",
    "biscom23de2025-02a08jun25": "El crecimiento de ventas de anticuerpos monoclonales y su peso en el gasto farmacéutico entre 2015 y 2024.",
    "biscom22de2025-26may01jun25": "Reportes de laboratorios, transacciones finales y secundarias: menos unidades y más valor en las ventas reportadas a SISMED.",
}


def escape(value):
    return html.escape(str(value), quote=True)


def sentencia_ribbon(prefix='../'):
    """Ruling banner (same as the home page) with its latest update; the ruling is always shown prominently."""
    latest = ''
    try:
        data = json.loads((pathlib.Path(__file__).resolve().parents[1] / 'agentes/sentencia/sentencia.json').read_text(encoding='utf-8'))
        updates = sorted(data.get('actualizaciones', []), key=lambda a: a.get('fecha', ''))
        if updates:
            latest = (f'<span style="flex-basis:100%;font-size:.86rem;color:#FDE9EE">Última actualización · '
                      f'{escape(updates[-1].get("fecha", ""))}: {escape(updates[-1].get("titulo", ""))}</span>')
    except (OSError, ValueError):
        pass
    return (f'<a class="sen-cinta" href="{prefix}sentencia.html" style="display:flex;flex-wrap:wrap;align-items:center;'
            'gap:8px 14px;margin:14px 0 0;padding:12px 16px;border-radius:8px;background:linear-gradient(120deg,#4A0E22,#8B1E3F);'
            'color:#fff;text-decoration:none"><b style="background:#F4BC3F;color:#4A0E22;font-size:12px;letter-spacing:.08em;'
            'padding:3px 8px;border-radius:4px">SEGUIMIENTO JUDICIAL</b><span style="font-weight:800">La sentencia del Consejo '
            'de Estado sobre precios de medicamentos: qué ordena y cómo avanza</span><span style="margin-left:auto;font-weight:800;'
            f'color:#F4BC3F">Ver →</span>{latest}</a>')


def visible(editions, site):
    return [ed for ed in editions if not ed.get('oculta') or
            (ed['id'] in {'biscom35de2026-24a30ago26', 'biscom36de2026-31ago06sep26'}
             and (site / 'boletines' / ed['url']).is_file())]


def edition_number(ed):
    match = re.search(r'BisCoM\s*(\d+)', ed['etiqueta'], re.I)
    return int(match[1]) if match else 0


def sort_week(ed):
    """BisCoM number, or the ISO week of a dated Foundation analysis so it sorts among the editions."""
    fecha = re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})', ed.get('orden', ''))
    if edition_number(ed) or not fecha:
        return edition_number(ed)
    return date(*map(int, fecha.groups())).isocalendar()[1]


def ordered(editions):
    return sorted(editions, key=lambda ed: (ed['orden'][:4], sort_week(ed),
                                            bool(ed.get('tablas')), ed.get('orden', '')), reverse=True)


def counts(editions):
    return {
        'publications': len(editions),
        'editions': len({(ed['orden'][:4], edition_number(ed)) for ed in editions}),
        'with_tables': sum(bool(ed.get('tablas')) for ed in editions),
        'tables': sum(ed.get('tablas') or 0 for ed in editions),
        'rows': sum(ed.get('filas') or 0 for ed in editions),
    }


def thousands(value):
    return f'{value:,}'.replace(',', '.')


def headline(ed):
    return FICHA.get(ed['id'], ('', ed.get('titulo', ed['etiqueta'])))[1]


def theme(ed):
    key = FICHA.get(ed['id'], ('', ''))[0]
    return TEMA.get(key, ('Salud y medicamentos', 't-general'))


def edition_url(ed, prefix=''):
    if prefix == 'home':
        return ed['url'][3:] if ed['url'].startswith('../') else 'boletines/' + ed['url']
    return ed['url']


def publication_kind(ed):
    if ed.get('tipo') == 'especial':
        return 'Informe especial'
    return 'Edición con tablas' if ed.get('tablas') else 'Síntesis editorial'


def archive_rows(editions, prefix=''):
    result = []
    for year in sorted({ed['orden'][:4] for ed in editions}, reverse=True):
        group = [ed for ed in ordered(editions) if ed['orden'][:4] == year]
        result.append(f'<section class="catalogue-year" aria-labelledby="year-{year}">'
                      f'<div class="catalogue-year-heading"><h3 id="year-{year}">{year}</h3>'
                      f'<span>{len(group)} publicaciones</span></div><div class="catalogue-rows">')
        for ed in group:
            label, color = theme(ed)
            number = (f'<span class="catalogue-number"><small>BisCoM</small><b>{edition_number(ed):02d}</b></span>'
                      if edition_number(ed) else '<span class="catalogue-number"><small>Análisis</small><b>★</b></span>')
            data = (f'{ed["tablas"]} tablas · {thousands(ed.get("filas") or 0)} filas'
                    if ed.get('tablas') else publication_kind(ed))
            result.append(
                f'<a class="catalogue-row {color}" href="{escape(edition_url(ed, prefix))}" '
                f'data-kind="{escape(ed.get("tipo", "boletin"))}" data-edition="{escape(ed["id"])}">'
                f'{number}'
                f'<span class="catalogue-copy"><span class="catalogue-topic">{escape(label)}</span>'
                f'<strong>{escape(headline(ed))}</strong><span class="catalogue-meta">'
                f'<time>{escape(ed.get("fecha", year))}</time><span>{escape(publication_kind(ed))}</span></span></span>'
                f'<span class="catalogue-data">{escape(data)}</span><span class="catalogue-arrow" aria-hidden="true">→</span></a>')
        result.append('</div></section>')
    return '\n'.join(result)


ROW_CSS = '''
.catalogue-year{margin-top:30px}
.catalogue-year-heading{display:flex;align-items:baseline;gap:18px;padding-bottom:12px;border-bottom:2px solid var(--linea)}
.catalogue-year-heading h3{font-size:1.5rem;font-weight:900;line-height:1.2;letter-spacing:0}
.catalogue-year-heading>span{font-size:.82rem;color:var(--suave);font-weight:600}
.catalogue-row{--topic:var(--azul);display:grid;grid-template-columns:80px minmax(0,1fr) 150px 20px;gap:22px;align-items:center;padding:20px 18px;border-bottom:1px solid var(--linea);border-left:4px solid var(--topic);color:var(--texto);background:#fff;text-decoration:none;transition:background .18s}
.catalogue-row.t-precios{--topic:#2A52C4}.catalogue-row.t-sismed{--topic:#00869F}.catalogue-row.t-diabetes{--topic:#7C3AED}.catalogue-row.t-soberania{--topic:#0F8A6A}.catalogue-row.t-venas{--topic:#C2410C}
.catalogue-row:hover,.catalogue-row:focus-visible{background:#EDF3FC;outline:2px solid var(--topic);outline-offset:-2px}
.catalogue-number{color:var(--topic);display:grid;gap:2px;align-content:start}
.catalogue-number small{font-size:.72rem;font-weight:800}.catalogue-number b{font-size:1.85rem;font-weight:900;line-height:1;letter-spacing:0;font-variant-numeric:tabular-nums}
.catalogue-copy{display:grid;gap:6px;min-width:0}
.catalogue-topic{color:var(--topic);font-size:.74rem;font-weight:800}
.catalogue-copy strong{font-size:1rem;line-height:1.35;font-weight:750;overflow-wrap:anywhere}
.catalogue-meta{display:flex;gap:6px 16px;flex-wrap:wrap;font-size:.78rem;line-height:1.4;color:var(--medio)}
.catalogue-data{font-size:.8rem;line-height:1.45;font-weight:600;color:var(--medio)}
.catalogue-arrow{font-size:1.25rem;color:var(--topic)}
.catalogue-summary{display:flex;gap:6px 24px;flex-wrap:wrap;margin:12px 0 0;font-size:.88rem;color:var(--medio)}
.catalogue-summary strong{color:var(--tinta)}
[hidden]{display:none!important}
@media(max-width:760px){.catalogue-row{grid-template-columns:48px minmax(0,1fr) 16px;gap:12px;padding:16px 10px}.catalogue-number b{font-size:1.5rem}.catalogue-copy strong{font-size:.94rem}.catalogue-data{grid-column:2;grid-row:2}.catalogue-arrow{grid-column:3;grid-row:1}.catalogue-year-heading{gap:12px}}
'''

VIEWER_CSS = '''
.image-peek{position:fixed;z-index:90;pointer-events:none;padding:10px;border:1px solid #CCD6E2;border-radius:6px;background:#fff;box-shadow:0 12px 40px rgba(11,18,32,.24);opacity:0;transition:opacity .12s}
.image-peek.on{opacity:1}
.image-peek img{display:block;width:100%;height:100%;object-fit:contain}
.image-modal{width:calc(100% - 32px);max-width:1800px;height:calc(100dvh - 32px);max-height:none;margin:auto;padding:0;border:0;border-radius:8px;background:#fff;color:var(--tinta)}
.image-modal::backdrop{background:rgba(11,18,32,.88)}
.image-toolbar{height:56px;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 14px;border-bottom:1px solid var(--linea)}
.image-toolbar h2{min-width:0;font-size:1rem;line-height:1.2;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin:0}
.image-toolbar button{width:36px;height:36px;flex-shrink:0;border:1px solid var(--linea);background:#fff;color:var(--tinta);display:grid;place-items:center;border-radius:4px;font-size:1.5rem;cursor:pointer}
.image-toolbar button:hover{color:var(--azul);border-color:var(--azul)}
.image-toolbar svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.image-stage{height:calc(100% - 56px);overflow:auto;display:grid;place-items:start center;background:#F8FAFC;padding:18px}
.image-stage img{max-width:100%;height:auto;display:block}
@media(prefers-reduced-motion:reduce){.image-peek,.catalogue-row{transition:none}}
'''

MODAL = '''
<div class="image-peek" id="image-peek" hidden aria-hidden="true"><img alt=""/></div>
<dialog class="image-modal" id="image-modal" aria-labelledby="image-title">
<div class="image-toolbar"><h2 id="image-title">Imagen</h2>
<button type="button" id="image-close" aria-label="Cerrar imagen" title="Cerrar">×</button></div>
<div class="image-stage"><img id="image-full" alt=""/></div></dialog>
'''

VIEWER_JS = '''
(function(){
 var dialog=document.getElementById('image-modal'),image=document.getElementById('image-full');
 var peek=document.getElementById('image-peek');
 if(!dialog||!image||!peek)return;
 var preview=peek.querySelector('img'),opener=null,previousOverflow='',active=null,skipFocus=false;
 function hidePreview(){active=null;peek.hidden=true;peek.classList.remove('on');preview.removeAttribute('src');}
 function placePreview(){
  if(!active)return;
  var rect=active.getBoundingClientRect(),topLimit=96,pad=22;
  var maxHeight=innerHeight-topLimit-16,maxWidth=Math.min(760,innerWidth-32);
  if(maxHeight<120||maxWidth<120){hidePreview();return;}
  var ratio=(preview.naturalWidth&&preview.naturalHeight)?preview.naturalWidth/preview.naturalHeight:16/9;
  var width=Math.min(maxWidth,(maxHeight-pad)*ratio+pad),height=(width-pad)/ratio+pad;
  var left=Math.max(16,Math.min(innerWidth-width-16,rect.left+(rect.width-width)/2));
  var top=Math.max(topLimit,Math.min(innerHeight-height-16,rect.top+(rect.height-height)/2));
  peek.style.width=width+'px';peek.style.height=height+'px';peek.style.left=left+'px';peek.style.top=top+'px';
 }
 function showPreview(media){
  if(dialog.open)return;
  var button=media.querySelector('.cover-expand');if(!button)return;
  active=media;preview.src=button.dataset.image;peek.hidden=false;placePreview();
  if(active)peek.classList.add('on');
 }
 preview.addEventListener('load',placePreview);
 document.querySelectorAll('.post-image').forEach(function(media){
  media.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse'&&matchMedia('(hover:hover) and (pointer:fine)').matches)showPreview(media);});
  media.addEventListener('pointerleave',hidePreview);
  media.addEventListener('focusin',function(){if(skipFocus){skipFocus=false;return;}if(matchMedia('(hover:hover) and (pointer:fine)').matches)showPreview(media);});
  media.addEventListener('focusout',function(e){if(!media.contains(e.relatedTarget))hidePreview();});
 });
 document.querySelectorAll('.cover-expand').forEach(function(button){button.addEventListener('click',function(){
  hidePreview();opener=button;image.src=button.dataset.image;image.alt=button.dataset.title;
  document.getElementById('image-title').textContent=button.dataset.title;
  previousOverflow=document.body.style.overflow;dialog.showModal();document.body.style.overflow='hidden';
 });});
 document.getElementById('image-close').addEventListener('click',function(){dialog.close();});
 dialog.addEventListener('click',function(e){if(e.target===dialog)dialog.close();});
 dialog.addEventListener('close',function(){document.body.style.overflow=previousOverflow;image.removeAttribute('src');if(opener){skipFocus=true;opener.focus();skipFocus=false;}});
 addEventListener('keydown',function(e){if(e.key==='Escape'){hidePreview();if(dialog.open){e.preventDefault();dialog.close();}}});
 addEventListener('scroll',hidePreview,{passive:true});addEventListener('resize',hidePreview);
})();
'''


def media(ed, site):
    asset = next((f'img/portadas/{ed["id"]}.{ext}' for ext in ('webp', 'svg')
                  if (site / 'boletines' / f'img/portadas/{ed["id"]}.{ext}').is_file()), None)
    if not asset:
        return ''
    title = escape(headline(ed))
    return (f'<div class="post-image"><a href="{escape(ed["url"])}" aria-label="Abrir boletín: {title}">'
            f'<img class="feature-image" src="{asset}" alt="Infografía: {title}"/></a>'
            f'<button class="cover-expand" type="button" data-image="{asset}" data-title="{title}" '
            f'aria-label="Ampliar imagen: {title}" title="Ampliar imagen">Ampliar imagen</button></div>')


PAGE_CSS = '''
:root{--azul:#2A52C4;--turq:#00A3C4;--verde:#2BB695;--tinta:#0B1220;--texto:#111827;--medio:#374151;--suave:#6B7280;--linea:#E4E7EC}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;color:var(--texto);background:#fff;line-height:1.5}a{color:inherit;text-decoration:none}img{display:block;max-width:100%}button,input,select{font:inherit}button{cursor:pointer}
.archive-mast{border-bottom:4px solid var(--azul)}.archive-mast-inner{max-width:1280px;margin:auto;padding:20px 28px;display:flex;gap:24px;align-items:center;justify-content:space-between}.archive-mast img{height:58px;width:auto}.archive-mast nav{display:flex;flex-wrap:wrap;gap:12px 22px;font-size:.88rem;font-weight:700}.archive-mast a:hover{color:var(--azul)}
.archive-main{max-width:1280px;margin:0 auto;padding:38px 28px 70px}.archive-heading{padding-bottom:24px;border-bottom:1px solid var(--linea)}.archive-heading h1{font-size:2.4rem;line-height:1.15;letter-spacing:0;margin:0 0 10px}.archive-heading p{margin:0;color:var(--medio)}.archive-id{display:flex;align-items:center;gap:20px;flex-wrap:wrap}.archive-id>img{height:92px;width:auto;border:1px solid var(--linea);border-radius:6px;background:#fff}.archive-issn{margin-top:8px!important;font-size:.88rem;letter-spacing:.02em}.archive-issn b{color:#16181D}
.archive-feature{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:36px;align-items:center;padding:32px 0;border-bottom:1px solid var(--linea)}.archive-feature>*{min-width:0}.feature-image{width:100%;height:auto;object-fit:contain;border:1px solid var(--linea)}.post-image>a{display:block}.cover-expand{display:block;margin:8px 0 0 auto;padding:6px 10px;background:#fff;border:1px solid var(--linea);border-radius:4px;font-size:.76rem;font-weight:700;color:var(--azul);max-width:100%}.cover-expand:hover,.cover-expand:focus-visible{border-color:var(--azul);outline:2px solid var(--azul)}
.archive-kicker{font-size:.78rem;font-weight:800;color:var(--azul);margin:0 0 12px}.archive-feature h2{font-family:Georgia,serif;font-size:1.8rem;line-height:1.2;margin:10px 0 14px;letter-spacing:0}.archive-feature p{color:var(--medio);font-size:.95rem;margin:10px 0}.archive-feature .read-edition{display:inline-flex;gap:14px;font-weight:800;color:var(--azul);margin-top:10px}.archive-feature .feature-meta{font-size:.82rem;font-weight:650;color:var(--medio)}
.archive-tools{display:flex;align-items:end;justify-content:space-between;gap:24px;margin:34px 0 24px}.archive-tools h2{font-size:1.45rem;margin:0 0 4px}.archive-tools p{font-size:.82rem;margin:0;color:var(--medio)}.archive-controls{display:flex;gap:14px;align-items:end;flex-wrap:wrap}.archive-controls label{display:grid;gap:5px;font-size:.74rem;font-weight:700;color:var(--medio)}.archive-controls input,.archive-controls select{height:40px;background:#fff;border:1px solid #CCD6E2;border-radius:4px;padding:8px 10px;color:var(--texto);max-width:100%;min-width:0}.archive-controls input{width:250px}.archive-controls input:focus,.archive-controls select:focus{outline:2px solid var(--azul);outline-offset:1px}.archive-empty{padding:32px 0;color:var(--medio)}
.archive-footer{background:#F5F7FA;border-top:1px solid var(--linea);padding:24px 28px}.archive-footer-inner{max-width:1224px;margin:auto;display:flex;gap:24px;justify-content:space-between;align-items:center;flex-wrap:wrap;font-size:.82rem;color:var(--medio)}.archive-footer-logos{display:flex;gap:20px;align-items:center}.archive-footer-logos img{max-height:38px;width:auto}.archive-footer a:hover{color:var(--azul)}
@media(max-width:1060px){.archive-mast-inner{align-items:start;flex-wrap:wrap}.archive-mast nav{padding-top:6px}.archive-tools{align-items:start;flex-direction:column}.archive-controls{width:100%}.archive-controls label:first-child{flex:1}.archive-controls input{width:100%}}
@media(max-width:760px){.archive-main{padding:28px 16px 50px}.archive-mast-inner{padding:16px;gap:14px}.archive-mast img{height:46px}.archive-mast nav{font-size:.8rem;gap:10px 18px}.archive-heading h1{font-size:1.85rem}.archive-feature{grid-template-columns:minmax(0,1fr);gap:20px;padding:24px 0}.archive-feature h2{font-size:1.5rem}.archive-controls{display:grid;grid-template-columns:minmax(0,1fr)}.archive-controls input,.archive-controls select{width:100%}.archive-footer{padding:22px 16px}}
'''

SEARCH_JS = '''
(function(){
 var search=document.getElementById('archive-search'),kind=document.getElementById('archive-kind'),count=document.getElementById('archive-count');
 function normalize(s){return s.toLocaleLowerCase('es').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');}
 function filter(){
  var terms=normalize(search.value.trim()).split(/\\s+/).filter(Boolean),total=0;
  document.querySelectorAll('.catalogue-year').forEach(function(group){
   var visible=0;group.querySelectorAll('.catalogue-row').forEach(function(row){
    var text=normalize(row.textContent);row.hidden=!!kind.value&&kind.value!==row.dataset.kind;
    row.hidden=row.hidden||!terms.every(function(term){return text.indexOf(term)!==-1;});if(!row.hidden){visible++;total++;}
   });group.hidden=!visible;group.querySelector('.catalogue-year-heading>span').textContent=visible+(visible===1?' publicación':' publicaciones');
  });count.textContent=total+(total===1?' publicación':' publicaciones');document.getElementById('archive-empty').hidden=!!total;
 }
 search.addEventListener('input',filter);kind.addEventListener('change',filter);
 if(location.hash==='#especial'||location.hash==='#boletin')kind.value=location.hash.slice(1);filter();
})();
'''


def render_index(editions, site):
    editions = ordered(visible(editions, site))
    stats = counts(editions)
    newest = next(ed for ed in editions if ed.get('tipo') != 'especial')
    title = escape(headline(newest))
    theme_label = escape(theme(newest)[0])
    summary = escape(RESUMEN_TARJETA.get(newest['id'], newest.get('resumen', '')))
    stats_html = (f'<p class="catalogue-summary"><span><strong>{stats["publications"]}</strong> publicaciones</span>'
                  f'<span><strong>{stats["editions"]}</strong> ediciones numeradas</span>'
                  f'<span><strong>{stats["with_tables"]}</strong> publicaciones con tablas</span>'
                  f'<span><strong>{stats["tables"]}</strong> tablas · <strong>{thousands(stats["rows"])}</strong> filas de datos</span></p>')
    return f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Boletines BisCoM — Observamed STAR</title><meta name="robots" content="noindex, nofollow"/>
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml"/>
<style>{PAGE_CSS}{ROW_CSS}{VIEWER_CSS}</style></head><body>
<header class="archive-mast"><div class="archive-mast-inner"><a href="../index.html"><img src="../img/marca.svg" alt="Observamed STAR"/></a>
<nav aria-label="Navegación principal"><a href="../index.html">Inicio</a><a href="../sentencia.html" style="color:#8B1E3F">La sentencia</a><a href="../buscador.html">Buscar medicamentos</a><a href="../glosario.html">Glosario</a></nav></div></header>
<main class="archive-main"><div class="archive-heading"><div class="archive-id"><img src="../img/logo-biscom.jpg" alt="Boletín Informática y Salud · Boletín BisCoM y del Consumidor de Medicamentos"/><div><h1>Boletines BisCoM</h1><p>Observatorio del Medicamento · Dr. Óscar Andía</p><p class="archive-issn"><b>ISSN-0121-4675</b> · <b>Res.Min.Gobierno 0036/91</b> · Publicado semanalmente desde 1991 · 36 años</p></div></div>{stats_html}{sentencia_ribbon()}</div>
<section class="archive-feature" aria-labelledby="feature-title">{media(newest, site)}<div><p class="archive-kicker">Última publicación · {escape(newest['etiqueta'])}</p>
<span class="catalogue-topic">{theme_label}</span><h2 id="feature-title"><a href="{escape(newest['url'])}">{title}</a></h2>
<p>{summary}</p><p class="feature-meta">{escape(newest['fecha'])} · {newest.get('tablas') or 0} tablas · {thousands(newest.get('filas') or 0)} filas</p>
<a class="read-edition" href="{escape(newest['url'])}">Leer el boletín <span aria-hidden="true">→</span></a></div></section>
<section aria-labelledby="archive-title"><div class="archive-tools"><div><h2 id="archive-title">Archivo completo</h2><p id="archive-count" aria-live="polite">{stats['publications']} publicaciones</p></div>
<div class="archive-controls"><label for="archive-search">Buscar en el archivo<input id="archive-search" type="search" placeholder="Título, tema o número"/></label>
<label for="archive-kind">Publicación<select id="archive-kind"><option value="">Todas las publicaciones</option><option value="boletin">Boletines</option><option value="especial">Informes especiales</option></select></label></div></div>
{archive_rows(editions)}<p class="archive-empty" id="archive-empty" hidden>No hay publicaciones que coincidan.</p></section></main>
<footer class="archive-footer"><div class="archive-footer-inner"><span>Observamed STAR · Boletín Informática y Salud</span><div class="archive-footer-logos">
<a href="https://www.colmedcundibogota.com/boletin-salud-al-dia-no-36/" target="_blank" rel="noopener"><img src="../img/cmcb.png" alt="Colegio Médico de Cundinamarca y Bogotá"/></a>
<a href="https://fundacionelmonitordelasalud.org/" target="_blank" rel="noopener"><img src="../img/monitor.png" alt="Fundación El Monitor de la Salud"/></a></div><a href="../index.html">Volver a Inicio →</a></div></footer>
{MODAL}<script>{VIEWER_JS}</script><script>{SEARCH_JS}</script></body></html>'''


def write_index(root):
    root = pathlib.Path(root)
    editions = json.loads((root / 'agentes/ediciones.json').read_text(encoding='utf-8'))['ediciones']
    page = render_index(editions, root / 'prototipo')
    (root / 'prototipo/boletines/index.html').write_text(page, encoding='utf-8')
