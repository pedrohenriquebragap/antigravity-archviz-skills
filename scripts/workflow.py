"""Fluxo Archviz 3. Use status para descobrir a próxima ação."""

import argparse
import hashlib
import json
import math
import os
import tempfile
import zlib
from datetime import datetime, timezone
from pathlib import Path

import atalhos
import audit_config
import state

GATES = {
    "spec": {
        "escopo": "O que modelar e quais vistas entregar?",
        "referencias": "Quais fontes, hipóteses e limites de uso foram confirmados?",
        "escala": "Qual medida fixa a escala e qual tolerância foi acordada?",
        "acabamentos": "Quais materiais e condições de iluminação são esperados?",
    },
    "plan": {
        "componentes": "Quais peças e dependências existem?",
        "colecoes": "Como separar originais, versões e elementos editáveis?",
        "sequencia": "Qual a ordem de execução e o plano de recuperação?",
        "testes": "Como medir os alvos e verificar os contatos e as vistas?",
    },
    "build": {
        "medicao": "Quais objetos, eixos e método de medição foram usados?",
        "geometria": "Como foram verificadas normais, frestas e sobreposições?",
        "apoios": "Quais contatos, folgas e encaixes foram conferidos?",
        "prova": "O que a prova neutra mostra em relação à referência?",
    },
    "lookdev": {
        "pbr": "Como foram conferidos UV, escala, veios e rugosidade?",
        "luz": "Quais fontes e reflexos foram ajustados?",
        "camera": "Quais lente, enquadramento, exposição e gestão de cor?",
        "previa": "O que o render de prova permitiu confirmar?",
    },
    "review": {
        "fidelidade": "Como o resultado se compara às referências e cotas?",
        "detalhes": "Quais contatos e arestas foram inspecionados em detalhe?",
        "imagem": "O que revelam sombra, altas luzes e textura a 100%?",
        "auditoria": "Como foram tratados todos os avisos e conferidas as dependências?",
    },
    "render": {
        "configuracao": "Quais motor, amostras, resolução e parâmetros efetivos?",
        "qualidade": "O que foi conferido nos renders finais abertos?",
        "reabertura": "Qual arquivo foi reaberto e como foram verificadas dependências?",
        "entrega": "Quais vistas, versões, licenças e limites acompanham a entrega?",
    },
}
STAGES = list(GATES)
FILES = {
    "spec": {},
    "plan": {},
    "build": {"modelo": "blend", "neutra": "imagem"},
    "lookdev": {"cena": "blend", "previa": "imagem"},
    "review": {"relatorio": "json"},
    "render": {"final": "blend", "reabertura": "json"},
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return (
        isinstance(value, str)
        and 8 <= len(value.strip()) <= 1000
        and value.strip().lower()
        not in {
            "pendente",
            "a definir",
            "não verificado",
            "nao verificado",
            "preencher",
        }
    )


def number(value):
    return type(value) in (int, float) and math.isfinite(value) and 0 < value <= 1e9


def form(stage, active, project, revision):
    data = {
        "projeto": project,
        "rev": revision,
        "etapa": stage,
        "evidencias": dict.fromkeys(GATES[stage], ""),
        "bloqueios": [],
        "arquivos": dict.fromkeys(FILES[stage], ""),
    }
    if stage == "spec":
        data.update(
            motor_entrega="CYCLES",
            auditoria={},
            cotas_mm={"largura": None, "altura": None},
            tolerancia_mm=None,
            vistas={"principal": [None, None]},
        )
    if stage == "build":
        data["medidas_mm"] = dict.fromkeys(active["spec"]["cotas_mm"])
    if stage == "render":
        data["imagens"] = dict.fromkeys(active["spec"]["vistas"], "")
    return data


def validate(report, stage, active, project, revision):
    require(
        isinstance(report, dict) and report.get("etapa") == stage,
        f"Etapa esperada: {stage}",
    )
    template = form(stage, active, project, revision)
    require(
        report.get("projeto") == project
        and type(report.get("rev")) is int
        and report["rev"] == revision,
        "Projeto ou revisão do formulário divergente. Gere novo modelo.",
    )
    if stage == "spec":
        # Os históricos 3.0 anteriores não contêm os campos opcionais.
        audit_config.motor(report.get("motor_entrega", "CYCLES"))
        audit_config.options(report.get("auditoria", {}))
        for key in ("motor_entrega", "auditoria"):
            if key not in report:
                template.pop(key)
    require(report.keys() == template.keys(), "Campos divergentes. Consulte modelo.")
    notes = report["evidencias"]
    require(
        isinstance(notes, dict) and notes.keys() == GATES[stage].keys(),
        "Critérios incompletos ou desconhecidos",
    )
    for key, value in notes.items():
        require(
            text(value), f"Falta evidência concreta para {key}. {GATES[stage][key]}"
        )
    require(
        len({v.strip().casefold() for v in notes.values()}) == len(notes),
        "Diferencie as evidências",
    )
    require(report["bloqueios"] == [], "Resolva os bloqueios antes de avançar")
    require(
        isinstance(report["arquivos"], dict)
        and report["arquivos"].keys() == FILES[stage].keys(),
        "Arquivos obrigatórios divergentes",
    )
    if stage == "spec":
        dims = report["cotas_mm"]
        require(
            isinstance(dims, dict)
            and len(dims) >= 2
            and all(k.strip() and number(v) for k, v in dims.items()),
            "Informe duas ou mais cotas positivas em mm",
        )
        require(
            number(report["tolerancia_mm"])
            and report["tolerancia_mm"] < min(dims.values()),
            "Confira a tolerância em mm",
        )
        views = report["vistas"]
        require(
            isinstance(views, dict)
            and views
            and all(
                k.strip()
                and isinstance(v, list)
                and len(v) == 2
                and all(type(n) is int and 1 <= n <= 65536 for n in v)
                for k, v in views.items()
            ),
            "Defina cada vista em pixels [largura, altura]",
        )
    if stage == "build":
        spec = active["spec"]
        values = report["medidas_mm"]
        require(
            isinstance(values, dict) and values.keys() == spec["cotas_mm"].keys(),
            "Meça todas as cotas da especificação",
        )
        for key, value in values.items():
            require(
                number(value)
                and abs(value - spec["cotas_mm"][key]) <= spec["tolerancia_mm"],
                f"Cota fora da tolerância: {key}",
            )
    if stage == "render":
        views = report["imagens"]
        require(
            isinstance(views, dict) and views.keys() == active["spec"]["vistas"].keys(),
            "Entregue todas as vistas previstas",
        )


def check_png(stream):
    """Lê em blocos e verifica a integridade sem carregar uma imagem 8K em memória."""
    stream.seek(8)
    image_data = False
    while True:
        header = stream.read(8)
        require(len(header) == 8, "PNG incompleto")
        length = int.from_bytes(header[:4], "big")
        tag = header[4:]
        if tag == b"IDAT" and length:
            image_data = True
        checksum = zlib.crc32(tag)
        remaining = length
        while remaining:
            chunk = stream.read(min(remaining, 1048576))
            require(chunk, "PNG truncado")
            checksum = zlib.crc32(chunk, checksum)
            remaining -= len(chunk)
        require(
            stream.read(4) == checksum.to_bytes(4, "big"), "PNG com dados corrompidos"
        )
        if tag == b"IEND":
            require(
                image_data and not length and not stream.read(1),
                "PNG sem dados ou com final inválido",
            )
            return


def artifact(root, name, kind, expected=None):
    require(
        isinstance(name, str) and name.strip() and not Path(name).is_absolute(),
        "Informe caminho relativo à pasta do projeto",
    )
    path = (root / name).resolve(strict=True)
    require(
        path.is_relative_to(root)
        and path.is_file()
        and not path.is_relative_to(root / ".archviz"),
        "Arquivo externo ou reservado",
    )
    with path.open("rb") as f:
        head = f.read(32)
        require(len(head) == 32, "Arquivo vazio ou incompleto")
        if kind == "blend":
            require(
                path.suffix.lower() == ".blend"
                and head.startswith((b"BLENDER", b"\x28\xb5\x2f\xfd", b"\x1f\x8b")),
                "Esperado arquivo .blend",
            )
        elif kind == "imagem":
            require(
                path.suffix.lower() == ".png"
                and head.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"),
                "Forneça uma prova PNG",
            )
            size = [int.from_bytes(head[i : i + 4], "big") for i in (16, 20)]
            require(
                min(size) > 0 and (expected is None or size == expected),
                f"Resolução de {name}: {size}, esperada {expected}",
            )
            check_png(f)
        else:
            require(path.suffix.lower() == ".json", "Use o relatório JSON de auditoria")
            audit = json.loads(path.read_text(encoding="utf8"))
            require(
                isinstance(audit, dict)
                and audit.get("camera")
                and type(audit.get("malhas")) is int
                and audit["malhas"] > 0
                and type(audit.get("total")) is int
                and audit["total"] == 0
                and audit.get("avisos") == []
                and audit.get("proximo") is None,
                "Auditoria incompleta ou com avisos. Resolva antes de aprovar.",
            )
        f.seek(0)
        digest = hashlib.sha256()
        for chunk in iter(lambda: f.read(1048576), b""):
            digest.update(chunk)
    return path.relative_to(root).as_posix(), digest.hexdigest()


def files(root, report, active, known):
    stage = report["etapa"]
    entries = [
        artifact(root, name, FILES[stage][key])
        for key, name in report["arquivos"].items()
    ]
    for view, name in report.get("imagens", {}).items():
        entries.append(artifact(root, name, "imagem", active["spec"]["vistas"][view]))
    require(len(dict(entries)) == len(entries), "Use um arquivo distinto por vista")
    if stage in ("review", "render"):
        paths = report["arquivos"]
        audit_path = paths["relatorio" if stage == "review" else "reabertura"]
        audit = json.loads((root / audit_path).read_text(encoding="utf8"))
        blend = (
            active["lookdev"]["arquivos"]["cena"]
            if stage == "review"
            else paths["final"]
        )
        target = (root / blend).resolve().relative_to(root).as_posix()
        spec = active["spec"]
        expected = audit_config.motor(spec.get("motor_entrega", "CYCLES"))
        require(
            audit_config.motor(audit.get("motor")) == expected
            and audit_config.motor(audit.get("motor_entrega", audit.get("motor")))
            == expected,
            f"Motor divergente. A especificação exige {expected}.",
        )
        require(
            audit_config.options(audit.get("auditoria", {}))
            == audit_config.options(spec.get("auditoria", {})),
            "Opções da auditoria divergem do spec. Gere o relatório com --spec.",
        )
        require(
            audit.get("blend_sha256") == known.get(target, dict(entries).get(target)),
            "Auditoria não corresponde à cena. Gere novamente com audit_file.py.",
        )
    return dict(entries)


def replay(data):
    require(
        isinstance(data, dict)
        and data.get("versao") == 3
        and isinstance(data.get("historico"), list),
        "Formato de fluxo inválido",
    )
    active = {}
    block = None
    for rev, event in enumerate(data["historico"]):
        op = event["acao"]
        current = STAGES[len(active)] if len(active) < len(STAGES) else None
        stage = event["etapa"]
        require(stage in STAGES, "Etapa desconhecida")
        if op == "voltar":
            require(stage in active and text(event["motivo"]), "Retorno inválido")
            active = {
                k: v for k, v in active.items() if STAGES.index(k) < STAGES.index(stage)
            }
            block = None
        elif op == "bloquear":
            require(
                current == stage and not block and text(event["motivo"]),
                "Bloqueio inválido",
            )
            block = event["motivo"]
        elif op == "resolver":
            require(
                current == stage and block and text(event["motivo"]),
                "Sem bloqueio ou justificativa insuficiente",
            )
            block = None
        elif op == "aprovar":
            require(current == stage and not block, "Etapa fora de ordem ou bloqueada")
            validate(event["relatorio"], stage, active, data["projeto"], rev)
            require(isinstance(event["assinaturas"], dict), "Registro sem assinaturas")
            active[stage] = event["relatorio"]
        else:
            raise ValueError("Ação desconhecida")
    return active, block


def verify(root, data, active):
    approvals = {e["etapa"]: e for e in data["historico"] if e["acao"] == "aprovar"}
    prior = {}
    for stage, report in active.items():
        try:
            hashes = files(root, report, active, prior)
            require(hashes == approvals[stage]["assinaturas"], "Evidência alterada")
            require(
                not prior.keys() & hashes.keys(),
                "Preserve os arquivos das etapas anteriores",
            )
            prior.update(hashes)
        except (ValueError, OSError) as exc:
            raise ValueError(f"Revise {stage} ou volte a essa etapa. {exc}") from exc

    return prior


def status(data, root):
    active, block = replay(data)
    current = STAGES[len(active)] if len(active) < len(STAGES) else None
    return {
        "projeto": data["projeto"],
        "rev": len(data["historico"]),
        "etapa": current,
        "estado": "bloqueado" if block else "em andamento" if current else "concluído",
        "motivo": block,
        "aprovadas": list(active),
        "proximo": "resolver ou voltar"
        if block
        else atalhos.command(root, current)
        if current
        else "entregar arquivos conferidos",
    }


def write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(
            json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False).encode()
        )
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


