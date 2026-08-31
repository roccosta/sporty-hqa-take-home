import pytest

from pages.betting_page import BettingPage


@pytest.mark.ui
def test_successful_single_bet_preserves_core_wager_values(driver, api_client, base_url, user_id):
    """Chosen because it covers the main betting flow from selection to receipt."""
    api_client.reset_balance()
    match = api_client.first_upcoming_match()
    selection = "HOME"
    odds = float(match["odds"]["home"])
    stake = 10.00
    expected_payout = stake * odds
    balance_before = float(api_client.get_balance()["balance"])

    try:
        page = BettingPage(driver, base_url, user_id).open()
        page.select_outcome(match["id"], selection)
        page.enter_stake(f"{stake:.2f}")

        assert page.potential_payout == f"€{expected_payout:.2f}"

        page.place_bet()
        receipt = page.receipt()

        assert receipt["bet_id"]
        assert match["homeTeam"] in receipt["match"]
        assert match["awayTeam"] in receipt["match"]
        assert receipt["stake"] == f"€{stake:.2f}"
        assert receipt["odds"] == f"{odds:.2f}"
        assert receipt["payout"] == f"€{expected_payout:.2f}"
        assert receipt["placed_at"]
        assert float(api_client.get_balance()["balance"]) == balance_before - stake

        page.close_receipt()
        assert page.active_bet_count == 0
    finally:
        api_client.reset_balance()
