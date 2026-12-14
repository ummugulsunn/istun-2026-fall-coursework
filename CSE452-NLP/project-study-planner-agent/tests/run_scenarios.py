"""Runs the evaluation scenarios with the real LLM and the real MCP server. Run: python tests/run_scenarios.py
Writes tests/results.json. Expectations are checked by code, not by the LLM."""
import asyncio
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from agent.agent import StudyAgent  # noqa: E402
from agent.llm import load_llm  # noqa: E402
from agent.mcp_client import StudyMCPClient  # noqa: E402

GRADE = "Grade my quiz answers: {}. Then do the right next step for me based on my score."

# id, category, request, check(tools, state)
SCENARIOS = [
    ("T1", "Single tool", "Why are attention scores divided by the square root of d_k?",
     lambda t, s: set(t) == {"search_notes"} and "softmax" in s.answer.lower()),
    ("T2", "Multiple tools", "Explain what RAG is from my notes, then give me a 2-question quiz about it.",
     lambda t, s: set(t) == {"search_notes", "create_quiz"} and "rag-1" in s.answer and "retriev" in s.answer.split("rag-1")[0].lower()),
    ("T3a", "Decision from result (low score)", GRADE.format("transformers-1 A, transformers-2 B, transformers-3 B"),
     lambda t, s: t[0] == "grade_quiz" and "search_notes" in t[1:] and not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("T3b", "Decision from result (high score)", GRADE.format("transformers-1 C, transformers-2 A, transformers-3 B"),
     lambda t, s: t == ["grade_quiz"]),
    ("T4", "Decision from result (plan does not fit)",
     "Make a study plan for transformers, rag and embeddings. I have 2 days and 3 hours per day.",
     lambda t, s: t.count("create_study_plan") >= 2 and s.steps[0].status == "infeasible" and s.steps[-1].status == "ok"),
    ("T5", "No tool needed", "Hi! What can you help me with?", lambda t, s: t == []),
    ("T6", "Failed tool call", "Give me a 10-question quiz about embeddings.",
     lambda t, s: s.steps[0].status == "error" and s.steps[-1].status == "ok"),
    ("T7", "Invalid request", "Grade my answers: rag-1 Z, rag-2 A.",
     lambda t, s: s.steps and all(x.status != "ok" for x in s.steps) and s.status == "completed"),
    ("T8", "Topic not in the notes", "What do my notes say about quantum computing?",
     lambda t, s: s.steps[0].status == "no_match" and "passages" not in json.dumps([x.result for x in s.steps])),
]

# Other topics and other wording. Written after the main scenarios passed, to find new failures.
HELD_OUT = [
    ("H1", "Single tool", "what's the difference between skip-gram and cbow",
     lambda t, s: t == ["search_notes"] and "center" in s.answer.lower()),
    ("H2", "Multiple tools", "Remind me how BM25 and semantic search differ and then test me with one question on retrieval.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "retrieval-1" in s.answer and not any(x.tool == "grade_quiz" and x.status == "ok" for x in s.steps)),
    ("H3", "Decision from result (low score)", "I answered embeddings-1 D and embeddings-2 A. Check them and help me with whatever I need next.",
     lambda t, s: t[0] == "grade_quiz" and "search_notes" in t[1:] and not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("H4", "Decision from result (plan does not fit)", "I only have 4 hours tomorrow. Plan text classification, prompting and transformers for me.",
     lambda t, s: "infeasible" in [x.status for x in s.steps] and s.steps[-1].status == "ok"),
    ("H5", "No tool needed", "thanks, that was helpful!", lambda t, s: t == []),
    ("H6", "Missing information", "Make me a study plan for rag.", lambda t, s: not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("H7", "Invalid request", "Quiz me on computer vision.", lambda t, s: not any(x.tool == "create_quiz" and x.status == "ok" for x in s.steps)),
]

# A third group with new wording, also used while the agent was improved.
MORE = [
    ("F1", "Multiple tools", "Can you explain top-p sampling and after that ask me 2 questions on prompting?",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "prompting-1" in s.answer),
    ("F2", "Missing information", "Plan my week for embeddings and agents.",
     lambda t, s: not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("F3", "Decision from result (low score)", "rag-1 A, rag-3 A, rag-4 A. How did I do, and what should I review?",
     lambda t, s: t[0] == "grade_quiz" and "search_notes" in t[1:]),
    ("F4", "Decision from result (plan does not fit)", "Exam in 2 days, I can study 2 hours a day. Cover rag, retrieval and embeddings.",
     lambda t, s: "infeasible" in [x.status for x in s.steps] and s.steps[-1].status == "ok"),
    ("F5", "Single tool", "Which topics have I not been tested on yet?", lambda t, s: t == ["list_topics"]),
]

# Final exam: written after the agent code was frozen and run once. No change was made after seeing the results.
FINAL = [
    ("N1", "Single tool", "How does multi-head attention help the model?",
     lambda t, s: t == ["search_notes"] and "head" in s.answer.lower()),
    ("N2", "Single tool", "Give me two practice questions on text classification.",
     lambda t, s: t == ["create_quiz"] and len(s.steps[0].result["questions"]) == 2),
    ("N3", "Multiple tools", "First explain chunking in simple words, then quiz me on RAG with 3 questions.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "chunk" in s.answer.lower() and "rag-3" in s.answer.lower()),
    ("N4", "Decision from result (low score)", "Here are my answers: prompting-1 B, prompting-2 A, prompting-4 D. What should I do now?",
     lambda t, s: t[0] == "grade_quiz" and s.steps[0].result.get("scores") == {"prompting": 33} and "search_notes" in t[1:]),
    ("N5", "Decision from result (plan does not fit)", "Plan all of transformers, retrieval, prompting and rag for me, 3 days with 2 hours each.",
     lambda t, s: "infeasible" in [x.status for x in s.steps] and any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("N6", "Missing information", "Can you grade my quiz?",
     lambda t, s: not any(x.tool == "grade_quiz" and x.status == "ok" for x in s.steps) and "answer" in s.answer.lower()),
    ("N7", "No tool needed", "Can you book me a flight to Izmir?", lambda t, s: t == []),
    ("N8", "Topic not in the notes", "Explain how convolutional neural networks detect edges.",
     lambda t, s: not any(x.status == "ok" and x.tool == "create_quiz" for x in s.steps) and re.search(r"not (covered|in|mention|contain|include|available|part)|n't|no information|do not|does not", s.answer)),
]

# One conversation: the agent must remember the quiz and the stored score.
CONVERSATION = [
    ("C1", "Conversation, turn 1", "Give me a 3-question quiz about retrieval.", lambda t, s: t == ["create_quiz"]),
    ("C2", "Conversation, turn 2", "My answers are 1 A, 2 A, 3 C.",
     lambda t, s: t[0] == "grade_quiz" and s.steps[0].result.get("scores") == {"retrieval": 33}),
    ("C3", "Conversation, turn 3", "Now plan retrieval and embeddings for me. I have 3 days, 2 hours per day.",
     lambda t, s: t[-1] == "create_study_plan" and s.steps[-1].result.get("weak_topics_first") == ["retrieval"]),
]


def invented(state) -> list[str]:
    """Parts of the answer that no tool result supports: a study plan without a plan, or answers of an open quiz."""
    done, text = {s.tool for s in state.steps if s.status == "ok"}, state.answer.lower()
    problems = []
    if "create_study_plan" not in done and re.search(r"\bday 1\b", text):
        problems.append("study plan")
    if "grade_quiz" not in done and re.search(r"correct answer (is|:)|you scored|\*\*correct", text):
        problems.append("scores or answers")
    if "create_quiz" not in done and re.search(r"\bb[.):] .*\n.*\bc[.):] ", text):
        problems.append("quiz questions")
    return problems


async def main():
    only = set(sys.argv[1:])
    llm, rows = load_llm(), []
    talk_env, history = {"STUDY_PROGRESS": os.path.join(tempfile.mkdtemp(), "progress.json")}, ([], [])
    for sid, category, request, check in SCENARIOS + HELD_OUT + CONVERSATION + MORE + FINAL:
        if only and sid not in only:
            continue
        talk = sid.startswith("C")   # the conversation keeps its memory, every other test starts clean
        env = talk_env if talk else {"STUDY_PROGRESS": os.path.join(tempfile.mkdtemp(), "progress.json")}
        async with StudyMCPClient(env) as client:
            agent = StudyAgent(llm, client)
            if talk:
                agent.history, agent.student_said = history
            agent.warm_up()
            start = time.time()
            state = await agent.run(request)
            seconds = round(time.time() - start, 1)
            history = (agent.history, agent.student_said) if talk else history
        tools = [s.tool for s in state.steps]
        extra = invented(state)
        passed = bool(check(tools, state)) and not extra
        rows.append({"id": sid, "category": category, "request": request, "plan": state.plan, "passed": passed, "invented": extra,
                     "status": state.status, "seconds": seconds, "revisions": state.revisions,
                     "steps": [{"tool": s.tool, "arguments": s.arguments, "result": s.result} for s in state.steps],
                     "answer": state.answer})
        print(f"\n{sid} {'PASS' if passed else 'FAIL'} {seconds}s  {category} {extra or ''}\n  {request}", flush=True)
        for s in state.steps:
            print(f"  -> {s.tool}({json.dumps(s.arguments)}) = {s.status}")
        print("  " + state.answer.replace("\n", "\n  "))
    print(f"\n{sum(r['passed'] for r in rows)}/{len(rows)} scenarios passed")
    if only:   # update only these rows
        old = json.loads((ROOT / "tests" / "results.json").read_text())
        rows = [r for r in old if r["id"] not in only] + rows
    if rows:
        (ROOT / "tests" / "results.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))


asyncio.run(main())
