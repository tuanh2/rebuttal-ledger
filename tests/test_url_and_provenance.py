import hashlib
import json
from pathlib import Path

import pytest
from tests.harness import MockWebResponse, gl_mock

from contracts.RebuttalLedger import MAX_ANALYSIS_CHARS, RebuttalLedger

SHA_A = "a" * 40
VALID_URL = f"https://raw.githubusercontent.com/org/repo/{SHA_A}/samples/manuscript_revised.md"
SAMPLE_MS = Path("samples/manuscript_revised.md").read_text(encoding="utf-8")
POST6000_MS = Path("samples/manuscript_long_post6000.md").read_text(encoding="utf-8")
COMMENTS = Path("samples/comments_sample.json").read_text(encoding="utf-8")
RESP_OK = Path("samples/responses_addressed.json").read_text(encoding="utf-8")


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def test_rejects_branch_urls_and_bad_digests():
    c = RebuttalLedger()
    c.register_case("paper-1", "Paper 1", COMMENTS)
    with pytest.raises(Exception, match="INPUT:"):
        c.submit_response("paper-1", RESP_OK, "https://raw.githubusercontent.com/org/repo/main/paper.md", "0" * 64)
    with pytest.raises(Exception, match="INPUT:"):
        c.submit_response("paper-1", RESP_OK, f"{VALID_URL}?x=1", "0" * 64)
    with pytest.raises(Exception, match="INPUT:"):
        c.submit_response("paper-1", RESP_OK, VALID_URL, "bad-sha")


def test_provenance_mismatch_and_source_unavailable():
    c = RebuttalLedger()
    c.register_case("paper-2", "Paper 2", COMMENTS)
    commit = c.submit_response("paper-2", RESP_OK, VALID_URL, sha256_hex(SAMPLE_MS))

    gl_mock.nondet.web.routes = {VALID_URL: MockWebResponse(status=200, body=b"TAMPERED")}
    assert c.evaluate("paper-2") == "PROVENANCE_MISMATCH"
    assert c.is_ready_for_rereview("paper-2", commit) is False

    gl_mock.nondet.web.routes = {VALID_URL: MockWebResponse(status=503, body=b"Down")}
    assert c.evaluate("paper-2") == "SOURCE_UNAVAILABLE"
    assert c.is_ready_for_rereview("paper-2", commit) is False


def test_50k_limit_fail_closed_and_post6000_full_coverage():
    c = RebuttalLedger()
    c.register_case("paper-huge", "Huge", COMMENTS)
    huge_ms = "# Paper\n" + ("text " * 10_050)
    assert len(huge_ms) > MAX_ANALYSIS_CHARS
    commit_huge = c.submit_response("paper-huge", RESP_OK, VALID_URL, sha256_hex(huge_ms))
    gl_mock.nondet.web.routes = {VALID_URL: MockWebResponse(status=200, body=huge_ms.encode("utf-8"))}
    assert c.evaluate("paper-huge") == "ANALYSIS_LIMIT_EXCEEDED"
    assert c.get_case("paper-huge")["full_coverage_verified"] is False
    assert c.is_ready_for_rereview("paper-huge", commit_huge) is False

    # Post-6000 manuscript quote must verify cleanly (no silent [:6000] truncation)
    c.register_case("paper-6k", "Post6k", COMMENTS)
    commit_6k = c.submit_response("paper-6k", RESP_OK, VALID_URL, sha256_hex(POST6000_MS))
    gl_mock.nondet.web.routes = {VALID_URL: MockWebResponse(status=200, body=POST6000_MS.encode("utf-8"))}
    gl_mock.nondet.mock_response = json.dumps({
        "assessments": [
            {"comment_id": "R1", "status": "ADDRESSED", "quote": "added Section 2.1 explicitly bounding malicious RPC relays", "quote_source": "response"},
            {"comment_id": "R2", "status": "ADDRESSED", "quote": "Table 2 reports p50/p95 latency: 3-validator 1.4s vs 5-validator 2.1s.", "quote_source": "manuscript"},
        ]
    })
    assert c.evaluate("paper-6k") == "READY_FOR_REREVIEW"
    assert c.is_ready_for_rereview("paper-6k", commit_6k) is True
