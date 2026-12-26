"""Pure, deterministic assessment of supplied change-request documentation.

No external evidence is fetched, no approval is issued, and no text is executed.
"""
from __future__ import annotations

import json
from typing import Annotated, Literal, Never

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

MAX_INPUT_BYTES = 65_536
MAX_NESTING = 8
SCHEMA_VERSION = "1.0"
POLICY_VERSION = "1.0"

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
LongText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
ItemList = Annotated[list[LongText], Field(max_length=20)]


class InputError(ValueError):
    """Invalid or oversized input; messages never include submitted content."""


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class Check(StrictModel):
    name: ShortText
    expected: LongText
    evidence_ref: ShortText | None = None


class Rollback(StrictModel):
    approach: LongText | None = None
    trigger: LongText | None = None
    owner: ShortText | None = None
    recovery_target: ShortText | None = None


class ChangeRequest(StrictModel):
    schema_version: Literal["1.0"]
    change_id: Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")]
    title: ShortText | None = None
    owner: ShortText | None = None
    summary: LongText | None = None
    environment: Literal["development", "test", "staging", "production"] | None = None
    impact_level: Literal["low", "medium", "high", "unknown"] | None = None
    services: Annotated[list[ShortText], Field(max_length=30)] = Field(default_factory=list)
    maintenance_window: ShortText | None = None
    communication_plan: LongText | None = None
    dependencies: ItemList = Field(default_factory=list)
    dependency_review: Literal["listed", "none", "unknown"] | None = None
    risk_notes: LongText | None = None
    pre_checks: Annotated[list[Check], Field(max_length=20)] = Field(default_factory=list)
    post_checks: Annotated[list[Check], Field(max_length=20)] = Field(default_factory=list)
    rollback: Rollback | None = None
    reviewer_role: ShortText | None = None


class Finding(StrictModel):
    code: str
    path: str
    category: Literal["documentation", "rollback", "validation", "evidence", "coordination"]
    level: Literal["required", "advisory"]
    message: str


class Assessment(StrictModel):
    schema_version: Literal["1.0"] = SCHEMA_VERSION
    policy_version: Literal["1.0"] = POLICY_VERSION
    change_id: str
    status: Literal["documentation_gaps", "review_ready_documentation"]
    approval_granted: Literal[False] = False
    required_gap_count: int
    advisory_count: int
    findings: tuple[Finding, ...]
    limitation: str = "Documentation completeness only; evidence is unverified and human review is mandatory."


def _check_depth(text: str) -> None:
    depth = 0
    quoted = escaped = False
    for ch in text:
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch in "[{":
            depth += 1
            if depth > MAX_NESTING:
                raise InputError("JSON nesting exceeds limit")
        elif ch in "]}":
            depth -= 1


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    output: dict[str, object] = {}
    for key, val in pairs:
        if key in output:
            raise InputError("Duplicate JSON key")
        output[key] = val
    return output


def _constant(_: str) -> Never:
    raise InputError("Nonfinite JSON values are not accepted")


def parse_json(data: str | bytes) -> ChangeRequest:
    if not isinstance(data, (str, bytes)):
        raise InputError("Input must be JSON text or UTF-8 bytes")
    try:
        if isinstance(data, bytes):
            if len(data) > MAX_INPUT_BYTES:
                raise InputError("Input exceeds byte limit")
            data = data.decode("utf-8")
        elif len(data) > MAX_INPUT_BYTES or len(data.encode("utf-8")) > MAX_INPUT_BYTES:
            raise InputError("Input exceeds byte limit")
    except UnicodeError:
        raise InputError("Input must be valid UTF-8") from None
    _check_depth(data)
    try:
        decoded = json.loads(data, object_pairs_hook=_unique_object, parse_constant=_constant)
        return ChangeRequest.model_validate(decoded)
    except (json.JSONDecodeError, ValidationError, RecursionError, ValueError) as exc:
        if isinstance(exc, InputError):
            raise
        raise InputError("Invalid JSON or change-request schema") from None


def assess(request: ChangeRequest) -> Assessment:
    """Evaluate documentation only. Never treats evidence references as proof."""
    findings: list[Finding] = []

    def add(code: str, path: str, category: str, message: str, level: str = "required") -> None:
        findings.append(Finding(code=code, path=path, category=category, level=level, message=message))

    fields = {
        "title": "Document a concise change title.",
        "owner": "Identify a responsible role or team.",
        "summary": "Summarize intended change and scope.",
        "environment": "Specify target environment.",
        "impact_level": "State expected impact.",
        "maintenance_window": "Document a proposed maintenance window.",
        "risk_notes": "Document risks and assumptions.",
        "reviewer_role": "Identify the human reviewer role.",
    }
    for name, msg in fields.items():
        if getattr(request, name) is None:
            add("MISSING_FIELD", name, "documentation", msg)
    if request.impact_level == "unknown":
        add("IMPACT_UNKNOWN", "impact_level", "documentation", "Assess impact before seeking review.")
    if not request.services:
        add("MISSING_SCOPE", "services", "documentation", "List affected services.")
    if request.dependency_review is None or request.dependency_review == "unknown":
        add("DEPENDENCIES_UNREVIEWED", "dependency_review", "coordination", "Review service dependencies.")
    elif request.dependency_review == "listed" and not request.dependencies:
        add("DEPENDENCIES_MISSING", "dependencies", "coordination", "List dependencies identified during review.")
    elif request.dependency_review == "none" and request.dependencies:
        add("DEPENDENCIES_CONFLICT", "dependencies", "coordination", "Resolve conflicting dependency declaration and list.")

    for phase in ("pre_checks", "post_checks"):
        checks = getattr(request, phase)
        if not checks:
            add("MISSING_CHECKS", phase, "validation", "Document at least one check and expected result.")
        seen: set[str] = set()
        for i, check in enumerate(checks):
            label = check.name.casefold()
            if label in seen:
                add("DUPLICATE_CHECK", f"{phase}.{i}.name", "validation", "Use distinct check names.")
            seen.add(label)
            if check.evidence_ref is None:
                add("EVIDENCE_REFERENCE_MISSING", f"{phase}.{i}.evidence_ref", "evidence",
                    "Supply a reference to supporting evidence for human review.")

    if request.rollback is None:
        add("ROLLBACK_MISSING", "rollback", "rollback", "Document a rollback or recovery plan.")
    else:
        for name in ("approach", "trigger", "owner", "recovery_target"):
            if getattr(request.rollback, name) is None:
                add("ROLLBACK_INCOMPLETE", f"rollback.{name}", "rollback", f"Document rollback {name.replace('_', ' ')}.")

    elevated = request.environment == "production" or request.impact_level == "high"
    if request.communication_plan is None:
        add("COMMUNICATION_MISSING", "communication_plan", "coordination",
            "Document stakeholder notification and escalation.", "required" if elevated else "advisory")
    if elevated:
        add("HUMAN_REVIEW_REQUIRED", "reviewer_role", "coordination",
            "Production or high-impact documentation requires independent human review.", "advisory")
    required = sum(f.level == "required" for f in findings)
    return Assessment(
        change_id=request.change_id,
        status="documentation_gaps" if required else "review_ready_documentation",
        required_gap_count=required,
        advisory_count=len(findings) - required,
        findings=tuple(findings),
    )


def assess_json(data: str | bytes) -> Assessment:
    return assess(parse_json(data))
