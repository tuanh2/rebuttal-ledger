# Verification Report

## 1. Static Lint & Direct-Mode Unit Tests
- `genvm-lint check contracts/RebuttalLedger.py`: `✓ Lint passed (3 checks)`, `✓ Validation passed`, `Contract: RebuttalLedger`, `Methods: 11 (6 view, 5 write)`.
- `pytest tests -v`: `8 passed in 0.14s` (including `test_steward_regression_human_resolve_requires_verified_quote`).

## 2. Current StudioNet Deployment (Post-Steward Fix)
- **Contract Address:** `0xE9E49AC79B7CD166ac74A86aa509ADF1b7d92e6b`
- **Deploy Tx Hash:** `0x3666a5c63639209ca89791e6832c6cd9dd93948db8359aa42706f0be345fd187` (`ACCEPTED`)
- **Explorer:** https://explorer-studio.genlayer.com/address/0xE9E49AC79B7CD166ac74A86aa509ADF1b7d92e6b
- *Supersedes:* `0x678b269042E570cfdC69D433B21CB86a6D20cae0`

## 3. Steward Regression E2E Cases (StudioNet)

| Steward Case | Write Tx Hash | Readback Result |
| :--- | :--- | :--- |
| `register_case` (`rl-stew-1`) | `0x15b306c6aa3e12837347f258e5f024664dc2bd19eaeaf98fc500210b476c3973` | Comments R1..R2 locked |
| `submit_response` (`rl-stew-1`) | `0xb2038b608e600a40e3be4486269ef64359f24d7661de8f145afb6c5f59f0ce95` | Responses + commit-pinned manuscript locked |
| `evaluate` (`rl-stew-1`) | `0x1b85c171a79e4c90fd03ec1d7d850cfaeed9ff6480c6d2b9e6843e3059e5f93e` | `READY_FOR_REREVIEW`, `is_ready_for_rereview = true`, both items `quote_verified = true` with verbatim manuscript quotes |
