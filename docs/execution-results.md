# Execution Results and Bug Reports

## Execution Notes

Only results reproduced during this execution are included below.

---

## BUG-001 - Reset balance response does not match persisted balance

**Severity:** Medium

### Preconditions

- Candidate user ID: `<candidate-user-id>`
- API available at the assignment environment.

### Reproduction Steps

1. Send `POST /api/reset-balance` with the valid `x-user-id` header.
2. Observe the successful reset response.
3. Wait approximately 1 second.
4. Send `GET /api/balance` with the same user ID.
5. Repeat the sequence to exclude a transient one-off response.
6. Open the web UI with the same user ID and compare the displayed balance.

### Expected Result

The reset response and persisted balance must be consistent. 

Based on the response and domain context, a successful reset reporting `125.50 EUR` should persist `125.50 EUR`, and the subsequent balance read and UI should show the same value.

### Actual Result

The API issue reproduced consistently in three isolated iterations:

```text
RESET: {"message":"Balance reset successfully","balance":125.5,"currency":"EUR"}
GET:   {"balance":120,"currency":"EUR"}
```

The same mismatch occurred on all 3 repetitions. 

The UI independently displayed `€120.00` in both the page header and Bet Slip, matching the persisted `GET /api/balance` value rather than the reset response.

### Business Impact

The reset endpoint cannot be used as reliable test setup because its response does not describe the state that subsequent requests actually use. 

This can make automated and manual test setup unreliable.

### Evidence

- `evidence/api/reset-consistency-reproduction-2026-08-30.txt`
- `evidence/ui/BUG-001-ui-balance-120.png`

### Specification Reference

`POST /api/reset-balance`: response body and persisted state must be consistent after reset.

---

## BUG-002 - Bet receipt reverses home/away teams and does not identify the placed selection

**Severity:** High

### Preconditions

- UI opened with candidate user.
- Upcoming match `Newcastle vs Brighton` selected with outcome `Home` (`1`) at odds `2.00`.
- Stake: `€10.00`.

### Reproduction Steps

1. Select `Newcastle vs Brighton` → `1` (Home), odds `2.00`.
2. Enter stake `€10.00`.
3. Confirm potential payout is `€20.00`.
4. Click `Place Bet`.
5. Inspect the success receipt.

### Expected Result

The receipt must preserve the match ordering used by the match list, with the home team first, and must identify the selected outcome. 
For this bet, the receipt should represent `Newcastle vs Brighton` and `HOME` consistently with the placed selection.

### Actual Result

The successful receipt displayed:

- Match: `Brighton vs Newcastle` (reversed from the match list)
- Stake: `€10.00`
- Odds: `2.00`
- Potential payout: `€20.00`
- Bet ID present
- Timestamp present
- No explicit selection value was visible in the receipt

This makes the confirmation ambiguous: the user placed a HOME bet on Newcastle, while the receipt presents Brighton first and does not state the selection.

### Business Impact

The receipt is the user's confirmation of the wager that was accepted. 

Reversing home/away ordering while omitting the selected outcome can make a correctly placed wager appear to reference a different team/outcome, reducing trust in bet confirmation and creating dispute/support risk.

### Evidence

- `evidence/ui/BUG-002-receipt.png`
- `evidence/ui/BUG-002-receipt.txt`

### Specification Reference

- Success receipt must show match details and selection.
- Match ordering convention carries through to the bet receipt: home team first, away team second.

---

## BUG-003 - UI balance remains stale after successful bet placement

**Severity:** High

### Preconditions

- UI balance before placement: `€120.00`.
- A successful `€10.00` bet has been placed.

### Reproduction Steps

1. Observe the UI balance before placement: `€120.00`.
2. Place a valid bet with stake `€10.00`.
3. Confirm the success receipt.
4. Close the receipt without refreshing the page.
5. Observe the balance in the page header and Bet Slip.
6. Query `GET /api/balance` using the same user ID.

### Expected Result

After a successful `€10.00` wager, the available balance should decrease from `€120.00` to `€110.00` and the UI should reflect the persisted backend balance.

### Actual Result

- Header balance after closing receipt: `€120.00`
- Bet Slip balance after closing receipt: `€120.00`
- `GET /api/balance`: `{"balance":110,"currency":"EUR"}`

The backend correctly deducted the stake, but the UI retained the pre-placement balance.

### Business Impact

Users can make subsequent wagering decisions based on an incorrect available balance. 
This can lead to confusing rejected bets, perceived financial inconsistencies, and loss of trust in account funds shown by the application.

### Evidence

- `evidence/ui/TC-01-after-close-balance.png`
- `evidence/api/TC-01-balance-after-bet.json`

### Specification Reference

- Balance is the user's available funds and decreases by the stake when a bet is placed.
- The balance is shared across the header and the bet slip.

