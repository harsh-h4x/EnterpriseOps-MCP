# SBOMRuleLedger

<!-- mcp-name: io.github.harsh-h4x/sbom-rule-ledger -->

A small read-only license inventory helper for enterprise release reviews. Normalize user-supplied SPDX 2.2/2.3 or CycloneDX 1.4–1.6 JSON inventories into deterministic policy results. No SBOM generation, scanning, fetch, dependency resolution, URL access, execution, authentication or legal advice. Not a certified enterprise product.

## CLI and library

Install a reviewed wheel locally with Python 3.11+. From a source checkout use the bundled synthetic examples:

```sh
sbom-rule-ledger examples/cyclonedx.json examples/policy.json --summary
```

The expected result is allow=1, deny=1, unknown=1. CLI exit 0 means all observed rows allowed, 1 means any deny or unknown, 2 means invalid input. Omit --summary for row names, versions, source-order indexes, and simple ID evidence. Review privacy before sharing.

```python
from sbom_rule_ledger import analyze
report = analyze('{"spdxVersion":"SPDX-2.3","packages":[{"name":"demo","versionInfo":"1","licenseDeclared":"MIT"}]}','{"allow":["MIT"],"deny":[]}')
assert report["decision"] == "allow"
```

## MCP (local stdio)

In a host supporting MCP stdio, configure launch command `sbom-rule-ledger-mcp` from the installed environment. Call `summarize_licenses` with two JSON strings: `sbom_json` and `policy_json`. Example:

```json
{"sbom_json":"{\"spdxVersion\":\"SPDX-2.3\",\"packages\":[{\"name\":\"demo\",\"versionInfo\":\"1\",\"licenseDeclared\":\"MIT\"}]}","policy_json":"{\"allow\":[\"MIT\"],\"deny\":[]}"}
```

The MCP result is count-only, no component identifiers; explicit invalid input yields an error object, never a permit. A host should treat errors and unknown as review gates, not approvals. No paths or URLs accepted by the tool. The library and CLI work offline; the CLI only reads its two explicit inputs.

## Conservative scope and limitations

Exact case-sensitive simple tokens are compared against the user-supplied allow/deny arrays, not a canonical SPDX license database. Complex expressions (AND, OR, WITH, parentheses), custom references, missing data and unrecognized IDs are unknown unless another *separate simple evidence field* matches a denial. A denied simple ID takes precedence; any missing/unsupported evidence otherwise blocks allowance. For SPDX both present declared/concluded fields are considered. For CycloneDX every license choice is considered; nested components inside the components inventory are included. No inference from license text, name-only choices, metadata root component, services, files or dependency relationships. No complete schema validation or legal compatibility judgment. Empty package lists, duplicate JSON keys, ambiguous formats and malformed roots fail.

Limits: 1 MiB each JSON input, 1000 component rows, depth 20, 100k JSON nodes, 128 allow and deny entries in each array, identity fields 256 characters. No partial successful results on overflow. This is a policy comparison of stated inventory records, not proof of accuracy, completeness, safety, entitlement or compliance.

Synthetic fixtures only. Tests are run locally or by CI; supported platforms require evidence. AI-assisted draft and implementation; review before production use.
