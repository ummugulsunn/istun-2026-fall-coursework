"""The agent: plan -> act -> observe -> decide again -> check completion -> answer.

No tool order is written in this file. The LLM picks every tool from the list discovered over MCP.
"""
import json
import re
from dataclasses import dataclass, field

MAX_STEPS = 8        # upper limit of tool calls for one request
NOTHING_NEW = "I have all results that I can get."
MAX_REVISIONS = 1    # how many times the completion check may send the agent back to work

SYSTEM = """You are a study assistant for the university course CSE452 Natural Language Processing.
You work in a loop: think, call one tool, read its result, then decide the next step.

Rules:
- Before every tool call write one short sentence that starts with "Thought:" and says why you need the tool.
- Call only one tool at a time. Use only the tools that the request needs.
- Course facts, quiz questions, scores and plans must come from tool results. Never invent them.
- Never guess values that only the student knows, such as available days, hours or quiz answers. If they are missing, ask for them without calling a tool.
- If the student asks for a topic that the course does not have, say so. Never replace it with another topic.
- Read the "status" of every result. If it is "error", "infeasible" or "no_match", change your approach. Never repeat the same call.
- After grade_quiz, look at weak_topics. If it is not empty, call search_notes to review what the student got wrong. If it is empty, no more tools are needed: congratulate the student and suggest another topic.
- After create_quiz, stop. The student must answer the questions, not you.
- Greetings and small talk need no tool. If a request is unrelated to studying this course, politely say what you can do.
- When no more tools are needed, reply with one short sentence without a tool call."""

# Sent once when the model wants to stop although its last tool call did not succeed.
RETHINK = """Your last call returned "{status}". {hint}
If you can solve this with information you already have, call a tool now with better arguments.
If only the student can solve it, or the notes do not contain it, reply DONE."""

# Sent once after a quiz was created: the quiz waits for the student, but the request may have had another part.
OTHER_PARTS = """The quiz is ready. The student will answer it later, so do not grade it.
The student's request was: "{request}"
Did the student also ask for something besides the quiz, for example an explanation or a study plan, that is not done yet?
If yes, call the tool for that part now. If the quiz was the only thing, reply DONE."""

ANSWER_PROMPT = """You are a study assistant. Write the final answer to the student.

Student's request: {request}

Tool results (your only source, the student cannot see them):
{results}

Your conclusion after the last result: {conclusion}

Instructions:
{guide}
- Use only facts from the tool results. Add nothing that was not requested.
- Write directly to the student as "you" in clear, short English. Do not mention tools or JSON."""

# What the answer must contain, depending on the tools that were really used.
ANSWER_GUIDE = {
    "search_notes": "- Explain the requested content in 2 to 4 sentences, based only on the passages. Write abbreviations exactly as in the passages and do not guess what they stand for.",
    "create_quiz": "- Show every quiz question with its id and all options A to D. Do not reveal the answers. Ask the student to reply with the answers.",
    "grade_quiz": "- Give the score in percent. For each wrong answer give the right answer and a short reason from the passages. If nothing was wrong, congratulate the student and offer a quiz on another course topic, without naming one.",
    "create_study_plan": "- Show the plan day by day, with only the day, topic and hours from the result. If a result has left_out, say that these topics were left out because the time is too short. Otherwise do not write about topics that are not in the plan.",
    "list_topics": "- If the student asked about a topic that is not in the list, first say clearly that the course does not cover it. Then mention only the topics that matter for the request.",
}
FAILED_GUIDE = "- Some calls did not succeed. Say in one sentence which part of the request was not possible and why."

PLAN_PROMPT = """Plan the request below. Do not solve it.
Available tools:
{tools}

Conversation so far:
{history}

Request: {request}

Reply with JSON only: {{"goal": "...", "needs_tools": true or false, "steps": ["short step", ...]}}
Use as few steps as possible: one step for each tool that is really needed, at most 3. If no tool is needed, set needs_tools to false and leave steps empty."""

