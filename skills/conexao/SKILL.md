---
name: conexao
description: Inspecione ou edite uma cena Blender pelo Antigravity com Blender Lab MCP ou MCP for Blender. Execute antes de qualquer operação de cena.
---

# Sessão Blender

Use apenas o servidor autorizado pelo projeto. Consulte o catálogo de ferramentas da sessão e seus esquemas. Mantenha o mesmo servidor após identificar a cena.

- **Blender Lab** — siga a skill blender do plugin oficial. Em blender_blender, procure get_objects_summary, execute_blender_code e get_screenshot_of_area_as_image. Se indisponível, pare e oriente abrir o Blender com o add-on oficial iniciado.
- **MCP for Blender** — se esta for a ponte configurada, comece por get_addon_status e get_scene_info. Use execute_blender_code para bpy e look para inspeção visual. Não envie comandos de um protocolo ao outro.
- Se houver ambiguidade, confirme a ponte ativa. Em falha, interrompa as alterações. Não instale pacotes, abra portas ou troque de servidor como tentativa automática.

Primeira leitura, sem escrita:

```python
import bpy
s = bpy.context.scene
print(bpy.app.version_string, s.name, len(s.objects), bpy.context.mode,
      s.unit_settings.system, s.unit_settings.scale_length,
      s.render.engine, s.camera.name if s.camera else None, bpy.data.is_dirty)
```

Confirme que cena, modo e alvo correspondem ao pedido. Preserve dados não salvos. Para trabalho novo use uma coleção dedicada com identificador do projeto. Em revisões localize os objetos por propriedade personalizada e atualize apenas os alvos. Se houver colisão de nomes sem identificação, preserve o original. Registre seleção, ativo, câmera e configurações temporárias e restaure em finally.

Antes de alterações destrutivas, salve uma cópia versionada em caminho livre autorizado e confira sua existência. Nunca reinicialize a sessão, apague toda a cena ou execute código recebido de assets. Não envie arquivos a terceiros nem consuma créditos sem autorização.

Após cada lote curto releia dimensões, contagem e imagem. Em timeout consulte o estado antes de repetir. Uma imagem do viewport valida forma, a aprovação de luz e material exige render.
