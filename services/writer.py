import csv
import json

AIRCRAFT_COLUMNS = (
    "code",
    "Avregistrerad",
    "Orsak",
    "Land",
    "Luftfartygstyp",
    "Tillverkningsnummer",
    "Tillverkningsår",
    "Max startvikt (kg)",
    "Luftvärdighetshandling giltig t.o.m.",
    "Registreringsdatum",
    "owners_amount",
)
OWNER_COLUMNS = ("type", "id", "name", "address", "since")


class Writer:
    @staticmethod
    def write_json(data, filename):
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    @staticmethod
    def write_csv(register, filename):
        # The published CSV uses decimal IDs when the column contains blanks.
        has_blank_ids = any(
            owner.get("id") is None
            for aircraft in register
            for owner in aircraft["owners"] or [{}]
        )
        with open(filename, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(
                [*AIRCRAFT_COLUMNS, *(f"owner.{key}" for key in OWNER_COLUMNS)]
            )
            for aircraft in register:
                fields = [aircraft.get(key) for key in AIRCRAFT_COLUMNS]
                for owner in aircraft["owners"] or [{}]:
                    if has_blank_ids and owner.get("id") is not None:
                        owner = owner | {"id": f"{owner['id']}.0"}
                    writer.writerow(
                        [*fields, *(owner.get(key) for key in OWNER_COLUMNS)]
                    )
