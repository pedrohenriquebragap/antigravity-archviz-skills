---
name: fotografia
description: Ilumine interiores, fachadas, maquetes e móveis, componha a câmera e refine renders fotorrealistas no Blender Cycles.
---

# Fotografia e Cycles

Siga [conexao](../conexao/SKILL.md). Registre câmera, sensor, distância, altura, deslocamento, exposição, transformação de cor, resolução e seed. Use valores abaixo como ensaios iniciais.

1. **Composição** — para sensor de 36 mm teste 28–40 mm em interiores, 45–70 mm em fachadas e 60–100 mm em móveis. Escolha a posição pela perspectiva e depois a lente pelo recorte. Nivele o eixo óptico para verticais paralelas e use shift Y. Confira bordas, tangências e espaço para circulação.
2. **Luz natural** — posicione o sol pela referência ou por orientação e horário documentados. Combine com céu coerente. Em HDRI com sol forte, verifique sombras duplicadas. Faça provas separadas de céu, sol e luminárias. Inspecione profundidade das esquadrias e rebotes no teto.
3. **Estúdio** — dimensione uma Area pela extensão desejada do reflexo. Use cartões para desenhar bordas e preservar contraste. Para miniatura, foque um detalhe na primeira faixa de interesse. Compare com foco profundo antes de aceitar desfoque.
4. **Cor** — comece com AgX quando disponível. Verifique neutro e textura em altas luzes. Fixe a exposição antes de mudar materiais. Revise janelas, luminárias e sombras em histograma e na imagem.
5. **Convergência** — prove em 25% com 32 amostras. Na resolução alvo compare regiões de sombra, vidro e trama com 128 e 256 amostras e limiar adaptativo de 0,01 como ponto de partida. Compare antes e depois da redução de ruído. Se perder fibras, aumente amostragem ou reduza o limiar. Para pontos brilhantes investigue emissores minúsculos, cáusticas e sobreposição antes de limitar energia.

Entregue prova e parâmetros efetivos. Para composição preserve EXR linear e gere cópia de visualização com a transformação aplicada uma vez.
