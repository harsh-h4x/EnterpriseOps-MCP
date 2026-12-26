"""Bounded, deterministic validation of explicit local JSON contracts."""
from __future__ import annotations

from collections import Counter
import argparse
import json
import math
import os
import stat
import sys

MAX_CONTRACT_BYTES = 65536
MAX_RECORD_BYTES = 524288
MAX_SCHEMA_DEPTH = 12
MAX_DATA_DEPTH = 24
MAX_SCHEMA_NODES = 256
MAX_DATA_NODES = 50000
MAX_RECORDS = 1000
MAX_BUCKETS = 32
TYPES = {"object", "array", "string", "number", "integer", "boolean", "null"}


class ContractError(ValueError):
    """The provided input cannot be processed under the contract limits."""


def _reject(_):
    raise ContractError("Invalid JSON number")


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError("Duplicate JSON key")
        result[key] = value
    return result


def _load(text, limit):
    if not isinstance(text, str):
        raise ContractError("Expected JSON text")
    try:
        if len(text) > limit or len(text.encode("utf-8")) > limit:
            raise ContractError("Input exceeds byte limit")
        value = json.loads(text, object_pairs_hook=_object, parse_constant=_reject)
    except (UnicodeError, json.JSONDecodeError, RecursionError, OverflowError) as exc:
        raise ContractError("Invalid or excessively nested JSON") from None
    except ValueError as exc:
        if isinstance(exc, ContractError):
            raise
        raise ContractError("Invalid JSON number") from None
    return value


def _bounded_data(value):
    stack = [(value, 0)]
    count = 0
    while stack:
        item, depth = stack.pop()
        count += 1
        if count > MAX_DATA_NODES or depth > MAX_DATA_DEPTH:
            raise ContractError("Data exceeds structure limit")
        if isinstance(item, float) and not math.isfinite(item):
            raise ContractError("Non-finite JSON number")
        if isinstance(item, dict):
            stack.extend((v, depth + 1) for v in item.values())
        elif isinstance(item, list):
            stack.extend((v, depth + 1) for v in item)


def _schema(value):
    n = 0

    def visit(node, depth):
        nonlocal n
        n += 1
        if n > MAX_SCHEMA_NODES or depth > MAX_SCHEMA_DEPTH:
            raise ContractError("Contract exceeds structure limit")
        if not isinstance(node, dict):
            raise ContractError("Contract node must be an object")
        kind = node.get("type")
        if not isinstance(kind, str) or kind not in TYPES:
            raise ContractError("Unsupported contract type")
        if kind == "object":
            if set(node) - {"type", "properties", "required", "additionalProperties"}:
                raise ContractError("Unsupported contract keyword")
            props = node.get("properties", {})
            required = node.get("required", [])
            extra = node.get("additionalProperties", False)
            if not isinstance(props, dict) or any(
                not k or len(k) > 64 or any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF for c in k)
                for k in props
            ):
                raise ContractError("Invalid contract property name")
            if not isinstance(required, list) or any(not isinstance(k, str) for k in required):
                raise ContractError("Invalid required list")
            if len(set(required)) != len(required) or not set(required) <= set(props):
                raise ContractError("Invalid required list")
            if type(extra) is not bool:
                raise ContractError("additionalProperties must be boolean")
            return {"type":kind, "properties":{k:visit(v, depth+1) for k,v in sorted(props.items())},
                    "required":sorted(required), "additionalProperties":extra}
        if kind == "array":
            if set(node) != {"type","items"}:
                raise ContractError("Array contract requires only type and items")
            return {"type":kind, "items":visit(node["items"], depth+1)}
        if set(node) != {"type"}:
            raise ContractError("Unsupported contract keyword")
        return {"type":kind}

    return visit(value, 0)


def parse_contract(text):
    return _schema(_load(text, MAX_CONTRACT_BYTES))


def _matches(kind, value):
    return {"object":type(value) is dict, "array":type(value) is list,
            "string":type(value) is str, "number":type(value) in (int,float),
            "integer":type(value) is int, "boolean":type(value) is bool,
            "null":value is None}[kind]


def _report(counter):
    ordered = sorted(counter.items(), key=lambda kv: (json.dumps(kv[0][0], ensure_ascii=True), kv[0][1]))
    return {"violations":sum(counter.values()),
            "errors":[{"path":list(path), "code":code, "count":count}
                      for (path,code),count in ordered[:MAX_BUCKETS]],
            "omitted_buckets":max(0,len(ordered)-MAX_BUCKETS)}


