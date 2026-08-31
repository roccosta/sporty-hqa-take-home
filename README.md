# Sporty Group HQA Take-Home

This repository contains my submission for the Single Bet Placement assignment. It includes the manual test plan, execution results, bug reports, a small Selenium/Pytest framework, and two automated tests.

I focused the work on the main betting flow and on rules that can affect money or account state.

## What is included

```text
.
├── clients/
│   └── betting_api.py
├── docs/
│   ├── execution-results.md
│   ├── strategy-recommendations.md
│   └── test-plan.md
├── evidence/
│   ├── api/
│   └── ui/
├── pages/
│   └── betting_page.py
├── tests/
│   ├── api/
│   │   └── test_bet_validation.py
│   └── ui/
│       └── test_single_bet.py
├── conftest.py
├── pytest.ini
├── requirements.txt
└── README.md
```


## Manual coverage

The test plan contains six prioritized scenarios. I executed the top three:

1. Successful single bet placement.
2. Stake above available balance.
3. Stake boundaries and precision.

I also did a short exploratory check for active-selection replacement.

Results and bug reports are in [`docs/execution-results.md`](docs/execution-results.md).

## Setup

Requirements:

- Python 3
- Latest desktop Google Chrome

Create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set the user ID provided with the assignment:

```bash
export USER_ID='<your-user-id>'
```

The application URL already defaults to the assignment environment. It can be overridden if needed:

```bash
export BASE_URL='https://qae-assignment-tau.vercel.app/'
```

The user ID is not hardcoded in the project.

## Running the tests

Run both tests:

```bash
pytest
```

UI only:

```bash
pytest -m ui
```

API only:

```bash
pytest -m api
```

The browser test runs headless. Selenium Manager resolves the compatible ChromeDriver automatically when needed.

Latest local result:

```text
2 passed
```

## Automated tests

### UI: successful single bet

`tests/ui/test_single_bet.py`

This test covers the main user flow: it prepares the account through the API, finds an upcoming match, selects an outcome, enters a stake, checks the payout, places the bet, validates the main receipt values and persisted balance, then closes the receipt and confirms the selection was cleared.

### API: maximum stake validation

`tests/api/test_bet_validation.py`

This test checks that a stake above the €100.00 maximum is rejected and that the rejected request does not change the account balance.

## Bugs found

- **BUG-001 — Medium:** reset balance response does not match the persisted balance.
- **BUG-002 — High:** the success receipt reverses home/away order and does not show the selected outcome.
- **BUG-003 — High:** the UI does not refresh the balance after a successful bet.
- **BUG-004 — Critical:** the API accepts a stake above the available balance and persists a negative balance.
- **BUG-005 — Medium:** the place-bet response returns `USD` while the account and specification use `EUR`.
- **BUG-006 — Critical:** the API accepts a negative stake and credits the account balance.

Full reproduction steps and evidence are in [`docs/execution-results.md`](docs/execution-results.md).

The feature specification also has a minimum-stake conflict: one section says `€1.00`, another says `€1.01`, while the documented UI message says `€1.00`. Both the UI and API currently implement `€1.00`. I recorded this as `SPEC-01`, not as an application bug.

## Framework notes

I kept the framework small because the assignment asks for two automated tests only:

- the Page Object contains browser interactions and selectors;
- the API client contains HTTP calls and common headers;
- Pytest fixtures provide configuration and browser/API instances;
- assertions stay in the tests;
- API calls are used for setup where possible so the UI test stays focused on the user flow.

More detail on the automation choices and how I would scale the coverage is in [`docs/strategy-recommendations.md`](docs/strategy-recommendations.md).
