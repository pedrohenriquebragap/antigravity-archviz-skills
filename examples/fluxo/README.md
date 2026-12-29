# Oficina de teste com a Galeria

Estes formulários descrevem um caso específico com o nome Galeria, revisões 0 a 5 e uma vista final. Cada arquivo contém o que foi observado na demonstração. Não reutilize essas respostas em projetos de clientes.

## Caminho rápido

Extraia o pacote galeria-fluxo-3.zip da [release](https://github.com/pedrohenriquebragap/antigravity-archviz-skills/releases/tag/v3.0.0) para uma pasta vazia chamada renders/galeria na raiz do clone. O ZIP inclui as provas e os relatórios. Examine-os antes de reproduzir o ciclo. Para abrir os .blend da demonstração prefira o Blender 5.3 ou compatível.

## Gerar os arquivos a partir do código

Como alternativa ao ZIP, use uma pasta nova. Execute na raiz do clone com Blender 5.3.1 RC ou compatível no PATH. O segundo comando cria duas cópias da cena de demonstração e gera as provas em processo separado. Este procedimento é exclusivo da galeria pronta. Em produção, cada etapa cria os seus arquivos no momento correspondente.

```bash
P=renders/galeria
blender -b --factory-startup --python-exit-code 1 -P examples/galeria.py -- "$P"
blender -b --factory-startup --disable-autoexec "$P/galeria.blend" --python-exit-code 1 -P examples/provas.py
blender -b --factory-startup --disable-autoexec "$P/look.blend" --python-exit-code 1 -P scripts/audit_file.py -- "$P/look.json"
blender -b --factory-startup --disable-autoexec "$P/final.blend" --python-exit-code 1 -P scripts/audit_file.py -- "$P/final.json"
```

## Reproduzir as seis aprovações

Na raiz do clone, em shell POSIX:

```bash
P=renders/galeria
python3 scripts/workflow.py "$P" iniciar --nome Galeria
python3 scripts/workflow.py "$P" aprovar --rev 0 --arquivo examples/fluxo/spec.json
python3 scripts/workflow.py "$P" aprovar --rev 1 --arquivo examples/fluxo/plan.json
python3 scripts/workflow.py "$P" aprovar --rev 2 --arquivo examples/fluxo/build.json
python3 scripts/workflow.py "$P" aprovar --rev 3 --arquivo examples/fluxo/lookdev.json
python3 scripts/workflow.py "$P" aprovar --rev 4 --arquivo examples/fluxo/review.json
python3 scripts/workflow.py "$P" aprovar --rev 5 --arquivo examples/fluxo/render.json
python3 scripts/workflow.py "$P" status
```

O resultado esperado é estado concluído e revisão 6. Para testar o retorno, execute no projeto de demonstração:

```bash
python3 scripts/workflow.py "$P" voltar --rev 6 --etapa build --motivo "Rever o encaixe da travessa"
python3 scripts/workflow.py "$P" modelo
```

A revisão passa para 7. Só spec e plan permanecem aprovadas. O formulário antigo de build agora é recusado. Gere outro com modelo e confira todas as evidências novamente. Veja o [guia de operação](../../FLUXO.md).
