from unittest.mock import Mock, patch

import pytest

import luftfartygsregistret as lfr
from services.downloader import Downloader


def test_filtered_search_reads_response_content():
    downloader = Mock()
    request = downloader.fetch_aircraft_list_with_code
    request.return_value.result.return_value.content = b"""
        <p class="help-block">1 luftfartyg</p>
        <table><tbody><tr>
          <td><a class="open-aircraft" regno="SE-RHJ">SE-RHJ</a></td>
          <td class="col-md-7">CESSNA-560XL</td>
        </tr></tbody></table>
    """
    assert lfr.get_aircraft_list("RH", downloader) == {"SE-RHJ": "CESSNA-560XL"}
    request.assert_called_once_with("RH")


def test_full_search_uses_one_registration_query():
    with patch("services.downloader.FuturesSession") as session:
        client = session.return_value
        client.get.return_value.result.return_value.content = b'<form id="form0"><input name="__RequestVerificationToken" value="abc"></form>'
        client.post.return_value.result.return_value.content = b"""
            <p class="help-block">2 luftfartyg</p>
            <table><tbody>
              <tr><td><a class="open-aircraft" regno="SE-RHJ">SE-RHJ</a></td>
                  <td class="col-md-7">CESSNA-560XL</td></tr>
              <tr><td><a class="open-aircraft" regno="SE-001">SE-001</a></td>
                  <td class="col-md-7">SAAB-2000</td></tr>
            </tbody></table>
        """
        assert lfr.get_aircraft_list() == {
            "SE-001": "SAAB-2000",
            "SE-RHJ": "CESSNA-560XL",
        }
        client.post.assert_called_once()
        assert client.post.call_args.kwargs["data"]["regno"] == "SE-"


def test_empty_full_search_stops_refresh():
    downloader = Mock(spec=Downloader)
    downloader.fetch_aircraft_list.return_value = [
        b'<p class="help-block">0 luftfartyg</p>'
    ]
    with pytest.raises(ValueError, match="no results"):
        lfr.get_aircrafts_with_details(downloader=downloader)
    downloader.fetch_aircrafts_with_details.assert_not_called()
