from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BettingPage:
    def __init__(self, driver, base_url: str, user_id: str, timeout: int = 10):
        self.driver = driver
        self.url = f"{base_url.rstrip('/')}?user-id={user_id}"
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(self.url)
        self.wait.until(EC.visibility_of_element_located((By.ID, "bet-slip-title")))
        return self

    def select_outcome(self, match_id: str, selection: str):
        button_id = f"odds-{match_id}-{selection.lower()}"
        button = self.wait.until(EC.element_to_be_clickable((By.ID, button_id)))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
        button.click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "bet-slip-stake-input")))

    def enter_stake(self, amount: str):
        field = self.wait.until(EC.element_to_be_clickable((By.ID, "bet-slip-stake-input")))
        field.clear()
        field.send_keys(amount)

    @property
    def potential_payout(self) -> str:
        return self.driver.find_element(By.ID, "bet-slip-potential-payout").text

    @property
    def active_bet_count(self) -> int:
        return int(self.driver.find_element(By.ID, "bet-slip-count").text)

    def place_bet(self):
        self.wait.until(EC.element_to_be_clickable((By.ID, "bet-slip-place-bet"))).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "modal-success")))

    def receipt(self) -> dict[str, str]:
        return {
            "bet_id": self.driver.find_element(By.ID, "modal-success-bet-id").text,
            "match": self.driver.find_element(By.ID, "modal-success-match").text,
            "stake": self.driver.find_element(By.ID, "modal-success-stake").text,
            "odds": self.driver.find_element(By.ID, "modal-success-odds").text,
            "payout": self.driver.find_element(By.ID, "modal-success-payout").text,
            "placed_at": self.driver.find_element(By.ID, "modal-success-placed-at").text,
        }

    def close_receipt(self):
        self.driver.find_element(By.ID, "modal-success-close").click()
        self.wait.until(EC.invisibility_of_element_located((By.ID, "modal-success")))
