"""Memória de decisões por pasta de projeto. Usa apenas a biblioteca padrão."""

import argparse
import json
import os
import tempfile
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "templates/project-state.json"


def folder(project):
    root = Path(project).resolve(strict=True)
    directory = root / ".archviz"
    if not root.is_dir() or directory.is_symlink():
        raise ValueError("Diretório de projeto inválido")
    return directory


def validate(data):
    template = json.loads(TEMPLATE.read_text(encoding="utf8"))
    if not isinstance(data, dict) or data.keys() != template.keys():
        raise ValueError("Campos inesperados")
    if any(type(data[k]) is not type(v) for k, v in template.items()):
        raise ValueError("Tipo inválido")
    if data["schema"] != 1 or data["revisao"] < 0 or not data["projeto"].strip():
        raise ValueError("Identificação ou revisão inválida")
    for k in ("decisoes", "pendencias"):
        if any(not isinstance(v, str) for v in data[k]):
            raise ValueError(k)
    if any(
        type(v) not in (int, float) or not -1e9 < v < 1e9
        for v in data["cotas_mm"].values()
    ):
        raise ValueError("Cota inválida")
    if len(json.dumps(data, ensure_ascii=False)) > 2400:
        raise ValueError("Resuma o estado em até 2400 caracteres")
    return data


def read(directory):
    path = directory / "project-state.json"
    if path.is_symlink():
        raise ValueError("Estado não pode ser um link")
    return validate(json.loads(path.read_text(encoding="utf8")))


def save(directory, name, revision=None, patch=None):
    directory.mkdir(mode=0o700, exist_ok=True)
    dest = directory / "project-state.json"
    lock = directory / "state.lock"
    with lock.open("x"):
        try:
            if revision is None:
                if dest.exists() or dest.is_symlink():
                    raise FileExistsError(dest)
                data = json.loads(TEMPLATE.read_text(encoding="utf8"))
                data["projeto"] = name
            else:
                data = read(directory)
                if data["projeto"] != name or data["revisao"] != revision:
                    raise ValueError("Projeto ou revisão divergente. Releia o estado.")
                editable = {
                    "cena",
                    "cotas_mm",
                    "decisoes",
                    "pendencias",
                    "proxima_acao",
                }
                if (
                    not isinstance(patch, dict)
                    or not patch
                    or not patch.keys() <= editable
                ):
                    raise ValueError("Atualização inválida")
                data.update(patch)
                data["revisao"] += 1
            content = json.dumps(validate(data), ensure_ascii=False, indent=2)
            with tempfile.NamedTemporaryFile(dir=directory, delete=False) as tmp:
                tmp.write(content.encode("utf8"))
            os.replace(tmp.name, dest)
            return data
        finally:
            lock.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta")
    parser.add_argument("acao", choices=["init", "show", "update"])
    parser.add_argument("--nome")
    parser.add_argument("--rev", type=int)
    parser.add_argument("--dados", type=json.loads)
    args = parser.parse_args()
    directory = folder(args.pasta)
    if args.acao == "show":
        result = read(directory)
    elif args.acao == "init" and args.nome:
        result = save(directory, args.nome)
    elif args.acao == "update" and args.nome and args.rev is not None:
        result = save(directory, args.nome, args.rev, args.dados)
    else:
        parser.error("Informe --nome e, para update, --rev e --dados")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
