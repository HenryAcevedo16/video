"""SQLite connection, transactional schema upgrades and maintenance."""

from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
import time


MIGRATIONS = Path(__file__).with_name("migrations")


def is_busy(error):
    return getattr(error, "sqlite_errorcode", 0) & 0xff == sqlite3.SQLITE_BUSY


@contextmanager
def write_transaction(db):
    for attempt in range(2):
        try:
            db.execute("BEGIN IMMEDIATE")
            break
        except sqlite3.OperationalError as error:
            if not is_busy(error) or attempt == 1:
                raise
            time.sleep(0.05)
    with db:
        yield db


def migration_statements(path):
    statement = ""
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        statement += line
        if sqlite3.complete_statement(statement):
            yield statement
            statement = ""
    if statement.strip():
        raise RuntimeError(f"Incomplete migration: {path.name}")


class Database:
    def __init__(self, path):
        self.path = path

    def connect(self):
        db = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA busy_timeout=5000")
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")
        except Exception:
            db.close()
            raise
        return db

    def initialize(self):
        version = sqlite3.sqlite_version_info
        wal_safe = (
            (3, 51, 3) <= version < (3, 52, 0)
            or version >= (3, 53, 0)
            or version[:2] == (3, 44) and version[2] >= 6
            or version[:2] == (3, 50) and version[2] >= 7
        )
        if not wal_safe:
            raise RuntimeError(f"SQLite {sqlite3.sqlite_version} fails the Phase 0 WAL gate")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        migrations = sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))
        if [int(path.name[:3]) for path in migrations] != list(range(1, len(migrations) + 1)) or not migrations:
            raise RuntimeError("Missing or unordered database migrations")
        # WAL negotiation on a fresh file can return BUSY without waiting.
        for attempt in range(3):
            try:
                with closing(self.connect()) as db:
                    if db.execute("PRAGMA journal_mode").fetchone()[0] != "wal":
                        if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
                            raise RuntimeError("SQLite could not enable WAL")
                    with write_transaction(db):
                        current = db.execute("PRAGMA user_version").fetchone()[0]
                        if current > len(migrations):
                            raise RuntimeError(f"Unsupported database schema version: {current}")
                        for number, path in enumerate(migrations[current:], current + 1):
                            for statement in migration_statements(path):
                                db.execute(statement)
                            db.execute(f"PRAGMA user_version={number}")
                return
            except sqlite3.OperationalError as error:
                if not is_busy(error) or attempt == 2:
                    raise
                time.sleep(0.05 * (attempt + 1))

    def backup_to(self, destination):
        """Copy a live snapshot to a new file and verify SQLite integrity."""
        # Exclusive creation also prevents replacing an existing database.
        with destination.open("xb"):
            pass
        try:
            with closing(self.connect()) as source, closing(sqlite3.connect(destination)) as target:
                source.backup(target)
                if target.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise RuntimeError("Backup failed integrity_check")
                if target.execute("PRAGMA foreign_key_check").fetchone() is not None:
                    raise RuntimeError("Backup failed foreign_key_check")
                schema = target.execute("PRAGMA user_version").fetchone()[0]
                if not 1 <= schema <= len(list(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))):
                    raise RuntimeError("Unsupported database schema in backup")
        except BaseException:
            destination.unlink()
            raise
