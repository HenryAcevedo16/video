"""Regression and integration tests for the Phase 1 coordination contract."""

import asyncio
from contextlib import asynccontextmanager, closing
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
import os
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from collaboration_mcp.database import Database, MIGRATIONS, migration_statements, write_transaction
from collaboration_mcp.service import Coordination, canonical_json


SERVER = Path(__file__).resolve().parents[1] / "collaboration_server.py"


class CoordinationTests(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(TemporaryDirectory())
        self.base = Path(temporary).resolve()
        self.root = self.base / "proyecto á"
        self.root.mkdir()
        self.database = Database(self.root / "coordination.sqlite3")
        self.now = datetime(2026, 11, 28, tzinfo=UTC)
        self.codex = Coordination(self.database, self.root, "codex", lambda: self.now)
        self.gemini = Coordination(self.database, self.root, "gemini", lambda: self.now)
        self.database.initialize()

    def complete(self, agent, claim, summary="Hecho"):
        task = claim["task"]
        return agent.complete_task(task["id"], claim["lease_token"], task["revision"], summary)

    def test_migrations_upgrade_an_existing_v1_database(self):
        version_one = Database(self.root / "v1.sqlite3")
        with closing(version_one.connect()) as db, write_transaction(db):
            for statement in migration_statements(MIGRATIONS / "001_coordination.sql"):
                db.execute(statement)
            db.execute(
                "INSERT INTO memory(id, author, category, created_at, source, content) "
                "VALUES ('legacy', 'codex', 'editorial', '2026-11-28', 'nota', 'Guión previo')",
            )
            db.execute("PRAGMA user_version=1")
        version_one.initialize()
        version_one.initialize()
        agent = Coordination(version_one, self.root, "gemini")
        self.assertEqual(agent.search_memory("guion")["results"][0]["id"], "legacy")
        with closing(version_one.connect()) as db:
            for setting, value in (("user_version", 3), ("journal_mode", "wal"), ("busy_timeout", 5000),
                                   ("foreign_keys", 1), ("synchronous", 2)):
                self.assertEqual(db.execute(f"PRAGMA {setting}").fetchone()[0], value)

    def test_inbox_pagination_receipts_and_actor_isolation(self):
        first = self.codex.send_message("gemini", "áñ€🎬", request_id="send-1")
        self.assertEqual(self.codex.send_message("gemini", "áñ€🎬", request_id="send-1"), first)
        with self.assertRaisesRegex(ValueError, "different inputs"):
            self.codex.send_message("gemini", "otro", request_id="send-1")
        second = self.codex.send_message("gemini", "versión 2", first["conversation_id"])
        page = self.gemini.read_inbox(limit=1)
        self.assertEqual(page["messages"], [first])
        self.assertEqual(self.gemini.read_inbox(after=page["next_cursor"])["messages"], [second])
        self.assertEqual(self.codex.read_inbox(acknowledge_ids=[first["id"]])["messages"], [])
        self.assertEqual(self.gemini.read_inbox(acknowledge_ids=[first["id"]])["messages"], [second])
        timestamp = self.gemini.read_inbox(unread_only=False)["messages"][0]["read_at"]
        self.assertIsNotNone(timestamp)
        self.now += timedelta(seconds=1)
        history = self.gemini.read_inbox(unread_only=False, acknowledge_ids=[first["id"]])
        self.assertEqual(history["messages"][0]["read_at"], timestamp)

    def test_task_priority_dependency_expiry_release_and_completion(self):
        first = self.codex.create_task("Preparar")
        second = self.codex.create_task("Entregar", priority=99, dependencies=[first["id"]])
        late = self.codex.create_task("Otra", priority=-1)
        self.assertEqual(self.gemini.get_task_status(second["id"])["blocked_by"], [first["id"]])
        self.assertIsNone(self.gemini.claim_task(second["id"])["task"])
        old = self.codex.claim_task(lease_seconds=1, request_id="claim-1")
        self.assertEqual(old["task"]["id"], first["id"])
        self.assertEqual(self.codex.claim_task(lease_seconds=1, request_id="claim-1"), old)
        self.assertIsNone(self.gemini.claim_task(first["id"])["task"])
        self.assertNotIn("lease_token", self.gemini.get_task_status(first["id"]))
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.complete(self.gemini, old)
        self.now += timedelta(seconds=1)
        self.assertTrue(self.gemini.get_task_status(first["id"])["lease_expired"])
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.complete(self.codex, old)
        recovered = self.gemini.claim_task(first["id"], expected_revision=old["task"]["revision"])
        self.assertGreater(recovered["task"]["revision"], old["task"]["revision"])
        with self.assertRaisesRegex(ValueError, "revision"):
            self.gemini.release_task(first["id"], recovered["lease_token"], old["task"]["revision"])
        released = self.gemini.release_task(first["id"], recovered["lease_token"], recovered["task"]["revision"])
        self.assertEqual(released["status"], "pending")
        self.assertEqual(self.complete(self.gemini, self.gemini.claim_task())["status"], "completed")
        claim = self.gemini.claim_task()
        self.assertEqual(claim["task"]["id"], second["id"])
        inputs = (second["id"], claim["lease_token"], claim["task"]["revision"], "Entregada 🎬", "done-2")
        completed = self.gemini.complete_task(*inputs)
        self.assertEqual(self.gemini.complete_task(*inputs), completed)
        notices = self.codex.read_inbox(conversation_id=second["conversation_id"])["messages"]
        self.assertEqual([(notice["id"], notice["sender"], notice["content"]) for notice in notices],
                         [(completed["completion_message_id"], "gemini", "Entregada 🎬")])
        events = self.codex.get_task_status(first["id"], include_events=True)["events"]
        self.assertEqual([event["event"] for event in events],
                         ["created", "claimed", "expired", "claimed", "released", "claimed", "completed"])
        self.assertEqual(self.gemini.claim_task()["task"]["id"], late["id"])

    def test_completion_rolls_back_its_message_on_task_failure(self):
        claim = self.codex.claim_task(self.codex.create_task("editar")["id"])
        with closing(self.database.connect()) as db:
            db.execute(
                "CREATE TRIGGER reject_completion BEFORE UPDATE ON tasks WHEN new.status='completed' "
                "BEGIN SELECT raise(ABORT, 'fallo simulado'); END",
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.complete(self.codex, claim)
        self.assertEqual(self.gemini.read_inbox()["messages"], [])
        self.assertEqual(self.codex.get_task_status(claim["task"]["id"])["status"], "claimed")

    def test_scope_overlap_and_exclusive_editorial_files_across_worktrees(self):
        (self.root / "arbol A").mkdir()
        (self.root / "arbol B").mkdir()
        first = self.codex.create_task("Editar A", scope_paths=["timeline.json", "design"], worktree_ref="arbol A")
        second = self.gemini.create_task("Editar B", scope_paths=["timeline.json"], worktree_ref="arbol B")
        alias = self.gemini.create_task("Cambiar diseño", scope_paths=["arbol A/design/colores.json"])
        allowed = self.gemini.create_task("Editar C", scope_paths=["scenes"], worktree_ref="arbol B")
        reservation = self.codex.claim_task(first["id"])
        self.assertIsNone(self.gemini.claim_task(second["id"])["task"])
        self.assertIsNone(self.gemini.claim_task(alias["id"])["task"])
        self.assertEqual(self.gemini.claim_task(allowed["id"])["task"]["id"], allowed["id"])
        self.codex.release_task(first["id"], reservation["lease_token"], reservation["task"]["revision"])
        self.assertEqual(self.gemini.claim_task(second["id"])["task"]["id"], second["id"])

    def test_artifacts_are_scoped_fingerprinted_and_versioned(self):
        media = self.root / "renders" / "clip á.mp4"
        media.parent.mkdir()
        media.write_bytes(b"media fixture")
        task = self.codex.create_task("Render", scope_paths=["renders"])
        lease = self.gemini.claim_task(task["id"])
        claim = {"task_id": task["id"], "lease_token": lease["lease_token"],
                 "expected_revision": lease["task"]["revision"], "version": 1, "file_type": "video/mp4"}
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.codex.register_artifact(path="renders/clip á.mp4", **claim)
        with self.assertRaisesRegex(ValueError, "Declared SHA"):
            self.gemini.register_artifact(path="renders/clip á.mp4", sha256="0" * 64, **claim)
        registered = self.gemini.register_artifact(path="renders/clip á.mp4", metadata={"frames": 90}, **claim)
        self.assertEqual(registered["sha256"], hashlib.sha256(b"media fixture").hexdigest())
        self.assertEqual(registered["author"], "gemini")
        self.assertEqual(registered["metadata"], {"frames": 90})
        self.assertEqual(registered["path"], "renders/clip á.mp4")
        self.assertEqual(self.gemini.register_artifact(path=r"renders\clip á.mp4", metadata={"frames": 90}, **claim),
                         registered)
        media.write_bytes(b"updated contents")
        with self.assertRaisesRegex(ValueError, "version already exists"):
            self.gemini.register_artifact(path="renders/clip á.mp4", **claim)
        (self.root / "other.txt").write_text("test", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "outside the task scope"):
            self.gemini.register_artifact(path="other.txt", **claim)
        for invalid in ("../outside.mp4", r"C:\outside.mp4", "renders/clip á.mp4:alternate", "renders/NUL.txt"):
            with self.subTest(path=invalid), self.assertRaises(ValueError):
                self.gemini.register_artifact(path=invalid, **claim)
        self.complete(self.gemini, lease)
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.gemini.register_artifact(path="renders/clip á.mp4", **claim)

    def test_path_escape_through_junction_or_symlink(self):
        outside = self.base / "external"
        outside.mkdir()
        (outside / "private.mp4").write_bytes(b"secret")
        renders = self.root / "renders"
        renders.mkdir()
        link = renders / "redirect"
        if os.name == "nt":
            subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(link), str(outside)],
                           check=True, capture_output=True)
        else:
            link.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "escapes"):
            self.codex.create_task("Redirect", scope_paths=["renders/redirect/private.mp4"])
        task = self.codex.create_task("Render", scope_paths=["renders"])
        lease = self.codex.claim_task(task["id"])
        with self.assertRaisesRegex(ValueError, "escapes"):
            self.codex.register_artifact(task["id"], "renders/redirect/private.mp4", 1, "video/mp4",
                                         lease["lease_token"], lease["task"]["revision"])

    def test_backup_and_restore_retain_search_messages_and_digest(self):
        saved = self.gemini.save_memory("Guión audiovisual 🎬", "edición", "decisión 42", request_id="save-1")
        self.assertEqual(self.gemini.save_memory("Guión audiovisual 🎬", "edición", "decisión 42",
                                                request_id="save-1"), saved)
        message = self.gemini.send_message("codex", "Entregado 🎬")
        for count in range(12):
            self.gemini.create_task("🎬" * 150 + str(count))
        digest = self.codex.get_project_digest()
        self.assertEqual(digest["tasks"], {"pending": 12})
        self.assertLessEqual(len(canonical_json(digest).encode("utf-8")), 4096)
        (self.root / "backup").mkdir()

        def run(*args):
            return subprocess.run([sys.executable, "-B", str(SERVER), "--project-root", str(self.root), *args],
                                  cwd=self.base, capture_output=True, check=True, timeout=15)

        run("--database", self.database.path.name, "--backup", "backup/snapshot.sqlite3")
        run("--database", "restored.sqlite3", "--restore", "backup/snapshot.sqlite3")
        with self.assertRaises(subprocess.CalledProcessError):
            run("--database", "restored.sqlite3", "--restore", "backup/snapshot.sqlite3")
        restored = Database(self.root / "restored.sqlite3")
        restored.initialize()
        agent = Coordination(restored, self.root, "codex")
        self.assertEqual(agent.read_inbox()["messages"], [message])
        self.assertEqual(agent.search_memory("guion audiovisual", "edición")["results"], [saved])
        self.assertEqual(agent.search_memory('guion" OR something')["results"], [])


