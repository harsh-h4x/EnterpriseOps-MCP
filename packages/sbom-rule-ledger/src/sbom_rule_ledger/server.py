from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from .core import analyze, InputError

mcp=FastMCP("SBOMRuleLedger")

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
def summarize_licenses(sbom_json: str, policy_json: str) -> dict:
    """Classify supplied SPDX/CycloneDX JSON using the supplied policy; counts only. No file paths, network or legal assessment."""
    try:
        return analyze(sbom_json, policy_json, include_rows=False)
    except InputError as exc:
        return {"error": str(exc)}

def main():
    mcp.run(transport="stdio")
