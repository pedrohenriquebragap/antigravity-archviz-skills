---
name: materiais
description: Crie e calibre materiais PBR, UVs e microdetalhes de madeira, pedra, vidro, metal e tecido para archviz no Cycles.
---

# Superfícies sob luz real

Aplique [conexao](../conexao/SKILL.md). Trabalhe numa amostra e valide sob iluminação difusa e rasante antes de propagar. Registre fonte e licença de cada textura. Sem mapas autorizados, use uma aproximação procedural declarada.

- Confira o tamanho físico com uma régua UV. Uma textura de 2 m cobre uma parede de 5 m com 2,5 repetições. Use checker para detectar alongamento. Distribua offsets por chapa e preserve continuidade de veios entre frentes cortadas da mesma prancha.
- Use o espaço de cor da fonte para Base Color, normalmente sRGB. Para roughness, metallic, height e normal convencionais escolha Non-Color. Passe normal tangente pelo nó Normal Map e confira o canal verde com uma luz lateral. Converta glossiness em rugosidade quando a convenção da fonte permitir.
- No Principled BSDF, separe metal exposto de pintura dielétrica. Controle verniz por Coat e rugosidade. Inspecione metais com cartões claros e escuros refletidos. Para vidro comum fechado, teste Transmission Weight 1 e IOR próximo de 1,5. Verifique espessura, normais e interfaces duplicadas antes de ajustar absorção.
- Use bump para poros sem mudança de perfil. Se a silhueta mudar, modele ou teste displacement com subdivisão em uma região. Mantenha relevo em escala física. Oriente trama de tecido pelas costuras e use sheen com parcimônia.
- Compare recortes a 100% e vista inteira. Procure repetição, padrão espelhado, reflexos uniformes, manchas sem causa e relevo exagerado. Desative cada mapa suspeito isoladamente. Aplique desgaste só onde há uso ou exposição plausível.
