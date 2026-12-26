# Install contractdesk-mcp v0.1.0 locally
This distribution includes a pure Python wheel built and locally tested in Python 3.12. Python 3.11 is recommended. No official package index or marketplace publication is claimed.

Create a dedicated virtual environment and install its dependencies and included wheel:
```sh
python -m venv .venv
.venv/bin/python -m pip install "mcp>=1.29,<2" "pydantic>=2.11,<3"
.venv/bin/python -m pip install wheels/contractdesk_mcp-0.1.0-py3-none-any.whl
```
On Windows, use `py -m venv .venv` and `.\.venv\Scripts\python.exe`.
Wheel SHA-256: `6496591dd5e9254e315d380c12071e4ef2f6ef68554f10bd5d2bdd4d7cd0eb5b`. Keep the original license. The server is an SDK v1 local stdio executable; replace the example path to `contractdesk-mcp` with its real absolute path (on Windows use the .exe under Scripts). Copy the MCP config into a compatible trusted agent host; inspect discovered tools. Other hosts use different configuration shapes. Dependency installation may require network access; the MCP tools themselves make no network requests.
Review package limitations in the suite README. The host controls data transmission; never supply credentials or restricted records. This is an early preview, not a certification or authorization engine.
