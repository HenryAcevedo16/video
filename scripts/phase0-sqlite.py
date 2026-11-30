"""Exercise an isolated SQLite database on the workspace volume."""

import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from contextlib import closing


def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=5)
    db.execute("PRAGMA foreign_keys=ON")
    return db


def claim(path):
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        count = db.execute("UPDATE task SET claimed=1 WHERE claimed=0").rowcount
        db.commit()
        print(count)


def probe():
    version = sqlite3.sqlite_version_info
    wal_fix = (
        (3, 51, 3) <= version < (3, 52, 0)
        or version >= (3, 53, 0)
        or version[:2] == (3, 44) and version[2] >= 6
        or version[:2] == (3, 50) and version[2] >= 7
    )
    root = Path(__file__).resolve().parents[1]
    with TemporaryDirectory(prefix="phase0-sqlite-", dir=root) as directory:
        path = Path(directory) / "probe.sqlite3"
        with closing(connect(path)) as db:
            result = {
                "python": sys.version.split()[0], "executable": sys.executable,
                "sqlite": sqlite3.sqlite_version,
                "source_id": db.execute("SELECT sqlite_source_id()").fetchone()[0],
                "wal_reset_release_gate": wal_fix,
                "journal": db.execute("PRAGMA journal_mode=WAL").fetchone()[0],
                "busy_timeout_ms": db.execute("PRAGMA busy_timeout").fetchone()[0],
                "foreign_keys": db.execute("PRAGMA foreign_keys").fetchone()[0],
            }
            db.execute("CREATE TABLE task(claimed INTEGER NOT NULL)")
            db.execute("INSERT INTO task VALUES(0)")
            try:
                db.execute("CREATE VIRTUAL TABLE probe USING fts5(body)")
                db.execute("INSERT INTO probe VALUES(?)", ("guión audiovisual",))
                result["fts5_match"] = db.execute(
                    "SELECT count(*) FROM probe WHERE probe MATCH ?", ("guion",)
                ).fetchone()[0]
            except sqlite3.OperationalError as error:
                result["fts5_error"] = str(error)

            # A reader and two competing writers exercise ordinary transactions.
            # This is not a reproducer or a test for the WAL-reset defect.
            db.execute("BEGIN")
            result["reader_before"] = db.execute("SELECT claimed FROM task").fetchone()[0]
            command = [sys.executable, "-B", __file__, "--claim", str(path)]
            with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as first:
                with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as second:
                    claims = []
                    for process in (first, second):
                        try:
                            output, _ = process.communicate(timeout=10)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.communicate()
                            raise
                        if process.returncode:
                            raise RuntimeError(f"Writer exit code {process.returncode}")
                        claims.append(int(output))
            result["writer_claims"] = sorted(claims)
            result["reader_snapshot"] = db.execute("SELECT claimed FROM task").fetchone()[0]
            db.rollback()
            result["reader_after"] = db.execute("SELECT claimed FROM task").fetchone()[0]
            result["integrity"] = db.execute("PRAGMA integrity_check").fetchone()[0]
        print(json.dumps(result, indent=2))
    functional = (result["journal"] == "wal" and result.get("fts5_match") == 1
                  and result["writer_claims"] == [0, 1] and result["reader_snapshot"] == 0
                  and result["reader_after"] == 1 and result["integrity"] == "ok")
    return 0 if functional and wal_fix and sys.version_info >= (3, 12) else 2


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--claim":
        claim(sys.argv[2])
    else:
        sys.exit(probe())
