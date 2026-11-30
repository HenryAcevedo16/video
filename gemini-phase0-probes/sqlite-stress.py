"""Stress test concurrent WAL transactions across multiple processes on Windows."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory


def connect(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path, isolation_level=None, timeout=5)
    db.execute("PRAGMA busy_timeout=5000")
    db.execute("PRAGMA foreign_keys=ON")
    return db


def worker(path: Path, worker_id: int, iterations: int) -> None:
    claimed = 0
    with closing(connect(path)) as db:
        for _ in range(iterations):
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT id FROM jobs WHERE owner IS NULL ORDER BY id LIMIT 1").fetchone()
            if row is not None:
                cur = db.execute("UPDATE jobs SET owner = ? WHERE id = ? AND owner IS NULL", (worker_id, row[0]))
                claimed += cur.rowcount
            db.commit()
    print(claimed)


def main() -> int:
    root = Path(__file__).resolve().parent
    total_jobs = 80
    workers = 4
    iterations = 30
    with TemporaryDirectory(prefix="sqlite-stress-", dir=root) as tmp:
        db_path = Path(tmp) / "stress.sqlite3"
        with closing(connect(db_path)) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("CREATE TABLE jobs(id INTEGER PRIMARY KEY, owner INTEGER)")
            db.executemany("INSERT INTO jobs(id, owner) VALUES (?, NULL)", [(i,) for i in range(total_jobs)])

        procs = [
            subprocess.Popen(
                [sys.executable, "-B", __file__, "--worker", str(db_path), str(w), str(iterations)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for w in range(workers)
        ]
        per_worker = []
        for p in procs:
            out, err = p.communicate(timeout=30)
            if p.returncode != 0:
                raise RuntimeError(f"Worker failed ({p.returncode}): {err}")
            per_worker.append(int(out.strip()))

        with closing(connect(db_path)) as db:
            distinct_owners = db.execute("SELECT count(*), count(owner) FROM jobs").fetchone()
            integrity = db.execute("PRAGMA integrity_check").fetchone()[0]

        summary = {
            "sqlite": sqlite3.sqlite_version,
            "workers": workers,
            "total_jobs": total_jobs,
            "claimed_per_worker": per_worker,
            "sum_claimed": sum(per_worker),
            "db_total_and_owned": list(distinct_owners),
            "integrity": integrity,
        }
        print(json.dumps(summary, indent=2))
        assert sum(per_worker) == total_jobs
        assert list(distinct_owners) == [total_jobs, total_jobs]
        assert integrity == "ok"
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--worker":
        worker(Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    else:
        raise SystemExit(main())
