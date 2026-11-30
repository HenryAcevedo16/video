"""Persistent coordination for a fixed MCP process identity."""

from contextlib import closing
from datetime import UTC, datetime, timedelta
import hashlib
from itertools import groupby
import json
import os
from unicodedata import category as unicode_category
from uuid import uuid4

from collaboration_mcp.database import write_transaction
from collaboration_mcp.paths import EDITORIAL_FILES, editorial_resources, fingerprint, overlaps, project_path


ACTORS = ("codex", "gemini")
TASK_STATES = ("pending", "claimed", "completed", "blocked")
SYMBOL_SCAN_LIMIT = 1000


def utc_stamp(value):
    return value.isoformat(timespec="microseconds").replace("+00:00", "Z")


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def required(value, name):
    if not value.strip():
        raise ValueError(f"{name} cannot be blank")
    return value


def bounded_limit(limit):
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    return limit


def page(rows, key, limit, offset):
    return {key: rows[:limit], "next_offset": offset + limit if len(rows) > limit else None}


def validate_offset(offset):
    if not 0 <= offset < 2**63:
        raise ValueError("offset must be a nonnegative 64-bit integer")


def check_actor_filter(actor):
    if actor is not None and actor not in ACTORS:
        raise ValueError("Unknown actor filter")


def memory_query_parts(query):
    if len(query) > 256 or any(
        unicode_category(char) in {"Cc", "Cs"} and not char.isspace() for char in query
    ):
        raise ValueError("query must contain at most 256 characters and no non-whitespace controls or surrogates")

    def word_character(char):
        codepoint = ord(char)
        if 0xFE00 <= codepoint <= 0xFE0F or 0xE0100 <= codepoint <= 0xE01EF:
            return False  # Keep presentation selectors with their literal symbols.
        kind = unicode_category(char)
        return kind[0] in "LNM" or kind == "Co"

    terms, symbols = [], []
    for chunk in required(query, "query").split():
        for word, characters in groupby(chunk, key=word_character):
            (terms if word else symbols).append("".join(characters))
    if len(terms) + len(symbols) > 16:
        raise ValueError("query must contain at most 16 terms or symbol groups")
    match = " AND ".join('"' + term.replace('"', '""') + '"' for term in terms)
    return match, symbols


