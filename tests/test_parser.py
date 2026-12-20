import pytest

from services.parser import Parser


def test_csrf_token_decodes_entities():
    page = b'<form id="form0"><input name="__RequestVerificationToken" value="a&amp;b"></form>'
    assert Parser.parse_csrf_token(page) == "a&b"


def test_aircraft_list_preserves_nested_text_and_swedish_characters():
    page = """<p class="help-block">2 luftfartyg</p><table><tbody>
      <tr><td><a class="open-aircraft" regno="SE-ABC">SE-ABC</a></td>
          <td class="col-md-7"> Saab <strong>91</strong> Safir </td></tr>
      <tr><td><a class="open-aircraft" regno="SE-DEF">SE-DEF</a></td>
          <td class="col-md-7">Övningsflygplan</td></tr>
    </tbody></table>""".encode()
    assert Parser.parse_aircraft_list(page) == {
        "SE-ABC": "Saab 91 Safir",
        "SE-DEF": "Övningsflygplan",
    }


DETAIL = """<h2><strong>SE-ABC</strong></h2>
<table class="table"><tr><td class="col-md-3"><strong>Luftfartygstyp</strong></td>
  <td class="col-md-9">Saab <b>91</b></td></tr>
  <tr><td class="col-md-3"><strong>Anmärkning</strong></td><td class="col-md-9"></td></tr>
</table>
<div class="row ts-row-align"><div class="col-sm-12 col-xs-12"><div>
  <label>Ägare</label><a ownerid="2"><strong>Flyg &amp; Co</strong></a>
  Storgatan 1
  123 45 Örebro
  Från och med 2020-01-02
</div><div><label>Innehavare</label>privatperson</div></div></div>""".encode()


def test_aircraft_details_preserve_table_rows_and_owners():
    assert Parser.parse_aircraft_details(DETAIL) == {
        "code": "SE-ABC",
        "Luftfartygstyp": "Saab 91",
        "Anmärkning": None,
        "owners": [
            {
                "type": "Ägare",
                "id": 2,
                "name": "Flyg & Co",
                "address": "Storgatan 1 123 45 Örebro",
                "since": "2020-01-02",
            },
            {
                "type": "Innehavare",
                "id": None,
                "name": "ANONYMOUS",
                "address": None,
                "since": None,
            },
        ],
    }


def test_single_aircraft_list_uses_details_page():
    assert Parser.parse_aircraft_list(DETAIL) == {"SE-ABC": "Saab 91"}


def test_runtime_error_returns_none():
    assert Parser.parse_aircraft_list(b"<h1>Runtime Error</h1>") is None
    assert Parser.parse_aircraft_details(b"<h1>Runtime Error</h1>") is None


DETAILS = """
<h2><strong>SE-ABC</strong></h2>
<table class="table">
  <tr><td class="col-md-3"><strong>Luftfartygstyp</strong></td>
      <td class="col-md-9">SAAB-2000</td></tr>
  <tr><td class="col-md-3"><strong>Tillverknings&#229;r</strong></td>
      <td class="col-md-9"></td></tr>
</table>
<div class="row ts-row-align">
  <div class="col-sm-12 col-xs-12"><div>
    <label>Registrerad &#228;gare</label><br />
    <a ownerid="42"><strong>Flyg &amp; Co</strong></a><br>
    Storgatan 1<br>
    123 45 Örebro<br>
    Fr&#229;n och med 2023-05-01
  </div></div>
  <div class="col-sm-12 col-xs-12"><div>
    <label>Registrerad innehavare</label><br />
    Innehas av privatperson, namn visas inte.
  </div></div>
</div>
""".encode()

LIST = b"""
<p class="help-block">2 luftfartyg</p>
<table><tbody>
  <tr><td><a class="open-aircraft" regno="SE-XYZ">SE-XYZ</a></td>
      <td class="col-md-7"> CESSNA-560XL </td></tr>
  <tr><td><a class="open-aircraft" regno="SE-DEF">SE-DEF</a></td>
      <td class="col-md-7">BOEING-737</td></tr>
</tbody></table>
"""


def test_csrf_token():
    form = (
        b'<form id="form0"><input name="__RequestVerificationToken" value="abc"></form>'
    )
    assert Parser.parse_csrf_token(form) == "abc"


def test_merge_search_results_including_single_match():
    results = Parser.parse_aircraft_lists([LIST, DETAILS])
    assert list(results.items()) == [
        ("SE-ABC", "SAAB-2000"),
        ("SE-DEF", "BOEING-737"),
        ("SE-XYZ", "CESSNA-560XL"),
    ]


def test_aircraft_details():
    assert Parser.parse_aircraft_details(DETAILS) == {
        "code": "SE-ABC",
        "Luftfartygstyp": "SAAB-2000",
        "Tillverkningsår": None,
        "owners": [
            {
                "type": "Registrerad ägare",
                "id": 42,
                "name": "Flyg & Co",
                "address": "Storgatan 1 123 45 Örebro",
                "since": "2023-05-01",
            },
            {
                "type": "Registrerad innehavare",
                "id": None,
                "name": "ANONYMOUS",
                "address": None,
                "since": None,
            },
        ],
    }


def test_server_error_stops_incomplete_list_export():
    with pytest.raises(ValueError, match="Register server error"):
        Parser.parse_aircraft_lists([LIST, b"<h1>Runtime Error</h1>"])


def test_shared_owners_and_holder_in_separate_section():
    response = """
    <h2><strong>SE-XYZ</strong></h2>
    <div class="row ts-row-align">
      <div class="col-sm-12 col-xs-12"><div>
        <label>Registrerad ägare</label>
        <a ownerid="30"><strong>A</strong></a><br>Från och med 2020-01-01
        <label>Registrerad delägare</label>
        <a ownerid="10"><strong>B</strong></a><br>Lund<br>Från och med 2021-02-02
      </div></div>
      <div class="col-sm-12 col-xs-12"><div>
        <label>Registrerad innehavare</label>
        <a ownerid="20"><strong>C</strong></a><br>Umeå<br>Från och med 2022-03-03
      </div></div>
    </div>
    """.encode()
    details = Parser.parse_aircraft_details(response)
    assert details is not None
    assert [
        (o["type"], o["id"], o["name"], o["address"]) for o in details["owners"]
    ] == [
        ("Registrerad delägare", 10, "B", "Lund"),
        ("Registrerad innehavare", 20, "C", "Umeå"),
        ("Registrerad ägare", 30, "A", ""),
    ]
