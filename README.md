# Öppna luftfartygsregistret

This python script can automatically fetch all or a predefined list of aircrafts registred in Sweden from the national aircraft register managed by Transportstyrelsen.

It exports the result as JSON or CSV. In JSON, there is a bigger file (`register.json` with all owner data, including those (unnammed) who are anonymous) and a "light" one (`register_light.json` with only non-anonymous owners). In CSV (`register.csv`), only the non-anonymous owners are kept and the aircrafts with several of them are represented on several lines.

You can download the data directly from this repository. GitHub Actions runs the update on the first day of each month at 01:00 UTC.

The register is updated continuously by Transportstyrelsen. The data made available by this hobby project might be outdated, or inaccurate.

License for the code is AGPL 3.0, license for the data is CC0 (but attribution is appreciated).

## Why?

In Sweden, the national aircraft register (luftfartygsregistret) is made publicly available through a rudimentary (as in old and non-user friendly) [search engine](https://sle-p.transportstyrelsen.se/extweb/sv-se/sokluftfartyg) by the national transport authority (Transportstyrelsen).

Unlike many other countries, the information isn't made available as open data (see for instance our neighbour [Finland](https://www.traficom.fi/sv/aktuellt/oppna-data?toggle=Luftfartyg)). Considering the Swedish government's poor motivation in opening its own data, the chance is small that this will happen in the near future.

Therefore, introducing Öppna luftfartygsregistret.

## Installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run the following command in the repository. uv installs Python 3.15 if needed and creates a virtual environment with the locked dependencies.

```sh
uv sync --locked
```

## Usage

Run `uv run run.py` to refresh all three register files.

For individual queries, start `uv run python` and import `luftfartygsregistret`.

```python
import luftfartygsregistret as lfr

# Getting a list of all planes in the register
aircraft_list = lfr.get_aircraft_list()

# Getting a list of all planes with 'R' in their
# registration code(registreringsbeteckning) in the register
aircraft_list_rh = lfr.get_aircraft_list("R")

# Getting details of a plane, here SE-RHJ, the private jet of billionnaire Göran Berglund
aircraft_details = lfr.get_aircraft("RHJ")

# Getting a list with the details of all planes in the register
all_aircrafts_with_details = lfr.get_aircrafts_with_details()
```

## Development

Run the same checks as CI locally. The tests use sample HTML and run offline.

```sh
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked ty check
uv run --locked pytest
```

## Might be of interest

- This really good investigation by Dagens ETC: [Så flyger Sveriges förmögna med privatjet](https://www.etc.se/feature/saa-flyger-sveriges-foermoegna-med-privatjet).
- The [Wikipedia article](https://sv.wikipedia.org/wiki/Luftfartygsregistret) about the Swedish aircraft register. One can for instance learn that all private jets start with **SE-D** or **SE-R**.
