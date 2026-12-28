# -*- coding: utf-8 -*-
import json
import urllib.request
from pathlib import Path

vals = {}
for raw in Path(r"C:\Users\Andres\.cursor\secrets\mybelic.env").read_text(encoding="utf-8").splitlines():
    line = raw.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    vals[k.strip()] = v.strip()

url = vals["MYBELIC_API_URL"].rstrip("/") + "/api/v1/admin/customers/" + vals["MYBELIC_CUSTOMER_ID"] + "/tasks"
req = urllib.request.Request(url, headers={"X-MyBeLic-Token": vals["MYBELIC_API_TOKEN"]})
with urllib.request.urlopen(req, timeout=60) as resp:
    data = json.loads(resp.read().decode("utf-8"))

for item in data["items"]:
    created = str(item.get("created_at") or "")
    key = str(item.get("app_key") or "") + " " + str(item.get("app_name") or "") + " " + str(item.get("version") or "")
    blob = json.dumps(item, ensure_ascii=False)
    if "1.0.5.78" in blob or created.startswith("2026-12-28"):
        print(
            item.get("action"),
            item.get("status"),
            item.get("app_key") or item.get("app_name"),
            item.get("version"),
            item.get("run_at"),
            item.get("immediate"),
            item.get("result_message") or item.get("error_message") or "",
        )
