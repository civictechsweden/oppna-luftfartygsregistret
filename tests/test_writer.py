import csv
import json

from services.writer import Writer


def test_json_preserves_swedish_characters(tmp_path):
    path = tmp_path / "register.json"
    data = [{"Tillverkningsår": None}]
    Writer.write_json(data, path)
    text = path.read_text(encoding="utf-8")
    assert "Tillverkningsår" in text
    assert json.loads(text) == data


def test_csv_has_one_row_per_owner_and_keeps_aircraft_without_owners(tmp_path):
    path = tmp_path / "register.csv"
    owner = {
        "type": "Registrerad ägare",
        "id": 42,
        "name": "Flyg, AB",
        "address": "Örebro",
        "since": "2023-05-01",
    }
    register = [
        {"code": "SE-ABC", "owners_amount": 2, "owners": [owner, owner | {"id": 43}]},
        {"code": "SE-DEF", "owners_amount": 1, "owners": []},
    ]
    Writer.write_csv(register, path)
    with path.open(encoding="utf-8", newline="") as file:
        first, second, anonymous = csv.DictReader(file)
    assert first["code"] == second["code"] == "SE-ABC"
    assert first["owner.name"] == "Flyg, AB"
    assert first["owner.address"] == "Örebro"
    assert first["owner.id"] == "42.0"
    assert second["owner.id"] == "43.0"
    assert anonymous["code"] == "SE-DEF"
    assert anonymous["owners_amount"] == "1"
    assert anonymous["Land"] == anonymous["owner.id"] == anonymous["owner.name"] == ""
    assert register[1]["owners"] == []


def test_csv_without_blank_ids_keeps_integers(tmp_path):
    path = tmp_path / "register.csv"
    Writer.write_csv([{"code": "SE-ABC", "owners": [{"id": 42}]}], path)
    with path.open(encoding="utf-8", newline="") as file:
        assert next(csv.DictReader(file))["owner.id"] == "42"
