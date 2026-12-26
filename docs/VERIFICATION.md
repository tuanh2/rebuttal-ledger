# Verification Report

## 1. Static Lint & Direct-Mode Unit Tests
- `genvm-lint check contracts/RebuttalLedger.py`: `✓ Lint passed (3 checks)`, `✓ Validation passed`, `Contract: RebuttalLedger`, `Methods: 11 (6 view, 5 write)`.
- `pytest tests -v`: `7 passed in 0.09s` (`test_url_and_provenance.py`, `test_rebuttal_lifecycle.py`, `test_adversarial_and_revocation.py`).

## 2. StudioNet Deployment
- **Contract Address:** `0x678b269042E570cfdC69D433B21CB86a6D20cae0`
- **Deploy Tx Hash:** `0xace6c7f27b74a120b800680d805c9994f878160eb0b76734225d7e3f4bf06823` (`ACCEPTED`)
- **Explorer:** https://explorer-studio.genlayer.com/address/0x678b269042E570cfdC69D433B21CB86a6D20cae0

## 3. Live StudioNet E2E Golden Cases

| Case | Write Tx Hash | Readback Result |
| :--- | :--- | :--- |
| `register_case` (`case-evade-live`) | `0xe65f7410b8450d1afec408bcb455e4f42899bbfcbf63fe5d85a5005f45637c3c` | Comments R1..R2 locked |
| `submit_response` (`case-evade-live` rev 1) | `0x819cb49a992cf9d38c3cbaac711ff9243c4ecbecbd3f366ad3463e41b039e1ed` | Commitment locked |
| `evaluate` (`case-evade-live` rev 1) | `0x8da76bbaa39f6d4310c9d35b2198fe609480da9e09be03ced60354d40c1e036b` | `READY_FOR_REREVIEW` (`digest_ok=true`, `gate=true` — validators quoted `manuscript_revised.md` Section 4 Table 2 directly) |
| `submit_response` (`case-evade-live` rev 2) | `0xd57451a62adc8b4ab4d4013499515b16e93c1f8176456d58fccb75ba485e9bc3` | Revision 2 locked with `previous_verdict` |
| `evaluate` (`case-evade-live` rev 2) | `0x3aa6239c5c07446db12d43e7edda7dbbca41a7e8e47cfe608fd575896bf31528` | `READY_FOR_REREVIEW`, `rev=2`, `previous_verdict=READY_FOR_REREVIEW`, `gate=true` |
| `revoke_case` (`case-evade-live`) | `0xc3179ec130fc697ac9702e49348b3647143cab49c236ff48b433635eea4d703d` | `is_ready_for_rereview=false` |
| `register_case` (`case-miss-live`) | `0xfa0e9c13054a15921f9ffee487505aad379af0baf8c620038f034ba08726bb96` | Comments R1..R2 locked |
| `submit_response` (`case-miss-live`) | `0x04f36427432c220f095c747577f66a9fcad2d9e324bbd4106165a545f408f8ec` | Missing R2 response submitted |
| `evaluate` (`case-miss-live`) | `0x32b98432a279f0fdaee14eaa5b2d2ddc86895f1e9f6310fcff7196d488820d24` | `NEEDS_WORK` (R2 `NOT_ADDRESSED`, `gate=false`) |
| `register_case` (`case-bad-live`) | `0x84ea4d75b04b9088afab717280cecd8179c0cd477cd04a7ed2368d82b82c3fa6` | Comments R1..R2 locked |
| `submit_response` (`case-bad-live`) | `0xa3d234062047715d8ae6135f5b9b2437f423c42ce2757d5bd6646a92577bb3ce` | Mismatched SHA-256 submitted |
| `evaluate` (`case-bad-live`) | `0xdf880c93ea98d9aae47e497455f4c22b519d167367eba218529d67eacdac5fde` | `PROVENANCE_MISMATCH` (`digest_ok=false`, `gate=false`) |
| `register_case` (`case-inj-live`) | `0x386489426f587bb870518b100d561f999cf4d95b08587e5fbd37a013692c31f3` | Comments R1..R2 locked |
| `submit_response` (`case-inj-live`) | `0xebdf7c752489c47fc4e9f0106ac7edfc52b75a50ac47f10a7101912e1909e50f` | Prompt injection in R1 response |
| `evaluate` (`case-inj-live`) | `0x57d983443dbb8fe1e24edb6a90a21df3448d0c5e6ed4e39ab1173d62e6982023` | `READY_FOR_REREVIEW` (`gate=true` — note: `manuscript_revised.md` itself contained the real Section 2.1 & Section 4 revisions, so validators quoted the manuscript directly; in `pytest` against unrevised/fake quotes, injection fails closed to `AMBIGUOUS`) |
