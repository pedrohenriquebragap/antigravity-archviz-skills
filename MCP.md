# Antigravity e Blender via MCP

O plugin archviz fornece instruções e uma auditoria local. A ponte dá acesso ao Blender e pode executar Python com as permissões do usuário. Restrinja o serviço à máquina local, confira os scripts e trabalhe com arquivos confiáveis. Preserve uma cópia versionada antes de editar um projeto existente.

## Caminho recomendado • Blender Lab

1. Instale o [Blender](https://www.blender.org/download/) e siga a [instalação do Blender Lab MCP](https://www.blender.org/lab/mcp-server/). Ative e inicie o add-on no Blender.
2. No catálogo de plugins do Antigravity, habilite **Blender** do Google. Confira com `agy plugin list`. Em instalações personalizadas, a variável BLENDER_PATH deve apontar para o executável completo.
3. Com o Blender aberto, inicie uma nova sessão do Antigravity. Use `/archviz:conexao` e peça uma leitura. Compare o nome da cena e a quantidade de objetos com o Outliner. O servidor do plugin é identificado como blender_blender.
4. Abra uma cópia da galeria e solicite `/archviz:revisao`. Peça primeiro o relatório ARCHVIZ_JSON e depois a inspeção visual. A cena original da demonstração tem 112 malhas, câmera ativa e resolução de 1440 × 810.

## Se já usa MCP for Blender

Mantenha o adaptador e o add-on correspondentes ao [MCP for Blender](https://github.com/ahujasid/blender-mcp). Verifique a configuração com `agy mcp list`. Peça explicitamente a essa ponte get_addon_status e get_scene_info antes de iniciar. Confira quais ferramentas foram expostas na sessão. O nome do servidor sozinho não identifica o protocolo.

Se dois add-ons apontam para a mesma porta, deixe ativo apenas o par escolhido ou separe as portas nos dois lados. Em caso de timeout, confira se há outra sessão usando a conexão, se o Blender está ocupado e se o add-on corresponde ao servidor. Interrompa a operação e releia a cena antes de repetir uma alteração. Nunca reinicialize a cena para testar a comunicação.

## Teste opcional do lançador oficial

Para quem já tem o plugin oficial instalado e a extensão com o comando blender_mcp, abra uma instância separada com a demonstração. Use uma porta local livre. No primeiro terminal:

```bash
blender -b renders/v001/galeria.blend -c blender_mcp --host 127.0.0.1 --port 19887
```

Em outro terminal, com Python e o SDK Python MCP 1.x ou uv:

```bash
uv run --no-project --with 'mcp>=1.10,<2' python scripts/testar_lab.py --porta 19887
```

O teste inicia o lançador definido pelo plugin local em `~/.gemini/config/plugins/blender/mcp_config.json` e executa apenas a auditoria na instância de teste. Revise essa configuração antes de usá-la. Para outro diretório passe `--plugin CAMINHO`. O teste foi desenvolvido para o plugin Blender 1.0.0 com Blender Lab 1.0.3. Encerre o primeiro processo com Ctrl+C após a leitura.

O JSON mostra oito avisos por padrão e aceita até 30 por página. Consulte [memória e paginação](MEMORIA.md). Confira o total, as unidades e a imagem. Para a galeria original espere zero avisos. O teste cobre o transporte e o script de leitura. A escolha de ferramentas pelo modelo em uma conversa pode variar.
