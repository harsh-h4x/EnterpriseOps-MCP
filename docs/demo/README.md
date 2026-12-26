# Recorded local MCP demo

![Terminal transcript showing three MCP servers and five tool calls returning the expected synthetic results](terminal.png)

[Watch the silent terminal replay (GIF)](terminal-replay.gif) · [Captured stdout](run-transcript.txt)

The still and animated replay are rendered from the actual captured stdout of the run below, not simulated GUI footage. JSON lines are visually wrapped; the plain transcript is unmodified apart from the command prompt line. Replay timing is adjusted for reading, not a benchmark.

## Reproduce

Verified on Linux x86_64, Python 3.12.16, MCP SDK 1.29.0, Pydantic 2.13.4. Repository input commit `fd3993b238b5400f4b984323373090cf8f44510e` and all three included v0.1.0 wheel SHA-256 checks matched the checked-in manifest.

From the suite root, create the virtual environment and install the dependencies and local wheels as described in the [main README](../../README.md), then run:

```sh
.venv/bin/python examples/suite_demo.py
```

For the recording, a fresh virtual environment inherited the machine's existing Python dependencies. The three verified local wheels were installed offline using pip's `--no-index --no-deps` options. The script initialized each real local stdio MCP server and exercised all five tools using the bundled synthetic examples. It returned exit code 0.

**Read the result:** ChangeBrief found no required documentation gaps but granted no approval. ContractDesk reported one invalid record and two violations, then one optional property difference. SBOMRuleLedger counted one allowed, one denied, and one unknown declared license; its policy decision was deny.

The MCP SDK produced an incomplete Pydantic field-definition warning on stderr, but tool discovery and all calls completed successfully. Only stdout is presented in the images. The demo is a local protocol smoke test, not a security certification, production approval, complete SBOM validator or legal conclusion.
