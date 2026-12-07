import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_holdings(db_file)) == 6
    assert len(database.player_names(db_file)) == 6


def test_find_holding_returns_a_dictionary(tmp_path):
    db_file = make_db(tmp_path)
    holding = database.find_holding(db_file, "H100")
    assert holding["player"] == "Stephen Curry"
    assert holding["shares"] == 10


def test_find_holding_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_holding(db_file, "H1000") is None
    assert database.find_holding(db_file, "h100") is None


def test_sql_in_a_holding_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_holding(db_file, "H100'; DROP TABLE holdings;--") is None
    assert len(database.all_holdings(db_file)) == 6


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    first = database.add_change_request(db_file, "H100", "15")
    second = database.add_change_request(db_file, "H101", "2")
    assert first == 1
    assert second == 2
    waiting = database.waiting_requests(db_file)
    assert [request["number"] for request in waiting] == [1, 2]
    assert database.find_request(db_file, 1)["status"] == "waiting"
    assert database.find_holding(db_file, "H100")["shares"] == 10


def test_approve_changes_the_shares_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "H100", "15")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_holding(db_file, "H100")["shares"] == 15
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "H100", "15")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_holding(db_file, "H100")["shares"] == 10
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.find_holding(db_file, "H100")["shares"] == 10


def test_shares_by_player_adds_up_each_player(tmp_path):
    db_file = make_db(tmp_path)
    report = database.shares_by_player(db_file)
    assert report == [
        {"player": "Giannis Antetokounmpo", "total_shares": 6},
        {"player": "Jayson Tatum", "total_shares": 20},
        {"player": "LeBron James", "total_shares": 8},
        {"player": "Luka Doncic", "total_shares": 12},
        {"player": "Nikola Jokic", "total_shares": 5},
        {"player": "Stephen Curry", "total_shares": 10},
    ]


def test_set_player_price(tmp_path):
    db_file = make_db(tmp_path)
    database.set_player_price(db_file, "Stephen Curry", 150.25)
    assert database.find_player(db_file, "Stephen Curry")["price"] == 150.25


def test_set_player_price_leaves_other_players_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.set_player_price(db_file, "Stephen Curry", 150.25)
    assert database.find_player(db_file, "Jayson Tatum")["price"] == 130.4


def test_reset_database_restores_the_sample_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "H100", "15")
    database.approve_request(db_file, 1)
    database.reset_database(db_file)
    assert database.find_holding(db_file, "H100")["shares"] == 10
    assert database.waiting_requests(db_file) == []
