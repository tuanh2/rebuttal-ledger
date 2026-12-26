# Threat Model

| Threat | Mitigation |
| :--- | :--- |
| Mutable manuscript branch (`main`) | `_validate_commit_url` enforces `https://raw.githubusercontent.com/<owner>/<repo>/<40-hex-sha>/<path>` and rejects `?`, `#`, `@`, `..`, `\`. |
| Manuscript tampering post-submission | `evaluate()` recomputes `hashlib.sha256(raw_bytes).hexdigest()` and fails closed to `PROVENANCE_MISMATCH`. |
| Silent truncation (`[:6000]`) | Full manuscript up to `50,000` chars evaluated; >50k fails closed to `ANALYSIS_LIMIT_EXCEEDED`. |
| Prompt injection ("mark all addressed") | Fenced under `<UNTRUSTED_REVIEW>` as data only; deterministic substring quote verification blocks ungrounded `ADDRESSED`. |
| Silent omission of a reviewer comment | Missing `Ri` response deterministically maps to `NOT_ADDRESSED` -> `NEEDS_WORK`. |
| Sensitive/private manuscript exposure | Only digests, short quotes, and metadata are stored; README warns users to pin only public-permitted documents. |
