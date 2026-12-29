<div align="center"><img src="assets/enterpriseops-banner.svg" alt="EnterpriseOps: read-only decision support" width="100%"></div>

# EnterpriseOps MCP Suite

[![CI](https://github.com/harsh-h4x/EnterpriseOps-MCP/actions/workflows/ci.yml/badge.svg)](https://github.com/harsh-h4x/EnterpriseOps-MCP/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/harsh-h4x/EnterpriseOps-MCP?include_prereleases)](https://github.com/harsh-h4x/EnterpriseOps-MCP/releases) [![M8ven verification status](https://m8ven.ai/badge/mcp/harsh-h4x/enterpriseops-mcp?variant=verified)](https://m8ven.ai/mcp/harsh-h4x/enterpriseops-mcp?s=readme)

Three Python libraries for reviewing IT change requests, JSON contracts and declared software licenses. Each includes a command-line interface and local stdio MCP server. Run the supplied synthetic examples without a hosted service, production access or cloud credentials; no autonomous actions.

| Tool | Job it solves | MCP capabilities |
|---|---|---|
| [ChangeBrief](packages/changebrief) | Review change-request documentation for missing checks, rollback details and ownership. | Schema, assessment |
| [ContractDesk](packages/contractdesk) | Validate supplied JSON records and review structural contract drift without exposing record values. | Validation, diff |
| [SBOMRuleLedger](packages/sbom-rule-ledger) | Summarize declared software licenses against explicit allow/deny rules, flag uncertainty. | License counts and decision |

For enterprise adoption, a human owns every actual change, contract approval and license judgment. These tools report evidence gaps and bounded results; they do not certify compliance or grant authorization.

## Local install (Python 3.11+ recommended for the full suite)

Download this distribution, extract it and create an environment:

```sh
python -m venv .venv
.venv/bin/python -m pip install "mcp>=1.29,<2" "pydantic>=2.11,<3"
.venv/bin/python -m pip install wheels/*.whl
.venv/bin/python examples/suite_demo.py
```

Windows PowerShell: use `py -m venv .venv`, replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`, and give pip the three wheel filenames individually. Installation of dependencies may need internet; server runtime is local. Each package has its own README and source directory. No official registry release is claimed for these three new packages.

## Try the workflow

- Assess a fictional request; missing information prevents a documentation-ready result, and even a complete result always has `approval_granted:false`.
- Validate a fictional record batch: two records, one invalid record, two violations. Diff the next contract: one optional field.
- Review supplied synthetic CycloneDX inventory: one allowed, one denied, one unknown. Unknown requires review.

[Actual MCP transcript](docs/mcp-demo.txt) records a local Python 3.12/MCP SDK 1.29 test of all five tools after installing the three wheels. Independent installed-wheel test totals: ChangeBrief 38, ContractDesk 10, SBOMRuleLedger 12. [Hosted CI](https://github.com/harsh-h4x/EnterpriseOps-MCP/actions/runs/51984189463) passed all four Linux/Windows Python 3.11/3.12 jobs, including the real MCP demo. Native Windows testing beyond hosted CI has not been independently verified.

## See the actual demo

![Captured terminal output demonstrating all three installed MCP servers and five tools on synthetic fixtures](docs/demo/terminal.png)

[Silent terminal replay (GIF)](docs/demo/terminal-replay.gif) · [Reproduce the recorded run and review its limitations](docs/demo/README.md). Both visuals are rendered from actual captured stdout, not live GUI footage.

## Skill packages

The independent skills under `skills/` each contain root SKILL.md, installation directions, an MCP config template, MIT license and the corresponding pure-Python wheel. They are distributed as free portable skills; marketplace listing and acceptance have not been verified. User-configured agents retain control over what is sent to a model provider.

## Registry readiness

[Review the three MCP Registry metadata drafts and publishing prerequisites](docs/MCP_REGISTRY.md). No official listing or automatic PyPI installation is claimed.

## Security boundaries

- MCP handlers take explicit bounded JSON text, never filesystem paths or URLs.
- The CLI reads only explicit local inputs; use regular files under your control.
- Outputs are deterministic and designed to minimize unnecessary data exposure, not to guarantee private processing. Do not supply secret or sensitive data to an agent.
- No network scanning, remote access, remediation, shell execution, remote tool calls, or changes to production.
- These are MIT-licensed early previews, not enterprise-certified products. Development used AI assistance. Independent operational validation is still outstanding.

**Verification checked 29 December 2026:** [4/4 CI jobs passed](https://github.com/harsh-h4x/EnterpriseOps-MCP/actions/runs/52415655934) for Linux and Windows Python 3.11/3.12 wheel installation and MCP demo jobs. This records the tested revision, not a new production-readiness certification.
