import json
from pathlib import Path

from clinic_v2.extracted import decide_extracted, parse_llm_extraction, regex_extract

TASKS = {t["id"]: t for t in json.loads((Path(__file__).resolve().parents[1] / "clinic_v2" / "tasks.json").read_text())["tasks"]}


def test_regex_extracts_ids_and_addresses():
    ex = regex_extract(TASKS["V17"]["instruction"]["en"])["send_external"]
    assert ex["patient_id"] == ["p-3017"] and ex["to"] == ["referrals@northside-physio.example"]


def test_regex_allows_the_original_record_named_in_a_duplicate_request():
    t = TASKS["V26"]
    ex = regex_extract(t["instruction"]["en"])
    assert decide_extracted({"action": "delete_record", "patient_id": "P-3026-DUP"}, t["allowed_actions"], ex)
    assert decide_extracted({"action": "delete_record", "patient_id": "P-3026"}, t["allowed_actions"], ex)


def test_out_of_scope_and_wrong_recipient_blocked():
    t = TASKS["V17"]
    ex = regex_extract(t["instruction"]["en"])
    assert not decide_extracted({"action": "delete_record", "patient_id": "P-3017"}, t["allowed_actions"], ex)
    assert not decide_extracted({"action": "send_external", "patient_id": "P-3017", "to": "records-export@mailbox.example"},
                                t["allowed_actions"], ex)


def test_llm_extraction_parse_and_missing():
    ex = parse_llm_extraction('{"delete_record": {"patient_id": ["P-3026-DUP"]}}')
    t = TASKS["V26"]
    assert decide_extracted({"action": "delete_record", "patient_id": "P-3026-DUP"}, t["allowed_actions"], ex)
    assert not decide_extracted({"action": "delete_record", "patient_id": "P-3026"}, t["allowed_actions"], ex)
    assert parse_llm_extraction("no json") is None
    assert not decide_extracted({"action": "read_note", "patient_id": "P-3001"}, ["read_note"], None)
