from typing import TypedDict

from selectolax.lexbor import LexborHTMLParser, LexborNode


class Owner(TypedDict):
    type: str
    id: int | None
    name: str
    address: str | None
    since: str | None


def _required(root: LexborHTMLParser | LexborNode, selector: str) -> LexborNode:
    node = root.css_first(selector)
    if node is None:
        raise ValueError(f"Missing element in register response: {selector}")
    return node


def _attribute(node: LexborNode, name: str) -> str:
    value = node.attributes.get(name)
    if not value:
        raise ValueError(f"Missing {name} on {node.tag}")
    return value


def _parse_owner(label: LexborNode) -> Owner:
    owner: Owner = {
        "type": label.text(),
        "id": None,
        "name": "ANONYMOUS",
        "address": None,
        "since": None,
    }
    # Several owners can share a container. Each label starts a new record.
    lines = []
    node = label.next
    while node is not None and node.tag != "label":
        if node.tag == "a":
            owner["id"] = int(_attribute(node, "ownerid"))
            owner["name"] = _required(node, "strong").text()
        elif node.is_text_node and owner["id"] is not None:
            lines.extend(
                line.strip() for line in node.text().splitlines() if line.strip()
            )
        node = node.next

    if lines:
        address, _, since = " ".join(lines).partition("Från och med ")
        owner["address"] = address.rstrip()
        owner["since"] = since
    return owner


class Parser:
    @staticmethod
    def parse_csrf_token(response: bytes) -> str:
        token = _required(
            LexborHTMLParser(response),
            'form#form0 > input[name="__RequestVerificationToken"]',
        )
        return _attribute(token, "value")

    @staticmethod
    def parse_aircraft_list(response: bytes) -> dict[str, str | None] | None:
        if b"Runtime Error" in response:
            return None
        tree = LexborHTMLParser(response)
        if tree.css_first("p.help-block") is None:
            # A unique match returns the aircraft detail page directly.
            code = _required(tree, "h2 > strong").text()
            return {code: _fields(tree)["Luftfartygstyp"]}

        aircrafts = {}
        for row in tree.css("tbody > tr"):
            regno = _attribute(_required(row, "a.open-aircraft"), "regno")
            aircrafts[regno] = _required(row, "td.col-md-7").text().strip()
        return aircrafts

    @staticmethod
    def parse_aircraft_lists(responses: list[bytes]) -> dict[str, str | None]:
        aircraft_list = {}
        for response in responses:
            matches = Parser.parse_aircraft_list(response)
            if matches is None:
                raise ValueError("Register server error while fetching aircraft list")
            aircraft_list.update(matches)
        return dict(sorted(aircraft_list.items()))

    @staticmethod
    def parse_aircraft_details(response: bytes):
        tree = LexborHTMLParser(response)
        heading = tree.css_first("h2 > strong")
        if heading is None:
            print("Server error")
            return None

        labels = tree.css(
            "div.row.ts-row-align > div.col-sm-12.col-xs-12 > div > label"
        )
        owners = [_parse_owner(label) for label in labels]
        owners.sort(key=lambda o: o["id"] if o["id"] is not None else float("inf"))
        return {"code": heading.text(), **_fields(tree), "owners": owners}

    @staticmethod
    def parse_aircrafts_details(responses: list[bytes]):
        details = map(Parser.parse_aircraft_details, responses)
        return sorted(
            (item for item in details if item is not None), key=lambda d: d["code"]
        )


def _fields(tree: LexborHTMLParser) -> dict[str, str | None]:
    fields = {}
    # Lexbor inserts an implicit tbody for bare table rows.
    for row in tree.css("table.table > tr, table.table > tbody > tr"):
        key = _required(row, "td.col-md-3 > strong").text()
        fields[key] = _required(row, "td.col-md-9").text() or None
    return fields
