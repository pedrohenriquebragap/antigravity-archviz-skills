# Auditoria de geometria e entrega

## Para começar

Em `/archviz:spec`, diga qual motor deve estar ativo no arquivo entregue e quais testes deseja exigir. Por exemplo:

> Entregar em EEVEE. Conferir topologia e n-gons. Testar P1 de 0 a +90° e P2 de 0 a −90° contra Geladeira e Balcão, a cada 2°. Verificar se as origens estão nas dobradiças. Manter o modelo intacto.

O [modelo de cozinha](examples/auditoria/cozinha.json) mostra os **dois campos que entram no formulário de spec**. Mantenha o restante do formulário, inclusive cotas, projeto e revisão. Para diagnóstico avulso, o mesmo arquivo serve diretamente como configuração. Adapte os nomes ao Outliner.

```json
{
  "motor_entrega": "BLENDER_EEVEE",
  "auditoria": {
    "topologia": true,
    "ngons": true,
    "duplicados_mm": 0.01,
    "colisoes": false,
    "pares": [["Geladeira", "Balcão"]],
    "portas": [
      {"objeto": "P1", "obstaculos": ["Geladeira", "Balcão"], "angulo_graus": 90, "passo_graus": 2},
      {"objeto": "P2", "obstaculos": ["Geladeira", "Balcão"], "angulo_graus": -90, "passo_graus": 2}
    ]
  }
}
```

### O que cada campo controla

| Campo | Padrão | Efeito |
|---|---|---|
| motor_entrega | CYCLES | Compara o motor real com o exigido. BLENDER_EEVEE e BLENDER_EEVEE_NEXT representam EEVEE nas versões testadas |
| topologia | false | Examina a malha base de cada objeto renderizável, antes dos modificadores |
| ngons | false | Conta faces com mais de quatro vértices, independentemente de topologia |
| duplicados_mm | 0.01 | Distância máxima em mm para considerar dois vértices de uma mesma malha coincidentes. Vale com topologia ativa |
| colisoes | false | Se ativado, testa os pares de malhas visíveis da cena com caixas sobrepostas |
| pares | [] | Testa apenas os pares nomeados quando a varredura global está desligada. Quando ligada, os pares são adicionais |
| portas | [] | Simula cada porta contra os obstáculos nomeados, mesmo com colisoes desligado |

Projetos da versão 3.0 sem esses campos continuam com Cycles e os testes básicos. Em um ciclo formal, review e render exigem o motor e as opções aprovados em spec. Uma verificação opcional passa a ser obrigatória quando selecionada. Para mudar essa política, volte a spec. O script não troca o motor, não corrige malhas e não altera objetos.

## Visibilidade e topologia

A auditoria segue as coleções a partir da raiz da cena. Uma coleção com hide_render ativo corta todo o caminho abaixo dela. Se um objeto também estiver ligado a uma coleção visível por outro caminho, ele é auditado uma única vez. O hide_render do próprio objeto sempre prevalece. Materiais exclusivos dos guias ocultos não geram avisos de imagem externa ausente. Uma imagem também usada em material visível continua sendo conferida.

Isso é independente do modo de exibição WIRE. Um guia apenas desenhado em arame continua renderizável se não for ocultado no render. Confira separadamente exclusões da View Layer, instâncias de coleções, sequências e UDIM. Faça a leitura em modo Objeto com a cena ativa.

| Aviso | Como interpretar |
|---|---|
| arestas_nao_manifold | Quantidade de arestas sem duas faces adjacentes, incluindo bordas abertas |
| arestas_sem_face | Arestas soltas, também incluídas na contagem não manifold |
| vertices_soltos | Vértices sem aresta conectada |
| vertices_duplicados | Vértices com ao menos um vizinho de índice anterior dentro da tolerância em espaço mundial |
| normais_inconsistentes | Arestas compartilhadas em que as orientações das faces divergem |
| normais_invertidas | Componentes fechados e coerentes com volume orientado negativo, calculado em espaço local |
| n_gons | Faces de cinco ou mais vértices |

