# -*- coding: utf-8 -*-
import json
import os
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\Andres\Source\Python\Informespy")
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

for raw in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    line = raw.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    key, value = line.split("=", 1)
    os.environ.setdefault(key.strip(), value.strip().strip("'"))

from informespy.generic.definition import ReportDefinition
from informespy.generic.storage import ReportRepository

definition = ReportDefinition.from_dict(
    json.loads((ROOT / "data" / "report_definitions" / "2103_resumen-intercambio.json").read_text(encoding="utf-8"))
)
definition.validate()
repo = ReportRepository.from_env()
existing = repo.get_definition(definition.id)
repo.save_definition(definition)
print("saved", definition.id, definition.name, "existed" if existing else "new")
