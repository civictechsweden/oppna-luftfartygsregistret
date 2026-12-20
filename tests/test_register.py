from unittest.mock import Mock

import luftfartygsregistret as lfr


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