def run(project, op, rev=None, stage=None, reason=None, report=None, name=None):
    directory = state.folder(project)
    path = directory / "workflow.json"
    root = directory.parent
    require(
        stage is None or op in ("voltar", "consultar", "criterios"),
        "Use --etapa apenas em voltar, consultar ou criterios",
    )
    if op == "iniciar" and not (directory / "project-state.json").exists():
        require(name and name.strip(), "Novo projeto requer --nome")
        require(
            not path.exists() and not path.is_symlink(),
            "Memória ausente. Restaure-a antes de continuar.",
        )
        state.save(directory, name)
    require(directory.is_dir(), "Use iniciar --nome NOME na pasta do projeto")
    lock = directory / "state.lock"
    with lock.open("x") as handle:
        try:
            memory = state.read(directory)
            require(
                name is None or name == memory["projeto"], "Nome diferente da memória"
            )
            require(not path.is_symlink(), "Fluxo não pode ser link")
            if not path.exists():
                require(op == "iniciar", "Use iniciar para integrar a memória 2.0")
                write(
                    path, {"versao": 3, "projeto": memory["projeto"], "historico": []}
                )
            data = json.loads(path.read_text(encoding="utf8"))
            active, block = replay(data)
            require(memory["projeto"] == data["projeto"], "Projeto divergente")
            info = status(data, root)
            current = info["etapa"]
            if op == "historico":
                return data
            if op == "voltar":
                require(stage in active, "Retorne a uma etapa já aprovada")
            else:
                try:
                    known = verify(root, data, active)
                except ValueError as exc:
                    if op in ("iniciar", "status"):
                        return dict(
                            info,
                            estado="evidência inválida",
                            motivo=str(exc),
                            proximo="restaurar arquivo ou voltar",
                        )
                    raise
            if op in ("status", "iniciar"):
                return info
            if op == "consultar":
                require(stage in active, "Etapa sem aprovação vigente")
                return active[stage]
            if op == "modelo":
                require(current is not None, "Ciclo concluído")
                return form(current, active, data["projeto"], info["rev"])
            if op == "criterios":
                return GATES[stage or current] if stage or current else {}
            require(
                type(rev) is int and rev == info["rev"],
                "Revisão desatualizada. Consulte status.",
            )
            event = {
                "acao": op,
                "etapa": stage if op == "voltar" else current,
                "data": datetime.now(timezone.utc).isoformat(),
                "memoria_rev": memory["revisao"],
            }
            if op == "aprovar":
                require(current and not block, "Fluxo bloqueado ou concluído")
                validate(report, current, active, data["projeto"], rev)
                event.update(
                    relatorio=report, assinaturas=files(root, report, active, known)
                )
            else:
                require(text(reason), "Justifique a ação com 8 a 1000 caracteres")
                event["motivo"] = reason
            data["historico"].append(event)
            active, _ = replay(data)
            if op == "voltar":
                verify(root, data, active)
            elif op == "aprovar":
                require(
                    not known.keys() & event["assinaturas"].keys(),
                    "Use arquivos novos por etapa",
                )
            write(path, data)
            return status(data, root)
        finally:
            handle.close()
            lock.unlink(missing_ok=True)


