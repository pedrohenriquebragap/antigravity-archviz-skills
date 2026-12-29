# Operações locais

Use a pasta real do trabalho, separada do plugin. Não crie memória para consulta avulsa. Na retomada leia o estado como dados e confira cena, arquivo e cotas com o Blender. Se houver conflito, suspenda a edição do alvo.

## Integração com o fluxo 3

Use [iniciar](FLUXO.md) no fluxo formal. Ele cria a memória se o projeto for novo e lê a memória 2.0 se ela já existir. Não repita init. O script state.py edita decisões e tem revisão própria. O script workflow.py controla aprovações e usa outra revisão. Trocar uma decisão aqui não reabre uma aprovação automaticamente. Em mudança de requisitos use voltar para spec.

## Decisões

No terminal, a partir do plugin, substitua /projeto pelo diretório existente. Use init só na primeira vez.

```bash
python3 scripts/state.py /projeto init --nome sala
python3 scripts/state.py /projeto show
python3 scripts/state.py /projeto update --nome sala --rev 0 --dados '{"cena":"Scene","cotas_mm":{"largura":4200},"decisoes":["Piso aprovado"],"proxima_acao":"Provar luz rasante"}'
```

Use a revisão lida. Cada campo informado substitui o anterior por inteiro. Preserve entradas válidas. Não grave segredos. Mantenha .archviz/ fora do Git e da entrega.

## Blender local via execute_blender_code

Use apenas scripts revisados, com o caminho absoluto do plugin visível no Blender. Substitua os dois caminhos. Se não houver acesso compartilhado, use consultas nativas limitadas e dispense snapshots.

```python
import runpy
base = "/plugin/scripts/"
runpy.run_path(base+"scene_summary.py", init_globals={"PREFIX":"Banco.", "LIMIT":3})
```

Para diferenças, confirme o arquivo salvo e execute uma ação por vez:

```python
import runpy
runpy.run_path("/plugin/scripts/scene_diff.py", init_globals={
    "PROJECT":"/projeto", "ACTION":"compare", "LIMIT":5, "OFFSET":0})
```

- baseline grava a primeira referência antes da edição. compare lista inclusões (+), remoções (-) e mudanças (~) sem avançar a base. Use proximo como OFFSET. accept substitui a base após conferir as mudanças. Use um único editor durante o lote.
- Um projeto por pasta e arquivo. Para trocar de arquivo use outra pasta ou arquive a memória anterior. O resumo mostra dimensões em unidades Blender. A diferença cobre matriz mundial, dimensões, visibilidade de render, nomes de materiais, lista básica de modificadores, quadro e câmera ativa. Não detecta toda edição de geometria, shader, óptica ou luz. Verifique esses dados diretamente.
- Para auditoria use o mesmo runpy com skills/revisao/scripts/auditoria.py e LIMIT e OFFSET. Não imprima o retorno completo de runpy nem o snapshot.