Uma superfície aberta não define sozinha um lado externo. Uma cavidade interna pode ter orientação intencionalmente oposta. O determinante da transformação continua sendo verificado separadamente. Em chapas, tecidos e móveis com painéis planos, escolha os testes de acordo com a representação do projeto. Não elimine n-gons ou una vértices automaticamente.

## Colisões e abertura de portas

Use sólidos fechados. A auditoria usa malhas avaliadas no contexto atual, com transformações mundiais e modificadores ativos. O resultado pode divergir do render se os modificadores de viewport forem diferentes. As caixas delimitadoras filtram candidatos. O teste geométrico usa triângulos, árvore BVH e consultas de interior para diferenciar penetração, contenção e contato simples. Não mede folga de fabricação nem garante detectar toda interseção degenerada. Para ambientes grandes, comece pelos pares de interesse.

- **Posição inicial** — mantenha as portas fechadas. A rotação é relativa à posição atual em torno de Z mundial. O sentido positivo é anti-horário visto de cima.
- **Dobradiça** — a origem do objeto é o pivô padrão. Se ela estiver no centro da folha, acrescente ao item da porta, por exemplo, `"pivo_m": [1.20, 0.55, 0.00]`. Use coordenadas mundiais em metros e confirme a posição real.
- **Amostragem** — cada porta é uma malha rígida. O teste inclui 0° e o ângulo final, com passo máximo de 2° por padrão. Abertura de até ±360° e passo de 0,1° a 30°. Para obstáculos estreitos, reduza o passo. Uma colisão entre amostras pode passar despercebida.
- **Conjuntos** — obstáculos permanecem parados. Puxadores, filhos e outras folhas não se movem automaticamente com a malha testada. Verifique peças separadas com o mesmo pivô ou use uma cópia consolidada de teste. Dobradiças inclinadas e movimento simultâneo exigem outra análise.

O aviso `["colisao_3d","A","B"]` indica interferência na posição atual. O aviso `["colisao_abertura","P1","Geladeira",38.0]` indica o primeiro ângulo **amostrado** que apresentou interferência nesse par. Um alvo explícito ausente ou oculto gera `alvo_ausente_ou_oculto` para não aprovar silenciosamente um teste que não aconteceu.

## Executar

No fluxo formal exporte a especificação vigente com `consultar --etapa spec`. Use o [procedimento de revisão e reabertura](FLUXO.md) com --spec. A auditoria formal registra as opções, o motor real e o identificador SHA-256 do arquivo aberto. Uma auditoria com avisos não passa pela aprovação.

Para diagnosticar uma cópia isolada, a partir da raiz do plugin, use caminhos de saída livres:

```bash
blender -b --factory-startup --disable-autoexec cozinha.blend --python-exit-code 1 -P scripts/audit_file.py -- diagnostico.json --spec examples/auditoria/cozinha.json
```

Para a cena aberta via MCP, use caminhos revisados e acessíveis ao Blender:

```python
import json, runpy
from pathlib import Path
plugin = Path("/caminho/archviz")
spec = json.loads(Path("/obra/spec-aprovado.json").read_text(encoding="utf8"))
runpy.run_path(str(plugin/"skills/revisao/scripts/auditoria.py"), init_globals={
    "MOTOR_ENTREGA": spec.get("motor_entrega", "CYCLES"),
    "AUDITORIA": spec.get("auditoria", {}),
    "LIMIT": 8, "OFFSET": 0
})
```

Para outra página use proximo como OFFSET. No teste do [lançador Blender Lab](MCP.md), scripts/testar_lab.py também aceita --spec. A leitura via MCP não substitui a reabertura do arquivo salvo.

### Teste reproduzível

```bash
blender -b --factory-startup --python-exit-code 1 -P tests/auditoria.py
```

A cena sintética testa coleções aninhadas, imagens compartilhadas, orientação das faces, vértices, n-gons, sólidos em contato, contenção, portas e EEVEE. Os ângulos obtidos nesse teste são específicos da geometria sintética.
