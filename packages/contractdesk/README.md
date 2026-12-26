# ContractDesk

<!-- mcp-name: io.github.harsh-h4x/contractdesk -->

![ContractDesk logo](assets/mark.svg)

**Bounded local JSON contract validation and structural drift review.** ContractDesk works with explicit user-supplied records for CI, data operations and MCP integration assistants. It is a preview, not a production certification or replacement for a full JSON Schema validator.

## Quick start

Python 3.10+. Install locally with `python -m pip install .` or the built wheel. Optional MCP v1 SDK support: `python -m pip install '.[mcp]'`.

```sh
contractdesk validate --contract examples/contract.json --records examples/records.json
contractdesk diff --before examples/contract.json --after examples/contract-next.json
```

[Captured synthetic demo output](docs/demo-output.txt). The fictional batch has two records, one invalid, and two violations. The second command reports one optional property added. Output is JSON on stdout. Exit 0 = valid/unchanged; 1 = invalid records/changes; 2 = invalid input. Python API: `validate(contract_json_text, records_json_text)` and `diff(before_json_text, after_json_text)`.

## Contract subset

A node specifies one exact `type`: object, array, string, number, integer, boolean, null. Object nodes may specify `properties`, `required` (subset of declared keys; default []) and `additionalProperties` (boolean; default false). Array nodes require an `items` schema. Scalar nodes accept only type. Unknown keywords are rejected, not silently ignored. This is not standard JSON Schema; no references, regex, coercion, enum, default values, formats or remote schemas. Integer means an integer token, not 1.0; booleans distinct.

The input batch is an outer JSON array. Paths in output are arrays: [] is the root; strings name declared contract properties; null denotes all elements of an array. Unknown keys are counted at their containing object, not enumerated. Error counts aggregate per declared path and code; the first 32 buckets are shown plus omitted-bucket count. Violations can exceed invalid-record count. Structural diff reports explicit changes, not a semantic compatibility proof.

## MCP

Run `contractdesk-mcp` for stdio. Example MCP host setup:

```json
{"mcpServers":{"contractdesk":{"command":"contractdesk-mcp","args":[]}}}
```

Tools `validate_records(contract_json, records_json)` and `diff_contracts(before_json, after_json)` take JSON text, not paths. Both are read-only, closed-world tools. SDK v1 may return JSON as a text content block. No automatic file reads, writes, remote queries, tokens, telemetry, shell execution or model calls. The host may log its own traffic. Record values and unknown field names are not included in diagnostics, but declared property names can be sensitive; avoid putting sensitive names in contracts. The MCP SDK parses its outer envelope before these input limits, so use an authorized trusted host with process/resource bounds.

## Limits and tests

Contract 65,536 bytes; records 524,288 bytes; schema ≤256 nodes and depth 12; data ≤50,000 nodes and depth 24; batch ≤1,000 records; property name length ≤64; ≤32 diagnostic buckets. Duplicate keys, malformed JSON, nonfinite numbers and unsupported contract keywords rejected. CLI reads bounded bytes from explicitly named local files under the user's control. Do not send real or private records to unauthorized agent hosts.

`python -m unittest discover -s tests -v` (install project first). Tests cover aggregation, strict matching, structural bounds, deterministic output, file-backed CLI and actual MCP stdio client calls. Synthetic examples only. MIT license; AI-assisted initial implementation.
