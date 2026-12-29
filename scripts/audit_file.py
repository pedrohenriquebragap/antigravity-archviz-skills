"""Em Blender background, vincula a auditoria ao arquivo aberto e grava JSON novo."""

import hashlib
import json
import runpy
import sys
from pathlib import Path

import bpy

if not bpy.app.background or not bpy.data.filepath or "--" not in sys.argv:
    raise RuntimeError(
        "Use blender -b --factory-startup cena.blend --python-exit-code 1 -P scripts/audit_file.py -- saida.json"
    )
target = Path(sys.argv[sys.argv.index("--") + 1])
source = Path(bpy.data.filepath)
script = Path(__file__).resolve().parents[1] / "skills/revisao/scripts/auditoria.py"
audit = runpy.run_path(str(script))["auditar"]
result = audit(bpy.context.scene, 30)
digest = hashlib.sha256()
with source.open("rb") as f:
    for chunk in iter(lambda: f.read(1048576), b""):
        digest.update(chunk)
result["blend_sha256"] = digest.hexdigest()
result["motor"] = bpy.context.scene.render.engine
with target.open("x", encoding="utf8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("Relatório salvo", target.name, "avisos", result["total"])
