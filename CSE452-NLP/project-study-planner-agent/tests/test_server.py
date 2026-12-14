"""Checks every MCP tool through a real MCP client over stdio (no LLM). Run: python tests/test_server.py"""
import asyncio
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from agent.mcp_client import StudyMCPClient  # noqa: E402


async def main():
    env = {"STUDY_PROGRESS": os.path.join(tempfile.mkdtemp(), "p.json")}
    async with StudyMCPClient(env) as client:
        assert {t["name"] for t in client.tools} == {
            "list_topics", "search_notes", "create_quiz", "grade_quiz", "create_study_plan"}

        async def ok(name, args, status="ok"):
            r = await client.call(name, args)
            assert r["status"] == status, (name, args, r)
            return r

        assert len((await ok("list_topics", {}))["topics"]) == 7
        assert (await ok("search_notes", {"query": "why divide by sqrt(d_k)"}))["passages"][0]["topic"] == "transformers"
        await ok("search_notes", {"query": "quantum cooking recipes"}, "no_match")
        await ok("search_notes", {"query": "the of"}, "error")
        quiz = await ok("create_quiz", {"topic": "RAG", "num_questions": 3})
        assert len(quiz["questions"]) == 3 and "answer" not in quiz["questions"][0]
        await ok("create_quiz", {"topic": "cooking"}, "error")
        await ok("create_quiz", {"topic": "rag", "num_questions": 50}, "error")
        await ok("create_quiz", {"topic": "rag", "num_questions": "many"}, "error")
        assert (await ok("grade_quiz", {"answers": {"rag-1": "b", "rag-2": "A"}}))["scores"] == {"rag": 100}
        g = await ok("grade_quiz", {"answers": {"rag-1": "A", "rag-2": "A", "rag-3": "A"}})
        assert g["scores"] == {"rag": 33} and g["weak_topics"] == ["rag"]
        await ok("grade_quiz", {"answers": {"rag-1": "Z"}}, "error")
        p = await ok("create_study_plan", {"topics": ["embeddings", "rag"], "days": 3, "hours_per_day": 2})
        assert p["plan"][0]["topic"] == "rag" and p["required_hours"] == 6  # weak topic first, 3 + 1 hours
        p = await ok("create_study_plan", {"topics": ["transformers", "rag"], "days": 1, "hours_per_day": 4}, "infeasible")
        assert p["topics_that_fit"] == ["rag"]
        await ok("create_study_plan", {"topics": ["rag"], "days": 0, "hours_per_day": 2}, "error")
        await ok("delete_everything", {}, "error")
    print("All server tests passed")


asyncio.run(main())
