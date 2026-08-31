# Risk-Based Test Plan - Single Bet Placement

## TC-01 - Successful single bet placement preserves financial and receipt integrity

**Priority:** 

Critical

**Risk Rationale:** 

This is the main betting flow. 
Incorrect selection, odds, payout, receipt data, or balance deduction can create direct financial and trust impact.

### Preconditions

- Valid candidate user context.
- Known available balance.
- At least one valid upcoming football match.
- No active selection.

### Steps

1. Open the application using the candidate user ID.
2. Record the displayed balance.
3. Select a valid match outcome.
4. Confirm the selection appears in the bet slip.
5. Enter a valid stake (for example, €10.00).
6. Record the selected odds and potential payout.
7. Confirm `potential payout = stake x odds`.
8. Click `Place Bet`.
9. Observe the `Placing...` / in-progress state.
10. Validate the success receipt.
11. Close the receipt.
12. Validate the final balance against the accepted stake.
13. Cross-check persisted balance through the API.

### Expected Result

- Only the selected match/outcome is placed.
- Loading/in-progress state is displayed before the final outcome.
- Receipt contains consistent bet ID, match, selection, stake, placement odds, payout, and timestamp.
- Payout matches the displayed pre-placement calculation.
- Balance decreases exactly by the accepted stake.
- UI and API persisted balance agree.
- Closing the receipt returns to the main flow with no active selection.

---

## TC-02 - Stake above available balance is rejected without mutating financial state

**Priority:** 

Critical

**Risk Rationale:** 

Allowing a wager above available funds can create negative balances and direct financial risk. 
The request must be fully rejected without changing account state.

### Preconditions

- Valid candidate user context.
- Known balance lower than the attempted stake, while the attempted stake remains within the per-bet maximum where possible.
- Valid match and selection.

### Steps

1. Establish and record the current balance via API.
2. Select a valid match and outcome.
3. Enter a stake greater than the current available balance.
4. Attempt placement through the UI.
5. Repeat the equivalent rule check through `POST /api/place-bet`.
6. Record the returned status/message.
7. Re-read balance through the API.

### Expected Result

- UI blocks or clearly rejects placement with insufficient-balance feedback.
- API rejects the request with `422`.
- No wager is accepted.
- Balance after rejection equals balance before the request.
- Balance never becomes negative.

---

## TC-03 - Stake boundaries, numeric format, and precision are enforced consistently

**Priority:** 

High

**Risk Rationale:** 

Stake validation protects monetary calculations and prevents malformed values from entering the betting flow. 
Boundary inconsistencies between UI and API can cause acceptance/rejection mismatches.

### Specification Clarification

The supplied specification is internally inconsistent about the minimum stake:

- Business Rules: €1.00
- Validation Rules: €1.01
- Minimum expected UI copy: `Minimum stake is €1.00`

This should be treated as a product/specification clarification rather than choosing an expected value arbitrarily.

### Steps

Exercise representative values through UI and/or API as appropriate:

1. Missing/empty stake.
2. `0`.
3. Negative value.
4. `1.00`.
5. `1.01`.
6. `100.00`.
7. `100.01`.
8. More than two decimal places, e.g. `10.001`.
9. Non-numeric value.

For rejected API requests, compare balance before and after.

### Expected Result

- Missing, zero, negative, above-maximum, excessive-precision, and non-numeric values are rejected.
- `100.00` is accepted when sufficient balance exists and other inputs are valid.
- Rejected requests do not mutate balance.
- Actual behavior for `1.00` vs `1.01` is documented without inventing a requirement where the specification conflicts.

---

## TC-04 - A new odds selection replaces the previous active selection

**Priority:** 

High

**Risk Rationale:** 

The feature supports single bets only. 
Retaining multiple active selections can accidentally create unsupported multi-bet behavior or place the wrong outcome.

### Preconditions

- No placed bet is required; this validates active selection behavior before placement.

### Steps

1. Select `HOME` on Match A.
2. Without placing the bet, select `DRAW` on Match B.
3. Confirm the bet slip state.
4. Repeat within one match by selecting `HOME`, then `DRAW`, then `AWAY`.
5. Use per-selection remove and `Remove All` where available.

### Expected Result

- A new selection replaces the previous active selection.
- The bet slip never contains more than one active selection.
- Removal actions clear the expected selection/stake state.

---

## TC-05 - Failed placement resolves to the specified error modal and retry/close semantics

**Priority:** 

High

**Risk Rationale:** 

Failure handling must not leave the user uncertain whether money was wagered. 
Retry behavior must not duplicate a bet, and close behavior must clear state as specified.

### Preconditions

- A reliable, repeatable placement failure is available.

### Steps

1. Prepare a valid selection and stake.
2. Trigger a controlled placement failure if a reliable method exists.
3. Validate error title/body.
4. Click `Rebet` and observe retry behavior.
5. Reproduce the failure if needed and click `Close`.
6. Repeat using the top-right `X`.

### Expected Result

- Error modal title is `Something went wrong` with useful retry guidance.
- `Rebet` closes the modal and retries placement once.
- `Close` clears current selection/stake.
- `X` behaves the same as `Close`.
- No duplicate successful wager is created by retry behavior.

### Execution Note

If there is no reliable way to reproduce a failure, record `NOT REPRODUCED` rather than forcing an unstable test condition.

---

## TC-06 - Date and odds filters enforce inclusive ranges and reject invalid ranges clearly

**Priority:** 

Medium

**Risk Rationale:** 

Filters affect match discoverability but are less financially critical than wager placement and balance integrity.

### Steps

1. Apply a single-day date filter.
2. Apply a date range and inspect both boundary dates.
3. Apply minimum-only and maximum-only odds filters.
4. Apply a valid min/max odds range and inspect boundary odds.
5. Enter an invalid range where minimum exceeds maximum.

### Expected Result

- Date and odds boundaries are inclusive.
- Only matching events/outcomes remain visible.
- Invalid ranges are rejected with clear feedback.
- Filtering does not mutate bet/balance state unexpectedly.

---

# Planned Execution Order

1. TC-01 - Critical
2. TC-02 - Critical
3. TC-03 - High
4. Brief exploratory checks around selection replacement, receipt, balance, and error handling

The assignment requires execution of the top 3 scenarios;
TC-04 to TC-06 remain planned/manual unless exploration or risk findings justify additional execution.
