# Install sbom-rule-ledger v0.1.0 locally
This distribution includes a pure Python wheel built and locally tested in Python 3.12. Python 3.11 is recommended. No official package index or marketplace publication is claimed.

Create a dedicated virtual environment and install its dependencies and included wheel:
```sh
python -m venv .venv
.venv/bin/python -m pip install "mcp>=1.29,<2" "pydantic>=2.11,<3"
.venv/bin/python -m pip install wheels/sbom_rule_ledger-0.1.0-py3-none-any.whl
```
On Windows, use `py -m venv .venv` and `.\.venv\Scripts\python.exe`.
Wheel SHA-256: `8026c7d3dcfb661123b4d986d86ab88ded055cb94d9d558becce8e20bb9d5ad6`. Keep the original license. The server is an SDK v1 local stdio executable; replace the example path to `sbom-rule-ledger-mcp` with its real absolute path (on Windows use the .exe under Scripts). Copy the MCP config into a compatible trusted agent host; inspect discovered tools. Other hosts use different configuration shapes. Dependency installation may require network access; the MCP tools themselves make no network requests.
Review package limitations in the suite README. The host controls data transmission; never supply credentials or restricted records. This is an early preview, not a certification or authorization engine.