---

## BUG-004 - API accepts stake above available balance and persists a negative balance

**Severity:** Critical

### Preconditions

- Persisted balance confirmed by both UI and `GET /api/balance`: `€90.00`.
- Valid upcoming match: `Newcastle vs Brighton`.
- Stake under test: `€100.00` (within the configured per-bet maximum, but above the available balance).

### Reproduction Steps

1. Confirm current balance is `€90.00`.
2. Send `POST /api/place-bet` for a valid match and selection with stake `100`.
3. Observe the HTTP response.
4. Query `GET /api/balance` for the same user.

### Expected Result

The API must reject the wager with `422` for insufficient balance and must not change the user's balance. 
The balance should remain `€90.00`.

### Actual Result

The API accepted the wager:

```text
HTTP 200
{"message":"Bet placed successfully","matchId":"premier-league-newcastle-brighton-2026-09-02","selection":"HOME","stake":100,"odds":2,"payout":200,"balance":-10,"currency":"USD"}
```

A subsequent balance read confirmed the invalid state was persisted:

```text
{"balance":-10,"currency":"EUR"}
```

### Business Impact

This permits wagering funds the user does not have and persists a negative account balance. 
This directly breaks the account balance rules and allows invalid wagers to be accepted.

### Evidence

- `evidence/ui/TC-02-insufficient-balance-ui.png` — UI correctly blocks the same stake at a €90 balance.
- `evidence/api/TC-02-insufficient-balance-api.txt` — API accepts it and persists `-10`.
- `evidence/ui/BUG-004-negative-balance-after-refresh.png` — refreshed UI displays the persisted negative balance.

### Specification Reference

- Stake must not exceed available balance (UI + API).
- Semantic validation failures should return `422`.
- Rejected financial operations must not mutate persisted state.


---

## BUG-005 - Place-bet response reports USD instead of the specified EUR currency

**Severity:** Medium

### Preconditions

- Valid candidate user and match.
- `GET /api/balance` reports the account currency as `EUR`.

### Reproduction Steps

1. Send `POST /api/place-bet` with a valid match, selection, and numeric stake.
2. Inspect the `currency` field in the successful response.
3. Query `GET /api/balance` for the same user.

### Expected Result

The `POST /api/place-bet` response must report `currency: "EUR"`, consistent with the API contract and the user's balance currency.

### Actual Result

The accepted bet response returned:

```json
"currency": "USD"
```

while the persisted balance endpoint returned:

```json
"currency": "EUR"
```

### Business Impact

Consumers of the betting API receive inconsistent currency metadata for the same account and transaction. 
This can lead to incorrect display or reporting in clients that consume the response, even when the numeric amounts are unchanged.

### Evidence

- `evidence/api/TC-02-insufficient-balance-api.txt`
- `evidence/api/TC-03-stake-boundary-matrix.txt`

### Specification Reference

- Account currency is `EUR (€)`.
- `POST /api/place-bet` successful response specifies `currency: "EUR"`.


---

## BUG-006 - API accepts a negative stake and increases the account balance

**Severity:** Critical

### Preconditions

- Valid candidate user and match.
- Persisted balance before the request: `€120.00`.

### Reproduction Steps

1. Confirm the current balance with `GET /api/balance`.
2. Send `POST /api/place-bet` with a valid match and selection and `stake: -1`.
3. Inspect the response.
4. Read the balance again.

### Expected Result

The API must reject a negative stake with `422` and leave the balance unchanged.

### Actual Result

The request was accepted:

```text
HTTP 200
{"message":"Bet placed successfully","stake":-1,"odds":2,"payout":-2,"balance":121,"currency":"USD"}
```

The following balance read returned:

```text
{"balance":121,"currency":"EUR"}
```

The negative stake therefore credited `€1.00` to the account.

### Business Impact

A client can increase account funds by submitting negative wagers. 
This directly allows balance manipulation by accepting an invalid negative wager.

### Evidence

- `evidence/api/TC-03-stake-boundary-matrix.txt`

### Specification Reference

- Stake must be positive and respect the configured minimum.
- Stake validation applies to the API.
- Semantic validation failures should return `422`.

---

## SPEC-01 - Minimum stake is inconsistent in the specification

The supplied specification gives different minimum-stake values:

- Business Rules: `€1.00`
- Stake Validation: `€1.01`
- Expected UI message: `Minimum stake is €1.00`

Both the UI and API currently accept `€1.00`. This is recorded as a specification clarification rather than an application bug.

---

# Scenario Execution Status

## TC-01 - Successful single bet placement preserves financial and receipt integrity

**Status:** FAIL — BUG-002 and BUG-003 confirmed.

### Pre-placement checkpoint

