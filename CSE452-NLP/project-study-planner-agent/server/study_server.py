"""Custom MCP server: study tools for the CSE452 course.

Run by the agent as a separate process; they talk over stdio with the MCP protocol.
Every tool is a plain Python function. The server never calls an LLM.
"""
import json
import math
import os
import re
from datetime import date
from pathlib import Path
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

DATA = Path(__file__).resolve().parent.parent / "data"
PROGRESS_FILE = Path(os.environ.get("STUDY_PROGRESS", DATA / "progress.json"))
PASS_SCORE = 60  # below this a topic counts as weak

# Marks parameters in the JSON Schema that only the student can provide. The agent must not guess them.
FROM_STUDENT = Field(json_schema_extra={"source": "student"})

mcp = MCPServer("study-server", log_level="ERROR")


# ---------- data loading ----------
def load_topics() -> dict:
    """Read every note file into {topic_id: {title, hours, difficulty, sections}}."""
    topics = {}
    for path in sorted((DATA / "notes").glob("*.md")):
        head, *sections = path.read_text(encoding="utf-8").split("\n## ")
        topics[path.stem] = {
            "title": re.search(r"^# (.+)$", head, re.M).group(1),
            "difficulty": int(re.search(r"^difficulty: (\d+)$", head, re.M).group(1)),
            "hours": int(re.search(r"^hours: (\d+)$", head, re.M).group(1)),
            "sections": [s.strip().split("\n", 1) for s in sections],
        }
    return topics


TOPICS = load_topics()
QUESTIONS = {q["id"]: q for q in json.loads((DATA / "questions.json").read_text(encoding="utf-8"))}


def read_progress() -> dict:
    return json.loads(PROGRESS_FILE.read_text()) if PROGRESS_FILE.exists() else {}


def check_topic(topic: str) -> str:
    """Return the topic id. Other names are accepted if they fit only one topic: a part of the id or title
    ("agents and MCP") or a name that contains the id ("few-shot prompting")."""
    key = topic.strip().lower().replace(" ", "_").replace("-", "_")
    if key in TOPICS:
        return key
    words = set(re.findall(r"[a-z]+", topic.lower())) - {"and"}
    fits = [t for t, i in TOPICS.items() if words and words <= set(re.findall(r"[a-z]+", f"{t} {i['title']}".lower().replace("_", " ")))]
    fits = fits or [t for t in TOPICS if set(t.split("_")) <= words]
    if len(fits) != 1:
        raise ToolError(f"Unknown topic '{topic}'. Valid topics: {', '.join(TOPICS)}. "
                        "If one of them is in the student's request, call the tool again with it. "
                        "Otherwise do not use another topic and say that the course does not cover this one.")
    return fits[0]


# ---------- BM25 search ----------
STOP = set("a an the of to in is are and or for on with how what why does do it its be as by from i me my "
           "you about explain tell which when that this can".split())


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if w not in STOP]


SECTIONS = [(topic, title, body, tokenize(f"{info['title']} {title} {title} {body}"))
            for topic, info in TOPICS.items() for title, body in info["sections"]]
AVG_LEN = sum(len(s[3]) for s in SECTIONS) / len(SECTIONS)


def bm25(query: list[str], doc: list[str], k1: float = 1.5, b: float = 0.75) -> float:
    score = 0.0
    for term in set(query):
        tf = doc.count(term)
        if tf:
            df = sum(term in s[3] for s in SECTIONS)
            idf = math.log(1 + (len(SECTIONS) - df + 0.5) / (df + 0.5))
            score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(doc) / AVG_LEN))
    return score


# ---------- MCP tools ----------
@mcp.tool()
def list_topics() -> dict:
    """List all course topics with their id, difficulty (1-3), study hours and the student's last quiz score.
    Use it only for questions about the topics or scores. It is not needed before a search, a quiz or a plan."""
    progress = read_progress()
    return {"status": "ok", "topics": [
        {"topic": t, "title": i["title"], "difficulty": i["difficulty"], "hours": i["hours"],
         "last_score": progress.get(t, {}).get("score", "not tested yet")} for t, i in TOPICS.items()]}


@mcp.tool()
def search_notes(query: str) -> dict:
    """Search the course notes and return the most relevant passages.
    Use it to answer or explain any question about course content."""
    terms = tokenize(query)
    if not terms:
        raise ToolError("The query is empty. Give at least one meaningful keyword.")
    hits = sorted(((bm25(terms, s[3]), s) for s in SECTIONS), key=lambda h: -h[0])
    hits = [(score, s) for score, s in hits if score > 1.5][:2]
    if not hits:
        return {"status": "no_match", "query": query,
                "hint": "The notes do not cover this. Try other keywords once, or tell the student it is not in the notes."}
    return {"status": "ok", "passages": [
        {"topic": s[0], "section": s[1], "text": s[2].strip()} for _, s in hits]}


