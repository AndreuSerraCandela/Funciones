"""Envía correo a janaya@malla.es para verificar fecha de factura FC26-00100."""
from __future__ import annotations

import os
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

ENV_CANDIDATES = [
    Path(r"C:\Users\Andres\Source\Python\AutoCursor\.env"),
    Path(os.environ.get("USERPROFILE", "")) / ".cursor" / "secrets" / "autocursor.env",
]

TO = "janaya@malla.es"
SUBJECT = "Verificar fecha factura compra FC26-00100 (Malla de serv. técnicos)"

BODY = """Hola Janaya,

Te escribo desde AutoCursor para que verifiques una corrección pendiente en Business Central.

Documento
- Factura de compra registrada: FC26-00100
- Empresa: Malla de serv. técnicos
- Proveedor: REGISTRO MERCANTIL DE MALLORCA, C.B. (DEPFIR5/2026/15124)

Situación actual
- Fecha documento (emisión) en cabecera: 15/12/2026
- Fecha registro (Posting): 15/12/2026 (no se cambiaría)
- En movimientos (proveedor/IVA/contabilidad) aparece Document Date 21/12/2026 (desalineado)
- SII: no reportada (Reportado SII = 0, sin upload)

Corrección propuesta
- Fecha documento (emisión) y VAT Reporting Date → 05/08/2026
- Sin cambiar Posting Date, vencimiento ni movimientos de recurso/retención

¿Puedes confirmar si la fecha correcta de emisión del documento es el 05/08/2026?
Cuando confirmes, aplicaremos el cambio en BC.

Gracias,
AutoCursor (Grupo Malla)
"""


def load_env(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def main() -> int:
    env_path = next((p for p in ENV_CANDIDATES if p.is_file()), None)
    if env_path is None:
        print("ERROR: no se encontró .env SMTP de AutoCursor", file=sys.stderr)
        return 1

    env = load_env(env_path)
    host = env.get("SMTP_HOST", "")
    port = int(env.get("SMTP_PORT", "465") or "465")
    security = (env.get("SMTP_SECURITY") or "ssl").strip().lower()
    mail_from = env.get("SMTP_FROM", "")
    username = env.get("SMTP_USERNAME", "")
    password = env.get("SMTP_PASSWORD", "")

    if not host or not mail_from:
        print("ERROR: SMTP_HOST/SMTP_FROM incompletos", file=sys.stderr)
        return 1

    msg = EmailMessage()
    msg["From"] = mail_from
    msg["To"] = TO
    msg["Subject"] = SUBJECT
    msg.set_content(BODY)

    ssl_context = ssl.create_default_context()
    address = (host, port)
    if security == "ssl":
        client = smtplib.SMTP_SSL(*address, timeout=30, context=ssl_context)
    else:
        client = smtplib.SMTP(*address, timeout=30)
    try:
        if security == "starttls":
            client.starttls(context=ssl_context)
        if username:
            client.login(username, password)
        client.send_message(msg)
    finally:
        client.close()

    print(f"OK: correo enviado a {TO}")
    print(f"Asunto: {SUBJECT}")
    print(f"From: {mail_from} via {host}:{port}/{security}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