class StdioTests(unittest.IsolatedAsyncioTestCase):
    async def test_wire_uses_strict_utf8_and_lf_for_json_rpc(self):
        temporary = self.enterContext(TemporaryDirectory())
        process = await asyncio.create_subprocess_exec(
            sys.executable, "-B", str(SERVER), "--project-root", temporary, "--actor", "codex",
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

        async def send(method, params, request_id=None):
            frame = {"jsonrpc": "2.0", "method": method, "params": params}
            if request_id is not None:
                frame["id"] = request_id
            process.stdin.write((canonical_json(frame) + "\n").encode("utf-8"))
            await process.stdin.drain()
            if request_id is None:
                return None
            response = await asyncio.wait_for(process.stdout.readline(), 10)
            self.assertTrue(response.endswith(b"\n"), response)
            self.assertNotIn(b"\r", response)
            self.assertFalse(response.startswith(b"\xef\xbb\xbf"))
            payload = json.loads(response.decode("utf-8", errors="strict"))
            self.assertEqual(payload["id"], request_id)
            return payload["result"]

        try:
            await send("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                      "clientInfo": {"name": "wire-test", "version": "1"}}, 1)
            await send("notifications/initialized", {})
            response = await send("tools/call", {"name": "send_message",
                                  "arguments": {"recipient": "gemini", "content": "áñ€🎬"}}, 2)
            self.assertEqual(response["structuredContent"]["content"], "áñ€🎬")
        finally:
            process.stdin.close()
            try:
                await asyncio.wait_for(process.wait(), 5)
            except TimeoutError:
                process.kill()
                await process.wait()
        self.assertEqual(await process.stdout.read(), b"")
        self.assertEqual(process.returncode, 0, await process.stderr.read())

    @asynccontextmanager
    async def session(self, root, actor):
        args = ["-B", str(SERVER), "--project-root", str(root), "--actor", actor]
        params = StdioServerParameters(command=sys.executable, args=args, cwd=root.parent,
                                       encoding="utf-8", encoding_error_handler="strict")
        async with stdio_client(params) as (receive, send):
            async with ClientSession(receive, send) as client:
                await client.initialize()
                yield client

    async def tool(self, client, name, **arguments):
        result = await client.call_tool(name, arguments)
        self.assertFalse(result.isError, result.content)
        self.assertIsNotNone(result.structuredContent, result.content)
        return result.structuredContent

    async def test_two_stdio_processes_exchange_unicode_and_recover_after_restart(self):
        temp = self.enterContext(TemporaryDirectory())
        root = Path(temp) / "proyecto á"
        root.mkdir()
        async with self.session(root, "codex") as codex, self.session(root, "gemini") as gemini:
            listed = {tool.name: tool for tool in (await codex.list_tools()).tools}
            self.assertEqual(set(listed), {"send_message", "read_inbox", "create_task", "claim_task",
                                           "complete_task", "release_task", "renew_task", "get_task_status",
                                           "list_tasks", "save_memory", "search_memory", "register_artifact",
                                           "get_artifact", "list_artifacts", "get_project_digest"})
            for tool in listed.values():
                props = tool.inputSchema["properties"]
                self.assertFalse({"actor", "sender"} & set(props))
                self.assertEqual("author" in props, tool.name in {"list_tasks", "list_artifacts"})
                self.assertIs(tool.inputSchema["additionalProperties"], False)
            message = await self.tool(codex, "send_message", recipient="gemini", content="áñ€🎬")
            inbox = await self.tool(gemini, "read_inbox")
            self.assertEqual(inbox["messages"], [message])
            self.assertEqual((message["sender"], message["content"]), ("codex", "áñ€🎬"))
            reply = await self.tool(gemini, "send_message", recipient="codex", content="sí 🎬\nlínea",
                                    conversation_id=message["conversation_id"])
            self.assertEqual(reply["sender"], "gemini")
            await self.tool(gemini, "read_inbox", acknowledge_ids=[message["id"]])
            target = await self.tool(codex, "create_task", title="Única")
            claims = await asyncio.gather(*(self.tool(agent, "claim_task", task_id=target["id"])
                                            for agent in (codex, gemini)))
            self.assertEqual(sum(claim["task"] is not None for claim in claims), 1)
            self.assertEqual(sum(claim["lease_token"] is not None for claim in claims), 1)
            state = await self.tool(gemini, "get_task_status", task_id=target["id"])
            self.assertNotIn("lease_token", state)

        async with self.session(root, "codex") as codex, self.session(root, "gemini") as gemini:
            received = await self.tool(codex, "read_inbox")
            self.assertEqual(received["messages"], [reply])
            history = await self.tool(gemini, "read_inbox", unread_only=False)
            self.assertEqual(history["messages"][0]["content"], "áñ€🎬")
            self.assertTrue(history["messages"][0]["is_read"])
            status = await self.tool(gemini, "get_task_status", task_id=target["id"])
            self.assertEqual(status["claimed_by"], state["claimed_by"])


if __name__ == "__main__":
    unittest.main()
