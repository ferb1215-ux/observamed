"""Turno de los agentes de Observamed (versión Python de obs-turno.sh: mismo candado agentes/.turno)."""
import os as _os, pathlib as _pl  # OBS_ROOT: project root (env var, else this repo, else the Mac folder)
_HERE = _pl.Path(__file__).resolve().parent
OBS_ROOT = _os.environ.get("OBS_ROOT") or (str(_HERE.parent) if (_HERE.parent / "prototipo").is_dir() else _os.path.expanduser("~/Documents/Claude/Projects/Observamed"))
import os, time, shutil, atexit, sys
TURNO = os.path.join(OBS_ROOT, "agentes/.turno")
def tomar(quien, max_espera=1800):
    espera = 0
    while True:
        try:
            os.mkdir(TURNO); break
        except FileExistsError:
            try: pid = int(open(f"{TURNO}/pid").read().strip())
            except Exception: pid = None
            vivo = False
            if pid:
                try: os.kill(pid, 0); vivo = True
                except OSError: vivo = False
            if not vivo and espera > 5:
                shutil.rmtree(TURNO, ignore_errors=True); continue
            if espera == 0:
                try: print("⏳ esperando turno: está trabajando", open(f"{TURNO}/quien").read().strip())
                except Exception: pass
            time.sleep(5); espera += 5
            if espera >= max_espera: sys.exit("❌ 30 min esperando turno; no hago nada")
    open(f"{TURNO}/pid", "w").write(str(os.getpid())); open(f"{TURNO}/quien", "w").write(quien)
    atexit.register(soltar)
def soltar():
    try:
        if open(f"{TURNO}/pid").read().strip() == str(os.getpid()): shutil.rmtree(TURNO, ignore_errors=True)
    except Exception: pass
