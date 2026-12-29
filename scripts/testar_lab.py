"""Teste de leitura com o lançador local do plugin oficial Blender para Antigravity."""

import argparse
import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def testar(root, porta, spec=None):
    config = json.loads((root / "mcp_config.json").read_text())["mcpServers"]["blender"]
    env = {
        **os.environ,
        **config.get("env", {}),
        "BLENDER_MCP_HOST": "127.0.0.1",
        "BLENDER_MCP_PORT": str(porta),
    }
    params = StdioServerParameters(
        command=config["command"],
        args=[arg.replace("${PLUGIN_ROOT}", str(root)) for arg in config["args"]],
        env=env,
    )
    script = Path(__file__).resolve().parents[1] / "skills/revisao/scripts/auditoria.py"
    settings = json.loads(spec.read_text(encoding="utf8")) if spec else {}
    policy = Path(__file__).with_name("audit_config.py").read_text(encoding="utf8")
    code = (
        policy
        + "\nAUDIT_CONFIG={'motor':motor,'options':options}\n"
        + f"MOTOR_ENTREGA={settings.get('motor_entrega', 'CYCLES')!r}\n"
        + f"AUDITORIA={settings.get('auditoria', {})!r}\n"
        + script.read_text(encoding="utf8")
    )
    async with (
        stdio_client(params) as (reader, writer),
        ClientSession(reader, writer) as client,
    ):
        await client.initialize()
        tools = {tool.name for tool in (await client.list_tools()).tools}
        if "execute_blender_code" not in tools:
            raise RuntimeError("Confira a versão do plugin Blender Lab.")
        result = await client.call_tool("execute_blender_code", {"code": code})
        if result.isError:
            raise RuntimeError("Falha na execução. Confira o add-on, host e porta.")
        payload = json.loads(result.content[0].text)
        if payload.get("status") != "ok":
            raise RuntimeError("O Blender não confirmou a leitura.")
        line = next(
            x for x in payload["stdout"].splitlines() if x.startswith("ARCHVIZ_JSON ")
        )
        print(
            json.dumps(json.loads(line.split(" ", 1)[1]), indent=2, ensure_ascii=False)
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--plugin", type=Path, default=Path.home() / ".gemini/config/plugins/blender"
    )
    parser.add_argument("--porta", type=int, required=True)
    parser.add_argument("--spec", type=Path, help="Especificação aprovada em JSON")
    args = parser.parse_args()
    if not 1 <= args.porta <= 65535:
        parser.error("Porta inválida.")
    asyncio.run(
        asyncio.wait_for(
            testar(args.plugin.resolve(), args.porta, args.spec), timeout=60
        )
    )
