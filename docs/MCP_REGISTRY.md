# Official MCP Registry readiness

**Three manual-installation metadata drafts, not published.** These independent Python/MCP previews already have a public [GitHub release v0.1.0](https://github.com/harsh-h4x/EnterpriseOps-MCP/releases/tag/v0.1.0) and [actual offline MCP stdio demonstration](demo/README.md). No official MCP Registry or PyPI listing is claimed for the suite's three new packages.

| Tool | Proposed personal namespace | PyPI package name from pyproject | Local stdio executable | Metadata draft |
| --- | --- | --- | --- | --- |
| ChangeBrief | `io.github.harsh-h4x/changebrief` | `changebrief-mcp` | `changebrief-mcp` | [server.json](../packages/changebrief/server.json) |
| ContractDesk | `io.github.harsh-h4x/contractdesk` | `contractdesk-mcp` | `contractdesk-mcp` | [server.json](../packages/contractdesk/server.json) |
| SBOMRuleLedger | `io.github.harsh-h4x/sbom-rule-ledger` | `sbom-rule-ledger` | `sbom-rule-ledger-mcp` | [server.json](../packages/sbom-rule-ledger/server.json) |

December 26, 2026: the official registry's public searches returned HTTP 200 with zero records for all three proposed names. That does not reserve them. The manifests were checked with Draft 7 against the official live [pinned schema](https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json), including format constraints. All three public, tag-specific installation guides exist. These checks are not submission validation or package ownership verification.

The official [registry requirements](https://github.com/modelcontextprotocol/registry/blob/main/docs/reference/server-json/official-registry-requirements.md) permit a manual-installation entry containing an HTTPS website URL and no package or remote endpoint. These drafts use that form only; no PyPI package declarations or invented remote URLs. The public PyPI indexes could not be confirmed for the three names, so they should remain treated as unpublished or unknown, not available.

## Next steps for an authorized maintainer

1. Review the published GitHub release, the three manifests and [registry terms](https://modelcontextprotocol.io/registry/terms-of-service). Public registry metadata is dedicated under CC0; the underlying software remains MIT licensed.
2. Follow the [official publisher CLI quickstart](https://modelcontextprotocol.io/registry/quickstart). From each package directory, run `mcp-publisher validate server.json` to recheck the draft. Do not publish a draft without the owner's review.
3. A future PyPI-backed entry requires a verified published version, exact package name, version, stdio transport and package-specific ownership checks. Each source README now contains its intended `mcp-name:` ownership-verification marker; existing v0.1.0 release wheels are unchanged. Build and test a fresh release, verify the marker in the actual public package metadata, and only then add its matching PyPI package declaration.
4. Once the owner explicitly approves a specific public submission and accepts terms, the owner personally authenticates through the supported GitHub device login (`mcp-publisher login github`) and follows the official publication steps. Never put tokens, device codes or credentials in a repository or chat.
5. Verify the exact matching name/version in the registry before reporting publication.

Read-only registry lookups: [ChangeBrief](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.harsh-h4x%2Fchangebrief) · [ContractDesk](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.harsh-h4x%2Fcontractdesk) · [SBOMRuleLedger](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.harsh-h4x%2Fsbom-rule-ledger)

No registry authentication, package publication, terms acceptance, OAuth permission change or workflow change was performed. The tools remain local, read-only and synthetic-first. A listing is not certification or legal approval.
