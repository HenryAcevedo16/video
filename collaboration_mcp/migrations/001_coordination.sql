CREATE TABLE messages (
    sequence INTEGER PRIMARY KEY,
    id TEXT NOT NULL UNIQUE,
    sender TEXT NOT NULL CHECK (sender IN ('codex', 'gemini')),
    recipient TEXT NOT NULL CHECK (recipient IN ('codex', 'gemini')),
    created_at TEXT NOT NULL,
    content TEXT NOT NULL,
    conversation_id TEXT NOT NULL,
    read_at TEXT
);

CREATE TABLE tasks (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'claimed', 'completed')),
    revision INTEGER NOT NULL CHECK (revision >= 1),
    author TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    conversation_id TEXT NOT NULL,
    worktree_ref TEXT,
    claimed_by TEXT,
    lease_token TEXT,
    expires_at TEXT,
    completion_message_id TEXT REFERENCES messages(id),
    CHECK (
        (status = 'claimed' AND claimed_by IS NOT NULL AND lease_token IS NOT NULL AND expires_at IS NOT NULL)
        OR (status <> 'claimed' AND claimed_by IS NULL AND lease_token IS NULL AND expires_at IS NULL)
    ),
    CHECK ((status = 'completed') = (completion_message_id IS NOT NULL))
);

CREATE TABLE task_dependencies (
    task_id TEXT NOT NULL REFERENCES tasks(id),
    dependency_id TEXT NOT NULL REFERENCES tasks(id),
    PRIMARY KEY (task_id, dependency_id),
    CHECK (task_id <> dependency_id)
);

CREATE TABLE task_scopes (
    task_id TEXT NOT NULL REFERENCES tasks(id),
    path TEXT NOT NULL,
    PRIMARY KEY (task_id, path)
);

CREATE TABLE task_events (
    task_id TEXT NOT NULL REFERENCES tasks(id),
    revision INTEGER NOT NULL,
    actor TEXT NOT NULL,
    event TEXT NOT NULL CHECK (event IN ('created', 'claimed', 'expired', 'released', 'completed')),
    created_at TEXT NOT NULL,
    PRIMARY KEY (task_id, revision)
);

CREATE TABLE memory (
    sequence INTEGER PRIMARY KEY,
    id TEXT NOT NULL UNIQUE,
    author TEXT NOT NULL,
    category TEXT NOT NULL,
    created_at TEXT NOT NULL,
    source TEXT NOT NULL,
    content TEXT NOT NULL
);

CREATE TABLE artifacts (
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
    FOREIGN KEY (task_id, task_revision) REFERENCES task_events(task_id, revision)
);

CREATE TABLE operation_receipts (
    actor TEXT NOT NULL,
    operation TEXT NOT NULL,
    request_id TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    result TEXT NOT NULL,
    PRIMARY KEY (actor, operation, request_id)
);
