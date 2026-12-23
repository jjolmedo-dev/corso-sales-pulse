"""Cortes de Dexter por inactividad (Jon, 23 dic 2026). Lo corre GitHub Actions cada día y después de cada publicación.
Lee la lista de cortes del Apps Script (solo nombres cifrados con SHA-256) y deja en blanco la entrada de contraseña de esa
persona en su Dexter (W[j] = null). La entrada de "acceso desactivado" (R[j]) se queda: con su clave solo ve el aviso.
Si la lista no se puede leer, no toca nada. La llave maestra nunca se corta."""
import hashlib, json, pathlib, re, sys, urllib.request
URL = "https://script.google.com/macros/s/AKfycbzMNRDh2MgtPS1G2daFG8-uMvtUw0_I39-UY9Tdsm3BrmC8SRyT3nMgbNi361WPd_Fj/exec"
try:
    j = json.load(urllib.request.urlopen(URL + "?c=1", timeout=60))
    assert j.get("ok") is True and isinstance(j.get("c"), list)
except Exception as e:
    print("Sin lista de cortes, no se toca nada:", e); sys.exit(0)
C = set(j["c"]); cambios = 0
for f in sorted(pathlib.Path(".").glob("hub*.html")):
    s = f.read_text(encoding="utf-8")
    iw, iq = s.find("const W="), s.find("const Q=")
    if iw < 0 or iq < 0 or s.startswith("null", iq + 8): continue
    dec = json.JSONDecoder(); W, fw = dec.raw_decode(s, iw + 8); Q, _ = dec.raw_decode(s, iq + 8); n = 0
    for k, q in enumerate(Q):
        if q and q.get("n") != "Jonathan" and k < len(W) and W[k] is not None and hashlib.sha256(("dexter-corte:" + q["n"].lower()).encode()).hexdigest() in C:
            W[k] = None; n += 1; print("Corte aplicado en", f.name)
    if n:
        f.write_text(s[:iw + 8] + json.dumps(W) + s[fw:], encoding="utf-8"); cambios += n
print("Cortes aplicados:", cambios)
