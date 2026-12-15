CREATE TABLE IF NOT EXISTS trips (
    owner_id TEXT NOT NULL,
    trip_id TEXT NOT NULL,
    preferences_json TEXT NOT NULL,
    accepted_json TEXT,
    version INTEGER NOT NULL DEFAULT 0 CHECK (version >= 0),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    PRIMARY KEY (owner_id, trip_id)
);

CREATE TABLE IF NOT EXISTS commands (
    owner_id TEXT NOT NULL,
    trip_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    command_digest TEXT NOT NULL,
    result_version INTEGER NOT NULL,
    PRIMARY KEY (owner_id, trip_id, request_id),
    FOREIGN KEY (owner_id, trip_id) REFERENCES trips(owner_id, trip_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS revision_intents (
    owner_id TEXT NOT NULL,
    trip_id TEXT NOT NULL,
    request_id TEXT NOT NULL,
    command_digest TEXT NOT NULL,
    PRIMARY KEY (owner_id, trip_id, request_id),
    FOREIGN KEY (owner_id, trip_id) REFERENCES trips(owner_id, trip_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS sample_sessions (
    digest TEXT PRIMARY KEY,
    owner_id TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS trip_reports (
    owner_id TEXT NOT NULL,
    trip_id TEXT NOT NULL,
    data TEXT NOT NULL,
    PRIMARY KEY (owner_id, trip_id),
    FOREIGN KEY (owner_id, trip_id) REFERENCES trips(owner_id, trip_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS evaluated_trips (
    owner_id TEXT NOT NULL,
    trip_id TEXT NOT NULL,
    PRIMARY KEY (owner_id, trip_id),
    FOREIGN KEY (owner_id, trip_id) REFERENCES trips(owner_id, trip_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS evaluation_outbox (
    anonymous_id TEXT PRIMARY KEY,
    data TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS accounts (
    owner TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL, profile TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS verification (
    email TEXT PRIMARY KEY, code_hash TEXT, issued INTEGER NOT NULL,
    guesses INTEGER NOT NULL, sends TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS credentials (
    digest TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES accounts(owner) ON DELETE CASCADE,
    expires INTEGER NOT NULL
);
