# database.py
# Author: Mateus De Mesquita

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_player(db_file, name):
    """Return one player, or None if there is no player with exactly this name."""
    return query_one(db_file, "SELECT * FROM players WHERE name = ?", (name,))


def player_names(db_file):
    """Return the name of every player."""
    rows = query_all(db_file, "SELECT name FROM players ORDER BY name")
    return [row["name"] for row in rows]


def find_holding(db_file, holding_id):
    """Return one holding, or None if there is no holding with exactly this ID."""
    return query_one(
        db_file, "SELECT * FROM holdings WHERE holding_id = ?", (holding_id,)
    )


def all_holdings(db_file):
    """Return every holding, in ID order."""
    return query_all(db_file, "SELECT * FROM holdings ORDER BY holding_id")


def add_change_request(db_file, holding_id, new_value):
    """File a new share-count change. It waits for staff. Return its number."""
    sql = "INSERT INTO change_requests (holding_id, new_value) VALUES (?, ?)"
    return change(db_file, sql, (holding_id, new_value))


def find_request(db_file, number):
    """Return one change request, or None if there is no request with this number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return the requests still waiting for staff, oldest first."""
    sql = "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number"
    return query_all(db_file, sql)


def approve_request(db_file, number):
    """Approve one waiting request: change the holding's shares and mark it approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    conn = sqlite3.connect(db_file)
    conn.execute(
        "UPDATE holdings SET shares = ? WHERE holding_id = ?",
        (int(request["new_value"]), request["holding_id"]),
    )
    conn.execute(
        "UPDATE change_requests SET status = 'approved' WHERE number = ?", (number,)
    )
    conn.commit()
    conn.close()
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject one waiting request. The holding does not change."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    sql = "UPDATE change_requests SET status = 'rejected' WHERE number = ?"
    change(db_file, sql, (number,))
    return f"Request {number} rejected."


def all_players(db_file):
    """Return every player, in name order."""
    return query_all(db_file, "SELECT * FROM players ORDER BY name")


def shares_by_player(db_file):
    """Return how many shares are held in each player."""
    sql = (
        "SELECT player, SUM(shares) AS total_shares FROM holdings "
        "GROUP BY player ORDER BY player"
    )
    return query_all(db_file, sql)


def set_player_price(db_file, name, price):
    """Set one player's price per share."""
    change(db_file, "UPDATE players SET price = ? WHERE name = ?", (price, name))


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS holdings")
    conn.execute("DROP TABLE IF EXISTS players")
    conn.commit()
    conn.close()
    create_tables(db_file)
