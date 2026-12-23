# Observamed · Sistema de Medios de la Fundación Observamed STAR

Sitio del Observatorio del Medicamento (Boletín BisCoM), en vivo en
https://www.med-informatica.net/BisCoM/index.html. Lo sube por FTP el equipo del Dr. Andía desde un zip.

## Carpetas
- `prototipo/` — el sitio estático completo (lo que va al servidor, carpeta `/BisCoM/`).
- `portada/` — generadores en Python (portada, temas, revista, franja de logos, estilo editorial…).
- `agentes/` — datos: `temas.json` (el primero visible = Tema de la semana), `ediciones.json`,
  `del-doctor/<fecha-tema>/` (material del doctor + `meta.json`), glosario, sentencia, traducciones, logo.
- `bin/` — comandos `obs-*` (obs-material, obs-ingles, obs-armar, obs-tablas…).

Rutas: los scripts usan la raíz del repo. Para otra ubicación: `export OBS_ROOT=/ruta/al/proyecto`.
Chrome: se busca solo; si no, `export CHROME_BIN=/ruta/a/chrome`.

## Dependencias
- Python 3.10+ con `pillow`, `pymupdf`, `fonttools` (`pip install pillow pymupdf fonttools`).
- Google Chrome o Chromium (headless) para PDF, capturas e infografías.
- `obs-ingles`, `obs-investigador`, `obs-glosario-nuevos` llaman a la CLI de Claude; `obs-fotos-revista` a Codex.

## Orden de armado (desde la raíz del repo)
```sh
bin/obs-material                 # material nuevo de agentes/del-doctor (--solo-paginas: sin reconvertir imágenes)
python3 portada/hacer-portada.py
python3 portada/hacer-sentencia.py
python3 portada/hacer-revista.py # sin argumentos solo refresca; revista nueva: --borrador notas.md --sin-marca
python3 portada/franja-boletines.py
python3 portada/estilo-editorial.py
python3 portada/hacer-tema.py
python3 portada/hacer-ejes.py
python3 portada/franja-boletines.py
python3 portada/estilo-editorial.py
bin/obs-ingles
python3 portada/estilo-editorial.py
```
Logo, banner y favicon: `python3 agentes/logo/hacer-logo.py`.

## Zip para el servidor (solo lo que cambió, por hash)
```sh
(cd prototipo && find . -type f -exec shasum {} + | sort -k2) > /tmp/antes.sha
# … cambios y orden de armado …
(cd prototipo && find . -type f -exec shasum {} + | sort -k2) > /tmp/despues.sha
diff <(awk '{print $2,$1}' /tmp/antes.sha) <(awk '{print $2,$1}' /tmp/despues.sha) | grep '^>' | awk '{print $2}' \
  | sed 's|^\./||' | grep -v -x -e 404.html -e img/logo-fundacion.jpg > /tmp/lista.txt
(cd prototipo && zip -q -X ../BisCoM-cambios-AAAA-MM-DD.zip -@ < /tmp/lista.txt)
```
Nunca con `find -newer`. No incluir `404.html` ni `img/logo-fundacion.jpg` (los del servidor los ajustó el doctor).

## Reglas
- Textos y cifras salen solo del material del doctor; se cotejan literalmente.
- Se escribe MedInfo<em>Grafía</em>.
- Nada se publica sin el visto bueno.
