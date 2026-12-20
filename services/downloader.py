from concurrent.futures import as_completed

from requests_futures.sessions import FuturesSession

from services.parser import Parser

URL = "https://etjanster-luftfart.transportstyrelsen.se/sv-se/sokluftfartyg"


class Downloader:
    def __init__(self):
        self.s = FuturesSession(max_workers=30)
        self.csrf_token = self.get_csrf_token()

    def params(self, code=""):
        return {
            "Type MIME": "application/x-www-form-urlencoded; charset=UTF-8",
            "selection": "regno",
            "regno": code,
            "owner": "",
            "part": "",
            "item": "",
            "X-Requested-With": "XMLHttpRequest",
            "__RequestVerificationToken": self.csrf_token,
        }

    def get_csrf_token(self):
        return Parser.parse_csrf_token(self.s.get(URL).result().content)

    def fetch_aircraft_list_with_code(self, code):
        print(f"Fetching aircraft(s) for code {code}")

        return self.s.post(URL, data=self.params(code))

    def _fetch_many(self, codes):
        futures = {self.fetch_aircraft_list_with_code(code): code for code in codes}
        for i, future in enumerate(as_completed(futures), start=1):
            print(f"Fetched {futures[future]} ({i}/{len(futures)})")
        return [future.result().content for future in futures]

    def fetch_aircraft_list(self):
        # The registration search accepts the national prefix on its own.
        response = self.fetch_aircraft_list_with_code("SE-").result()
        response.raise_for_status()
        return [response.content]

    def fetch_aircrafts_with_details(self, codes):
        return self._fetch_many(codes)