class Coordination:
    def __init__(self, database, root, actor, clock=None):
        if actor not in ACTORS:
            raise ValueError("Unknown process identity")
        self.db = database
        self.root = root.resolve(strict=True)
        self.actor = actor
        self.clock = clock or (lambda: datetime.now(UTC))

    def mutation(self, operation, request_id, arguments, apply, prepare=None):
        with closing(self.db.connect()) as db:
            receipt_key = (self.actor, operation, request_id)
            if request_id is not None:
                required(request_id, "request_id")
                input_hash = hashlib.sha256(canonical_json(arguments).encode("utf-8")).hexdigest()
                prior = self.receipt(db, receipt_key, input_hash)
                if prior is not None:
                    return prior
            prepared = prepare() if prepare is not None else None
            with write_transaction(db):
                if request_id is not None:
                    prior = self.receipt(db, receipt_key, input_hash)
                    if prior is not None:
                        return prior
                result = apply(db, self.clock(), prepared)
                if request_id is not None:
                    db.execute(
                        "INSERT INTO operation_receipts VALUES (?, ?, ?, ?, ?)",
                        (*receipt_key, input_hash, canonical_json(result)),
                    )
                return result

    @staticmethod
    def receipt(db, key, input_hash):
        prior = db.execute(
            "SELECT input_hash, result FROM operation_receipts "
            "WHERE actor=? AND operation=? AND request_id=?", key,
        ).fetchone()
        if prior is None:
            return None
        if prior["input_hash"] != input_hash:
            raise ValueError("request_id was already used with different inputs")
        return json.loads(prior["result"])

    def insert_message(self, db, recipient, content, conversation_id, now):
        message_id = uuid4().hex
        return self.message(db.execute(
            "INSERT INTO messages(id, sender, recipient, created_at, content, conversation_id) "
            "VALUES (?, ?, ?, ?, ?, ?) RETURNING *",
            (message_id, self.actor, recipient, now, content, conversation_id),
        ).fetchone())

    @staticmethod
    def message(row):
        return {**dict(row), "is_read": row["read_at"] is not None}

    def send_message(self, recipient, content, conversation_id=None, request_id=None):
        if recipient not in ACTORS:
            raise ValueError("Unknown recipient")
        required(content, "content")
        if conversation_id is not None:
            required(conversation_id, "conversation_id")

        def apply(db, now, _):
            return self.insert_message(db, recipient, content, conversation_id or uuid4().hex, utc_stamp(now))

        return self.mutation("send_message", request_id, [recipient, content, conversation_id], apply)

    def read_inbox(self, limit=20, unread_only=True, after=0, conversation_id=None, acknowledge_ids=()):
        bounded_limit(limit)
        if after < 0 or len(acknowledge_ids) > 100:
            raise ValueError("Invalid cursor or too many acknowledgements")
        with closing(self.db.connect()) as db:
            if acknowledge_ids:
                with write_transaction(db):
                    now = utc_stamp(self.clock())
                    db.executemany(
                        "UPDATE messages SET read_at=? WHERE id=? AND recipient=? AND read_at IS NULL",
                        ((now, mid, self.actor) for mid in acknowledge_ids),
                    )
            rows = db.execute(
                "SELECT * FROM messages WHERE recipient=? AND sequence>? "
                "AND (? IS NULL OR conversation_id=?) AND (?=0 OR read_at IS NULL) "
                "ORDER BY sequence LIMIT ?",
                (self.actor, after, conversation_id, conversation_id, unread_only, limit + 1),
            ).fetchall()
        return {
            "messages": [self.message(row) for row in rows[:limit]],
            "next_cursor": rows[limit - 1]["sequence"] if len(rows) > limit else None,
        }

    def create_task(self, title, description="", priority=0, dependencies=(), scope_paths=(),
                    worktree_ref=None, conversation_id=None, request_id=None):
        required(title, "title")
        if conversation_id is not None:
            required(conversation_id, "conversation_id")
        if not -(2**31) <= priority < 2**31:
            raise ValueError("priority must fit in a signed 32-bit integer")
        dependency_ids = sorted(set(dependencies))

        def prepare():
            tree = self.root
            if worktree_ref is not None:
                tree = project_path(self.root, worktree_ref, must_exist=True)
                if not tree.is_dir():
                    raise ValueError("worktree_ref must refer to a directory")
            scopes = set()
            editorial = set()
            for path in scope_paths:
                absolute = project_path(tree, path)
                scopes.add(absolute.relative_to(tree).as_posix())
                editorial.update(editorial_resources(path))
                editorial.update(editorial_resources(absolute.relative_to(self.root).as_posix()))
            normalized_tree = tree.relative_to(self.root).as_posix() if worktree_ref is not None else None
            return normalized_tree, sorted(scopes), sorted(editorial)

        def apply(db, now, prepared):
            tree, scopes, editorial = prepared
            for dependency in dependency_ids:
                self.task(db, dependency)
            # Dependencies can only point to tasks that already exist, so cycles cannot be created.
            task_id = uuid4().hex
            when = utc_stamp(now)
            db.execute(
                "INSERT INTO tasks(id, title, description, priority, status, revision, author, "
                "created_at, updated_at, conversation_id, worktree_ref) VALUES (?, ?, ?, ?, 'pending', 1, ?, ?, ?, ?, ?)",
                (task_id, title, description, priority, self.actor, when, when, conversation_id or uuid4().hex, tree),
            )
            db.executemany("INSERT INTO task_dependencies VALUES (?, ?)", ((task_id, dep) for dep in dependency_ids))
            db.executemany("INSERT INTO task_scopes VALUES (?, ?)", ((task_id, path) for path in scopes))
            db.executemany("INSERT INTO task_editorial_scopes VALUES (?, ?)",
                           ((task_id, resource) for resource in editorial))
            self.event(db, task_id, 1, "created", when)
            return self.task_view(db, self.task(db, task_id), when)

        args = [title, description, priority, dependency_ids, list(scope_paths), worktree_ref, conversation_id]
        return self.mutation("create_task", request_id, args, apply, prepare)

    @staticmethod
    def task(db, task_id):
        row = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise ValueError(f"Unknown task: {task_id}")
        return row

    @staticmethod
    def task_view(db, row, now):
        task_id = row["id"]
        result = dict(row)
        del result["lease_token"]
        if row["path_issue"] is not None:
            result["status"] = "blocked"
        result["lease_expired"] = row["status"] == "claimed" and row["expires_at"] <= now
        dependencies = db.execute(
            "SELECT t.id, t.status FROM task_dependencies d JOIN tasks t ON t.id=d.dependency_id "
            "WHERE d.task_id=? ORDER BY t.id", (task_id,),
        ).fetchall()
        result["dependencies"] = [dep["id"] for dep in dependencies]
        result["blocked_by"] = [dep["id"] for dep in dependencies if dep["status"] != "completed"]
        result["scope_paths"] = Coordination.scopes(db, task_id)
        return result

    @staticmethod
    def scopes(db, task_id):
        return [row["path"] for row in db.execute(
            "SELECT path FROM task_scopes WHERE task_id=? ORDER BY path", (task_id,),
        )]

    def event(self, db, task_id, revision, event, now, actor=None, detail=None):
        db.execute("INSERT INTO task_events VALUES (?, ?, ?, ?, ?, ?)",
                   (task_id, revision, actor or self.actor, event, now, detail))

    def clear_lease(self, db, row, now, event, message_id=None):
        status = "completed" if event == "completed" else "pending"
        revision = row["revision"] + 1
        db.execute(
            "UPDATE tasks SET status=?, revision=?, updated_at=?, claimed_by=NULL, lease_token=NULL, "
            "expires_at=NULL, completion_message_id=? WHERE id=?",
            (status, revision, now, message_id, row["id"]),
        )
        self.event(db, row["id"], revision, event, now, "system" if event == "expired" else None)

    def effective_scopes(self, db, row):
        tree = self.root
        if row["worktree_ref"] is not None:
            reference = row["worktree_ref"]
            try:
                tree = project_path(self.root, reference, must_exist=True)
                if tree != self.root / reference or not tree.is_dir():
                    raise ValueError("Worktree was redirected or is no longer a directory")
            except ValueError as error:
                raise ValueError(f"Invalid worktree_ref {reference!r}: {error}") from error
        physical = []
        editorial = {item[0] for item in db.execute(
            "SELECT resource FROM task_editorial_scopes WHERE task_id=?", (row["id"],),
        )}
        for path in self.scopes(db, row["id"]):
            try:
                canonical = project_path(tree, path)
                if canonical != tree / path:
                    raise ValueError("Scope was redirected")
            except ValueError as error:
                raise ValueError(f"Invalid scope_path {path!r}: {error}") from error
            physical.append(canonical)
            editorial.update(editorial_resources(canonical.relative_to(self.root).as_posix()))
            for resource in EDITORIAL_FILES:
                if canonical.is_dir() and (canonical / resource).is_file():
                    editorial.add(resource)
        return physical, editorial

    def reconcile_scopes(self, db, row, now):
        try:
            scopes = self.effective_scopes(db, row)
            issue = None
        except (ValueError, OSError) as error:
            scopes = None
            issue = str(error) if isinstance(error, ValueError) else "Task scope could not be inspected"
        if issue != row["path_issue"]:
            revision = row["revision"] + 1
            db.execute(
                "UPDATE tasks SET status='pending', revision=?, updated_at=?, path_issue=?, "
                "claimed_by=NULL, lease_token=NULL, expires_at=NULL WHERE id=?",
                (revision, now, issue, row["id"]),
            )
            event = "path_blocked" if issue is not None else "path_recovered"
            self.event(db, row["id"], revision, event, now, "system", issue or row["path_issue"])
        return scopes

    def claim_task(self, task_id=None, lease_seconds=900, expected_revision=None, request_id=None):
        if not 1 <= lease_seconds <= 86400:
            raise ValueError("lease_seconds must be between 1 and 86400")
        if task_id is None and expected_revision is not None:
            raise ValueError("expected_revision requires a task_id")

        def apply(db, instant, _):
            now = utc_stamp(instant)
            if task_id is not None:
                original = self.task(db, task_id)
                if expected_revision is not None and original["revision"] != expected_revision:
                    raise ValueError("Task revision has changed")
            for expired in db.execute(
                "SELECT * FROM tasks WHERE status='claimed' AND expires_at<=?", (now,),
            ).fetchall():
                self.clear_lease(db, expired, now, "expired")

            active = []
            for other in db.execute("SELECT * FROM tasks WHERE status='claimed'").fetchall():
                scopes = self.reconcile_scopes(db, other, now)
                if scopes is not None:
                    active.append(scopes)
            candidates = db.execute(
                "SELECT * FROM tasks t WHERE status='pending' AND (? IS NULL OR t.id=?) "
                "ORDER BY priority DESC, created_at, id",
                (task_id, task_id),
            )
            for row in candidates:
                scopes = self.reconcile_scopes(db, row, now)
                if scopes is None:
                    continue
                physical, editorial = scopes
                dependency = db.execute(
                    "SELECT 1 FROM task_dependencies d JOIN tasks p ON p.id=d.dependency_id "
                    "WHERE d.task_id=? AND p.status<>'completed' LIMIT 1", (row["id"],),
                ).fetchone()
                if dependency is not None or any(
                    editorial & other_editorial or any(overlaps(a, b) for a in physical for b in other_paths)
                    for other_paths, other_editorial in active
                ):
                    continue
                row = self.task(db, row["id"])
                token = uuid4().hex
                expiry = utc_stamp(instant + timedelta(seconds=lease_seconds))
                revision = row["revision"] + 1
                db.execute(
                    "UPDATE tasks SET status='claimed', revision=?, updated_at=?, claimed_by=?, lease_token=?, "
                    "expires_at=? WHERE id=?", (revision, now, self.actor, token, expiry, row["id"]),
                )
                self.event(db, row["id"], revision, "claimed", now)
                return {"task": self.task_view(db, self.task(db, row["id"]), now), "lease_token": token}
            result = {"task": None, "lease_token": None}
            if task_id is not None:
                issue = self.task(db, task_id)["path_issue"]
                if issue is not None:
                    result["path_issue"] = issue
            return result

        return self.mutation("claim_task", request_id, [task_id, lease_seconds, expected_revision], apply)

    def require_lease(self, db, task_id, lease_token, expected_revision, now):
        row = self.task(db, task_id)
        if (row["status"] != "claimed" or row["claimed_by"] != self.actor
                or row["lease_token"] != lease_token or row["expires_at"] <= now):
            raise ValueError("A valid reservation for this actor is required")
        if expected_revision != row["revision"]:
            raise ValueError("Task revision has changed")
        return row

    def complete_task(self, task_id, lease_token, expected_revision, summary, request_id=None):
        required(summary, "summary")

        def apply(db, instant, _):
            now = utc_stamp(instant)
            row = self.require_lease(db, task_id, lease_token, expected_revision, now)
            self.effective_scopes(db, row)
            recipient = row["author"] if row["author"] != self.actor else next(
                actor for actor in ACTORS if actor != self.actor
            )
            message = self.insert_message(db, recipient, summary, row["conversation_id"], now)
            self.clear_lease(db, row, now, "completed", message["id"])
            return self.task_view(db, self.task(db, task_id), now)

        return self.mutation("complete_task", request_id, [task_id, lease_token, expected_revision, summary], apply)

    def release_task(self, task_id, lease_token, expected_revision, request_id=None):
        def apply(db, instant, _):
            now = utc_stamp(instant)
            row = self.require_lease(db, task_id, lease_token, expected_revision, now)
            self.clear_lease(db, row, now, "released")
            return self.task_view(db, self.task(db, task_id), now)

        return self.mutation("release_task", request_id, [task_id, lease_token, expected_revision], apply)

    def renew_task(self, task_id, lease_token, expected_revision, lease_seconds=900, request_id=None):
        if not 1 <= lease_seconds <= 86400:
            raise ValueError("lease_seconds must be between 1 and 86400")

        def apply(db, instant, _):
            now = utc_stamp(instant)
            row = self.require_lease(db, task_id, lease_token, expected_revision, now)
            self.effective_scopes(db, row)
            revision = row["revision"] + 1
            expires = max(row["expires_at"], utc_stamp(instant + timedelta(seconds=lease_seconds)))
            db.execute("UPDATE tasks SET revision=?, updated_at=?, expires_at=? WHERE id=?",
                       (revision, now, expires, task_id))
            self.event(db, task_id, revision, "renewed", now)
            return {"task": self.task_view(db, self.task(db, task_id), now), "lease_token": lease_token}

        args = [task_id, lease_token, expected_revision, lease_seconds]
        return self.mutation("renew_task", request_id, args, apply)

    def list_tasks(self, status=None, author=None, claimed_by=None, conversation_id=None, limit=20, offset=0):
        bounded_limit(limit)
        validate_offset(offset)
        check_actor_filter(author)
        check_actor_filter(claimed_by)
        if status is not None and status not in TASK_STATES:
            raise ValueError("Unknown task status")
        with closing(self.db.connect()) as db, db:
            db.execute("BEGIN")
            now = utc_stamp(self.clock())
            rows = db.execute(
                "SELECT * FROM tasks WHERE (? IS NULL OR (CASE WHEN path_issue IS NULL THEN status ELSE 'blocked' END)=?) "
                "AND (? IS NULL OR author=?) AND (? IS NULL OR claimed_by=?) "
                "AND (? IS NULL OR conversation_id=?) ORDER BY priority DESC, created_at, id LIMIT ? OFFSET ?",
                (status, status, author, author, claimed_by, claimed_by, conversation_id, conversation_id,
                 limit + 1, offset),
            ).fetchall()
            tasks = [self.task_view(db, row, now) for row in rows[:limit]]
            return {"tasks": tasks, "next_offset": offset + limit if len(rows) > limit else None}

    def get_task_status(self, task_id, include_events=False):
        with closing(self.db.connect()) as db, db:
            db.execute("BEGIN")
            result = self.task_view(db, self.task(db, task_id), utc_stamp(self.clock()))
            if include_events:
                result["events"] = [dict(event) for event in db.execute(
                    "SELECT revision, actor, event, created_at, detail FROM task_events WHERE task_id=? ORDER BY revision",
                    (task_id,),
                )]
            return result

    def save_memory(self, content, category, source, request_id=None):
        for value, name in ((content, "content"), (category, "category"), (source, "source")):
            required(value, name)

        def apply(db, now, _):
            return dict(db.execute(
                "INSERT INTO memory(id, author, category, created_at, source, content) "
                "VALUES (?, ?, ?, ?, ?, ?) RETURNING id, author, category, created_at, source, content",
                (uuid4().hex, self.actor, category, utc_stamp(now), source, content),
            ).fetchone())

        return self.mutation("save_memory", request_id, [content, category, source], apply)

    def search_memory(self, query, category=None, limit=20, offset=0):
        bounded_limit(limit)
        if not 0 <= offset <= 10000:
            raise ValueError("memory search offset must be between 0 and 10000")
        match, symbols = memory_query_parts(query)
        fields = "m.id, m.author, m.category, m.created_at, m.source, m.content"
        category_filter = "m.category=?" if category is not None else "1"
        category_args = [category] if category is not None else []
        with closing(self.db.connect()) as db:
            if not symbols:
                rows = db.execute(
                    f"SELECT {fields} FROM memory_fts JOIN memory m ON m.sequence=memory_fts.rowid "
                    f"WHERE memory_fts MATCH ? AND {category_filter} "
                    "ORDER BY rank, m.sequence DESC LIMIT ? OFFSET ?",
                    (match, *category_args, limit + 1, offset),
                ).fetchall()
            else:
                if match:
                    candidates = (
                        "SELECT memory_fts.rowid AS sequence, rank AS score FROM memory_fts "
                        f"JOIN memory m ON m.sequence=memory_fts.rowid WHERE memory_fts MATCH ? AND {category_filter} "
                        "ORDER BY memory_fts.rowid DESC LIMIT ?"
                    )
                    candidate_args = [match, *category_args]
                else:
                    candidates = f"SELECT sequence, 0 AS score FROM memory m WHERE {category_filter} ORDER BY sequence DESC LIMIT ?"
                    candidate_args = category_args
                literal = "(instr(m.content, ?) > 0 OR instr(m.category, ?) > 0 OR instr(m.source, ?) > 0)"
                requirements = " AND ".join(literal for _ in symbols)
                rows = db.execute(
                    f"WITH candidates AS MATERIALIZED ({candidates}) SELECT {fields} FROM candidates c "
                    f"JOIN memory m ON m.sequence=c.sequence WHERE {requirements} "
                    "ORDER BY c.score, m.sequence DESC LIMIT ? OFFSET ?",
                    (*candidate_args, SYMBOL_SCAN_LIMIT, *(symbol for symbol in symbols for _ in range(3)),
                     limit + 1, offset),
                ).fetchall()
            result = page([dict(row) for row in rows], "results", limit, offset)
            if result["next_offset"] is not None and result["next_offset"] > 10000:
                result["next_offset"] = None
            return result

    def register_artifact(self, task_id, path, version, file_type, lease_token,
                          expected_revision, metadata=None, sha256=None, request_id=None):
        required(file_type, "file_type")
        if not 1 <= version < 2**63:
            raise ValueError("version must be a positive 64-bit integer")
        metadata_json = canonical_json(metadata if metadata is not None else {})

        def prepare():
            with closing(self.db.connect()) as db:
                self.require_lease(db, task_id, lease_token, expected_revision, utc_stamp(self.clock()))
            return fingerprint(self.root, path)

        def apply(db, instant, prepared):
            normalized, digest, hashed_stat = prepared
            now = utc_stamp(instant)
            task = self.require_lease(db, task_id, lease_token, expected_revision, now)
            if sha256 is not None and sha256.lower() != digest:
                raise ValueError("Declared SHA-256 differs from the file")
            absolute = self.root / normalized
            current = project_path(self.root, normalized, must_exist=True)
            current_stat = current.stat()
            if current != absolute or not os.path.samestat(hashed_stat, current_stat) or (
                hashed_stat.st_size, hashed_stat.st_mtime_ns
            ) != (current_stat.st_size, current_stat.st_mtime_ns):
                raise ValueError("Artifact changed before registration")
            if not any(absolute.is_relative_to(scope) for scope in self.effective_scopes(db, task)[0]):
                raise ValueError("Artifact path is outside the task scope")
            prior = db.execute(
                "SELECT * FROM artifacts WHERE task_id=? AND path=? AND version=?",
                (task_id, normalized, version),
            ).fetchone()
            if prior:
                if (prior["sha256"], prior["file_type"], prior["author"], prior["metadata"]) != (
                    digest, file_type, self.actor, metadata_json,
                ):
                    raise ValueError("Artifact version already exists with other values")
                row = prior
            else:
                row = db.execute(
                    "INSERT INTO artifacts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING *",
                    (uuid4().hex, task_id, expected_revision, normalized, digest, version,
                     self.actor, file_type, metadata_json, hashed_stat.st_size, now),
                ).fetchone()
            return self.artifact_view(row)

        args = [task_id, path, version, file_type, lease_token, expected_revision, metadata_json, sha256]
        return self.mutation("register_artifact", request_id, args, apply, prepare)

    @staticmethod
    def artifact_view(row):
        return {**dict(row), "metadata": json.loads(row["metadata"])}

    def get_artifact(self, artifact_id):
        with closing(self.db.connect()) as db:
            row = db.execute("SELECT * FROM artifacts WHERE id=?", (artifact_id,)).fetchone()
            if row is None:
                raise ValueError(f"Unknown artifact: {artifact_id}")
            return self.artifact_view(row)

    def list_artifacts(self, task_id=None, author=None, file_type=None, limit=20, offset=0):
        bounded_limit(limit)
        validate_offset(offset)
        check_actor_filter(author)
        with closing(self.db.connect()) as db:
            rows = db.execute(
                "SELECT * FROM artifacts WHERE (? IS NULL OR task_id=?) AND (? IS NULL OR author=?) "
                "AND (? IS NULL OR file_type=?) ORDER BY created_at DESC, id LIMIT ? OFFSET ?",
                (task_id, task_id, author, author, file_type, file_type, limit + 1, offset),
            ).fetchall()
            return page([self.artifact_view(row) for row in rows], "artifacts", limit, offset)

    def get_project_digest(self):
        with closing(self.db.connect()) as db, db:
            db.execute("BEGIN")
            now = utc_stamp(self.clock())
            unread = db.execute(
                "SELECT count(*) FROM messages WHERE recipient=? AND read_at IS NULL", (self.actor,),
            ).fetchone()[0]
            counts = {row[0]: row[1] for row in db.execute(
                "SELECT CASE WHEN path_issue IS NOT NULL THEN 'blocked' "
                "WHEN status='claimed' AND expires_at<=? THEN 'pending' ELSE status END AS state, "
                "count(*) FROM tasks GROUP BY state", (now,),
            )}
            result = {"actor": self.actor, "unread": unread, "tasks": counts, "next_tasks": []}
            for row in db.execute(
                "SELECT id, title, priority FROM tasks t "
                "WHERE path_issue IS NULL AND (status='pending' OR (status='claimed' AND expires_at<=?)) AND NOT EXISTS ("
                "SELECT 1 FROM task_dependencies d JOIN tasks p ON p.id=d.dependency_id "
                "WHERE d.task_id=t.id AND p.status<>'completed') ORDER BY priority DESC, created_at, id LIMIT 12",
                (now,),
            ):
                item = {**dict(row), "title": row["title"][:120]}
                result["next_tasks"].append(item)
                if len(canonical_json(result).encode("utf-8")) > 4096:
                    result["next_tasks"].pop()
                    break
            return result
