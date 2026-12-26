"""Local MCP stdio entry point; accepts bounded JSON data, never paths or URLs."""
from typing import Annotated, Any

from .core import Assessment, ChangeRequest, InputError, MAX_INPUT_BYTES, assess_json


def main() -> None:
    try:
        from mcp.server.fastmcp import FastMCP
        from mcp.types import ToolAnnotations
        from pydantic import Field
    except ImportError:
        raise SystemExit("Install changebrief-mcp[mcp] to use the MCP server.") from None

    server = FastMCP("ChangeBrief", instructions=(
        "Assess supplied change-request documentation only. "
        "Never approve or execute a change; evidence references are not verified."
    ))
    hints = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)

    @server.tool(annotations=hints, structured_output=True)
    def assess_change(request_json: Annotated[str, Field(max_length=MAX_INPUT_BYTES)]) -> Assessment:
        """Assess user-supplied version 1.0 JSON text. No file, shell, or network access."""
        try:
            return assess_json(request_json)
        except InputError:
            raise ValueError("Invalid or oversized change-request JSON") from None

    @server.tool(annotations=hints, structured_output=True)
    def change_request_schema() -> dict[str, Any]:
        """Return the version 1.0 input JSON Schema for constructing a request."""
        return ChangeRequest.model_json_schema()

    server.run(transport="stdio")


if __name__ == "__main__":
    main()