- Match: `Newcastle vs Brighton`
- Selection: `Match Winner: Home`
- Odds: `2.00`
- Displayed balance: `€120.00`
- Stake entered: `€10.00`
- Total stake: `€10.00`
- Potential payout displayed: `€20.00`
- Expected payout by rule `stake × odds`: `€20.00`
- Place Bet control became enabled.

**Result:** PASS — pre-placement selection, stake, and payout were internally consistent.

**Evidence:** `evidence/ui/TC-01-stake-payout-before-placement.png`

### Placement/receipt checkpoint

- Placement succeeded.
- Bet ID present.
- Receipt match displayed as `Brighton vs Newcastle`, reversing the source match order.
- Receipt did not visibly identify the selection.
- Stake `€10.00`, odds `2.00`, potential payout `€20.00` remained internally consistent.
- Timestamp present.

**Result:** FAIL — BUG-002.

### Post-placement balance checkpoint

- UI remained at `€120.00` after closing receipt.
- API persisted balance was `€110.00`.

**Result:** FAIL — BUG-003.

## TC-02 - Stake above available balance is rejected without mutating financial state

**Status:** FAIL — UI validation passed, API enforcement failed (BUG-004).

### Controlled baseline

- UI balance after refresh: `€90.00`
- API balance before attempt: `€90.00`
- Stake under test: `€100.00`
- Stake is within the allowed maximum (`€100.00`) but exceeds available balance by `€10.00`.

### UI checkpoint

- UI displayed `Insufficient balance`.
- `Place Bet` remained disabled.
- No wager was sent through the UI.

**Result:** PASS — client-side insufficient-balance validation behaved as specified.

### API checkpoint

- Direct `POST /api/place-bet` with the same stake returned HTTP `200`.
- Bet was reported as successfully placed.
- Response balance: `-10`.
- Persisted `GET /api/balance` after the request: `-10 EUR`.

**Result:** FAIL — BUG-004 (Critical).

**Evidence:**
- `evidence/ui/TC-02-baseline-ui-90.png`
- `evidence/ui/TC-02-insufficient-balance-ui.png`
- `evidence/api/TC-02-insufficient-balance-api.txt`

## TC-03 - Stake boundaries, numeric format, and precision are enforced consistently

**Status:** FAIL — negative stake validation failed in the API (BUG-006). 
The minimum-stake specification ambiguity remains tracked as SPEC-01.

### UI checkpoints

- `€1.00` accepted; `Place Bet` enabled; payout calculated correctly.
- `€0.99` rejected with `Minimum stake is €1.00`; placement disabled.
- `€100.01` rejected with `Maximum stake is €100.00`; placement disabled.
- The input prevented a third decimal digit (`10.001` could not be entered).

### API checkpoints

Each case started after reset and used the actual persisted balance returned by `GET /api/balance`:

- missing stake -> HTTP `422`; balance unchanged.
- `0` -> HTTP `422 invalid_stake_min`; balance unchanged.
- `-1` -> HTTP `200`; bet accepted and balance increased `120 -> 121` (**BUG-006**).
- `0.99` -> HTTP `422 invalid_stake_min`; balance unchanged.
- `1.00` -> HTTP `200`; accepted.
- `1.01` -> HTTP `200`; accepted.
- `100.00` -> HTTP `200`; accepted.
- `100.01` -> HTTP `422 invalid_stake_max`; balance unchanged.
- `10.001` -> HTTP `422 invalid_stake_precision`; balance unchanged.
- non-numeric `"abc"` -> HTTP `422 invalid_stake_type`; balance unchanged.

**Result:** The tested minimum, maximum, precision, missing-value, and type checks behave as expected, and runtime behavior uses a `€1.00` minimum. Negative stake validation fails at the API layer and can increase the account balance, so the scenario fails overall. The `€1.00` vs `€1.01` documentation conflict remains `SPEC-01`.

**Evidence:** `evidence/api/TC-03-stake-boundary-matrix.txt`. UI results were also observed manually and are summarized above.

## Exploratory Checks

- Reset/persisted-balance consistency: **FAIL** — BUG-001 confirmed.
- Receipt match/selection integrity: **FAIL** — BUG-002 confirmed.
- UI/backend post-bet balance consistency: **FAIL** — BUG-003 confirmed.
- Insufficient-balance API enforcement: **FAIL** — BUG-004 confirmed.
- Place-bet response currency consistency: **FAIL** — BUG-005 confirmed.
- Negative-stake API enforcement: **FAIL** — BUG-006 confirmed.
- Active selection replacement: **PASS** — selecting `Sevilla vs Valencia / Draw / 3.15` replaced `Newcastle vs Brighton / Home / 2.00`, leaving exactly one active selection. The previously entered `€10.00` stake was cleared to `€0.00`; stake persistence on replacement is not specified. Evidence: `evidence/ui/exploratory-selection-replacement.png`.
