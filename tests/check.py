"""Verificações locais sem Blender, rede ou dependências externas."""

import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "plugin.json").read_text())
assert (root / manifest["logo"]).is_file()
expected = {
    "projeto",
    "spec",
    "plan",
    "build",
    "lookdev",
    "review",
    "render",
    "conexao",
    "arquitetura",
    "maquete",
    "mobiliario",
    "materiais",
    "fotografia",
    "revisao",
}
skills = list(root.glob("skills/*/SKILL.md"))
assert {f.parent.name for f in skills} == expected
for file in skills:
    meta, body = file.read_text().split("---\n")[1:]
    headers = dict(line.split(": ", 1) for line in meta.splitlines())
    assert headers["name"] == file.parent.name and headers["description"]
    if file.parent.name != "conexao":
        assert "../conexao/SKILL.md" in body
for file in root.rglob("*.md"):
    for link in re.findall(r"\]\(([^)]+)\)", file.read_text()):
        if not link.startswith(("https://", "#")):
            assert (file.parent / link.split("#")[0]).is_file(), link
for file in root.rglob("*.py"):
    compile(file.read_text(), str(file), "exec")


assert (root / "rules/AGENTS.md").is_file()
assert (root / "templates/GEMINI.md").is_file()
assert manifest["version"] == "3.0.0"
print("OK — manifesto, regra nativa, 14 skills, caminhos locais e sintaxe Python")
