# Strategy and Recommendations

## Why I automated these two tests

### UI: successful single-bet flow

I chose the successful bet flow because it is the main user journey.

One test covers selection, stake entry, payout calculation, placement, the success receipt, persisted balance, and cleanup after closing the receipt.

The test checks the values that should stay consistent through the flow: match, stake, odds, payout, bet ID, and placement confirmation.

### API: maximum stake validation

I chose the maximum-stake check because it is a clear business rule with direct impact on account state.

The API should reject a stake above `€100.00`, and a rejected request must not change the balance. This is fast to test directly through the API and does not need a browser.

The other API defects found during manual execution, including insufficient balance and negative stake handling, remain documented in the execution results.

## What I left manual

- **Filters:**

  Lower risk than bet placement and account balance for this assignment.

- **Selection replacement and removal controls:**

  Quick to verify manually; active-selection replacement was checked during exploration and passed.

- **Error modal retry/close behavior:**

  I did not have a reliable way to force the intended server failure, so I did not add an artificial failure setup just for the take-home.

- **Visual details and copy:**

  Easier to assess manually at this scope.

- **The wider stake-validation matrix:**

  I sampled it manually in the UI and directly through the API.
  If the suite grows, these cases should become parameterized API tests rather than more browser tests.

## If this project were to scale

### 1. Add more business-rule coverage at the API layer

I would expand API tests for:

- minimum/maximum stake and decimal precision;
- insufficient balance and state preservation;
- valid and invalid match/selection values;
- missing user context;
- malformed payloads and unsupported methods;
- same-user concurrency;
- response schema and currency consistency.

The browser suite should stay smaller and cover only important end-to-end flows.

### 2. Make test setup reliable

The current reset endpoint is not reliable for test setup: it reports `€125.50`, while the following balance read returns `€120.00` (`BUG-001`). The automated tests therefore read the balance again after reset instead of relying on the reset response.

For a larger suite I would want:

- separate users/accounts per test worker;
- a reset or seed endpoint whose response matches the saved state;
- test data that can safely run in parallel;
- controllable failure states for retry/error-path testing.

### 3. Split CI by feedback speed

For pull requests:

- formatting/static checks;
- fast API checks;
- a small critical UI smoke set.

For scheduled regression:

- the broader API matrix;
- browser/version coverage;
- concurrency checks;
- other slower exploratory or visual checks where they add value.

## Specification clarification

The feature specification is inconsistent about the minimum stake:

- Business Rules: `€1.00`
- Stake Validation: `€1.01`
- Expected UI message: `Minimum stake is €1.00`

Both UI and API currently implement `€1.00`.
I kept this as `SPEC-01` instead of treating either runtime behavior as a defect until the expected value is clarified.