@mcp.tool()
def create_quiz(topic: str, num_questions: int = 3) -> dict:
    """Create a multiple-choice quiz about one topic. Returns questions with ids but without the answers.
    After this, show the questions to the student and wait for the answers.
    If the student asked for a topic that is not in the course, do not create a quiz about something else."""
    key = check_topic(topic)
    pool = [q for q in QUESTIONS.values() if q["topic"] == key]
    if not 1 <= num_questions <= len(pool):
        raise ToolError(f"There are only {len(pool)} questions about '{key}', so num_questions must be between 1 and {len(pool)}.")
    return {"status": "ok", "topic": key, "waits_for_student": True, "questions": [
        {"id": q["id"], "question": q["question"], "options": q["options"]} for q in pool[:num_questions]]}


@mcp.tool()
def grade_quiz(answers: Annotated[dict[str, str], FROM_STUDENT]) -> dict:
    """Grade the student's quiz answers and save the score.
    answers maps each question id to the chosen letter, for example {"rag-1": "B", "rag-2": "A"}."""
    if not answers:
        raise ToolError("No answers were given. Ask the student for the answers.")
    unknown = [i for i in answers if i not in QUESTIONS]
    if unknown:
        raise ToolError(f"Unknown question ids: {unknown}. Ids look like 'rag-1'.")
    invalid = {i: a for i, a in answers.items() if a.strip().upper() not in ("A", "B", "C", "D")}
    if invalid:
        raise ToolError(f"Answers must be A, B, C or D. Invalid: {invalid}. Ask the student to correct them.")

    details, per_topic = [], {}
    for qid, given in answers.items():
        q = QUESTIONS[qid]
        correct = given.strip().upper() == q["answer"]
        per_topic.setdefault(q["topic"], []).append(correct)
        details.append({"id": qid, "question": q["question"], "given": given.strip().upper(), "correct": correct,
                        "right_answer": f"{q['answer']}) {q['options'][q['answer']]}"})
    progress = read_progress()
    scores = {t: round(100 * sum(r) / len(r)) for t, r in per_topic.items()}
    for topic, score in scores.items():
        progress[topic] = {"score": score, "date": date.today().isoformat()}
    PROGRESS_FILE.write_text(json.dumps(progress, indent=1))
    weak = [t for t, s in scores.items() if s < PASS_SCORE]
    result = {"status": "ok", "scores": scores, "weak_topics": weak, "details": details}
    if weak:
        result["hint"] = ("The student is weak here. Review the notes before answering, search for: "
                          + " ".join(d["question"] for d in details if not d["correct"]))
    return result


@mcp.tool()
def create_study_plan(topics: list[str], days: Annotated[int, FROM_STUDENT],
                      hours_per_day: Annotated[float, FROM_STUDENT]) -> dict:
    """Create a day-by-day study plan for the given topics. Weak topics come first and get one extra hour.
    Use it only when the student told you the number of days and the hours per day.
    Returns status 'infeasible' if the topics do not fit into the available time."""
    if not topics:
        raise ToolError("Give at least one topic.")
    if days < 1 or not 0 < hours_per_day <= 12:
        raise ToolError("days must be at least 1 and hours_per_day must be between 0 and 12.")
    progress = read_progress()
    keys = list(dict.fromkeys(check_topic(t) for t in topics))

    def is_weak(t):
        return progress.get(t, {}).get("score", 100) < PASS_SCORE

    need = {t: TOPICS[t]["hours"] + (1 if is_weak(t) else 0) for t in keys}
    order = sorted(keys, key=lambda t: (not is_weak(t), -TOPICS[t]["difficulty"]))
    required, available = sum(need.values()), days * hours_per_day
    if required > available:
        fits, left = [], available
        for t in order:
            if need[t] <= left:
                fits.append(t)
                left -= need[t]
        return {"status": "infeasible", "required_hours": required, "available_hours": available,
                "hours_per_topic": need, "topics_that_fit": fits, "left_out": [t for t in order if t not in fits],
                "hint": "Call create_study_plan again with only topics_that_fit and tell the student what was left out."}

    plan, day, free = [], 1, hours_per_day
    for t in order:
        left = need[t]
        while left > 1e-9:
            if free < 1e-9:
                day, free = day + 1, hours_per_day
            used = min(left, free)
            plan.append({"day": day, "topic": t, "hours": round(used, 2)})
            left, free = left - used, free - used
    return {"status": "ok", "required_hours": required, "available_hours": available,
            "weak_topics_first": [t for t in order if is_weak(t)], "plan": plan}


if __name__ == "__main__":
    mcp.run("stdio")
