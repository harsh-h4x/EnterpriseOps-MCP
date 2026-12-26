# ChangeBrief

<!-- mcp-name: io.github.harsh-h4x/changebrief -->

![ChangeBrief logo](assets/logo.svg)

**Local documentation readiness assessor for IT change reviews.**

Change requests can stall when service scope, expected checks, rollback details,
or review evidence are missing. ChangeBrief evaluates a supplied JSON request
against a fixed, versioned checklist and returns machine-readable findings.
It is a preview utility for human review, not an approval system or an
enterprise certification.

## Installation and demonstration

Python 3.11+; install from the wheel or repository source:

```sh
python -m pip install ./changebrief_mcp-0.1.0-py3-none-any.whl
changebrief assess examples/incomplete.json
changebrief assess examples/reviewable.json
changebrief schema input
changebrief schema output
```

The first fictional example reports documentation gaps (exit 1). The second
reports `review_ready_documentation` (exit 0). Both set
`approval_granted: false`. Invalid/unreadable input exits 2. JSON output is
written to stdout; invalid input errors to stderr. The command also accepts
JSON on stdin with `changebrief assess -`.

Example summary (abridged from the full structured report):

```json
{
  "schema_version": "1.0",
  "policy_version": "1.0",
  "change_id": "DEMO-0002",
  "status": "review_ready_documentation",
  "approval_granted": false,
  "required_gap_count": 0,
  "advisory_count": 0
}
```

## Library

```python
from changebrief import assess_json
result = assess_json('{"schema_version":"1.0","change_id":"DEMO-42"}')
print(result.model_dump_json(indent=2))
```

## MCP stdio

Install with the optional official MCP Python SDK:

```sh
python -m pip install '.[mcp]'
changebrief-mcp
```

Configure a trusted MCP client with a local executable command and no arguments.
For example, a host accepting an `mcpServers` configuration:

```json
{"mcpServers":{"changebrief":{"command":"changebrief-mcp","args":[]}}}
```

Use an absolute executable path when the client has a different PATH.
Tools:

- `change_request_schema`: returns input schema.
- `assess_change`: accepts `request_json`, a JSON string, not a path or URL.
  Returns structured versioned report with deterministic finding codes,
  fields, categories, levels, counts and false approval flag.

The actual SDK uses stdio transport. No HTTP server, network access, credentials,
repository scanning, or production change action is provided by our tools.
The MCP SDK itself handles transport parsing; isolate the server and constrain
resources at the host level for clients you do not trust.

## Contract and scope

Input schema 1.0 requires an identifier of at most 64 safe ASCII characters and
exact version. Unknown fields, duplicate JSON keys, invalid UTF-8, nonfinite
numbers, excessive nesting and inputs larger than 64 KiB are rejected. Lists
and string fields are constrained. Missing descriptive fields are reported as
gaps rather than silently defaulting to “approved.” Empty or whitespace-only
strings are invalid. The Python library provides a typed `ChangeRequest`
and `assess`; use `assess_json` for untrusted serialized input.

The fixed policy checks documentation of scope, ownership, environment,
impact, window, risk, dependency review, pre/post checks and evidence
references, rollback approach/trigger/owner/target, and reviewer role.
A stakeholder communication plan is required for production/high-impact
requests, advisory otherwise. Human review is always required; production/high
impact reports include an additional reminder.

Evidence references are opaque text. They are **not** opened, checked, or
trusted. A complete form can still describe an unsafe, unauthorized or
incorrect operation. No real access or approval is inferred. The output is
not a substitute for your organization's policy, human review, or technical
verification. Avoid entering secrets or personal data. We do not echo arbitrary
supplied prose in findings; the change identifier is returned.

## Development

```sh
python -m pip install '.[test]'
python -m pytest -q
python -m pip wheel --no-deps . -w dist
```

CI tests Python 3.11 and 3.12 on Linux and Windows and smoke-tests a wheel.
MCP implementation uses the [official Python SDK](https://github.com/modelcontextprotocol/python-sdk).
All examples are synthetic. AI-assisted initial implementation, submitted for
owner review. MIT licensed.
