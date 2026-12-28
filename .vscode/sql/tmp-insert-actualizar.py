from pathlib import Path

p = Path(r"C:\Users\Andres\Source\Bc\MallaWaweBc270\src\pages\ListaIntercambios.al")
text = p.read_text(encoding="utf-8")
needle = """    PROCEDURE FiltroFecha(Desde: Date; Hast: Date);
    BEGIN
        Rec.SETRANGE("Date Filter", Desde, Hast);
    END;
"""
insert = needle + """
    procedure ActualizarDiario()
    begin
        Rec.SetRange("Date Filter", DMY2Date(1, 1, 2012), DMY2Date(31, 12, 2028));
        Calcular('', true);
    end;
"""
if needle not in text:
    raise SystemExit("needle missing")
if "procedure ActualizarDiario()" in text:
    print("already present")
else:
    text = text.replace(needle, insert, 1)
    p.write_text(text, encoding="utf-8")
    print("inserted", text.count("procedure ActualizarDiario()"))
