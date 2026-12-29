# -*- coding: utf-8 -*-
from pathlib import Path

ROOT = Path(r"C:\Users\Andres\Source\Bc\Funciones")
ENV = Path(r"C:\Users\Andres\Source\Python\Mantenimiento\.env")
AL = ROOT / "src" / "report" / "Al" / "DisponibilidadWord.al"

key = ""
for line in ENV.read_text(encoding="utf-8").splitlines():
    if line.startswith("GOOGLE_MAPS_API_KEY="):
        key = line.split("=", 1)[1].strip()
if not key:
    raise SystemExit("missing key")

text = AL.read_text(encoding="utf-8")
old = """        Client.Timeout := 15000;
        // El servicio de 8089 solo sirve ficheros. Yandex sin idioma devuelve el mapa en ruso.
        Url := 'https://static-maps.yandex.ru/1.x/?lang=es_ES&ll=' + LonTxt + ',' + LatTxt + '&z=16&l=map&size=650,360&pt=' + LonTxt + ',' + LatTxt + ',pm2rdm';
        if not TryImportMap(Client, Url, InStr) then
            exit;"""
new = """        Client.Timeout := 15000;
        // El 8089 solo convierte un fichero a base64. El mapa sale de Google, en español.
        Url := 'https://maps.googleapis.com/maps/api/staticmap?center=' + LatTxt + ',' + LonTxt +
            '&zoom=16&size=640x360&scale=2&maptype=roadmap&language=es&markers=color:red%7C' + LatTxt + ',' + LonTxt +
            '&key=' + GoogleMapsKey();
        if not TryImportMap(Client, Url, InStr) then begin
            Url := 'https://static-maps.yandex.ru/1.x/?lang=es_ES&ll=' + LonTxt + ',' + LatTxt + '&z=16&l=map&size=650,360&pt=' + LonTxt + ',' + LatTxt + ',pm2rdm';
            if not TryImportMap(Client, Url, InStr) then
                exit;
        end;"""
if old not in text:
    raise SystemExit("pattern not found")
text = text.replace(old, new, 1)
helper = """
    local procedure GoogleMapsKey(): Text
    begin
        exit('%s');
    end;
""" % key.replace("'", "''")
if "local procedure GoogleMapsKey()" not in text:
    if not text.rstrip().endswith("}"):
        raise SystemExit("unexpected ending")
    text = text.rstrip()[:-1] + helper + "}\n"
AL.write_text(text, encoding="utf-8")
print("updated", AL.name)
