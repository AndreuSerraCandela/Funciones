# -*- coding: utf-8 -*-
from pathlib import Path
import json
import pyodbc
import urllib.parse
import urllib.request

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")

def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env

e = load_env()
cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
    f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60)
cur = cn.cursor()
cur.execute("""
SELECT [Tipo], [Ruta Imagenes]
FROM [Malla Publicidad$Tipo Recurso$7a7d3479-e693-4f3d-8336-aac424523182]
WHERE [Tipo] IN ('OPI', 'VALLA')
""")
rutas = {}
print("=== rutas")
for r in cur.fetchall():
    print(r[0], repr(r[1]))
    rutas[r[0]] = r[1] or ""
cn.close()

samples = [("OPI", "18-01006-01"), ("VALLA", "01-02014-01")]
for tipo, no in samples:
    ruta = rutas.get(tipo, "")
    path = (ruta[5:] if len(ruta) >= 6 else ruta) + "\\" + no + ".jpg"
    url = "http://192.168.10.226:8089/file?filepath=" + urllib.parse.quote(path)
    print("GET", path)
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            body = resp.read()
            print(" status", resp.status, "bytes", len(body))
            if body[:1] == b"{":
                data = json.loads(body.decode("utf-8"))
                print(" keys", list(data)[:6], "base64", len(data.get("base64") or ""))
            else:
                print(" start", body[:30])
    except Exception as ex:
        print(" error", type(ex).__name__, ex)

url = "http://192.168.10.226:8089/map.png?lat=39.5696&lon=2.6502"
print("GET", url)
try:
    with urllib.request.urlopen(url, timeout=10) as resp:
        body = resp.read(60)
        print(" status", resp.status, resp.headers.get("Content-Type"), body[:20])
except Exception as ex:
    print(" error", type(ex).__name__, ex)
