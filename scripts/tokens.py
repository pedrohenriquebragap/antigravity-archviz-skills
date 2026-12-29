"""Compare o texto do plugin com uma versão local do Git usando o200k_base."""

import argparse
import subprocess
from pathlib import Path

import tiktoken

root = Path(__file__).resolve().parents[1]
enc = tiktoken.get_encoding("o200k_base")


def count(text):
    return len(enc.encode_ordinary(text))


def report(ref=None):
    def read(path):
        if ref is None:
            return (root / path).read_text(encoding="utf8")
        return subprocess.check_output(
            ["git", "show", f"{ref}:{path}"], cwd=root
        ).decode()

    paths = (
        subprocess.check_output(["git", "ls-tree", "-r", "--name-only", ref], cwd=root)
        .decode()
        .splitlines()
        if ref
        else [p.relative_to(root).as_posix() for p in root.rglob("*.md")]
    )
    bodies = {
        Path(f).parent.name: read(f)
        for f in paths
        if f.startswith("skills/") and f.endswith("/SKILL.md")
    }
    always = count(read("rules/AGENTS.md")) if "rules/AGENTS.md" in paths else 0
    meta = sum(count(s.split("---")[1]) for s in bodies.values())
    sizes = {k: count(v) for k, v in bodies.items()}
    print(ref or "local", "regra", always, "metadados", meta, "soma", always + meta)
    print(sizes)
    for label, names in [
        ("móvel", ["mobiliario", "conexao"]),
        ("ambiente", [k for k in sizes if k not in ("maquete", "mobiliario")]),
        ("todas", list(sizes)),
    ]:
        print(label, always + sum(sizes[k] for k in names))
    if "references/protocolo.md" in paths:
        extra = count(read("references/protocolo.md"))
        print(
            "protocolo",
            extra,
            "ambiente com protocolo",
            always
            + extra
            + sum(v for k, v in sizes.items() if k not in ("maquete", "mobiliario")),
        )
    if not ref:
        print("Referências individuais")
        for path in sorted((root / "references").rglob("*.md")):
            print(path.name, count(path.read_text(encoding="utf8")))
        print("MEMORIA.md", count(read("MEMORIA.md")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Revisão Git anterior para comparação")
    parser.add_argument("--log", type=Path, help="Log do teste com ARCHVIZ_BENCH=1")
    args = parser.parse_args()
    if args.base:
        report(args.base)
    report()
    if args.log:
        for line in args.log.read_text(encoding="utf8").splitlines():
            if line.startswith("BENCH "):
                _, name, body = line.split(" ", 2)
                print(name, count(body))
