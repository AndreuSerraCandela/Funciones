# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
GRE = "Grepsa"
MEN = "Menorca de Publicidad, S_A_"


def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(n):
    return "[" + n.replace("]", "]]") + "]"


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()
    npro = f"Nº Proyecto${EXT}"
    ncon = f"Nº Contrato${EXT}"
    tipo = f"Tipo Facturacion${EXT}"
    creada = f"Creada su facturación${EXT}"
    estado = f"Estado${EXT}"
    prod = f"Producción${EXT}"

    sh = f"{GRE}$Sales Header${APP}"
    shx = f"{GRE}$Sales Header${APP}$ext"
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Document Type], h.[Status], h.[Posting Date],
               x.{br(tipo)}, x.{br(creada)}, x.{br(estado)}
        FROM {br(sh)} h
        JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        WHERE RTRIM(h.[No_])='GRC26-00735'
        """
    )
    print("CONTRATO GREPSA")
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    # borradores ya ligados al contrato
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(ISNULL(x.{br(npro)},''))
        FROM {br(sh)} h
        JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(x.{br(ncon)})='GRC26-00735'
        """
    )
    print("BORRADORES GREPSA", cur.fetchall())

    fp = f"{GRE}$Facturas Propuestas${EXT}"
    cur.execute(
        f"""
        SELECT TOP 20 [No_ linea], [Fecha Factura], [Importe sin IVA], RTRIM([No_ Borrador Factura])
        FROM {br(fp)} WHERE RTRIM([No_ Contrato])='GRC26-00735'
        ORDER BY [No_ linea]
        """
    )
    rows = cur.fetchall()
    print("PROPUESTAS", len(rows))
    for r in rows[:8]:
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))
    if len(rows) > 8:
        print("  ...", len(rows))

    # contrato menorca
    shm = f"{MEN}$Sales Header${APP}"
    shmx = f"{MEN}$Sales Header${APP}$ext"
    sl = f"{MEN}$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Status], h.[Posting Date], x.{br(creada)}, x.{br(estado)}, x.{br(tipo)}
        FROM {br(shm)} h
        JOIN {br(shmx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        WHERE RTRIM(h.[No_])='MHC26-00378'
        """
    )
    print("CONTRATO MENORCA")
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    cur.execute(
        f"""
        SELECT [Line No_], [Type], RTRIM([No_]), RTRIM([Description]), [Quantity], [Unit Price], [Line Amount]
        FROM {br(sl)}
        WHERE RTRIM([Document No_])='MHC26-00378' AND [Document Type]=1 AND [Type]<>0
        ORDER BY [Line No_]
        """
    )
    print("LINEAS IMPORTE MENORCA")
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    rt = f"{MEN}$Resource${APP}"
    rx = f"{MEN}$Resource${APP}$ext"
    cur.execute(
        f"""
        SELECT RTRIM(r.[No_]), RTRIM(r.[Name]), e.{br(prod)}
        FROM {br(rt)} r LEFT JOIN {br(rx)} e ON e.[No_]=r.[No_]
        WHERE RTRIM(r.[No_]) IN ('ALQ.VALLAS','ALQ.VALLA','ALQ.OPIS','ALQ.BANDEROLAS','DTO. X VOLUMEN','111080000003')
        """
    )
    print("RECURSOS MENORCA ORIGEN")
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    # existe ME47287 y el maximo ME sin año
    cur.execute(
        f"""
        SELECT TOP 5 RTRIM([No_]) FROM {br(shm)}
        WHERE [Document Type]=2 AND RTRIM([No_]) LIKE 'ME[0-9][0-9][0-9][0-9][0-9]'
          AND RTRIM([No_]) NOT LIKE 'ME2[4-9]%'
        ORDER BY [No_] DESC
        """
    )
    print("VIEJOS ME", [r[0].strip() for r in cur.fetchall()])
    cn.close()


if __name__ == "__main__":
    main()
