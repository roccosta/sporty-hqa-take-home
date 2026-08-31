import pytest


@pytest.mark.api
def test_stake_above_maximum_is_rejected_without_state_change(api_client):
    """Chosen because the maximum stake is a core business rule enforced by the API."""
    api_client.reset_balance()
    match = api_client.first_upcoming_match()

    try:
        balance_before = float(api_client.get_balance()["balance"])
        response = api_client.place_bet(match["id"], "HOME", 100.01)
        balance_after = float(api_client.get_balance()["balance"])

        assert response.status_code == 422
        assert response.json()["error"] == "invalid_stake_max"
        assert balance_after == balance_before
    finally:
        api_client.reset_balance()