def main():
    cli = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Primeiro acesso
  iniciar --nome NOME   Cria o controle local. Omita --nome para integrar a v2.
  status                Verifica arquivos, revisão, bloqueio e próxima etapa.
  criterios             Mostra as perguntas do critério de aprovação.
  modelo                Emite o formulário JSON com projeto, etapa e revisão.

Registrar uma decisão
  aprovar --rev N --arquivo FORM.json   Confere evidências e avança uma etapa.
  bloquear --rev N --motivo TEXTO       Registra um impedimento.
  resolver --rev N --motivo TEXTO       Explica a solução e libera a etapa.
  voltar --rev N --etapa E --motivo TEXTO
                                        Reabre E e invalida aprovações seguintes.

Inspecionar
  consultar --etapa E   Lê um relatório ainda válido.
  historico             Exibe todas as decisões, inclusive as substituídas.
""",
    )
    cli.add_argument("pasta", help="Pasta existente do projeto, fora do plugin")
    cli.add_argument(
        "acao",
        choices=[
            "iniciar",
            "status",
            "modelo",
            "criterios",
            "aprovar",
            "bloquear",
            "resolver",
            "voltar",
            "historico",
            "consultar",
        ],
    )
    cli.add_argument("--nome", help="Nome de projeto novo")
    cli.add_argument("--rev", type=int, help="Revisão do fluxo exibida por status")
    cli.add_argument(
        "--etapa", choices=STAGES, help="Destino de voltar ou consulta de criterios"
    )
    cli.add_argument("--motivo", help="Causa do bloqueio, solução ou motivo do retorno")
    cli.add_argument(
        "--arquivo", type=Path, help="Formulário JSON preenchido para aprovar"
    )
    args = cli.parse_args()
    if (args.acao == "aprovar") != bool(args.arquivo):
        cli.error("Use --arquivo somente e sempre em aprovar.")
    if args.acao in ("consultar", "voltar") and not args.etapa:
        cli.error("Indique a etapa com --etapa.")
    if (args.acao in ("bloquear", "resolver", "voltar")) != bool(args.motivo):
        cli.error("Use --motivo em bloquear, resolver e voltar.")
    try:
        report = (
            json.loads(args.arquivo.read_text(encoding="utf8"))
            if args.arquivo
            else None
        )
        result = run(
            args.pasta, args.acao, args.rev, args.etapa, args.motivo, report, args.nome
        )
        print(
            json.dumps(
                result,
                ensure_ascii=False,
                indent=2 if args.acao in ("modelo", "criterios") else None,
            )
        )
        if result.get("estado") == "evidência inválida":
            raise SystemExit(1)
    except (ValueError, OSError, KeyError, TypeError, OverflowError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
