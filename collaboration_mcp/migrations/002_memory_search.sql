CREATE INDEX inbox_sequence ON messages(recipient, sequence);
CREATE INDEX inbox_unread ON messages(recipient, sequence) WHERE read_at IS NULL;
CREATE INDEX task_queue ON tasks(status, priority DESC, created_at, id);
CREATE INDEX task_expiry ON tasks(expires_at) WHERE status = 'claimed';

CREATE VIRTUAL TABLE memory_fts USING fts5(
    content, category, source,
    content='memory', content_rowid='sequence',
    tokenize='unicode61 remove_diacritics 2'
);

CREATE TRIGGER memory_index_insert AFTER INSERT ON memory BEGIN
    INSERT INTO memory_fts(rowid, content, category, source)
    VALUES (new.sequence, new.content, new.category, new.source);
END;

INSERT INTO memory_fts(memory_fts) VALUES ('rebuild');
