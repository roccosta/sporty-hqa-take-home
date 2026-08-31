import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from clients.betting_api import BettingApiClient


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("BASE_URL", "https://qae-assignment-tau.vercel.app/")


@pytest.fixture(scope="session")
def user_id():
    value = os.getenv("USER_ID")
    if not value:
        pytest.fail("USER_ID environment variable is required.")
    return value


@pytest.fixture
def api_client(base_url, user_id):
    return BettingApiClient(base_url, user_id)


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()
