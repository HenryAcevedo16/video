ALTER TABLE tasks ADD COLUMN path_issue TEXT;

CREATE TABLE task_editorial_scopes (
    task_id TEXT NOT NULL REFERENCES tasks(id),
    resource TEXT NOT NULL,
    PRIMARY KEY (task_id, resource)
);

CREATE TABLE task_events_v3 (
    task_id TEXT NOT NULL REFERENCES tasks(id),
    revision INTEGER NOT NULL,
    actor TEXT NOT NULL,
    event TEXT NOT NULL CHECK (event IN (
        'created', 'claimed', 'expired', 'released', 'completed',
        'renewed', 'path_blocked', 'path_recovered'
    )),
    created_at TEXT NOT NULL,
    detail TEXT,
    PRIMARY KEY (task_id, revision)
);

INSERT INTO task_events_v3(task_id, revision, actor, event, created_at)
SELECT task_id, revision, actor, event, created_at FROM task_events;

CREATE TABLE artifacts_v3 (
    id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    task_revision INTEGER NOT NULL,
    path TEXT NOT NULL,
    sha256 TEXT NOT NULL CHECK (length(sha256) = 64),
    version INTEGER NOT NULL CHECK (version >= 1),
    author TEXT NOT NULL,
    file_type TEXT NOT NULL,
    metadata TEXT NOT NULL,
    size_bytes INTEGER NOT NULL CHECK (size_bytes >= 0),
    created_at TEXT NOT NULL,
    UNIQUE (task_id, path, version),
    FOREIGN KEY (task_id, task_revision) REFERENCES task_events_v3(task_id, revision)
);

INSERT INTO artifacts_v3 SELECT * FROM artifacts;
DROP TABLE artifacts;
DROP TABLE task_events;
ALTER TABLE task_events_v3 RENAME TO task_events;
ALTER TABLE artifacts_v3 RENAME TO artifacts;

CREATE INDEX task_list_order ON tasks(priority DESC, created_at, id);
CREATE INDEX artifact_list_order ON artifacts(created_at DESC, id);
CREATE INDEX artifact_task_order ON artifacts(task_id, created_at DESC, id);
CREATE INDEX memory_category_sequence ON memory(category, sequence DESC);
