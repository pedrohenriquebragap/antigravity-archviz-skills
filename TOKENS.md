# Medição de contexto

Estimativa de texto com tiktoken e o200k_base. A tokenização e a montagem do contexto pelo Gemini podem variar. A medição não cobre imagens, mensagens do sistema, histórico, esquemas de ferramentas, raciocínio nem cobranças do provedor.

| Texto lido | 1.0.0 | 2.0.0 | Redução |
|---|---:|---:|---:|
| Descrições e nomes de todas as skills + regra | 279 | 260 | 6,8% |
| Mobiliário + conexão + regra | 862 | 502 | 41,8% |
| Ambiente completo + regra | 2.547 | 1.256 | 50,7% |
| Oito arquivos SKILL.md + regra | 3.328 | 1.584 | 52,4% |

As linhas são cenários independentes. A primeira soma os blocos YAML sem os delimitadores e a regra permanente. As outras somam os arquivos integrais das skills escolhidas e a regra uma vez. O ambiente inclui projeto, conexão, arquitetura, materiais, fotografia e revisão. A regra custa 80 tokens. A v1 não tinha regra.

**Quando a economia diminui** — se o agente abrir o guia de memória, acrescente 532 tokens. Para a referência de iluminação, acrescente 443. Um ambiente com os dois chega a 2.231. Abrir todos os documentos de uma vez pode custar mais que na v1. Carregue apenas o material relativo à decisão atual.

## Respostas do Blender

No arquivo da galeria, com 115 objetos, o teste desloca uma ripa em 10 mm em memória, sem salvar o arquivo. Resultados no Blender 5.3.1 RC:

| Conteúdo retornado | Tokens |
|---|---:|
| Lista com nome e três dimensões de cada objeto | 2.054 |
| Resumo geral da cena | 67 |
| Diferença com o nome da ripa alterada | 16 |

São consultas diferentes. A lista de dimensões não informa a translação, enquanto a diferença identifica o alvo a inspecionar. O resumo não substitui medições. O script compara os objetos localmente e devolve só as alterações. O custo de processamento e armazenamento local ainda cresce com a cena. Os números excluem o código enviado, a resposta externa do protocolo e o custo inicial de guardar a base.

## Como reproduzir

Em um clone com histórico, gere a galeria como descrito no [README](README.md). No shell POSIX execute:

```bash
ARCHVIZ_BENCH=1 blender -b --factory-startup renders/v001/galeria.blend --python-exit-code 1 -P tests/blender.py > renders/bench.log
uv run --no-project --with tiktoken python scripts/tokens.py --base 4b46ed8 --log renders/bench.log
```

Sem histórico local, omita --base. O log detalhado é ativado apenas no teste da galeria. Não o envie ao modelo. Use as metas de [contexto por operação](references/fluxo.md) como orientação. São metas de texto, sem limite imposto à sessão.
