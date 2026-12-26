# RebuttalLedger Specification

## Purpose & Non-Goals
RebuttalLedger verifies whether every reviewer comment (`R1..Rn`, `n <= 20`) was genuinely answered and backed by concrete revisions in an immutable, commit-pinned manuscript, exposing `is_ready_for_rereview(ref, expected_commitment) -> bool` for editorial workflows.

**Explicit Non-Goals:**
- Not a paper grading or acceptance/rejection engine.
- Does not replace peer reviewers or verify scientific truth of experimental claims.
- Never stores full manuscripts on-chain; only digests, verdicts, selected short quotes (`<= 300` chars), and metadata are persisted.

## Commitments & Canonicalization Rules
- `comments_commitment = SHA-256(canonical_json(R1..Rn))` (immutable once registered).
- `commitment = SHA-256(f"{comments_commitment}|{canonical_json(responses)}|{manuscript_digest}")`.
- Missing response for any `Ri` -> `NOT_ADDRESSED` deterministically in code.
- `ADDRESSED` requires a >=6-char normalized substring quote verified against the declared `quote_source` (`response` or `manuscript`); otherwise downgraded to `AMBIGUOUS` inside `_canonicalize_evaluation()` before consensus.
