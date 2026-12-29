---
name: conexao
description: Conecte o Blender Lab MCP ou MCP for Blender e opere a cena.
---

# Sessão

Confirme a ponte e o catálogo uma vez por sessão. Blender Lab requer a skill blender e blender_blender. Para MCP for Blender use get_addon_status e get_scene_info com limite baixo. Em falha pare, confira o add-on e [diagnostique](../../MCP.md). Nunca troque de protocolo automaticamente.

Via execute_blender_code obtenha [resumo](../../scripts/scene_summary.py) e confirme cena, modo, unidades, alvo e dados não salvos. Use [memória e diferenças](../../MEMORIA.md) na edição contínua.

- Preserve originais. Antes de destruir, confirme cópia versionada. Nunca reinicialize, apague a cena, rode código de assets ou envie dados e créditos sem autorização.
- Agrupe mudanças relacionadas em coleção identificada. Atualize só alvos confirmados por identificador. Restaure seleção, ativo e ajustes temporários em finally.
- Meta de 250 tokens por resumo e 350 por diferença. Confira cotas após cada lote e releia após timeout antes de repetir. Peça prévia só se a mudança exigir avaliação visual. Valide acabamento com render.