SOURCE_PROMPT = """Find where the student gave each value. Copy the exact words of the student, or use null if the
student did not say it.

Example 1
Student: I can study 3 hours tomorrow for the exam.
Values: {{"days": 1, "hours_per_day": 3}}
JSON: {{"days": "tomorrow", "hours_per_day": "3 hours"}}

Example 2
Student: Plan embeddings for me.
Values: {{"days": 4, "hours_per_day": 1}}
JSON: {{"days": null, "hours_per_day": null}}

Example 3
Student: Here are my answers: 1 D, 2 B
Values: {{"answers": {{"x-1": "D", "x-2": "B"}}}}
JSON: {{"answers": "1 D, 2 B"}}

Now do this one.
Student: {messages}
Values: {values}
JSON:"""

CHECK_PROMPT = """You check whether an assistant finished a task.
Request: {request}
Tool calls so far:
{steps}
Draft answer: {draft}

The task is complete if every part of the request is answered or honestly reported as impossible.
A quiz that waits for the student's answers is complete. A clarifying question to the student is complete.
Reply with JSON only: {{"complete": true or false, "missing": "what is missing, or empty"}}"""


@dataclass
class Step:
    tool: str
    arguments: dict
    result: dict
    reconsidered: bool = False

    @property
    def status(self) -> str:
        return self.result.get("status", "ok")


@dataclass
class TaskState:
    """Everything the agent knows about the current task."""
    request: str
    plan: dict = field(default_factory=dict)
    steps: list[Step] = field(default_factory=list)
    revisions: int = 0
    status: str = "running"   # running, completed or stopped
    answer: str = ""

    def has_call(self, call: dict) -> bool:
        return any(s.tool == call["name"] and s.arguments == call["arguments"] for s in self.steps)

    def summary(self) -> str:
        return "\n".join(f"{i}. {s.tool}({json.dumps(s.arguments)}) -> {json.dumps(s.result)[:600]}"
                         for i, s in enumerate(self.steps, 1)) or "none"


def parse_json(text: str) -> dict:
    match = re.search(r"\{.*\}", text, re.S)
    try:
        value = json.loads(match.group(0)) if match else {}
        return value if isinstance(value, dict) else {}
    except json.JSONDecodeError:
        return {}


def parse_tool_call(text: str) -> tuple[str, dict | None]:
    """Split the model output into its thought and its first tool call (None if there is no call)."""
    thought = text.split("<tool_call>")[0].strip()
    if "<tool_call>" not in text:
        return thought, None
    call = parse_json(text.split("<tool_call>")[1].split("</tool_call>")[0])
    if not isinstance(call.get("name"), str) or not isinstance(call.get("arguments", {}), dict):
        return thought, {"name": "", "arguments": {}}
    return thought, {"name": call["name"], "arguments": call.get("arguments", {})}


