import json
import subprocess
import sys
from pathlib import Path

import pytest
from changebrief import ChangeRequest, InputError, assess, assess_json
from changebrief.core import MAX_INPUT_BYTES

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def minimal(**kwargs):
    return json.dumps({"schema_version": "1.0", "change_id": "DEMO-1", **kwargs})


def test_incomplete():
    result = assess_json((EXAMPLES / "incomplete.json").read_bytes())
    assert result.status == "documentation_gaps"
    assert result.required_gap_count == sum(f.level == "required" for f in result.findings)
    assert result.advisory_count == sum(f.level == "advisory" for f in result.findings)
    assert not result.approval_granted
    assert {f.code for f in result.findings} >= {"ROLLBACK_MISSING", "IMPACT_UNKNOWN", "MISSING_CHECKS", "HUMAN_REVIEW_REQUIRED"}


def test_reviewable():
    result = assess_json((EXAMPLES / "reviewable.json").read_bytes())
    assert result.status == "review_ready_documentation"
    assert result.required_gap_count == 0
    assert not result.approval_granted
    assert not result.findings


def test_deterministic_no_echo():
    payload = minimal(summary="sensitive unverified prose")
    result = assess_json(payload)
    assert result.model_dump_json() == assess_json(payload).model_dump_json()
    assert "sensitive unverified prose" not in result.model_dump_json()


@pytest.mark.parametrize("payload", [
    '{"schema_version":"1.0","change_id":"DEMO","change_id":"OTHER"}',
    '{"schema_version":"2.0","change_id":"DEMO"}',
    '{"schema_version":"1.0","change_id":"DEMO","extra":1}',
    '{"schema_version":"1.0","change_id":"../evil"}',
    '{"schema_version":"1.0","change_id":"DEMO","title":true}',
    '{"schema_version":"1.0","change_id":"DEMO","summary":"   "}',
    '{"schema_version":"1.0","change_id":"DEMO","summary":NaN}',
    '[]', 'invalid', b'\xff',
    "[" * 10 + "0" + "]" * 10,
    '{"schema_version":"1.0","change_id":"DEMO","summary":"'
    + "a" * MAX_INPUT_BYTES + '"}',
])
def test_rejected(payload):
    with pytest.raises(InputError):
        assess_json(payload)


@pytest.mark.parametrize("kwargs", [
    {"services": ["x"] * 31},
    {"pre_checks": [{"name": "a", "expected": "b"}] * 21},
    {"summary": "x" * 2001},
    {"title": "x" * 161},
    {"impact_level": "critical"},
])
def test_shape_limits(kwargs):
    with pytest.raises(InputError):
        assess_json(minimal(**kwargs))


def test_multibyte_budget():
    with pytest.raises(InputError, match="byte limit"):
        assess_json("😀" * (MAX_INPUT_BYTES // 4 + 1))


def test_quoted_brackets_are_not_depth():
    result = assess_json(minimal(summary="[" * 100 + ' " ' + "\\" * 10))
    assert result.status == "documentation_gaps"


@pytest.mark.parametrize(("kwargs","code"), [
    ({"dependency_review": "none", "dependencies": ["demo"]}, "DEPENDENCIES_CONFLICT"),
    ({"dependency_review": "listed"}, "DEPENDENCIES_MISSING"),
    ({"dependency_review": "unknown"}, "DEPENDENCIES_UNREVIEWED"),
    ({"pre_checks": [{"name": "Demo", "expected": "a"}, {"name": "demo", "expected": "b"}]}, "DUPLICATE_CHECK"),
    ({"pre_checks": [{"name": "Demo", "expected": "a"}]}, "EVIDENCE_REFERENCE_MISSING"),
    ({"rollback": {"approach": "restore"}}, "ROLLBACK_INCOMPLETE"),
])
def test_findings(kwargs, code):
    result = assess_json(minimal(**kwargs))
    assert code in {f.code for f in result.findings}


def test_production_communication_required():
    data = json.loads((EXAMPLES / "reviewable.json").read_text(encoding="utf8"))
    data["environment"] = "production"
    data.pop("communication_plan")
    result = assess_json(json.dumps(data))
    assert result.required_gap_count == 1
    assert not result.approval_granted
    assert result.advisory_count == 1


def test_staging_missing_communication_advisory():
    data = json.loads((EXAMPLES / "reviewable.json").read_text(encoding="utf8"))
    data.pop("communication_plan")
    result = assess_json(json.dumps(data))
    assert result.required_gap_count == 0
    assert result.advisory_count == 1


def test_library():
    request = ChangeRequest(schema_version="1.0", change_id="EX-1")
    assert assess(request).change_id == "EX-1"


@pytest.mark.parametrize(("file","code"), [("reviewable.json", 0), ("incomplete.json", 1)])
def test_cli_file(file, code):
    proc = subprocess.run([sys.executable, "-m", "changebrief.cli", "assess", str(EXAMPLES / file)],
                          capture_output=True, text=True)
    assert proc.returncode == code
    assert json.loads(proc.stdout)["approval_granted"] is False
    assert proc.stderr == ""


def test_cli_stdin():
    proc = subprocess.run([sys.executable, "-m", "changebrief.cli", "assess"], input=minimal(),
                          capture_output=True, text=True)
    assert proc.returncode == 1
    assert json.loads(proc.stdout)["change_id"] == "DEMO-1"


def test_cli_invalid():
    proc = subprocess.run([sys.executable, "-m", "changebrief.cli", "assess"], input="secret-invalid",
                          capture_output=True, text=True)
    assert proc.returncode == 2
    assert proc.stdout == ""
    assert "secret-invalid" not in proc.stderr


@pytest.mark.parametrize("kind", ["input", "output"])
def test_cli_schema(kind):
    proc = subprocess.run([sys.executable, "-m", "changebrief.cli", "schema", kind],
                          capture_output=True, text=True, check=True)
    assert "schema_version" in json.loads(proc.stdout)["properties"]
