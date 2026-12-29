"""Crie atalhos do Archviz no projeto aberto no Antigravity."""

import argparse
from pathlib import Path

COMMANDS = {
    "projeto": "Conduzir ou retomar o ciclo completo de arquitetura no Blender.",
    "spec": "Definir cotas, vistas e critérios de entrega no Blender.",
    "plan": "Planejar a modelagem e os testes da cena.",
    "build": "Modelar e validar as medidas no Blender.",
    "lookdev": "Ajustar materiais, fotografia e luz no Blender.",
    "review": "Auditar a cena e revisar as imagens.",
    "render": "Renderizar e conferir a entrega final.",
}


def shortcut(key):
    name = f"archviz-{key}"
    desc = COMMANDS[key]
    target = f"skills/{key}/SKILL.md"
    return f"""---
name: {name}
description: {desc}
---

Leia e siga `~/.gemini/config/plugins/archviz/{target}` no diretório pessoal do usuário.
Resolva links e scripts a partir do plugin instalado. Aplique o pedido à pasta de trabalho atual.
Se o arquivo estiver ausente, informe que é preciso instalar o plugin archviz.
"""


def command(project, key):
    path = project / ".agents" / "skills" / f"archviz-{key}" / "SKILL.md"
    try:
        if path.is_file() and path.read_text(encoding="utf8") == shortcut(key):
            return f"/archviz-{key}"
    except (OSError, UnicodeError):
        pass
    return f"/archviz:{key}"


def install(project, remove=False):
    project = Path(project).expanduser().resolve(strict=True)
    root = project / ".agents" / "skills"
    plugin = Path.home() / ".gemini/config/plugins/archviz"
    if not project.is_dir() or root.is_symlink() or root.parent.is_symlink():
        raise ValueError("Use uma pasta de projeto local sem links em .agents/skills.")
    pending = []
    for key in COMMANDS:
        name = f"archviz-{key}"
        path = root / name / "SKILL.md"
        target = f"skills/{key}/SKILL.md"
        if not remove and not (plugin / target).is_file():
            raise FileNotFoundError(
                f"Instale o plugin archviz antes. Ausente: {plugin / target}"
            )
        body = shortcut(key)
        if (
            path.is_symlink()
            or path.parent.is_symlink()
            or (path.exists() and path.read_text(encoding="utf8") != body)
            or (path.parent.exists() and not path.exists())
        ):
            raise FileExistsError(f"Atalho existente preservado: {path.parent}")
        pending.append((path, body))
    for path, body in pending:
        if remove:
            if path.exists():
                path.unlink()
                if not any(path.parent.iterdir()):
                    path.parent.rmdir()
        elif not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf8") as file:
                file.write(body)
        print(f"/{path.parent.name}", "removido" if remove else "disponível no projeto")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", help="Raiz do projeto de arquitetura")
    parser.add_argument(
        "--remover",
        action="store_true",
        help="Retirar os atalhos sem alterações locais",
    )
    args = parser.parse_args()
    install(args.pasta, args.remover)
