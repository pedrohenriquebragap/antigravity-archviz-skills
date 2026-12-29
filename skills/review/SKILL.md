---
name: review
description: Verifique fidelidade e auditoria vinculada à cena antes da entrega.
---

# 5 · Revisão

Leia spec, build e lookdev. Execute [revisao](../revisao/SKILL.md). Compare referências, medições e prova renderizada. Examine detalhes a 100%, contatos, textura, sombras e altas luzes. Gere relatorio JSON com [audit_file.py](../../scripts/audit_file.py) com --spec apontando ao spec vigente sobre o arquivo cena aprovado em lookdev, seguindo o [guia](../../FLUXO.md).

Só aprove após conferir a imagem e auditoria limpa. Volte a build para erro de forma, lookdev para acabamento, luz ou câmera, spec para requisito alterado. Registre o motivo. Repita todas as etapas invalidadas antes de render.

Siga o [protocolo](../../references/protocolo.md) desde o início. Antes de acessar a cena use [conexao](../conexao/SKILL.md). Em modo manual pare após a aprovação desta etapa.
