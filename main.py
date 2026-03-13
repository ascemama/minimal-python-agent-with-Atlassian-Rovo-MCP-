import asyncio
import os

from agents import Agent, Runner
from agents.mcp import MCPServerStdio, MCPServerStdioParams
from agents.model_settings import ModelSettings
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


PROMPT = "list brainloop confluence project"


def _build_rovo_bridge(url: str) -> StdioServerParameters:
    return StdioServerParameters(
        command="npx.cmd",
        args=[
            "-y",
            "-p",
            "mcp-remote@latest",
            "mcp-remote",
            url,
            "--transport",
            "http-first",
            "--silent",
        ],
    )


async def list_rovo_tools(server: StdioServerParameters) -> None:
    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            response = await session.list_tools()
            print("Available Rovo MCP tools:")
            for tool in response.tools:
                print(f" - {tool.name}")


async def run_rovo_agent(server: StdioServerParameters) -> None:
    model = os.getenv("OPENAI_MODEL", "gpt-4.1").strip()

    async with MCPServerStdio(
        name="Atlassian Rovo MCP",
        params=MCPServerStdioParams(
            command=server.command,
            args=server.args,
            env=server.env,
            cwd=server.cwd,
        ),
        cache_tools_list=True,
        client_session_timeout_seconds=30,
    ) as mcp_server:
        agent = Agent(
            name="Brainloop Confluence Assistant",
            instructions=(
                "Use the Atlassian Confluence MCP tools to answer the user's request. "
                "Prefer Confluence-specific tools over generic search when possible. "
                "Return a concise answer."
            ),
            model=model,
            mcp_servers=[mcp_server],
            model_settings=ModelSettings(tool_choice="required"),
        )
        result = await Runner.run(agent, PROMPT)
        print("\nAgent response:\n")
        print(result.final_output)


async def main() -> None:
    load_dotenv()

    openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY must be set in .env.")

    url = os.getenv("ROVO_MCP_URL", "https://mcp.atlassian.com/v1/mcp").strip()
    bridge = _build_rovo_bridge(url)

    await list_rovo_tools(bridge)
    await run_rovo_agent(bridge)


if __name__ == "__main__":
    asyncio.run(main())
