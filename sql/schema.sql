CREATE TABLE drivers      (driver_id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE constructors (constructor_id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE circuits     (circuit_id TEXT PRIMARY KEY, name TEXT NOT NULL);

CREATE TABLE races (
    race_id    INTEGER PRIMARY KEY,
    season     INTEGER NOT NULL,
    round      INTEGER NOT NULL,
    date       TEXT NOT NULL,
    grand_prix TEXT NOT NULL,
    circuit_id TEXT NOT NULL REFERENCES circuits
);

CREATE TABLE results (
    race_id        INTEGER NOT NULL REFERENCES races,
    driver_id      TEXT NOT NULL REFERENCES drivers,
    constructor_id TEXT NOT NULL REFERENCES constructors,
    grid           INTEGER,          -- NULL = pit lane start or did not start
    finish         INTEGER,          -- NULL = not classified
    status         TEXT NOT NULL,    -- FINISHED, DNF, DNS, DSQ, ...
    points         REAL NOT NULL,    -- Sunday race only, no sprint points
    reason_retired TEXT,
    PRIMARY KEY (race_id, driver_id)
);

CREATE TABLE qualifying (            -- lap times in seconds
    race_id        INTEGER NOT NULL REFERENCES races,
    driver_id      TEXT NOT NULL REFERENCES drivers,
    constructor_id TEXT NOT NULL REFERENCES constructors,
    q1 REAL, q2 REAL, q3 REAL,
    PRIMARY KEY (race_id, driver_id)
);
