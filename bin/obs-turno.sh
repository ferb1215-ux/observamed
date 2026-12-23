# =====================================================================
OBS_ROOT="${OBS_ROOT:-$(d="$(cd "$(dirname "$0")/.." && pwd)"; [ -d "$d/prototipo" ] && echo "$d" || echo "$HOME/Documents/Claude/Projects/Observamed")}"  # project root
OBS_BIN="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
#  obs-turno.sh — el "turno" de los agentes de Observamed.
#  Un solo agente escribe en el sitio a la vez: el que llega espera su
#  turno (hasta 30 min) y, si el anterior se murió, recupera el turno.
#  Uso en bash:  source obs-turno.sh ; tomar_turno "nombre" || exit 1 ; … ; soltar_turno
# =====================================================================
TURNO="$OBS_ROOT/agentes/.turno"
tomar_turno() {
  local quien="$1" espera=0
  while ! mkdir "$TURNO" 2>/dev/null; do
    local pid; pid=$(cat "$TURNO/pid" 2>/dev/null || echo "")
    if [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null; then   # el dueño ya no existe
      rm -rf "$TURNO"; continue
    fi
    [ $espera -eq 0 ] && echo "⏳ esperando turno: está trabajando $(cat "$TURNO/quien" 2>/dev/null)"
    sleep 10; espera=$((espera + 10))
    [ $espera -ge 1800 ] && { echo "❌ 30 min esperando turno; no hago nada"; return 1; }
  done
  echo $$ > "$TURNO/pid"; echo "$quien" > "$TURNO/quien"
  trap 'rm -rf "$TURNO"' EXIT
}
soltar_turno() { rm -rf "$TURNO"; trap - EXIT; }
