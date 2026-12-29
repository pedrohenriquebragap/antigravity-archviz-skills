# Como conduzir um projeto na versão 3

## Escolha o comando compatível

Os exemplos com dois-pontos foram verificados no CLI 1.6.4. Se o seletor do aplicativo não os encontrar, pesquise `/projeto` ou use os [atalhos opcionais do projeto](README.md#se-o-menu-mostrar-nenhum-resultado-correspondente). Com os atalhos, substitua os dois-pontos por hífen em todos os sete comandos deste guia. Por exemplo, `/archviz-projeto` inicia o ciclo e `/archviz-build` seleciona a modelagem.

## Comece pela tarefa

No Antigravity use **/archviz:projeto** para conduzir o ciclo completo. Informe a pasta de trabalho, as referências, as medidas conhecidas e o que deseja receber. O agente executa os comandos do controlador no terminal. Para acompanhar uma etapa por vez, use os seis comandos abaixo em ordem. Uma etapa manual encerra depois de registrar sua aprovação. Se houver uma pausa solicitada pelo cliente, a orientação é respeitá-la.

| Comando | O que o agente deve conferir | O que fica salvo |
|---|---|---|
| [1 · /archviz:spec](skills/spec/SKILL.md) | Escopo, referências, escala, acabamentos e vistas | Briefing com cotas nominais em mm, tolerância e dimensões em pixels |
| [2 · /archviz:plan](skills/plan/SKILL.md) | Componentes, coleções, sequência, recuperação e testes | Plano de execução e medição |
| [3 · /archviz:build](skills/build/SKILL.md) | Geometria, medidas reais, contato e silhueta | Modelo .blend e prova neutra PNG |
| [4 · /archviz:lookdev](skills/lookdev/SKILL.md) | Materiais, escala das texturas, luz, câmera e composição | Cópia .blend com acabamentos e prévia PNG |
| [5 · /archviz:review](skills/review/SKILL.md) | Comparação visual, recortes a 100%, cotas e recursos externos | Parecer e relatório JSON vinculado à cena de lookdev |
| [6 · /archviz:render](skills/render/SKILL.md) | Qualidade, enquadramento, arquivos reabertos e dependências | .blend final, auditoria da versão final e um PNG por vista |

Os formulários e decisões ficam no histórico. Os modelos, imagens e auditorias ficam na pasta de trabalho, em caminhos relativos. Preserve os arquivos aprovados. Trabalhe em cópias novas. O PNG é a prova exigida pelo controlador. Inclua EXR ou outros formatos quando acordados.

**Diferença entre review e revisao.** A skill revisao auxilia na inspeção de qualquer cena. A etapa review exige essa inspeção, recebe o relatório, verifica o vínculo com a cena aprovada e controla a passagem para render. As demais especialidades também podem ser usadas em tarefas avulsas sem marcar etapas concluídas.

## Atualizar da 2.0

1. Preserve personalizações e arquivos de trabalho fora do diretório instalado. A reinstalação substitui o conteúdo do plugin.
2. Repita a instalação e abra uma sessão nova.

```bash
agy plugin install https://github.com/pedrohenriquebragap/antigravity-archviz-skills.git
agy plugin list
```

3. Confirme **archviz 3.1.1**, 14 skills e uma regra. Na pasta habitual do trabalho, peça ao agente:

```text
/archviz:projeto
Retome este projeto da versão 2. Confira as decisões e cotas existentes,
preserve os objetos e os snapshots e pare após validar a especificação.
```

O primeiro iniciar cria apenas .archviz/workflow.json ao encontrar uma memória válida da v2. Tanto project-state.json quanto snapshot.json continuam no formato anterior. A revisão do fluxo começa em zero, independentemente da revisão da memória. Repetir iniciar preserva o progresso. Aproveite evidências existentes após conferir o arquivo e preencher cada etapa. Nenhuma aprovação é presumida. Não é preciso reconstruir o modelo.

Para voltar ao plugin 2.0, extraia o ZIP da [release 2.0](https://github.com/pedrohenriquebragap/antigravity-archviz-skills/releases/tag/v2.0.0) e execute `agy plugin install CAMINHO_DA_PASTA_EXTRAÍDA` na pasta que contém plugin.json. A v2 ignora workflow.json. Se houver mudanças no projeto, revise o histórico ao retornar à v3 e reabra a primeira etapa afetada.

## Operação pelo terminal

Esta seção explica o que o agente faz e permite acompanhar o trabalho sem depender da conversa. Use Python 3.10+ e os scripts da instalação ou de um clone confiável. No shell POSIX, ajuste P para uma pasta existente. Em Windows use os caminhos correspondentes e o interpretador Python disponível.

```bash
P="$HOME/Projetos/Sala"
W="$HOME/.gemini/config/plugins/archviz/scripts/workflow.py"
python3 "$W" "$P" iniciar --nome Sala
python3 "$W" "$P" status
python3 "$W" "$P" criterios
python3 "$W" "$P" modelo
```

Na migração use apenas `iniciar`, sem --nome. Para um projeto novo, use --nome. Em um clone, W pode apontar para scripts/workflow.py. As operações de leitura voltam a verificar os arquivos aprovados. Em cenas grandes, a leitura integral dos arquivos pode levar algum tempo.

### Preencher e aprovar

Consulte `criterios` para ver as perguntas da etapa. Guarde `modelo` em um novo arquivo, por exemplo com o comando abaixo, apenas se esse destino estiver livre.

```bash
python3 "$W" "$P" modelo > "$P/spec-r0.json"
```

Preencha o JSON antes da aprovação. Mantenha projeto, etapa e rev gerados. Cada evidência exige uma observação distinta de 8 a 1.000 caracteres. Diga o que foi inspecionado e qual foi o resultado. Um texto longo não prova qualidade. Registre bloqueios reais pelo comando bloquear. Uma lista bloqueios não vazia impede a aprovação.

Na especificação, forneça ao menos duas cotas positivas e uma tolerância positiva em mm, inferior à menor cota. As chaves de medidas_mm em build devem coincidir com cotas_mm. Cada diferença absoluta deve ser menor ou igual à tolerância. As vistas são pares de dimensão inteira em pixels, entre 1 e 65.536 por eixo. Em render, cada nome de vista precisa de um arquivo PNG próprio com a dimensão pedida.

```bash
python3 "$W" "$P" aprovar --rev 0 --arquivo "$P/spec-r0.json"
python3 "$W" "$P" consultar --etapa spec
python3 "$W" "$P" status
```

Repita criterios, modelo e aprovar na etapa indicada em status. A revisão aumenta em cada aprovação, bloqueio, resolução e retorno. Nunca incremente a revisão manualmente. Se receber um conflito, releia status e gere um modelo atual. Os exemplos [spec](examples/fluxo/spec.json), [plan](examples/fluxo/plan.json), [build](examples/fluxo/build.json), [lookdev](examples/fluxo/lookdev.json), [review](examples/fluxo/review.json) e [render](examples/fluxo/render.json) são exclusivos da demonstração Galeria.

### Auditar o arquivo correto

Para configurar motor_entrega e os testes opcionais, consulte [auditoria](AUDITORIA.md). Use um destino livre para a cópia de spec e exporte a versão vigente após qualquer retorno.

Para review abra a cena aprovada em lookdev em processo separado. Para render faça o mesmo com a versão final. Use os nomes do seu projeto e destinos JSON livres. Se o Blender não estiver no PATH, substitua blender pelo caminho completo do executável.

```bash
A="$(dirname "$W")/audit_file.py"
python3 "$W" "$P" consultar --etapa spec > "$P/spec-auditoria.json"
blender -b --factory-startup --disable-autoexec "$P/look.blend" --python-exit-code 1 -P "$A" -- "$P/look.json" --spec "$P/spec-auditoria.json"
blender -b --factory-startup --disable-autoexec "$P/final.blend" --python-exit-code 1 -P "$A" -- "$P/final.json" --spec "$P/spec-auditoria.json"
```

Execute cada linha quando o arquivo correspondente estiver pronto. O relatório deve mostrar o motor definido em spec, câmera ativa, malhas e zero avisos. A auditoria inclui a soma SHA-256 do .blend aberto. Uma cena modificada exige nova inspeção. O relatório simples do MCP ajuda a diagnosticar problemas, mas não inclui o vínculo exigido nessas duas etapas. Se uma escala local intencional gerar alerta, preserve o original e prepare uma cópia validada para entrega. Não aplique correções globais para eliminar avisos.

### Corrigir, bloquear ou reabrir

| Situação | Ação |
|---|---|
| Faltou um arquivo ou um campo na etapa atual | Corrija a evidência e tente de novo com a mesma revisão se ela ainda for atual |
| Falta decisão do cliente | Bloqueie, peça a decisão e registre a solução antes de retomar |
| Mudou uma dimensão exigida | Volte a spec |
| Há interseção entre peças | Volte a build |
| A luz ou textura precisa mudar | Volte a lookdev |
| Um arquivo aprovado foi alterado ou sumiu | Restaure a versão exata ou volte à primeira etapa afetada |
| Falha de gravação por state.lock | Confira se há outro processo gravando. Só remova uma trava órfã após confirmar que o processo terminou |

Exemplos independentes de uma sessão. Substitua os números pela revisão atual.

```bash
python3 "$W" "$P" bloquear --rev 2 --motivo "Cliente precisa confirmar a altura do assento"
python3 "$W" "$P" resolver --rev 3 --motivo "Altura de 450 mm confirmada conforme o briefing"
python3 "$W" "$P" voltar --rev 5 --etapa build --motivo "Travessa colide com o pé esquerdo"
python3 "$W" "$P" historico
```

Voltar a build conserva spec e plan. Desativa build, lookdev, review e render. As aprovações antigas continuam no histórico. Nenhum arquivo do Blender é revertido ou apagado. Se um erro de versão anterior persistir, o controlador recusa o retorno insuficiente.

## Limites de validação

O controlador verifica sequência, revisão, campos, cotas informadas, caminhos, cabeçalhos de arquivos, dimensões e integridade dos blocos PNG, auditorias e integridade dos arquivos registrados. Ele não julga a veracidade de um texto nem extrai automaticamente do modelo as medidas escolhidas pelo usuário. O agente deve medir via MCP, inspecionar as imagens e respeitar as aprovações humanas solicitadas. Formulários, arquivos e histórico locais pressupõem um projeto confiável. A regra orienta o agente e o controlador protege as transições registradas. Edições diretas no Blender continuam possíveis.

A pasta .archviz é local. Mantenha-a fora do repositório e faça backup junto com a pasta da obra. Use [memória](MEMORIA.md) para decisões e diferenças durante a edição. O histórico do fluxo é a fonte das aprovações. Consulte [o protocolo do agente](references/protocolo.md) para detalhes de retomada.
