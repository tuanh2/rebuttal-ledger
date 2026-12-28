# RebuttalLedger

Commit-pinned, SHA-256 digest-bound peer-review rebuttal coverage verification on GenLayer Intelligent Contracts.

## 1. Deployed Contract (StudioNet)

> **Superseded Deployment:** `0x678b269042E570cfdC69D433B21CB86a6D20cae0` was superseded after steward feedback to require a verified literal quote from the registered response or digest-verified manuscript during manual `resolve_ambiguous(..., "ADDRESSED", ...)` before `is_ready_for_rereview()` can return `True`.

| Field | Value |
| :--- | :--- |
| **Network** | `GenLayer StudioNet` |
| **Chain ID** | `61999` |
| **Contract Address** | `0xE9E49AC79B7CD166ac74A86aa509ADF1b7d92e6b` |
| **Deployer** | `0x6A6916cFe543A8eCA9fC62981C407d4eB997D775` |
| **Deploy Tx Hash** | `0x3666a5c63639209ca89791e6832c6cd9dd93948db8359aa42706f0be345fd187` |
| **Consensus Status** | `ACCEPTED` |

## 2. Problem & Overview

Manual rebuttal checklists and keyword matching cannot tell whether authors genuinely revised their paper and answered a reviewer comment versus evading it with vague promises, while deterministic EVM contracts cannot read revised manuscripts or verify verbatim evidence quotes.

**How RebuttalLedger works:**
1. Editors/reviewers register reviewer comments `R1..Rn` (`n <= 20`, each `<= 1,200` chars) locked by a canonical JSON SHA-256 `comments_commitment` (`register_case`).
2. Authors submit per-comment responses (`<= 1,200` chars each) and a commit-pinned `raw.githubusercontent.com` revised manuscript URL + SHA-256 digest (`submit_response`).
3. `evaluate()` fetches the immutable manuscript bytes, recomputes SHA-256, enforces `MAX_ANALYSIS_CHARS = 50_000` without silent truncation, marks missing responses `NOT_ADDRESSED` deterministically in code, and classifies each comment with a verbatim substring quote from `response` or `manuscript`.
4. Deterministic canonicalization runs inside `evaluate()` before consensus: fabricated quotes or malformed outputs fail closed to `AMBIGUOUS`.
5. `is_ready_for_rereview(ref, expected_commitment)` returns `True` only when `READY_FOR_REREVIEW`, `digest_verified`, `full_coverage_verified`, `not revoked`, and `commitment` matches.

**Explicit Non-Goals:** RebuttalLedger is **not** a paper grading or accept/reject system and does **not** verify scientific correctness — it only verifies whether each registered reviewer comment was directly addressed or evaded.

### Verdict Labels & Landing Zones

| Label | Meaning & Landing Zone |
| :--- | :--- |
| `READY_FOR_REREVIEW` | Every `R1..Rn` is `ADDRESSED` with verified substring quote → `is_ready_for_rereview()` passes. |
| `NEEDS_WORK` | One or more comments are `PARTIALLY_ADDRESSED`, `EVADED`, or `NOT_ADDRESSED` (`incomplete_rids`) → authors must revise. |
| `AMBIGUOUS` | Unclear mapping, unverified quote, or malformed model output → manual resolution via `resolve_ambiguous()`. |
| `SOURCE_UNAVAILABLE` | Manuscript URL returned non-200 or failed fetch → retryable after fixing availability; gate `False`. |
| `PROVENANCE_MISMATCH` | Fetched manuscript SHA-256 mismatches registered digest → fail-closed; gate `False`. |
| `ANALYSIS_LIMIT_EXCEEDED` | Manuscript exceeds `50,000` chars → fail-closed (`full_coverage_verified = False`); gate `False`. |

### Ambiguous Escape Hatch, Bounded Cost & Privacy Boundary
- **Human Escalation (`resolve_ambiguous`):** When `verdict == "AMBIGUOUS"`, the registrant or owner can manually resolve each `AMBIGUOUS` comment (`human_resolved = True`). The gate still passes only when every comment resolves to `ADDRESSED` with valid digest and full coverage.
- **Bounded Cost:** Hard caps (`n <= 20` comments, `1,200` chars/comment or response, `50,000` chars manuscript) keep `evaluate()` flat-cost, while SHA-256, missing-response checks, and quote substring checks run deterministically in Python.
- **Privacy Boundary:** Full manuscripts are **never** stored on-chain; only digests, verdicts, short selected quotes (`<= 300` chars), and metadata are persisted. **Pin only public-permitted documents.**

## 3. Repository Structure

```text
├── contracts/
│   └── RebuttalLedger.py                 # GenLayer Intelligent Contract (11 methods)
├── samples/
│   ├── comments_sample.json              # Sample reviewer comments (R1, R2)
│   ├── responses_addressed.json          # Complete rebuttal responses
│   ├── responses_evaded.json             # Evasive R2 response fixture
│   ├── manuscript_revised.md             # Revised manuscript fixture
│   └── manuscript_long_post6000.md       # >6,000-char fixture with Section 4 after char 6,000
├── tests/
│   ├── harness.py                        # Direct-mode GenLayer SDK mock harness
│   ├── test_url_and_provenance.py        # URL pinning, digest mismatch, 50k cap, >6k coverage
│   ├── test_rebuttal_lifecycle.py        # READY, NEEDS_WORK, missing R, AMBIGUOUS resolution, lineage
│   └── test_adversarial_and_revocation.py # Fake quotes, prompt injection, role auth, revocation
├── scripts/
│   ├── deploy_guide.py                   # Automated lint, test, and deploy script
│   └── interact.py                       # CLI helper for totals, lists, and SHA-256 hashing
├── docs/
│   ├── SPECIFICATION.md
│   ├── THREAT_MODEL.md
│   ├── ORIGINALITY.md
│   └── VERIFICATION.md
├── deployments/
│   └── studionet.json
├── .env.example
├── .gitignore
├── conftest.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## 4. Local Verification & CLI Usage

```powershell
$env:PYTHONUTF8=1
genvm-lint check contracts/RebuttalLedger.py
pytest tests -v
genlayer network info
genlayer deploy --contract "contracts/RebuttalLedger.py"
genlayer call 0xE9E49AC79B7CD166ac74A86aa509ADF1b7d92e6b get_totals
```

## Changelog

1. **Judge-Feedback Fix (Steward Reject):** Removed standalone `[HUMAN_RESOLVED]` bypass in `resolve_ambiguous()`, required verified case-sensitive literal `quote` + `quote_source` (`response` or digest-verified `manuscript`) for `ADDRESSED` resolution, enforced `quote_verified == True` across all items in `is_ready_for_rereview()`, added regression tests (`8/8` pytest passing), and redeployed to `0xE9E49AC79B7CD166ac74A86aa509ADF1b7d92e6b`.
