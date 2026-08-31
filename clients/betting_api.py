from __future__ import annotations

from datetime import date

import requests


class BettingApiClient:
    def __init__(self, base_url: str, user_id: str, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"x-user-id": user_id})

    def get_matches(self) -> list[dict]:
        response = self.session.get(f"{self.base_url}/api/matches", timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def get_balance(self) -> dict:
        response = self.session.get(f"{self.base_url}/api/balance", timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def reset_balance(self) -> dict:
        response = self.session.post(f"{self.base_url}/api/reset-balance", timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def place_bet(self, match_id: str, selection: str, stake):
        return self.session.post(
            f"{self.base_url}/api/place-bet",
            json={"matchId": match_id, "selection": selection, "stake": stake},
            timeout=self.timeout,
        )

    def first_upcoming_match(self) -> dict:
        today = date.today().isoformat()
        matches = self.get_matches()
        upcoming = [match for match in matches if match["kickoffDate"] >= today]
        if not upcoming:
            raise RuntimeError("No upcoming match is available for test execution.")
        return min(upcoming, key=lambda match: match["kickoffDate"])
