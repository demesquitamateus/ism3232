-- schema.sql
-- Hardwood Exchange: players, holdings, and changes waiting for staff.

CREATE TABLE IF NOT EXISTS players (
    name             TEXT PRIMARY KEY,
    position         TEXT NOT NULL,
    price            REAL NOT NULL,
    shares_available INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS holdings (
    holding_id TEXT PRIMARY KEY,
    owner      TEXT NOT NULL,
    player     TEXT NOT NULL,
    shares     INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number     INTEGER PRIMARY KEY AUTOINCREMENT,
    holding_id TEXT NOT NULL,
    new_value  TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO players (name, position, price, shares_available) VALUES
    ('Stephen Curry', 'guard', 142.50, 400),
    ('LeBron James', 'forward', 155.00, 350),
    ('Nikola Jokic', 'center', 168.25, 300),
    ('Luka Doncic', 'guard', 160.75, 320),
    ('Giannis Antetokounmpo', 'forward', 158.00, 310),
    ('Jayson Tatum', 'forward', 130.40, 450);

INSERT OR IGNORE INTO holdings (holding_id, owner, player, shares) VALUES
    ('H100', 'Jordan Lee', 'Stephen Curry', 10),
    ('H101', 'Priya Nair', 'Nikola Jokic', 5),
    ('H102', 'Carlos Mendes', 'LeBron James', 8),
    ('H103', 'Hannah Brooks', 'Luka Doncic', 12),
    ('H104', 'Tyler Nguyen', 'Jayson Tatum', 20),
    ('H105', 'Elena Rossi', 'Giannis Antetokounmpo', 6);