def validate(contract_json, records_json):
    """Validate a JSON array of records; aggregate only contract paths and error codes."""
    schema = parse_contract(contract_json)
    records = _load(records_json, MAX_RECORD_BYTES)
    _bounded_data(records)
    if not isinstance(records, list) or len(records) > MAX_RECORDS:
        raise ContractError("Records must be an array within record limit")
    counts = Counter()

    def check(node, value, path):
        kind = node["type"]
        if not _matches(kind, value):
            counts[path, "type_mismatch"] += 1
            return
        if kind == "object":
            props = node["properties"]
            for key in node["required"]:
                if key not in value:
                    counts[path + (key,), "missing_required"] += 1
            if not node["additionalProperties"]:
                unknown = len(value.keys() - props.keys())
                if unknown:
                    counts[path, "unknown_property"] += unknown
            for k,p in props.items():
                if k in value:
                    check(p, value[k], path+(k,))
        elif kind == "array":
            for item in value:
                check(node["items"], item, path+(None,))

    invalid = 0
    for item in records:
        before = sum(counts.values())
        check(schema, item, ())
        invalid += sum(counts.values()) > before
    return {"records":len(records), "invalid_records":invalid, **_report(counts)}


def diff(before_json, after_json):
    """Compare two explicit contracts; structural changes, not a compatibility proof."""
    a, b = parse_contract(before_json), parse_contract(after_json)
    counts = Counter()

    def add(path, code):
        counts[path, code] += 1

    def compare(old, new, path):
        kind = old["type"]
        if kind != new["type"]:
            add(path,"type_changed")
            return
        if kind == "array":
            compare(old["items"],new["items"],path+(None,))
        if kind != "object":
            return
        op,np = old["properties"],new["properties"]
        if old["additionalProperties"] != new["additionalProperties"]:
            add(path, "unknown_keys_allowed" if new["additionalProperties"] else "unknown_keys_disallowed")
        for k in sorted(op.keys() - np.keys()):
            add(path+(k,), "property_removed")
        for k in sorted(np.keys() - op.keys()):
            add(path+(k,), "property_added_required" if k in new["required"] else "property_added_optional")
        for k in sorted(op.keys() & np.keys()):
            if (k in old["required"]) != (k in new["required"]):
                add(path+(k,), "required_added" if k in new["required"] else "required_removed")
            compare(op[k],np[k],path+(k,))

    compare(a,b,())
    result = _report(counts)
    return {"changes":result["violations"], "entries":result["errors"], "omitted_buckets":result["omitted_buckets"]}


def _read(path, limit):
    try:
        if not os.path.isfile(path):
            raise ContractError("Expected a regular UTF-8 file")
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as handle:
            if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                raise ContractError("Expected a regular UTF-8 file")
            raw=handle.read(limit+1)
        if len(raw)>limit:
            raise ContractError("Input exceeds byte limit")
        return raw.decode("utf-8")
    except (OSError, UnicodeError):
        raise ContractError("Cannot read UTF-8 input") from None


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("validate")
    p.add_argument("--contract",required=True)
    p.add_argument("--records",required=True)
    p=sub.add_parser("diff")
    p.add_argument("--before",required=True)
    p.add_argument("--after",required=True)
    arg=parser.parse_args(argv)
    try:
        if arg.command=="validate":
            result=validate(_read(arg.contract,MAX_CONTRACT_BYTES),_read(arg.records,MAX_RECORD_BYTES))
            code=1 if result["invalid_records"] else 0
        else:
            result=diff(_read(arg.before,MAX_CONTRACT_BYTES),_read(arg.after,MAX_CONTRACT_BYTES))
            code=1 if result["changes"] else 0
        print(json.dumps(result,ensure_ascii=True,sort_keys=True))
        return code
    except ContractError as exc:
        print(json.dumps({"error":str(exc)}),file=sys.stderr)
        return 2


def make_server():
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations

    server=FastMCP("ContractDesk")
    hints=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)

    @server.tool(annotations=hints)
    def validate_records(contract_json:str,records_json:str)->dict:
        """Validate explicitly supplied JSON text with the bounded ContractDesk schema subset."""
        try:
            return validate(contract_json,records_json)
        except ContractError as exc:
            return {"error":str(exc)}

    @server.tool(annotations=hints)
    def diff_contracts(before_json:str,after_json:str)->dict:
        """Compare two supplied contract JSON texts; return structural changes only."""
        try:
            return diff(before_json,after_json)
        except ContractError as exc:
            return {"error":str(exc)}

    return server


def mcp_main():
    make_server().run(transport="stdio")


if __name__=="__main__":
    sys.exit(main())
