# Dependency and release evidence

This note records declared dependencies from the repository manifests, not a vulnerability scan, security certification, signed attestation or exhaustive SBOM. Recheck it against the exact release tag being evaluated.

- Manifest: [changebrief](packages/changebrief/pyproject.toml), [contractdesk](packages/contractdesk/pyproject.toml), [sbom-rule-ledger](packages/sbom-rule-ledger/pyproject.toml)
- Runtime: changebrief requires Python ≥3.11 and pydantic ≥2.11,<3; MCP is optional ≥1.29,<2. contractdesk requires Python ≥3.10, no base runtime dependencies; MCP is optional ≥1.29,<2. sbom-rule-ledger requires Python ≥3.11 and mcp ≥1.29,<2.
- Build/test environment: setuptools ≥77 across packages; wheel for changebrief/contractdesk; suite CI installs pytest ≥8,<10, MCP ≥1.29,<2, pydantic ≥2.11,<3, and build.

## Capture local dependency evidence

For each separate, already installed isolated environment, record `python --version`, `python -m pip inspect --local > installed-environment.json`, and `python -m pip check`; explicitly note optional extras installed. `docs/sbom-demo.json` and package example SBOMs are synthetic input fixtures, not software bills of materials for the suite.

Keep this output with the exact release commit, OS/architecture, runtime or compiler version, and SHA-256 hashes of distributed files. Dependency metadata can expose local installation paths; review or redact privacy-sensitive details before sharing. Keep development, build, and runtime inventories distinct. An empty third-party package list does not eliminate risks from the language runtime, operating system, build tools, or CI actions.

## Release review checklist

- Review intended dependency changes and their licenses against the exact manifest/lock file.
- Test an isolated clean environment with synthetic fixtures before distributing a changed version.
- Compare package and artifact SHA-256 values against a separately trusted release source; hashes alone do not prove publisher authenticity.
- Retain a machine-readable dependency inventory for each platform and distribution artifact. Do not call it a complete SBOM unless its format, scope, relationships and coverage have been validated.
- Record any real signing or provenance verification separately; do not describe unsigned release hashes as attestations.
- Follow [SECURITY.md](SECURITY.md) for private security reports. Never include customer data, credentials, or undisclosed vulnerability details in a public issue.

These notes do not change CI workflows, access permissions, repository settings, or publication authority.
