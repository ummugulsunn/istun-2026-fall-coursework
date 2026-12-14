"""Terminal interface. Run: python main.py   or   python main.py "your request" """
import asyncio
import json
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

from agent.agent import StudyAgent
from agent.llm import load_llm
from agent.mcp_client import StudyMCPClient

console = Console()
COLORS = {"ok": "green", "error": "red", "infeasible": "yellow", "no_match": "yellow", "needs_student": "yellow"}


def show(kind: str, data) -> None:
    """Print every step, so that the tool calls and their results can be followed live."""
    if kind == "plan":
        steps = data.get("steps") or ["No tool needed"]
        console.print("[bold cyan]PLAN[/]")
        for i, step in enumerate(steps, 1):
            console.print(f"  {i}. {step}", markup=False)
    elif kind == "call":
        if data["thought"]:
            console.print(f"\n{data['thought']}", style="italic", markup=False)
        console.print(Text.assemble(("MCP CALL ", "bold magenta"), f"{data['name']}({json.dumps(data['arguments'])})"))
    elif kind == "result":
        status = data.get("status", "ok")
        body = json.dumps({k: v for k, v in data.items() if k != "status"}, ensure_ascii=False)
        body = body[:500] + (" ..." if len(body) > 500 else "")
        console.print(Text.assemble((f"RESULT {status} ", f"bold {COLORS.get(status, 'white')}"), body))
    elif kind == "rethink":
        console.print(f"[bold yellow]RETHINK:[/] last result was '{data}', looking for another way")
    elif kind == "repeat":
        console.print(f"[bold yellow]STOP:[/] {data} was already called with the same arguments")
    elif kind == "incomplete":
        console.print("[bold yellow]CHECK: not complete.[/]", end=" ")
        console.print(str(data), markup=False)
    elif kind == "answer":
        tools = " -> ".join(s.tool for s in data.steps) or "none"
        console.print(Panel(Markdown(data.answer), title="ANSWER", border_style="green"))
        console.print(f"Status: {data.status} | Tools used: {tools}\n", style="dim", markup=False)


async def main() -> None:
    console.print("Loading the language model ...", style="dim")
    llm = load_llm()
    async with StudyMCPClient() as mcp_client:
        console.print(f"Model: {llm.name}", markup=False)
        console.print("Tools discovered over MCP: " + ", ".join(t["name"] for t in mcp_client.tools) + "\n", markup=False)
        agent = StudyAgent(llm, mcp_client, show)
        agent.warm_up()
        if len(sys.argv) > 1:
            await agent.run(" ".join(sys.argv[1:]))
            return
        console.print("Type your request. 'exit' ends the program.\n", style="dim")
        while True:
            try:
                request = console.input("[bold]You:[/] ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if request.lower() in ("exit", "quit"):
                break
            if request:
                await agent.run(request)


if __name__ == "__main__":
    asyncio.run(main())
