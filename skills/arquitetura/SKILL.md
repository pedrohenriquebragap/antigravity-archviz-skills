---
name: arquitetura
description: Modele interiores, fachadas, plantas e volumes arquitetônicos no Blender com cotas, vãos, esquadrias e detalhes construtivos.
---

# Arquitetura em escala real

Antes de operar, aplique [conexao](../conexao/SKILL.md).

1. Fixe piso acabado em Z=0 ou documente o datum existente. Mapeie norte, eixos e pavimentos. Corrija unidades na importação, preserve o arquivo de referência bloqueado e separado.
2. Calibre o desenho pela razão distância real / distância medida. Exemplo: 4,20 m em 840 px equivalem a 5 mm/px numa planta ortogonal. Teste outro eixo e uma diagonal. Se divergirem além da tolerância do briefing, investigue deformação ou perspectiva.
3. Separe estrutura, vedações, revestimentos, esquadrias e equipamentos por pavimento. Desconte espessuras conforme a cota se refere ao eixo ou à face acabada. Valide pé-direito, profundidade dos vãos, vergas, peitoris e arcos de abertura em corte e planta.
4. Modele encontros de piso, soleiras, rodapés, juntas e recuos que projetem sombra na vista final. Preserve modificadores de recorte editáveis. Evite faces coplanares. Confira normais, inclusive no interior dos vãos.
5. Para exteriores, ligue a base ao terreno, varie instâncias de vegetação dentro da espécie e verifique escala por portas. Para interiores, inspecione cantos com iluminação externa e ambiente interno apagado para localizar frestas.

Entregue comparação previsto × medido, planta ortogonal e perspectiva neutra. Registre hipóteses de espessura. Visualização não certifica desempenho estrutural.
