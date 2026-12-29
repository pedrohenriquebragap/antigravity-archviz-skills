# Archviz para Antigravity

Oito skills em português para desenvolver **arquitetura, maquetes e mobiliário** no Blender via MCP. O fluxo parte de cotas verificáveis e termina com revisão visual de materiais, luz e fotografia no Cycles.

![Galeria em Cycles com banco ripado, painel de nogueira e vaso de cerâmica sob luz lateral](assets/galeria.png)

*Galeria · banco de 2.000 × 470 × 450 mm · câmera de 50 mm · materiais procedurais · [código da cena](examples/galeria.py) · [baixar os arquivos Blender](https://github.com/pedrohenriquebragap/antigravity-archviz-skills/releases/tag/v1.0.0)*

## Versão 2.0

O [AGENTS.md integrado](rules/AGENTS.md) orienta a seleção de skills. O Antigravity carrega essa regra do diretório rules. As instruções detalhadas ficam em referências consultadas conforme a tarefa.

- **Contexto** — o roteiro de ambiente caiu de 2.547 para 1.256 tokens de instruções. Veja a [metodologia, os custos adicionais e os limites da estimativa](TOKENS.md).
- **Retomada** — a [memória por pasta](MEMORIA.md) registra cotas em mm, decisões, pendências e revisão. O script rejeita gravações com revisão antiga.
- **Blender** — peça um [resumo](scripts/scene_summary.py), verifique [diferenças](scripts/scene_diff.py) após cada lote e consulte a auditoria por páginas. O plugin não inicia processos em segundo plano. A skill orienta o agente a executar esses passos.
- **Projetos externos** — [GEMINI.md](templates/GEMINI.md) é um modelo opcional para copiar ou incorporar às instruções de um projeto. Preserve as instruções existentes. A instalação do plugin já inclui a regra nativa.

## Comece pelo Antigravity

Com o [Antigravity CLI](https://www.agy.dev/docs/plugins/) instalado, execute no terminal:

```bash
agy plugin install https://github.com/pedrohenriquebragap/antigravity-archviz-skills.git
agy plugin list
```

Confira se aparece **archviz 2.0.0** com oito skills e uma regra. Para atualizar da v1, repita a instalação após preservar eventuais edições locais no plugin. Abra uma nova sessão. Para editar cenas, configure uma das pontes do [guia MCP](MCP.md). O pacote usa o servidor existente e não registra servidores adicionais.

Comece com uma leitura sem alterar o arquivo:

```text
/archviz:conexao
Inspecione a cena ativa pelo Blender Lab MCP. Informe versão, unidades, câmera,
modo e número de objetos. Pare antes de modificar qualquer dado.
```

Se a ponte escolhida for MCP for Blender, indique esse nome no pedido. Depois experimente:

```text
/archviz:projeto
Crie em uma coleção nova uma sala de 5 × 4 m com pé-direito de 2,80 m.
Na parede norte de 5 m, centralize uma janela de 2,40 × 1,50 m com peitoril
de 90 cm. Use piso de pedra e um banco de nogueira de 2 m na parede oposta.
Confira as cotas em planta. Mostre a prova neutra antes dos materiais.
Quero a imagem principal em 16:9 e um detalhe da união do pé com o assento.
```

## Escolha a etapa

| Skill | Quando usar | Evidência esperada |
|---|---|---|
| [projeto](skills/projeto/SKILL.md) | Coordenar o trabalho completo | Briefing, decisões e pendências |
| [conexao](skills/conexao/SKILL.md) | Abrir uma sessão de trabalho | Identificação da cena e do servidor |
| [arquitetura](skills/arquitetura/SKILL.md) | Plantas, interiores e fachadas | Cotas comparadas e cortes |
| [maquete](skills/maquete/SKILL.md) | Redução, base e vista explodida | Escala conferida e original preservado |
| [mobiliario](skills/mobiliario/SKILL.md) | Marcenaria, estofados e produto | Envoltória, apoios e juntas |
| [materiais](skills/materiais/SKILL.md) | UV, PBR e acabamento | Provas sob luz difusa e rasante |
| [fotografia](skills/fotografia/SKILL.md) | Luz, câmera, cor e Cycles | Comparação de recortes na resolução final |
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

Para verificar a estrutura do plugin:

```bash
python3 tests/check.py
python3 tests/state.py
agy plugin validate . --strict
```

O [script de auditoria](skills/revisao/scripts/auditoria.py) detecta problemas como câmera ausente e materiais vazios. A aprovação do fotorrealismo depende de comparar a imagem com referências, inclusive nos recortes de contato, reflexo e textura. A galeria demonstra o fluxo com materiais procedurais simplificados.

## Origem e referências

O projeto adapta a organização por etapas, as skills com instruções específicas e a revisão por evidências de [Addy Osmani, agent-skills v0.6.21](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08), publicado sob MIT. As instruções de visualização e a cena foram escritas para este projeto independente. Veja a [licença MIT](LICENSE).

Consulte o manual do Blender para [amostragem](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/sampling.html), [gerenciamento de cor](https://docs.blender.org/manual/en/latest/render/color_management.html) e [Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html).
