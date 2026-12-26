from __future__ import annotations
import json
import re
from collections import Counter
from typing import Any

MAX_BYTES = 1_048_576
MAX_ROWS = 1000
MAX_DEPTH = 20
MAX_TEXT = 256
MAX_POLICY = 128
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]{0,127}\Z")

class InputError(ValueError):
    pass

def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("duplicate JSON key")
        result[key] = value
    return result

def _reject_constant(_):
    raise InputError("non-finite JSON number")

def parse_json(raw: str | bytes) -> dict:
    if not isinstance(raw, (str, bytes)):
        raise InputError("expected JSON text")
    try:
        if len(raw) > MAX_BYTES or (isinstance(raw, str) and len(raw.encode("utf-8")) > MAX_BYTES):
            raise InputError("JSON exceeds 1 MiB")
        doc = json.loads(raw, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except (ValueError, UnicodeError, RecursionError) as exc:
        if isinstance(exc, InputError):
            raise
        raise InputError("invalid or excessively nested JSON") from None
    if not isinstance(doc, dict):
        raise InputError("JSON root must be an object")
    stack = [(doc, 0)]
    count = 0
    while stack:
        item, depth = stack.pop()
        count += 1
        if depth > MAX_DEPTH or count > 100000:
            raise InputError("JSON structural limit exceeded")
        if isinstance(item, dict):
            stack.extend((v, depth + 1) for v in item.values())
        elif isinstance(item, list):
            stack.extend((v, depth + 1) for v in item)
    return doc

def _token(value):
    return (isinstance(value, str) and TOKEN.fullmatch(value)
            and value not in {"NONE", "NOASSERTION", "AND", "OR", "WITH"}
            and not value.startswith(("LicenseRef-", "DocumentRef-")))

def _policy(doc):
    if set(doc) != {"allow", "deny"}:
        raise InputError("policy must have exactly allow and deny arrays")
    result=[]
    for key in ("allow", "deny"):
        items = doc[key]
        if not isinstance(items, list) or len(items) > MAX_POLICY or any(not _token(i) for i in items):
            raise InputError("policy entries must be bounded single license IDs")
        result.append(set(items))
    if result[0] & result[1]:
        raise InputError("conflicting policy entries")
    return result

def _text(value):
    if not isinstance(value, str) or not value or len(value) > MAX_TEXT or any(ord(c)<32 or ord(c)==127 for c in value):
        return None
    return value

def _spdx(row):
    values=[]
    for key in ("licenseDeclared", "licenseConcluded"):
        if key in row:
            values.append(row[key])
    return values

def _cdx(row):
    choices=row.get("licenses", [])
    if not isinstance(choices, list) or len(choices)>MAX_POLICY:
        return [None]
    values=[]
    for entry in choices:
        if not isinstance(entry, dict):
            values.append(None)
        elif "expression" in entry and "license" not in entry:
            values.append(entry["expression"])
        elif "license" in entry and "expression" not in entry and isinstance(entry["license"], dict):
            values.append(entry["license"].get("id"))
        else:
            values.append(None)
    return values

def analyze(sbom_json: str | bytes, policy_json: str | bytes, *, include_rows: bool=True) -> dict[str, Any]:
    """Inspect only supplied JSON text. No path, URL or environment lookup."""
    doc = parse_json(sbom_json)
    allowed, denied = _policy(parse_json(policy_json))
    if doc.get("spdxVersion") in ("SPDX-2.2", "SPDX-2.3") and "bomFormat" not in doc:
        format_name = "SPDX-2.x"
        roots = doc.get("packages")
        extractor = _spdx
        version_key = "versionInfo"
    elif doc.get("bomFormat") == "CycloneDX" and doc.get("specVersion") in ("1.4","1.5","1.6") and "spdxVersion" not in doc:
        format_name = "CycloneDX"
        roots = doc.get("components")
        extractor = _cdx
        version_key = "version"
    else:
        raise InputError("unsupported or ambiguous document format")
    if not isinstance(roots, list) or not roots:
        raise InputError("empty or missing package/component inventory")
    if len(roots) > MAX_ROWS:
        raise InputError("component limit exceeded")
    pending = list(reversed(roots))
    result=[]
    counts=Counter()
    while pending:
        if len(result)>=MAX_ROWS:
            raise InputError("component limit exceeded")
        row=pending.pop()
        if not isinstance(row, dict):
            raise InputError("component must be an object")
        if format_name == "CycloneDX" and "components" in row:
            nested=row["components"]
            if not isinstance(nested,list) or len(nested)+len(pending)+len(result)+1>MAX_ROWS:
                raise InputError("invalid nested component inventory or component limit exceeded")
            pending.extend(reversed(nested))
        evidence=extractor(row)
        ids=sorted({v for v in evidence if _token(v)})
        unsupported=not evidence or any(not _token(v) for v in evidence)
        name=_text(row.get("name"))
        version=_text(row.get(version_key))
        if any(v in denied for v in ids):
            decision,reason="deny","explicit_denial"
        elif unsupported:
            decision,reason="unknown","missing_or_unsupported_license"
        elif any(v not in allowed for v in ids):
            decision,reason="unknown","not_in_policy"
        elif not name or not version:
            decision,reason="unknown","missing_or_invalid_identity"
        else:
            decision,reason="allow","all_supplied_simple_ids_allowed"
        counts[decision]+=1
        result.append({"index":len(result)+1,"name":name,"version":version,"license_ids":ids,"decision":decision,"reason":reason})
    report={"schema_version":1,"format":format_name,"counts":{k:counts[k] for k in ("allow","deny","unknown")},"total":len(result),"decision":"deny" if counts["deny"] else ("unknown" if counts["unknown"] else "allow"),"warning":"User-supplied claims only; not legal advice or complete SBOM validation."}
    if include_rows:
        report["rows"]=result
    return report
