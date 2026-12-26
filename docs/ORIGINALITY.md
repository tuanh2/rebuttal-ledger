# Originality

RebuttalLedger targets **peer-review rebuttal coverage verification**, distinct from existing GenLayer contracts:
- **vs. Hackathon Judging / Rubric Grading:** Does not score quality or rank submissions; tracks 1-to-1 coverage of registered reviewer comments (`R1..Rn`) against author responses + revised manuscript bytes.
- **vs. Claim Verification / SyllabusScope:** Combines dual-source quote verification (`response` OR `manuscript`), deterministic missing-response detection (`NOT_ADDRESSED`), and revision lineage (`previous_commitment` + `previous_verdict`).