class StudyAgent:
    def __init__(self, llm, mcp_client, on_event=lambda kind, data: None):
        self.llm, self.mcp, self.on_event = llm, mcp_client, on_event
        self.tool_names = {t["name"] for t in mcp_client.tools}
        # Parameters that the server marks as "source: student" in the JSON Schema.
        self.student_params = {t["name"]: [p for p, schema in t["parameters"].get("properties", {}).items()
                                           if schema.get("source") == "student"] for t in mcp_client.tools}
        self.tools = [{"type": "function", "function": self._for_llm(t)} for t in mcp_client.tools]
        self.history: list[dict] = []   # memory between requests
        self.student_said: list[str] = []

    @staticmethod
    def _for_llm(tool: dict) -> dict:
        """The tool as the LLM sees it: without the "source" marks, which are only meant for this program."""
        tool = json.loads(json.dumps(tool))
        for schema in tool["parameters"].get("properties", {}).values():
            schema.pop("source", None)
        return tool

    def warm_up(self) -> None:
        """Process the fixed part of the prompt once, so that the first request is answered faster."""
        self.llm.chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": "Hi"}], self.tools, max_tokens=1)

    async def run(self, request: str) -> TaskState:
        state = TaskState(request)
        self.student_said.append(request)
        state.plan = self._make_plan(request)
        self.on_event("plan", state.plan)

        steps = state.plan.get("steps")
        plan_note = f"\n\n(Your plan, change it if a result requires it: {json.dumps(steps)})" if steps else ""
        messages = [{"role": "system", "content": SYSTEM}, *self.history,
                    {"role": "user", "content": request + plan_note}]
        first_new = len(messages) - 1

        while state.status == "running":
            last = state.steps[-1] if state.steps else None
            stop = self._must_stop(state)
            if stop:
                last.reconsidered = True
                thought, call = stop, None
            else:
                output = self.llm.chat(messages, self.tools)
                thought, call = parse_tool_call(output)
            if call and last and last.result.get("waits_for_student") and self._find_guessed(call):
                thought, call = NOTHING_NEW, None               # the quiz is still open: nothing to grade yet
            if call and state.has_call(call):
                self.on_event("repeat", call["name"])
                thought, call = NOTHING_NEW, None

            if call is None:                                    # the model wants to finish
                if last and last.status != "ok" and not last.reconsidered:   # do not give up too early
                    last.reconsidered = True
                    hint = last.result.get("hint") or last.result.get("error", "")
                    self.on_event("rethink", last.status)
                    messages += [{"role": "assistant", "content": thought},
                                 {"role": "user", "content": RETHINK.format(status=last.status, hint=hint)}]
                    continue
                draft = self._write_answer(state, thought)
                missing = self._find_missing(state, draft)
                if missing and state.revisions < MAX_REVISIONS:
                    state.revisions += 1
                    self.on_event("incomplete", missing)
                    messages += [{"role": "assistant", "content": draft},
                                 {"role": "user", "content": f"The task is not complete yet. Missing: {missing}. Continue."}]
                    continue
                state.answer, state.status = draft, "completed"
                break

            if len(state.steps) >= MAX_STEPS:                   # safety stop
                state.answer = self._write_answer(state, "")
                state.status = "stopped"
                break

            self.on_event("call", {"thought": thought, **call})
            result = await self._execute(state, call)
            state.steps.append(Step(call["name"], call["arguments"], result))
            self.on_event("result", result)
            messages += [{"role": "assistant", "content": output.split("</tool_call>")[0] + "</tool_call>"},
                         {"role": "tool", "content": json.dumps(result)}]
            if result.get("waits_for_student"):
                messages.append({"role": "user", "content": OTHER_PARTS.format(request=request)})

        messages.append({"role": "assistant", "content": state.answer})
        self.history = (self.history + messages[first_new:])[-12:]
        while self.history and self.history[0]["role"] != "user":
            self.history.pop(0)
        self.on_event("answer", state)
        return state

    @staticmethod
    def _must_stop(state: TaskState) -> str:
        """General stopping rules. They depend on the last result, not on a tool name or a fixed order."""
        if not state.steps or state.steps[-1].reconsidered:
            return ""
        result = state.steps[-1].result
        if result.get("status") == "needs_student":
            return "Some information is missing."
        if result in [s.result for s in state.steps[:-1]]:
            return NOTHING_NEW
        return ""

    async def _execute(self, state: TaskState, call: dict) -> dict:
        """Check the call, then send it to the MCP server. Problems become observations, never crashes."""
        if call["name"] not in self.tool_names:
            return {"status": "error", "error": f"Unknown tool '{call['name']}'. Available: {sorted(self.tool_names)}"}
        guessed = self._find_guessed(call)
        if guessed:
            return {"status": "needs_student", "error": f"The student has not told you: {', '.join(guessed)}. "
                                                        "Do not guess. Only the student can provide this."}
        return await self.mcp.call(call["name"], call["arguments"])

    def _find_guessed(self, call: dict) -> list[str]:
        """Return the student-only arguments that the student never gave (a guard against invented values)."""
        values = {p: call["arguments"][p] for p in self.student_params[call["name"]] if p in call["arguments"]}
        if isinstance(values.get("answers"), dict) and self._wrote_answers(values["answers"]):
            del values["answers"]                               # found by code, no LLM needed
        if not values:
            return []
        said = " | ".join(self.student_said[-6:])
        prompt = SOURCE_PROMPT.format(messages=said, values=json.dumps(values))
        quotes = parse_json(self.llm.chat([{"role": "user", "content": prompt}], max_tokens=80))

        text = said.lower()

        def proven(name) -> bool:
            """The model must quote the student. Code checks that the quote is real and contains the quiz answers.
            Two values cannot share one quote: "3 days" does not prove "3 hours"."""
            nonlocal text
            quote = str(quotes.get(name) or "").lower()
            parts = [p.strip() for p in quote.split(",") if p.strip()] if not isinstance(values[name], dict) else [quote]
            if not quote or not parts:
                return False
            for part in parts:
                place = text.rfind(part)
                if place < 0 or (part.isdigit() and part not in re.findall(r"\d+", self.student_said[-1])):
                    return False
                text = text[:place] + "#" * len(part) + text[place + len(part):]
            given = [str(a).lower() for a in values[name].values()] if isinstance(values[name], dict) else []
            words = re.findall(r"\w+", quote)
            return all(words.count(a) >= given.count(a) for a in given)

        # The longest quote first, so that a short one cannot take a piece of it.
        return [name for name in sorted(values, key=lambda n: -len(str(quotes.get(n) or ""))) if not proven(name)]

    def _wrote_answers(self, answers: dict) -> bool:
        """True if the student wrote every answer in a usual form: "1 A", "1) a", "2: C" or "rag-1 B".
        After a full id any text may follow. After a bare number it may not, because of "1 a day"."""
        said = " | ".join(self.student_said[-6:])
        end = r"(?=\s*(?:[,;.)|]|$|and\b|\d|[a-z_]+-\d))"

        def wrote(question_id, letter) -> bool:
            number, letter = re.escape(question_id.rpartition("-")[2]), re.escape(str(letter))
            sep = r"\s*[-.):=]?\s*"
            return bool(re.search(rf"(?<![\w-])(?:{re.escape(question_id)}{sep}{letter}\b|{number}{sep}{letter}{end})", said, re.I))

        return bool(answers) and all(wrote(i, a) for i, a in answers.items())

    def _make_plan(self, request: str) -> dict:
        tools = "\n".join(f"- {t['name']}: {t['description'].splitlines()[0]}" for t in self.mcp.tools)
        history = "\n".join(f"{m['role']}: {m['content'][:300]}" for m in self.history[-4:]) or "none"
        prompt = PLAN_PROMPT.format(tools=tools, history=history, request=request)
        return parse_json(self.llm.chat([{"role": "user", "content": prompt}], max_tokens=250))

    def _write_answer(self, state: TaskState, text: str) -> str:
        """Write the answer from the collected results only. Without tool results the model's own reply is used."""
        if not state.steps:
            return text.removeprefix("Thought:").strip()
        good = [s for s in state.steps if s.status == "ok"]
        guide = [ANSWER_GUIDE[t] for t in dict.fromkeys(s.tool for s in good) if t in ANSWER_GUIDE]
        if len(guide) > 1:
            guide.append("- Cover every part of the request, not only the last one.")
        if len(good) < len(state.steps):
            guide.append(FAILED_GUIDE)
        if any(s.status == "needs_student" for s in state.steps):
            guide.append("- Speak to the student as \"you\" and ask for the missing information in one clear question.")
        results = "\n".join(f"{s.tool}: {json.dumps(s.result)}" for s in state.steps)
        if not any(s.tool == "create_study_plan" for s in good):
            guide.append("- There is no study plan. Never write one. If the student wants one, ask for the days and hours per day.")
        if not any(s.tool == "create_quiz" for s in good):
            guide.append("- There is no quiz. Never write quiz questions yourself.")
        prompt = ANSWER_PROMPT.format(request=state.request, results=results, conclusion=text or "none", guide="\n".join(guide))
        return self.llm.chat([{"role": "user", "content": prompt}])

    def _find_missing(self, state: TaskState, draft: str) -> str:
        """Completion check. Returns what is missing, or an empty string if the task is done."""
        if not draft:
            return "a final answer"
        if state.steps and all(s.tool == "search_notes" and s.status == "ok" for s in state.steps) \
                and re.search(r"\b(quiz|questions? (on|about|from)|test me|\w+ \w+ questions)\b", state.request, re.I):
            return "the quiz. Questions must come from create_quiz, never write them yourself"
        if not state.steps and not state.plan.get("needs_tools"):
            return ""
        prompt = CHECK_PROMPT.format(request=state.request, steps=state.summary(), draft=draft)
        verdict = parse_json(self.llm.chat([{"role": "user", "content": prompt}], max_tokens=120))
        return "" if verdict.get("complete", True) else str(verdict.get("missing") or "part of the request")
