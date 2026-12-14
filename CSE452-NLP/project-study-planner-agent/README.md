# Study Planner Agent (MCP-based agentic AI system)

CSE452 Natural Language Processing, term project
Ümmügülsün Türkmen, 230611056 (individual project)

A study assistant for the CSE452 course. The student writes a request in plain English. The agent plans the task, discovers the tools of a custom MCP server, chooses tools one by one, reads every result and decides again until the task is done.

## How it works

```
User request -> Agent (Qwen3-4B) -> MCP client ==stdio==> MCP server -> 5 tools
                   ^                                          |
                   +------------- observation <---------------+
```

1. **Plan**: the LLM writes a short plan and decides whether tools are needed.
2. **Act**: the LLM picks one tool from the list discovered over MCP. The code contains no fixed tool order; the system prompt only gives general guidelines.
3. **Observe**: the result is added to the task state (`ok`, `error`, `infeasible`, `no_match` or `needs_student`).
4. **Decide again**: the LLM calls another tool, corrects a failed call or stops.
5. **Check**: a separate LLM call checks whether the request is fully answered. If not, the agent continues.

| MCP tool | Purpose |
|---|---|
| `list_topics` | Topics, difficulty, study hours and last quiz scores |
| `search_notes` | BM25 search in the course notes |
| `create_quiz` | Multiple-choice quiz for one topic |
| `grade_quiz` | Grades answers, saves scores, reports weak topics |
| `create_study_plan` | Day-by-day plan, reports when the topics do not fit |

## Files

| Path | Content |
|---|---|
| `main.py` | Terminal interface that shows the plan, MCP calls and results |
| `agent/agent.py` | Agent loop, planning, task state, completion check |
| `agent/mcp_client.py` | MCP client and tool discovery |
| `agent/llm.py` | Language model backends |
| `server/study_server.py` | MCP server and the five tools |
| `data/` | Course notes and question bank |
| `tests/` | Server tests, agent scenarios and their results |

## Installation

Requires Python 3.11 or newer. Tested with Python 3.13 on macOS (Apple M2).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On a Mac with Apple silicon nothing else is needed. The first start downloads the model (about 2.3 GB). After that it works offline. No API key is used.

On other computers, run any OpenAI-compatible server with a model that supports tool calling, for example Ollama (this mode was tried with `mlx_lm.server`, not with Ollama):

```bash
ollama pull qwen3:4b
export LLM_URL=http://localhost:11434/v1
export LLM_MODEL=qwen3:4b
```

## Run

```bash
python main.py                                   # conversation
python main.py "Quiz me on transformers"         # one request
```

Example requests:

- `Why are attention scores divided by the square root of d_k?`
- `Give me a 3-question quiz about retrieval.` and then `My answers are 1 A, 2 A, 3 C.`
- `Make a study plan for transformers, rag and embeddings. I have 2 days and 3 hours per day.`

Scores are saved in `data/progress.json`. Delete the file to start from zero.

## Tests

```bash
python tests/test_server.py       # all tools through a real MCP client, no LLM
python tests/run_scenarios.py     # agent scenarios with the LLM, writes tests/results.json
```
