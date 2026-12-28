import hashlib
import json
from pathlib import Path

import pytest

from tests.harness import MockWebResponse, gl_mock

from contracts.RebuttalLedger import RebuttalLedger

SHA_A = "b" * 40
VALID_URL = f"https://raw.githubusercontent.com/org/repo/{SHA_A}/samples/manuscript_revised.md"
SAMPLE_MS = Path("samples/manuscript_revised.md").read_text(encoding="utf-8")
COMMENTS = Path("samples/comments_sample.json").read_text(encoding="utf-8")
RESP_OK = Path("samples/responses_addressed.json").read_text(encoding="utf-8")
RESP_EVADED = Path("samples/responses_evaded.json").read_text(encoding="utf-8")


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def test_ready_evaded_missing_and_revision_lineage():
    c = RebuttalLedger()
    c.register_case("paper-ev", "Paper Evaded", COMMENTS)

    # 1. Evaded R2 -> NEEDS_WORK -> revision -> READY_FOR_REREVIEW (lineage preserved)
    commit1 = c.submit_response("paper-ev", RESP_EVADED, VALID_URL, sha256_hex(SAMPLE_MS))
    gl_mock.nondet.web.routes = {VALID_URL: MockWebResponse(status=200, body=SAMPLE_MS.encode("utf-8"))}
    gl_mock.nondet.mock_response = json.dumps({
        "assessments": [
            {"comment_id": "R1", "status": "ADDRESSED", "quote": "added Section 2.1 explicitly bounding malicious RPC relays", "quote_source": "response"},
            {"comment_id": "R2", "status": "EVADED", "quote": "plan to run additional benchmarks in future work", "quote_source": "response"},
        ]
    })
    assert c.evaluate("paper-ev") == "NEEDS_WORK"
    assert c.is_ready_for_rereview("paper-ev", commit1) is False
    assert c.get_case("paper-ev")["incomplete_rids"] == ["R2"]

    # Revision 2 fixes R2
    commit2 = c.submit_response("paper-ev", RESP_OK, VALID_URL, sha256_hex(SAMPLE_MS))
    gl_mock.nondet.mock_response = json.dumps({
        "assessments": [
            {"comment_id": "R1", "status": "ADDRESSED", "quote": "added Section 2.1 explicitly bounding malicious RPC relays", "quote_source": "response"},
            {"comment_id": "R2", "status": "ADDRESSED", "quote": "Table 2 reports p50/p95 latency across 100 trials", "quote_source": "manuscript"},
        ]
    })
    assert c.evaluate("paper-ev") == "READY_FOR_REREVIEW"
    rec = c.get_case("paper-ev")
    assert rec["revision"] == 2
    assert rec["previous_commitment"] == commit1
    assert rec["previous_verdict"] == "NEEDS_WORK"
    assert c.is_ready_for_rereview("paper-ev", commit2) is True

    # 2. Missing response for R2 -> deterministically NOT_ADDRESSED in code
    c.register_case("paper-miss", "Paper Missing", COMMENTS)
    c.submit_response("paper-miss", json.dumps({"R1": "We added Section 2.1 explicitly bounding malicious RPC relays."}), VALID_URL, sha256_hex(SAMPLE_MS))
    gl_mock.nondet.mock_response = json.dumps({
        "assessments": [
            {"comment_id": "R1", "status": "ADDRESSED", "quote": "added Section 2.1 explicitly bounding malicious RPC relays", "quote_source": "response"},
            {"comment_id": "R2", "status": "ADDRESSED", "quote": "added Table 2", "quote_source": "response"},
        ]
    })
    assert c.evaluate("paper-miss") == "NEEDS_WORK"
    miss_case = c.get_case("paper-miss")
    assert miss_case["assessments"][1]["status"] == "NOT_ADDRESSED"


def test_ambiguous_human_resolution():
    c = RebuttalLedger()
    c.register_case("paper-amb", "Paper Amb", COMMENTS)
    commit = c.submit_response("paper-amb", RESP_OK, VALID_URL, sha256_hex(SAMPLE_MS))
    gl_mock.nondet.web.routes = {VALID_URL: MockWebResponse(status=200, body=SAMPLE_MS.encode("utf-8"))}
    gl_mock.nondet.mock_response = json.dumps({
        "assessments": [
            {"comment_id": "R1", "status": "ADDRESSED", "quote": "added Section 2.1 explicitly bounding malicious RPC relays", "quote_source": "response"},
            {"comment_id": "R2", "status": "AMBIGUOUS", "quote": "", "quote_source": ""},
        ]
    })
    assert c.evaluate("paper-amb") == "AMBIGUOUS"
    assert c.is_ready_for_rereview("paper-amb", commit) is False

    # Steward regression: resolving ADDRESSED without a verified quote must be rejected
    with pytest.raises(Exception, match="INPUT:"):
        c.resolve_ambiguous("paper-amb", "R2", "ADDRESSED")
    assert c.is_ready_for_rereview("paper-amb", commit) is False

    assert (
        c.resolve_ambiguous(
            "paper-amb",
            "R2",
            "ADDRESSED",
            "We added Table 2 in Section 4 reporting p50/p95 latency",
            "response",
        )
        == "READY_FOR_REREVIEW"
    )
    assert c.get_case("paper-amb")["human_resolved"] is True
    assert c.is_ready_for_rereview("paper-amb", commit) is True
