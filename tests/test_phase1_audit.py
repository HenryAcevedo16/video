"""Independent Phase 1 technical audit tests (temp DBs only)."""

import asyncio
from contextlib import asynccontextmanager, closing
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import shutil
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


class AuditDomainTests(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(TemporaryDirectory())
        self.base = Path(temporary).resolve()
        self.root = self.base / "estudio á"
        self.root.mkdir()
        self.database = Database(self.root / "audit.sqlite3")
        self.now = datetime(2026, 11, 28, 12, 0, 0, tzinfo=UTC)
        self.codex = Coordination(self.database, self.root, "codex", lambda: self.now)
        self.gemini = Coordination(self.database, self.root, "gemini", lambda: self.now)
        self.database.initialize()

    def test_invalid_inputs_and_auth_boundaries(self):
        with self.assertRaises(ValueError):
            Coordination(self.database, self.root, "other")
        with self.assertRaises(ValueError):
            self.codex.send_message("other", "hola")
        with self.assertRaises(ValueError):
            self.codex.send_message("gemini", "   ")
        with self.assertRaises(ValueError):
            self.codex.read_inbox(limit=0)
        with self.assertRaises(ValueError):
            self.codex.read_inbox(limit=101)
        with self.assertRaises(ValueError):
            self.codex.read_inbox(after=-1)
        with self.assertRaises(ValueError):
            self.codex.read_inbox(acknowledge_ids=[f"id-{i}" for i in range(101)])
        with self.assertRaisesRegex(ValueError, "Unknown task"):
            self.codex.create_task("Hija", dependencies=["missing-id"])
        with self.assertRaises(ValueError):
            self.codex.claim_task(lease_seconds=0)
        with self.assertRaises(ValueError):
            self.codex.claim_task(lease_seconds=86401)
        with self.assertRaises(ValueError):
            self.codex.claim_task(expected_revision=1)

    def test_lease_expiry_boundary_and_self_created_task_completion(self):
        task = self.gemini.create_task("Auto-asignada")
        claim = self.gemini.claim_task(task["id"], lease_seconds=5)
        token = claim["lease_token"]
        rev = claim["task"]["revision"]

        # Unauthorized partner cannot complete or release even with the real token.
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.codex.complete_task(task["id"], token, rev, "Intento ajeno")
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.codex.release_task(task["id"], token, rev)

        # At exact expiry boundary (expires_at == now), reservation is invalid.
        self.now += timedelta(seconds=5)
        status = self.codex.get_task_status(task["id"])
        self.assertTrue(status["lease_expired"])
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.gemini.complete_task(task["id"], token, rev, "Tardía")
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.gemini.release_task(task["id"], token, rev)

        # Re-claim by gemini and complete: notice goes to partner (codex) since author == claimer.
        reclaimed = self.gemini.claim_task(task["id"], lease_seconds=60)
        done = self.gemini.complete_task(
            task["id"], reclaimed["lease_token"], reclaimed["task"]["revision"], "Lista",
        )
        self.assertEqual(done["status"], "completed")
        inbox = self.codex.read_inbox()["messages"]
        self.assertEqual(len(inbox), 1)
        self.assertEqual(inbox[0]["id"], done["completion_message_id"])
        self.assertEqual(inbox[0]["sender"], "gemini")

        # Cannot re-claim or re-complete a completed task.
        self.assertIsNone(self.codex.claim_task(task["id"])["task"])
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.gemini.complete_task(task["id"], reclaimed["lease_token"], done["revision"], "Otra vez")

    def test_memory_fts5_injection_and_unicode_edge_cases(self):
        m1 = self.codex.save_memory("Guión inicial € 🎬", "editorial", "sesion-1")
        m2 = self.gemini.save_memory("Revisión de audio", "qa", "sesion-2")

        # Hostile FTS5 / SQL injection payloads must not raise OperationalError or drop tables.
        hostile_queries = [
            "'; DROP TABLE memory; --",
            '" OR 1=1 --',
            "guion OR audio",
            "NEAR(guion, inicial)",
            "content:guion",
            "*",
            "()",
            '""',
            "---",
            "🎬",
            "€",
        ]
        for q in hostile_queries:
            res = self.codex.search_memory(q)
            self.assertIn("results", res)

        # AUD-05 originally returned no matches for symbols alone.
        self.assertEqual(self.codex.search_memory("🎬")["results"], [m1])
        self.assertEqual(self.codex.search_memory("€")["results"], [m1])
        # Terms match irrespective of accents and position.
        self.assertEqual([r["id"] for r in self.codex.search_memory("guion inicial")["results"]], [m1["id"]])
        self.assertEqual([r["id"] for r in self.codex.search_memory("revision de audio", category="qa")["results"]],
                         [m2["id"]])
        # AUD-05 originally required a contiguous phrase in one field.
        self.assertEqual(self.codex.search_memory("guion €")["results"], [m1])
        self.assertEqual(self.codex.search_memory("guion sesion-1")["results"], [m1])
        self.assertEqual(self.codex.search_memory("guion OR audio")["results"], [])

    def test_artifacts_zero_byte_worktree_and_invalid_paths(self):
        wt = self.root / "wt-a"
        (wt / "renders").mkdir(parents=True)
        empty_file = wt / "renders" / "empty.bin"
        empty_file.write_bytes(b"")

        task = self.codex.create_task("Empty artifact", scope_paths=["renders"], worktree_ref="wt-a")
        claim = self.gemini.claim_task(task["id"])
        art = self.gemini.register_artifact(
            task["id"], "wt-a/renders/empty.bin", 1, "application/octet-stream",
            claim["lease_token"], claim["task"]["revision"],
            sha256=hashlib.sha256(b"").hexdigest().upper(),
        )
        self.assertEqual(art["size_bytes"], 0)
        self.assertEqual(art["sha256"], hashlib.sha256(b"").hexdigest())

        for bad in (
            "",
            ".",
            "./renders/empty.bin",
            "renders/../wt-a/renders/empty.bin",
            "/etc/passwd",
            r"\\server\share\file.mp4",
            "C:relative.mp4",
            "wt-a/renders/CON",
            "wt-a/renders/file.",
            "wt-a/renders/file ",
            "wt-a/renders/empty.bin:stream",
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.gemini.register_artifact(
                    task["id"], bad, 2, "application/octet-stream",
                    claim["lease_token"], claim["task"]["revision"],
                )

    def test_deleted_worktree_does_not_poison_global_claim_queue(self):
        # AUD-01 originally aborted the global claim at the high-priority task.
        wt = self.root / "wt-gone"
        wt.mkdir()
        dead = self.codex.create_task("Dead worktree", priority=100, scope_paths=["scenes"], worktree_ref="wt-gone")
        live = self.codex.create_task("Live task", priority=1, scope_paths=["other"])
        shutil.rmtree(wt)

        self.assertEqual(self.gemini.claim_task()["task"]["id"], live["id"])
        blocked = self.codex.get_task_status(dead["id"], include_events=True)
        self.assertEqual(blocked["status"], "blocked")
        self.assertIn("wt-gone", blocked["path_issue"])
        self.assertEqual(blocked["events"][-1]["event"], "path_blocked")
        self.assertEqual(self.codex.claim_task(dead["id"])["path_issue"], blocked["path_issue"])
        wt.mkdir()
        self.assertEqual(self.codex.claim_task(dead["id"])["task"]["status"], "claimed")
        recovered = self.codex.get_task_status(dead["id"], include_events=True)
        self.assertEqual([event["event"] for event in recovered["events"]],
                         ["created", "path_blocked", "path_recovered", "claimed"])
        self.assertEqual(recovered["events"][1]["detail"], blocked["path_issue"])

    def test_editorial_exclusion_when_worktree_ref_omitted(self):
        # AUD-04 originally accepted both reservations when only one used worktree_ref.
        (self.root / "arbol-a").mkdir()
        (self.root / "arbol-b").mkdir()
        t1 = self.codex.create_task("A", scope_paths=["timeline.json"], worktree_ref="arbol-a")
        t2 = self.gemini.create_task("B", scope_paths=["arbol-b/timeline.json"])
        c1 = self.codex.claim_task(t1["id"])
        c2 = self.gemini.claim_task(t2["id"])
        self.assertIsNotNone(c1["task"])
        self.assertIsNone(c2["task"])
        self.codex.release_task(t1["id"], c1["lease_token"], c1["task"]["revision"])
        self.assertEqual(self.gemini.claim_task(t2["id"])["task"]["id"], t2["id"])

    def test_deleted_worktree_revokes_only_its_active_reservation(self):
        tree = self.root / "removed"
        tree.mkdir()
        task = self.codex.create_task("Scope temporarily gone", scope_paths=["design"], worktree_ref="removed")
        before = self.codex.claim_task(task["id"])
        token = before["lease_token"]
        revision = before["task"]["revision"]
        tree.rmdir()
        other = self.codex.create_task("Independent", scope_paths=["scenes"])
        self.assertEqual(self.gemini.claim_task()["task"]["id"], other["id"])
        listed = self.gemini.list_tasks(status="blocked")["tasks"]
        self.assertEqual([item["id"] for item in listed], [task["id"]])
        self.assertIsNone(listed[0]["claimed_by"])
        self.assertEqual(self.gemini.get_project_digest()["tasks"], {"claimed": 1, "blocked": 1})
        tree.mkdir()
        after = self.codex.claim_task(task["id"], expected_revision=listed[0]["revision"])
        self.assertNotEqual(after["lease_token"], token)
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.codex.complete_task(task["id"], token, revision, "stale")

    def test_invalid_scope_junction_can_be_repaired(self):
        scope = self.root / "scenes"
        scope.mkdir()
        task = self.codex.create_task("Scenes", scope_paths=["scenes"])
        scope.rmdir()
        if os.name == "nt":
            subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(scope), str(self.base)],
                           check=True, capture_output=True)
            self.addCleanup(lambda: scope.rmdir() if scope.is_junction() else None)
        else:
            scope.symlink_to(self.base, target_is_directory=True)
        result = self.gemini.claim_task(task["id"])
        self.assertIn("Invalid scope_path", result["path_issue"])
        if os.name == "nt":
            scope.rmdir()
        else:
            scope.unlink()
        scope.mkdir()
        self.assertEqual(self.gemini.claim_task(task["id"])["task"]["id"], task["id"])

    def test_renewal_ownership_expiry_and_revision(self):
        task_id = self.codex.create_task("Render largo")["id"]
        initial = self.codex.claim_task(task_id, lease_seconds=5)
        args = (task_id, initial["lease_token"], initial["task"]["revision"])
        with self.assertRaisesRegex(ValueError, "valid reservation"):
            self.gemini.renew_task(*args)
        self.now += timedelta(seconds=2)
        renewed = self.codex.renew_task(*args, lease_seconds=10, request_id="renew-1")
        self.assertEqual(self.codex.renew_task(*args, lease_seconds=10, request_id="renew-1"), renewed)
        self.assertEqual(renewed["lease_token"], initial["lease_token"])
        self.assertEqual(renewed["task"]["revision"], args[2] + 1)
        self.assertGreater(renewed["task"]["expires_at"], initial["task"]["expires_at"])
        with self.assertRaisesRegex(ValueError, "revision"):
            self.codex.renew_task(*args)
        with self.assertRaisesRegex(ValueError, "revision"):
            self.codex.complete_task(*args, "stale")
        self.assertIsNone(self.gemini.claim_task(task_id)["task"])
        self.now += timedelta(seconds=10)
        current = (task_id, renewed["lease_token"], renewed["task"]["revision"])
        for operation in (self.codex.renew_task, lambda *args: self.codex.complete_task(*args, "expired")):
            with self.assertRaisesRegex(ValueError, "valid reservation"):
                operation(*current)
        fresh = self.gemini.claim_task(task_id)
        self.assertNotEqual(fresh["lease_token"], renewed["lease_token"])
        events = self.gemini.get_task_status(task_id, include_events=True)["events"]
        self.assertEqual([event["event"] for event in events], ["created", "claimed", "renewed", "expired", "claimed"])

    def test_memory_search_bounds_order_and_exact_symbols(self):
        early = self.codex.save_memory("🎬 facturación 20%", "historia", "fuente €")
        exact = self.gemini.save_memory("Otra facturación 30%", "actual", "render 🎬")
        self.assertEqual(self.codex.search_memory("render facturacion % 🎬")["results"], [exact])
        self.assertEqual(self.codex.search_memory("%", category="historia")["results"], [early])
        self.assertEqual(self.codex.search_memory("_")["results"], [])
        self.assertEqual(self.codex.search_memory("facturacion €")["results"], [early])
        self.assertEqual(self.codex.search_memory("🎬", limit=1)["next_offset"], 1)
        self.assertEqual(self.codex.search_memory("🎬", limit=1, offset=1)["results"], [early])
        for invalid in ("", "\x00", "a" * 257, " ".join(["palabra"] * 17)):
            with self.subTest(query=invalid), self.assertRaises(ValueError):
                self.codex.search_memory(invalid)
        for invalid in (-1, 10001):
            with self.assertRaises(ValueError):
                self.codex.search_memory("🎬", offset=invalid)
        with closing(self.database.connect()) as db, write_transaction(db):
            db.executemany(
                "INSERT INTO memory(id, author, category, created_at, source, content) "
                "VALUES (?, 'codex', 'historia', '2026-11-28', 'src', 'facturación')",
                ((f"new-{number}",) for number in range(1000)),
            )
        self.assertEqual(self.codex.search_memory("facturacion 🎬", category="historia")["results"], [])
        self.assertEqual(self.codex.search_memory("facturacion 🎬", category="actual")["results"], [exact])

    def test_upgrade_populated_v2_snapshot_preserves_artifact_links_and_leases(self):
        source = Database(self.root / "legacy.sqlite3")
        with closing(source.connect()) as db, write_transaction(db):
            for name in ("001_coordination.sql", "002_memory_search.sql"):
                for statement in migration_statements(MIGRATIONS / name):
                    db.execute(statement)
            db.execute("PRAGMA user_version=2")
            db.execute(
                "INSERT INTO tasks(id,title,description,priority,status,revision,author,created_at,updated_at,"
                "conversation_id,claimed_by,lease_token,expires_at) "
                "VALUES ('task','Legacy','',0,'claimed',2,'codex','2026-11-28','2026-11-28','thread',"
                "'gemini','old-token','2026-11-28T13:00:00.000000Z')",
            )
            db.execute("INSERT INTO task_events VALUES ('task',1,'codex','created','2026-11-28')")
            db.execute("INSERT INTO task_events VALUES ('task',2,'gemini','claimed','2026-11-28')")
            db.execute(
                "INSERT INTO artifacts VALUES ('artifact','task',2,'clip.mp4',?,1,'gemini','video/mp4',?,5,'2026-11-28')",
                ("0" * 64, '{"label":"legacy"}'),
            )
            db.execute(
                "INSERT INTO memory(id,author,category,created_at,source,content) "
                "VALUES ('memory','gemini','legacy','2026-11-28','42','Guión 🎬')",
            )
        copy = Database(self.root / "legacy-copy.sqlite3")
        source.backup_to(copy.path)
        copy.initialize()
        reader = Coordination(copy, self.root, "codex", lambda: self.now)
        owner = Coordination(copy, self.root, "gemini", lambda: self.now)
        artifact = reader.get_artifact("artifact")
        self.assertEqual((artifact["task_revision"], artifact["metadata"]), (2, {"label": "legacy"}))
        self.assertEqual(reader.search_memory("guion 🎬")["results"][0]["id"], "memory")
        renewed = owner.renew_task("task", "old-token", 2)
        owner.complete_task("task", "old-token", renewed["task"]["revision"], "migrated")
        self.assertEqual(reader.read_inbox()["messages"][0]["conversation_id"], "thread")
        for database, expected in ((source, 2), (copy, 3)):
            with closing(database.connect()) as db:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], expected)
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_backup_captures_uncheckpointed_wal_and_rejects_corrupt_restore(self):
        # Hold an open writer/reader and perform uncheckpointed WAL write.
        msg = self.codex.send_message("gemini", "en WAL sin checkpoint 🎬")
        keeper = self.database.connect()
        keeper.execute("BEGIN")
        keeper.execute("SELECT count(*) FROM messages").fetchone()

        (self.root / "backups").mkdir()
        try:
            subprocess.run(
                [sys.executable, "-B", str(SERVER), "--project-root", str(self.root),
                 "--database", self.database.path.name, "--backup", "backups/wal-snap.sqlite3"],
                cwd=self.base, check=True, capture_output=True, timeout=15,
            )
        finally:
            keeper.close()

        subprocess.run(
            [sys.executable, "-B", str(SERVER), "--project-root", str(self.root),
             "--database", "restored-wal.sqlite3", "--restore", "backups/wal-snap.sqlite3"],
            cwd=self.base, check=True, capture_output=True, timeout=15,
        )
        restored = Database(self.root / "restored-wal.sqlite3")
        restored.initialize()
        self.assertEqual(Coordination(restored, self.root, "gemini").read_inbox()["messages"], [msg])

        # Corrupt source file must fail restore and leave no restored file behind.
        (self.root / "backups" / "corrupt.sqlite3").write_bytes(b"not a sqlite db")
        proc = subprocess.run(
            [sys.executable, "-B", str(SERVER), "--project-root", str(self.root),
             "--database", "should-not-exist.sqlite3", "--restore", "backups/corrupt.sqlite3"],
            cwd=self.base, capture_output=True, timeout=15,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertFalse((self.root / "should-not-exist.sqlite3").exists())

    def test_sqlite_contention_multi_process_stress(self):
        # Spawn two independent OS processes racing on SQLite BEGIN IMMEDIATE + claim_task.
        task_ids = [self.codex.create_task(f"Job {i}", priority=i)["id"] for i in range(40)]
        worker_code = (
            "import json, sys\n"
            "from pathlib import Path\n"
            "from collaboration_mcp.database import Database\n"
            "from collaboration_mcp.service import Coordination\n"
            "root = Path(sys.argv[1])\n"
            "db = Database(root / 'audit.sqlite3')\n"
            "actor = sys.argv[2]\n"
            "c = Coordination(db, root, actor)\n"
            "claimed = []\n"
            "for i in range(25):\n"
            "    c.send_message('gemini' if actor == 'codex' else 'codex', f'{actor}-{i}')\n"
            "    res = c.claim_task()\n"
            "    if res['task']:\n"
            "        claimed.append(res['task']['id'])\n"
            "print(json.dumps(claimed))\n"
        )
        repo_root = str(Path(__file__).resolve().parents[1])
        p1 = subprocess.Popen(
            [sys.executable, "-B", "-c", worker_code, str(self.root), "codex"],
            cwd=repo_root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        p2 = subprocess.Popen(
            [sys.executable, "-B", "-c", worker_code, str(self.root), "gemini"],
            cwd=repo_root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        out1, err1 = p1.communicate(timeout=30)
        out2, err2 = p2.communicate(timeout=30)
        self.assertEqual(p1.returncode, 0, err1)
        self.assertEqual(p2.returncode, 0, err2)
        c1 = json.loads(out1)
        c2 = json.loads(out2)
        self.assertEqual(len(c1) + len(c2), 40)
        self.assertEqual(set(c1) | set(c2), set(task_ids))
        self.assertEqual(set(c1) & set(c2), set())
        with closing(self.database.connect()) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertIsNone(db.execute("PRAGMA foreign_key_check").fetchone())


class AuditStdioTests(unittest.IsolatedAsyncioTestCase):
    @asynccontextmanager
    async def session(self, root, actor):
        args = ["-B", str(SERVER), "--project-root", str(root), "--actor", actor]
        params = StdioServerParameters(
            command=sys.executable, args=args, cwd=root.parent,
            encoding="utf-8", encoding_error_handler="strict",
        )
        async with stdio_client(params) as (receive, send):
            async with ClientSession(receive, send) as client:
                await client.initialize()
                yield client

    async def test_four_added_tools_over_stdio_and_editorial_alias_race(self):
        temp = self.enterContext(TemporaryDirectory())
        root = Path(temp).resolve()
        (root / "tree-a" / "design").mkdir(parents=True)
        (root / "tree-b" / "design").mkdir(parents=True)
        alias = root / "tree-alias"
        if os.name == "nt":
            subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(alias), str(root / "tree-b")],
                           check=True, capture_output=True)
        else:
            alias.symlink_to(root / "tree-b", target_is_directory=True)
        for tree in ("tree-a", "tree-b"):
            (root / tree / "design" / "tokens.json").write_text("{}", encoding="utf-8")

        async def call(client, tool, **arguments):
            response = await client.call_tool(tool, arguments)
            self.assertFalse(response.isError, response.content)
            return response.structuredContent

        async with self.session(root, "codex") as codex, self.session(root, "gemini") as gemini:
            first = await call(codex, "create_task", title="Tokens A", priority=2, worktree_ref="tree-a",
                               scope_paths=["design/tokens.json"], conversation_id="tokens")
            alternate_path = r"TREE-ALIAS\DESIGN\TOKENS.JSON" if os.name == "nt" else "tree-alias/design/tokens.json"
            second = await call(gemini, "create_task", title="Tokens B", priority=1, scope_paths=[alternate_path],
                                conversation_id="tokens")
            equivalent = await call(codex, "create_task", title="Same physical scope", worktree_ref="tree-b",
                                    scope_paths=["design/tokens.json"])
            claims = await asyncio.gather(call(codex, "claim_task", task_id=first["id"]),
                                          call(gemini, "claim_task", task_id=second["id"]))
            self.assertEqual(sum(item["task"] is not None for item in claims), 1)
            index = 0 if claims[0]["task"] is not None else 1
            claim = claims[index]
            owner, reviewer = (codex, gemini) if index == 0 else (gemini, codex)
            owner_name = "codex" if index == 0 else "gemini"
            requested = {"task_id": claim["task"]["id"], "lease_token": claim["lease_token"],
                         "expected_revision": claim["task"]["revision"]}
            self.assertTrue((await reviewer.call_tool("renew_task", requested)).isError)
            renewed = await call(owner, "renew_task", lease_seconds=1800, **requested)
            requested["expected_revision"] = renewed["task"]["revision"]
            matching_tasks = await call(reviewer, "list_tasks", status="claimed", claimed_by=owner_name)
            self.assertEqual(matching_tasks["tasks"], [renewed["task"]])
            first_page = await call(reviewer, "list_tasks", conversation_id="tokens", limit=1)
            self.assertEqual(first_page["tasks"][0]["id"], first["id"])
            second_page = await call(reviewer, "list_tasks", conversation_id="tokens", limit=1,
                                     offset=first_page["next_offset"])
            self.assertEqual(second_page["tasks"][0]["id"], second["id"])
            self.assertIsNone(second_page["next_offset"])
            self.assertIsNone((await call(reviewer, "claim_task", task_id=equivalent["id"]))["task"])

            media = ("tree-a" if index == 0 else "tree-b") + "/design/tokens.json"
            artifacts = [await call(owner, "register_artifact", path=media, version=version,
                                    file_type="application/json", metadata={"actor": "editorial-label"}, **requested)
                         for version in (1, 2)]
            self.assertEqual(await call(reviewer, "get_artifact", artifact_id=artifacts[0]["id"]), artifacts[0])
            self.assertTrue((await reviewer.call_tool("get_artifact", {"artifact_id": "missing"})).isError)
            filters = {"task_id": requested["task_id"], "author": owner_name, "file_type": "application/json"}
            first_artifact = await call(reviewer, "list_artifacts", limit=1, **filters)
            second_artifact = await call(reviewer, "list_artifacts", limit=1, offset=first_artifact["next_offset"], **filters)
            self.assertEqual({item["id"] for item in first_artifact["artifacts"] + second_artifact["artifacts"]},
                             {item["id"] for item in artifacts})
            self.assertEqual((await call(reviewer, "list_artifacts", file_type="video/mp4"))["artifacts"], [])
            await call(owner, "complete_task", summary="Tokens listos", **requested)

            (root / "tree-b" / "scenes").mkdir()
            (root / "tree-b" / "scenes" / "clip.txt").write_text("scene", encoding="utf-8")
            physical = await call(codex, "create_task", title="Canonical", worktree_ref="tree-b",
                                  scope_paths=["scenes/clip.txt"])
            alias_scope = r"TREE-ALIAS\SCENES\CLIP.TXT" if os.name == "nt" else "tree-alias/scenes/clip.txt"
            alternate = await call(gemini, "create_task", title="Alias", scope_paths=[alias_scope])
            physical_claims = await asyncio.gather(call(codex, "claim_task", task_id=physical["id"]),
                                                   call(gemini, "claim_task", task_id=alternate["id"]))
            self.assertEqual(sum(item["task"] is not None for item in physical_claims), 1)

    async def test_concurrent_stdio_contention_and_integrity(self):
        temp = self.enterContext(TemporaryDirectory())
        root = Path(temp) / "concurrent á"
        root.mkdir()
        Database(root / ".local" / "collaboration.sqlite3").initialize()

        async with self.session(root, "codex") as codex, self.session(root, "gemini") as gemini:
            # Create 12 tasks concurrently across both MCP processes.
            created = await asyncio.gather(
                *[codex.call_tool("create_task", {"title": f"C-{i}", "priority": i}) for i in range(6)],
                *[gemini.call_tool("create_task", {"title": f"G-{i}", "priority": i}) for i in range(6)],
            )
            self.assertTrue(all(not r.isError for r in created))

            # Race both MCP processes claiming from the queue concurrently.
            results = []
            for _ in range(8):
                pair = await asyncio.gather(
                    codex.call_tool("claim_task", {}),
                    gemini.call_tool("claim_task", {}),
                )
                results.extend(pair)
            self.assertTrue(all(not r.isError for r in results))
            claimed_ids = [
                r.structuredContent["task"]["id"]
                for r in results if r.structuredContent["task"] is not None
            ]
            # Every task claimed at most once, all 12 tasks claimed cleanly.
            self.assertEqual(len(claimed_ids), 12)
            self.assertEqual(len(set(claimed_ids)), 12)

            # Concurrent messaging + memory writes.
            msgs = await asyncio.gather(
                *[codex.call_tool("send_message", {"recipient": "gemini", "content": f"msg-{i} 🎬"})
                  for i in range(10)],
                *[gemini.call_tool("send_message", {"recipient": "codex", "content": f"reply-{i} €"})
                  for i in range(10)],
                *[codex.call_tool("save_memory", {"content": f"nota {i}", "category": "audit", "source": "s"})
                  for i in range(5)],
            )
            self.assertTrue(all(not r.isError for r in msgs))

        with closing(sqlite3.connect(root / ".local" / "collaboration.sqlite3")) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertIsNone(db.execute("PRAGMA foreign_key_check").fetchone())

    async def test_spoofing_parameters_and_invalid_mcp_calls(self):
        temp = self.enterContext(TemporaryDirectory())
        root = Path(temp) / "spoof"
        root.mkdir()
        Database(root / ".local" / "collaboration.sqlite3").initialize()

        process = await asyncio.create_subprocess_exec(
            sys.executable, "-B", str(SERVER), "--project-root", str(root), "--actor", "codex",
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        req_id = 0

        async def rpc(method, params, expect_reply=True):
            nonlocal req_id
            frame = {"jsonrpc": "2.0", "method": method, "params": params}
            if expect_reply:
                req_id += 1
                frame["id"] = req_id
            process.stdin.write((canonical_json(frame) + "\n").encode("utf-8"))
            await process.stdin.drain()
            if not expect_reply:
                return None
            line = await asyncio.wait_for(process.stdout.readline(), 10)
            self.assertTrue(line.endswith(b"\n"))
            self.assertNotIn(b"\r", line)
            return json.loads(line.decode("utf-8", errors="strict"))

        try:
            await rpc("initialize", {
                "protocolVersion": "2025-11-25", "capabilities": {},
                "clientInfo": {"name": "audit", "version": "1"},
            })
            await rpc("notifications/initialized", {}, expect_reply=False)

            # AUD-06 originally ignored these extra parameters rather than rejecting them.
            msg_spoof = await rpc("tools/call", {
                "name": "send_message",
                "arguments": {"recipient": "gemini", "content": "hi", "sender": "gemini", "actor": "gemini"},
            })
            self.assertTrue(msg_spoof["result"]["isError"])
            self.assertIn("Additional properties", msg_spoof["result"]["content"][0]["text"])

            task_spoof = await rpc("tools/call", {
                "name": "create_task",
                "arguments": {"title": "T", "author": "gemini", "claimed_by": "gemini", "status": "completed"},
            })
            self.assertTrue(task_spoof["result"]["isError"])

            mem_spoof = await rpc("tools/call", {
                "name": "save_memory",
                "arguments": {"content": "c", "category": "cat", "source": "s", "author": "gemini"},
            })
            self.assertTrue(mem_spoof["result"]["isError"])

            # Invalid tool operation returns isError without crashing stdout protocol.
            err_resp = await rpc("tools/call", {
                "name": "complete_task",
                "arguments": {"task_id": "nonexistent", "lease_token": "x", "expected_revision": 1, "summary": "s"},
            })
            self.assertTrue(err_resp["result"]["isError"])

            # Server remains healthy after errors.
            ok_resp = await rpc("tools/call", {
                "name": "send_message", "arguments": {"recipient": "gemini", "content": "ok áñ€🎬"},
            })
            self.assertFalse(ok_resp["result"]["isError"])
            self.assertEqual(ok_resp["result"]["structuredContent"]["sender"], "codex")
        finally:
            process.stdin.close()
            try:
                await asyncio.wait_for(process.wait(), 5)
            except TimeoutError:
                process.kill()
                await process.wait()

        with closing(sqlite3.connect(root / ".local" / "collaboration.sqlite3")) as db:
            self.assertEqual(db.execute("SELECT sender, content FROM messages").fetchall(), [("codex", "ok áñ€🎬")])
            self.assertEqual(db.execute("SELECT count(*) FROM tasks").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT count(*) FROM memory").fetchone()[0], 0)

    async def test_unexpected_kill_crash_recovery(self):
        temp = self.enterContext(TemporaryDirectory())
        root = Path(temp) / "crash"
        root.mkdir()
        Database(root / ".local" / "collaboration.sqlite3").initialize()

        process = await asyncio.create_subprocess_exec(
            sys.executable, "-B", str(SERVER), "--project-root", str(root), "--actor", "codex",
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

        async def rpc(method, params, rid=None):
            frame = {"jsonrpc": "2.0", "method": method, "params": params}
            if rid is not None:
                frame["id"] = rid
            process.stdin.write((canonical_json(frame) + "\n").encode("utf-8"))
            await process.stdin.drain()
            if rid is None:
                return None
            line = await asyncio.wait_for(process.stdout.readline(), 10)
            return json.loads(line.decode("utf-8", errors="strict"))

        try:
            await rpc("initialize", {
                "protocolVersion": "2025-11-25", "capabilities": {},
                "clientInfo": {"name": "crash", "version": "1"},
            }, 1)
            await rpc("notifications/initialized", {})
            msg = await rpc("tools/call", {
                "name": "send_message",
                "arguments": {"recipient": "gemini", "content": "antes de crash 🎬", "request_id": "crash-1"},
            }, 2)
            task = await rpc("tools/call", {"name": "create_task", "arguments": {"title": "Pendiente"}}, 3)
            task_id = task["result"]["structuredContent"]["id"]
            await rpc("tools/call", {"name": "claim_task", "arguments": {"task_id": task_id, "lease_seconds": 1}}, 4)
            # Abrupt termination (SIGKILL / TerminateProcess) without graceful shutdown.
            process.kill()
            await process.wait()
        finally:
            if process.returncode is None:
                process.kill()
                await process.wait()

        # Recover via fresh processes for both actors.
        async with self.session(root, "gemini") as gemini:
            inbox = (await gemini.call_tool("read_inbox", {})).structuredContent
            self.assertEqual(len(inbox["messages"]), 1)
            self.assertEqual(inbox["messages"][0]["id"], msg["result"]["structuredContent"]["id"])
            # Wait for 1s lease to expire and recover abandoned task.
            await asyncio.sleep(1.1)
            recovered = (await gemini.call_tool("claim_task", {"task_id": task_id})).structuredContent
            self.assertEqual(recovered["task"]["id"], task_id)
            self.assertEqual(recovered["task"]["claimed_by"], "gemini")

        with closing(sqlite3.connect(root / ".local" / "collaboration.sqlite3")) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertIsNone(db.execute("PRAGMA foreign_key_check").fetchone())


if __name__ == "__main__":
    unittest.main()
