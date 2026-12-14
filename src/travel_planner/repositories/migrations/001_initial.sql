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
