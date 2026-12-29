# Archviz 3 para Antigravity

Desenvolva **arquitetura, maquetes e mobiliário** no Blender via MCP. O coordenador conduz o trabalho em seis etapas e registra o que foi verificado antes de avançar.

```text
  DEFINIR      PLANEJAR      MODELAR       ILUMINAR       REVISAR      ENTREGAR
   spec   ───►   plan   ───►  build   ───► lookdev  ───►  review ───►  render
                                ▲             ▲              │
                                └─────────────┴──────────────┘
                                  corrigir e validar de novo
```

![Galeria em Cycles com banco ripado, painel de nogueira e vaso de cerâmica sob luz lateral](assets/galeria.png)

*Galeria · banco de 2.000 × 470 × 450 mm · [cena e prévias da demonstração](https://github.com/pedrohenriquebragap/antigravity-archviz-skills/releases/tag/v3.0.0) · [arquivos para Blender 4.5 LTS e 5.3 RC](https://github.com/pedrohenriquebragap/antigravity-archviz-skills/releases/tag/v1.0.0)*

## Instalar ou atualizar da versão 2

Use o [Antigravity CLI](https://www.agy.dev/docs/plugins/), Python 3.10+ e uma [ponte MCP para Blender](MCP.md). Guarde seus projetos e personalizações fora da pasta do plugin, que será substituída na atualização.

```bash
agy plugin install https://github.com/pedrohenriquebragap/antigravity-archviz-skills.git
agy plugin list
```

Confirme **archviz 3.1.1 · 14 skills · 1 regra**. Abra uma sessão nova. A memória da versão 2 é reutilizada. O fluxo cria um histórico separado no primeiro uso, sem presumir que o trabalho antigo já passou pela revisão. [Veja como migrar, retomar e voltar à versão anterior](FLUXO.md).

## Se o menu mostrar “Nenhum resultado correspondente”

A [documentação do Antigravity](https://antigravity.google/docs/slash-commands/) indica o nome direto da skill. Pesquise **/projeto** e confira a descrição do Archviz. No CLI 1.6.4, o seletor também identifica **/archviz:projeto**. Os exemplos com dois-pontos neste guia usam a sintaxe desse CLI.

Para ter comandos sem dois-pontos e evitar conflitos com outras skills chamadas spec, build e review, instale os atalhos opcionais na raiz do projeto aberto. Troque o último argumento pelo caminho da sua pasta.

```bash
python3 "$HOME/.gemini/config/plugins/archviz/scripts/atalhos.py" "/caminho/do/projeto"
```

Abra uma nova conversa no mesmo projeto. Digite **/archviz-projeto** para o ciclo completo ou use **/archviz-spec**, **/archviz-plan**, **/archviz-build**, **/archviz-lookdev**, **/archviz-review** e **/archviz-render**. Se a lista continuar desatualizada, reabra o projeto. Como alternativa, escreva “Leia ~/.gemini/config/plugins/archviz/skills/projeto/SKILL.md e siga o fluxo na pasta atual”.

Os sete atalhos ficam em .agents/skills e remetem ao plugin instalado no perfil local. Eles não duplicam o controlador nem substituem arquivos personalizados. Para removê-los, repita o comando acrescentando `--remover`.

## Novidades da versão 3.1

Em [spec](skills/spec/SKILL.md), escolha CYCLES ou BLENDER_EEVEE como motor de entrega. A [auditoria configurável](AUDITORIA.md) ignora guias em coleções ocultas para render e pode verificar topologia, n-gons, colisões entre sólidos e o arco de abertura de portas. Veja o [exemplo para P1, P2, geladeira e balcão](examples/auditoria/cozinha.json).

Atualize da 3.0 com o mesmo comando de instalação. Os projetos existentes continuam usando Cycles e a auditoria básica. Para mudar o motor ou exigir novas verificações num projeto já aprovado, volte a spec. Para um diagnóstico avulso não é preciso reabrir o fluxo.

## Escolha como trabalhar

**Ciclo completo** — use `/archviz:projeto`. O agente continua até a entrega ou até encontrar um impedimento que não consiga resolver sozinho. Indique se deseja aprovar uma prévia pessoalmente.

```text
/archviz:projeto
Na pasta aberta, crie um banco de nogueira de 2000 × 470 × 450 mm
com tolerância de 1 mm. Quero uma perspectiva de 1440 × 810 pixels
e um detalhe da união do pé com o assento de 1000 × 1000 pixels.
Use luz lateral e piso de pedra. Pare para minha aprovação da prova neutra.
```

**Uma etapa por vez** — use os comandos abaixo em ordem. Cada etapa formal consulta o controlador e para após registrar a aprovação. Para continuar depois, use /archviz:projeto ou invoque a próxima etapa.

| Comando no Antigravity | Pergunta que a etapa responde | Resultado |
|---|---|---|
| [/archviz:spec](skills/spec/SKILL.md) | O que será entregue e em qual escala? | Briefing, cotas, tolerância e vistas |
| [/archviz:plan](skills/plan/SKILL.md) | Como construir e verificar com segurança? | Componentes, sequência e testes |
| [/archviz:build](skills/build/SKILL.md) | A geometria corresponde às medidas? | Modelo, medições e prova neutra |
| [/archviz:lookdev](skills/lookdev/SKILL.md) | Como materiais e iluminação aparecem na câmera? | Cena com acabamento e prévia |
| [/archviz:review](skills/review/SKILL.md) | A imagem e a cena atendem ao briefing? | Parecer e auditoria da cena |
| [/archviz:render](skills/render/SKILL.md) | As vistas finais abrem na resolução combinada? | Imagens, cena final e auditoria de reabertura |

Para consultar o andamento, peça ao agente que use `status` do controlador. No terminal, execute `python3 scripts/workflow.py --help` na pasta do plugin para ver o significado de cada ação.

**Tarefa avulsa** — peça apenas uma inspeção ou um material usando uma especialidade abaixo. Isso não aprova uma etapa formal. Para incorporar uma alteração ao trabalho já aprovado, volte à primeira etapa afetada.

## Como o fluxo impede saltos

A [regra AGENTS.md](rules/AGENTS.md) orienta o agente. O [controlador Python](scripts/workflow.py) exige a etapa atual, a revisão correta, a resposta a cada critério e os arquivos previstos. Se a geometria falhar na revisão, voltar a build mantém o briefing e o plano e exige nova validação da modelagem em diante. O histórico preserva o motivo da correção.

| Arquivo local do trabalho | Finalidade |
|---|---|
| .archviz/project-state.json | Decisões, cotas e pendências da [memória](MEMORIA.md) |
| .archviz/snapshot.json | Referência opcional para medir diferenças entre lotes |
| .archviz/workflow.json | Aprovações, evidências, revisões, bloqueios e retornos |

A validação técnica depende das medições fornecidas e dos arquivos. A avaliação do realismo exige inspeção visual. Consulte o **[guia do fluxo com exemplos completos](FLUXO.md)** e a [medição de contexto](TOKENS.md). Há também um [modelo opcional de GEMINI.md](templates/GEMINI.md) para projetos externos.

## Coordenador e especialidades da versão 2


| Skill | Quando usar | Evidência esperada |
|---|---|---|
| [projeto](skills/projeto/SKILL.md) | Coordenar o trabalho completo | Briefing, decisões e pendências |
| [conexao](skills/conexao/SKILL.md) | Abrir uma sessão de trabalho | Identificação da cena e do servidor |
| [arquitetura](skills/arquitetura/SKILL.md) | Plantas, interiores e fachadas | Cotas comparadas e cortes |
| [maquete](skills/maquete/SKILL.md) | Redução, base e vista explodida | Escala conferida e original preservado |
| [mobiliario](skills/mobiliario/SKILL.md) | Marcenaria, estofados e produto | Envoltória, apoios e juntas |
| [materiais](skills/materiais/SKILL.md) | UV, PBR e acabamento | Provas sob luz difusa e rasante |
| [fotografia](skills/fotografia/SKILL.md) | Luz, câmera, cor e motor de entrega | Comparação de recortes na resolução final |
| [revisao](skills/revisao/SKILL.md) | Conferir e entregar | Relatório técnico e análise visual |

### Outros dois pedidos para experimentar

**Maquete** — `/archviz:maquete` Fotografe uma cópia do pavilhão de 6 × 4 m em escala 1:50 sobre base de 180 × 140 mm. Use cartão branco e cobertura removível. Verifique a projeção de 120 × 80 mm antes de iluminar.

**Móvel** — `/archviz:mobiliario` Modele um gabinete de 800 × 450 × 720 mm, laterais de 18 mm e duas portas. Confira o vão de 764 mm, declare folgas provisórias e mostre a abertura em três posições. Preserve o veio entre portas.

## Reproduza a galeria

No clone do repositório, com Blender disponível no PATH, use uma pasta nova. O gerador trabalha em processo separado e recusa uma cena já salva ou uma sessão interativa. Nunca cole o gerador na sessão MCP.

```bash
blender -b --factory-startup --python-exit-code 1 -P examples/galeria.py -- renders/v001
blender -b --factory-startup renders/v001/galeria.blend --python-exit-code 1 -P tests/blender.py
```

A primeira chamada gera o arquivo editável e um PNG de 1440 × 810. A segunda verifica o relatório, as dimensões e os apoios do banco, uma cena sem câmera, a paginação e a detecção de mudanças em memória. O teste encerra sem salvar essas mudanças. Testado com bpy 4.5.3 LTS e Blender 5.3.1 RC. As versões podem produzir diferenças de cor e ruído.

Para experimentar as seis etapas, veja a [demonstração reproduzível](examples/fluxo/README.md). Para verificar a estrutura do plugin e as travas de aprovação:

```bash
python3 tests/check.py
python3 tests/state.py
python3 tests/test_workflow.py
python3 tests/test_atalhos.py
blender -b --factory-startup --python-exit-code 1 -P tests/auditoria.py
agy plugin validate . --strict
```

O [script de auditoria](skills/revisao/scripts/auditoria.py) detecta problemas como câmera ausente e materiais vazios. A aprovação do fotorrealismo depende de comparar a imagem com referências, inclusive nos recortes de contato, reflexo e textura. A galeria demonstra o fluxo com materiais procedurais simplificados.

## Origem e referências

O projeto adapta a organização por etapas, as skills com instruções específicas e a revisão por evidências de [Addy Osmani, agent-skills v0.6.21](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), publicado sob MIT. As instruções de visualização e a cena foram escritas para este projeto independente. Veja a [licença MIT](LICENSE).

Consulte o manual do Blender para [amostragem](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/sampling.html), [gerenciamento de cor](https://docs.blender.org/manual/en/latest/render/color_management.html) e [Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html).
