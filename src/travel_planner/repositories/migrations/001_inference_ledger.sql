CREATE TABLE policy (
    id INTEGER PRIMARY KEY CHECK(id=1), project TEXT UNIQUE, rate TEXT,
    prior INTEGER, available INTEGER, expires INTEGER, frozen INTEGER
) STRICT;
CREATE TABLE attempts (
    attempt TEXT PRIMARY KEY, run TEXT, city TEXT, itinerary TEXT,
    step INTEGER, operation TEXT, phase TEXT, model TEXT, rate TEXT,
    digest TEXT, created INTEGER, reserved INTEGER, state TEXT,
    inputs INTEGER, cached INTEGER, outputs INTEGER, cost INTEGER, updated INTEGER,
    UNIQUE(run, city, step)
) STRICT;
