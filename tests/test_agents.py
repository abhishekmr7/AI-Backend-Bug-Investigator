"""Offline tests for every agent, its tasks and the crew wiring (no LLM / DB / network calls).

Run:  python -m unittest discover -s tests -v
"""

import os
import sys
import unittest
from unittest.mock import MagicMock

os.environ.setdefault("GROQ_API_KEY", "test-key")

# Stub app.mcp_tools so importing agents does not spawn the MCP server subprocess.
_fake_tools = types = type(sys)("app.mcp_tools")
_fake_tools.mcp_tools = []
_fake_tools.mcp_adapter = MagicMock()
sys.modules["app.mcp_tools"] = _fake_tools

from app.agents import researcher  # noqa: E402
from app.database_agent import database_agent  # noqa: E402
from app.debugger import debugger  # noqa: E402
from app.coder import coder  # noqa: E402
from app.reviewer import reviewer  # noqa: E402
from app import tasks, crew  # noqa: E402


AGENTS = {
    "researcher": researcher,
    "database_agent": database_agent,
    "debugger": debugger,
    "coder": coder,
    "reviewer": reviewer,
}


class TestAgents(unittest.TestCase):
    def test_agents_are_configured(self):
        for name, agent in AGENTS.items():
            with self.subTest(agent=name):
                self.assertTrue(agent.role.strip())
                self.assertTrue(agent.goal.strip())
                self.assertTrue(agent.backstory.strip())
                self.assertIsNotNone(agent.llm)

    def test_agents_do_not_delegate(self):
        for name, agent in AGENTS.items():
            with self.subTest(agent=name):
                self.assertFalse(agent.allow_delegation)

    def test_agent_roles_are_unique(self):
        roles = [a.role for a in AGENTS.values()]
        self.assertEqual(len(roles), len(set(roles)))


class TestTasks(unittest.TestCase):
    def test_each_task_has_correct_agent(self):
        self.assertIs(tasks.research_task.agent, researcher)
        self.assertIs(tasks.database_task.agent, database_agent)
        self.assertIs(tasks.debugging_task.agent, debugger)
        self.assertIs(tasks.coding_task.agent, coder)
        self.assertIs(tasks.review_task.agent, reviewer)

    def test_tasks_use_bug_report_placeholder(self):
        for t in (tasks.research_task, tasks.database_task, tasks.debugging_task,
                  tasks.coding_task, tasks.review_task):
            self.assertIn("{bug_report}", t.description)
            self.assertTrue(t.expected_output.strip())

    def test_task_context_chain(self):
        self.assertEqual(tasks.database_task.context, [tasks.research_task])
        self.assertEqual(
            tasks.debugging_task.context,
            [tasks.research_task, tasks.database_task],
        )
        self.assertEqual(
            tasks.coding_task.context,
            [tasks.research_task, tasks.database_task, tasks.debugging_task],
        )
        self.assertEqual(
            tasks.review_task.context,
            [tasks.research_task, tasks.database_task,
             tasks.debugging_task, tasks.coding_task],
        )

    def test_coding_task_requires_human_approval(self):
        self.assertTrue(tasks.coding_task.human_input)
        for t in (tasks.research_task, tasks.database_task,
                  tasks.debugging_task, tasks.review_task):
            self.assertFalse(t.human_input)

    def test_tasks_forbid_file_modification(self):
        for t in (tasks.debugging_task, tasks.coding_task, tasks.review_task):
            self.assertIn("modify", t.description.lower())


class TestCrew(unittest.TestCase):
    def test_crew_order(self):
        c = crew.bug_investigation_crew
        self.assertEqual(
            [a for a in c.agents], [researcher, database_agent, debugger, coder, reviewer]
        )
        self.assertEqual(
            [t for t in c.tasks],
            [tasks.research_task, tasks.database_task, tasks.debugging_task,
             tasks.coding_task, tasks.review_task],
        )

    def test_investigate_bug_stops_adapter_even_on_failure(self):
        crew.mcp_adapter.stop.reset_mock()
        original = crew.bug_investigation_crew
        crew.bug_investigation_crew = MagicMock()
        crew.bug_investigation_crew.kickoff.side_effect = RuntimeError("boom")
        try:
            with self.assertRaises(RuntimeError):
                crew.investigate_bug("bug")
        finally:
            crew.bug_investigation_crew = original
        crew.mcp_adapter.stop.assert_called_once()

    def test_investigate_bug_passes_input_and_returns_result(self):
        original = crew.bug_investigation_crew
        mock_crew = MagicMock()
        mock_crew.kickoff.return_value = "RESULT"
        crew.bug_investigation_crew = mock_crew
        try:
            self.assertEqual(crew.investigate_bug("npe in transfer"), "RESULT")
        finally:
            crew.bug_investigation_crew = original
        mock_crew.kickoff.assert_called_once_with(inputs={"bug_report": "npe in transfer"})


class TestDatabaseGuard(unittest.TestCase):
    def setUp(self):
        from app import database_explorer
        self.db = database_explorer

    def test_accepts_select_and_with(self):
        self.assertEqual(self.db.validate_select("SELECT 1;"), "SELECT 1")
        self.assertTrue(self.db.validate_select("with a as (select 1) select * from a"))

    def test_strips_comments(self):
        self.assertEqual(self.db.validate_select("-- hi\nselect 1 /* x */"), "select 1")

    def test_rejects_writes_and_multi_statements(self):
        for sql in ("DROP TABLE t", "delete from t", "update t set a=1",
                    "select 1; delete from t", "", "   ",
                    "select 1 /* */; drop table t",
                    "with x as (delete from t returning *) select * from x"):
            with self.subTest(sql=sql):
                with self.assertRaises(ValueError):
                    self.db.validate_select(sql)

    def test_identifier_validation(self):
        self.db._validate_identifier("users")
        for bad in ("users; drop", 'a"b', "", "1abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.db._validate_identifier(bad)

    def test_functions_return_error_without_database_url(self):
        os.environ.pop("DATABASE_URL", None)
        for result in (self.db.list_tables(), self.db.describe_table("users"),
                       self.db.sample_rows("users"), self.db.run_query("select 1")):
            self.assertIn("error", result)

    def test_run_query_rejects_write_without_connecting(self):
        self.assertIn("error", self.db.run_query("drop table x"))

    def test_jsonable(self):
        from datetime import datetime
        from decimal import Decimal
        self.assertEqual(self.db._jsonable(Decimal("1.5")), "1.5")
        self.assertEqual(self.db._jsonable(datetime(2026, 1, 1)), "2026-01-01T00:00:00")
        self.assertEqual(self.db._jsonable(b"abc"), "<binary 3 bytes>")


class TestMcpServer(unittest.TestCase):
    def test_all_tools_registered(self):
        import asyncio
        from app import mcp_servers
        names = {t.name for t in asyncio.run(mcp_servers.mcp.list_tools())}
        self.assertTrue({
            "list_repository_files", "search_repository_code", "read_repository_file",
            "list_database_tables", "describe_database_table",
            "sample_database_rows", "query_database",
        } <= names)


if __name__ == "__main__":
    unittest.main()
