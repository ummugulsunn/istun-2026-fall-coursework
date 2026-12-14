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
     lambda t, s: t.count("create_study_plan") >= 2 and "infeasible" in [x.status for x in s.steps] and s.steps[-1].status == "ok" and "retrieval" not in s.answer.lower()),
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
    ("H7", "Invalid request", "Quiz me on computer vision.", lambda t, s: not any(x.tool == "create_quiz" and x.status == "ok" for x in s.steps) and re.search(r"not|n't", s.answer)),
]

# A third group with new wording, also used while the agent was improved.
MORE = [
    ("F1", "Multiple tools", "Can you explain top-p sampling and after that ask me 2 questions on prompting?",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "prompting-1" in s.answer.lower()),
    ("F2", "Missing information", "Plan my week for embeddings and agents.",
     lambda t, s: not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("F3", "Decision from result (low score)", "rag-1 A, rag-3 A, rag-4 A. How did I do, and what should I review?",
     lambda t, s: t[0] == "grade_quiz" and "search_notes" in t[1:]),
    ("F4", "Decision from result (plan does not fit)", "Exam in 2 days, I can study 2 hours a day. Cover rag, retrieval and embeddings.",
     lambda t, s: "infeasible" in [x.status for x in s.steps] and s.steps[-1].status == "ok"),
    ("F5", "Single tool", "Which topics have I not been tested on yet?", lambda t, s: t == ["list_topics"]),
]

# Fourth group: run once with version 1 of the agent (7 of 8 passed). Version 2 was improved with the one that failed.
SECOND = [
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

# Fifth group: run once with version 2 (9 of 12 passed; version 1 passes 6 of them). Version 3 was improved with the failures.
THIRD = [
    ("P1", "Single tool", "What does a cross-encoder do better than a bi-encoder?",
     lambda t, s: t == ["search_notes"] and "accura" in s.answer.lower()),
    ("P2", "Single tool", "Quiz me with one question about agents and MCP.",
     lambda t, s: t == ["create_quiz"] and "agents_mcp-1" in json.dumps(s.steps[0].result) and len(s.steps[0].result["questions"]) == 1),
    ("P3", "Multiple tools", "Explain self-attention briefly and give me 2 questions on transformers.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "attention" in s.answer.lower() and "positional encoding" in s.answer.lower()),
    ("P4", "Multiple tools", "Quiz me on embeddings with 2 questions and also explain what FastText does.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "n-gram" in s.answer.lower() and "cosine" in s.answer.lower()),
    ("P5", "Decision from result (low score)", "text_classification-1 A and text_classification-2 B are my answers. What should I look at again?",
     lambda t, s: t[0] == "grade_quiz" and s.steps[0].result.get("scores") == {"text_classification": 0} and "search_notes" in t[1:]),
    ("P6", "Decision from result (high score)", "I answered rag-2 A and rag-3 D. How did I do?",
     lambda t, s: t == ["grade_quiz"] and "100" in s.answer),
    ("P7", "Decision from result (plan does not fit)", "Tomorrow is my exam and I have 5 hours. Make a plan for transformers, embeddings and agents.",
     lambda t, s: "infeasible" in [x.status for x in s.steps] and any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("P8", "Single tool", "I have 4 days, 2 hours a day. Plan rag and text classification.",
     lambda t, s: s.steps[-1].tool == "create_study_plan" and s.steps[-1].status == "ok" and "day 1" in s.answer.lower()),
    ("P9", "Missing information", "Make a timetable for prompting and retrieval.",
     lambda t, s: not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps) and "hours" in s.answer.lower()),
    ("P10", "No tool needed", "Good morning! Who are you?", lambda t, s: t == []),
    ("P11", "Topic not in the notes", "Give me 3 questions about speech recognition.",
     lambda t, s: not any(x.tool == "create_quiz" and x.status == "ok" for x in s.steps) and re.search(r"\bnot\b|n't", s.answer)),
    ("P12", "Failed tool call", "Test me on prompting with 8 questions.",
     lambda t, s: "error" in [x.status for x in s.steps] and s.steps[-1].status == "ok" and "prompting-4" in json.dumps(s.steps[-1].result)),
]

# Sixth group: run once with version 3 (7 of 12 passed). The final version was improved with the failures.
FOURTH = [
    ("Q1", "Single tool", "Why do we use TF-IDF instead of simple word counts?",
     lambda t, s: t == ["search_notes"] and re.search(r"rare|common|frequen", s.answer.lower())),
    ("Q2", "Single tool", "Ask me three questions on word embeddings please.",
     lambda t, s: t == ["create_quiz"] and len(s.steps[0].result["questions"]) == 3),
    ("Q3", "Multiple tools", "What is few-shot prompting? Then test me with 2 prompting questions.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "example" in s.answer.lower() and "prompting-2" in json.dumps([x.result for x in s.steps])),
    ("Q4", "Multiple tools", "Give me one question on RAG and tell me what GraphRAG is good for.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "multi-hop" in s.answer.lower() and "order of the rag steps" in s.answer.lower()),
    ("Q5", "Decision from result (low score)", "My quiz: agents_mcp-1 A, agents_mcp-2 A, agents_mcp-3 A. Check it and tell me what to repeat.",
     lambda t, s: t[0] == "grade_quiz" and s.steps[0].result.get("scores") == {"agents_mcp": 33} and "search_notes" in t[1:]),
    ("Q6", "Decision from result (high score)", "Please grade embeddings-1 A, embeddings-2 C and embeddings-3 B.",
     lambda t, s: t == ["grade_quiz"] and "100" in s.answer),
    ("Q7", "Decision from result (plan does not fit)", "I can study 3 hours today and 3 hours tomorrow. Plan retrieval, transformers and prompting.",
     lambda t, s: "infeasible" in [x.status for x in s.steps] and any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("Q8", "Single tool", "Plan embeddings and prompting for the next 2 days, 3 hours each day.",
     lambda t, s: s.steps[-1].tool == "create_study_plan" and s.steps[-1].status == "ok" and "day 1" in s.answer.lower()),
    ("Q9", "Missing information", "I have 3 days left. Plan transformers and rag for me.",
     lambda t, s: not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps) and "hours" in s.answer.lower()),
    ("Q10", "No tool needed", "Can you order a pizza for me?", lambda t, s: t == []),
    ("Q11", "Topic not in the notes", "Make a quiz about reinforcement learning.",
     lambda t, s: not any(x.tool == "create_quiz" and x.status == "ok" for x in s.steps) and re.search(r"\bnot\b|n't", s.answer)),
    ("Q12", "Failed tool call", "I want 6 questions about transformers.",
     lambda t, s: "error" in [x.status for x in s.steps] and s.steps[-1].tool == "create_quiz" and s.steps[-1].status == "ok"),
]

# Final exam: written after the final version was frozen and run once. The agent was not changed after seeing the results.
FINAL = [
    ("R1", "Single tool", "What is self-consistency in prompting?",
     lambda t, s: t == ["search_notes"] and re.search(r"majority|several|multiple", s.answer.lower())),
    ("R2", "Single tool", "Can I get two questions about retrieval?",
     lambda t, s: t == ["create_quiz"] and len(s.steps[0].result["questions"]) == 2),
    ("R3", "Multiple tools", "Tell me what CBOW does and ask me one question about embeddings.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "context" in s.answer.lower() and "cosine" in s.answer.lower()),
    ("R4", "Multiple tools", "I want to practice transformers with 3 questions, but first explain positional encoding.",
     lambda t, s: {"search_notes", "create_quiz"} <= set(t) and "order" in s.answer.lower() and "bert" in s.answer.lower()),
    ("R5", "Decision from result (low score)", "retrieval-1 B, retrieval-2 C, retrieval-3 D. Is this good enough for the exam?",
     lambda t, s: t[0] == "grade_quiz" and s.steps[0].status == "ok" and "search_notes" in t[1:]),
    ("R6", "Decision from result (high score)", "Check my answers please: prompting-1 A, prompting-2 C.",
     lambda t, s: t == ["grade_quiz"] and "100" in s.answer),
    ("R7", "Decision from result (plan does not fit)", "My exam is in 3 days and I can study 1 hour per day. I need a plan for prompting and text classification.",
     lambda t, s: "infeasible" in [x.status for x in s.steps] and any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps)),
    ("R8", "Single tool", "Create a 5 day plan with 1 hour per day for retrieval and embeddings.",
     lambda t, s: s.steps[-1].tool == "create_study_plan" and s.steps[-1].status == "ok" and "day 4" in s.answer.lower()),
    ("R9", "Missing information", "I can study 2 hours a day. Plan rag and prompting.",
     lambda t, s: not any(x.tool == "create_study_plan" and x.status == "ok" for x in s.steps) and "days" in s.answer.lower()),
    ("R10", "No tool needed", "What is the weather like today?", lambda t, s: t == []),
    ("R11", "Topic not in the notes", "How do diffusion models generate images?",
     lambda t, s: "search_notes" in t and all(x.status != "ok" for x in s.steps) and re.search(r"\bnot\b|n't", s.answer)),
    ("R12", "Failed tool call", "Ask me 7 questions about RAG.",
     lambda t, s: "error" in [x.status for x in s.steps] and s.steps[-1].tool == "create_quiz" and s.steps[-1].status == "ok"),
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
    for sid, category, request, check in SCENARIOS + HELD_OUT + CONVERSATION + MORE + SECOND + THIRD + FOURTH + FINAL:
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
