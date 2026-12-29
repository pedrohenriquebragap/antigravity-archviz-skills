# Revisão antes da entrega

Aplique [conexao](../skills/conexao/SKILL.md). Execute a [auditoria](../skills/revisao/scripts/auditoria.py) por páginas. O script considera malhas da cena sem hide_render e imagens FILE do arquivo. Instâncias, exclusões de camada, sequências e UDIM exigem conferência própria.

| Verificação | Evidência mínima | Se falhar |
|---|---|---|
| Dimensões | Duas cotas e diagonal comparadas ao briefing | Voltar à calibração |
| Apoios e vãos | Corte e sombra de contato | Corrigir geometria |
| Superfícies | Close de aresta, veio e reflexo | Revisar UV, normais e raio |
| Fotografia | Vista inteira e recortes de sombra e altas luzes a 100% | Repetir prova A/B |
| Portabilidade | Cópia reaberta em processo separado, sem dependências faltantes | Resolver caminhos e licenças |

Classifique cada item como confirmado, pendente ou bloqueado. Uma escala local diferente de um pode ser intencional. Nunca aplique correções em massa. Zero avisos técnicos não aprova a imagem.

Salve em destino livre, por exemplo sala_v003.blend e sala_v003_cam01.png. Confira câmera ativa, resolução efetiva, borda de render desativada quando apropriado e formato real. Empacote apenas recursos redistribuíveis. Registre versões, licenças, parâmetros e desvios. Se não puder visualizar o render, marque a revisão visual pendente.
