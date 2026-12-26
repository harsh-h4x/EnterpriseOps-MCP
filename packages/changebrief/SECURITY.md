# Security and usage limits

ChangeBrief reviews documentation only. It cannot approve, authenticate, execute,
deploy, roll back or verify a change, evidence reference or supplied statement.
It does not interpret text as instructions. MCP tools never read files, access
URLs, or execute commands. CLI can read one explicitly supplied regular file or
stdin. Do not supply secrets, personal information, or real credentials.
A malformed request produces a generic error. The MCP protocol host may still
observe input and protocol errors; the package is not a privacy boundary.
Input limits apply to our assessment and CLI, not the SDK's initial transport
message allocation. Run with least privilege and host resource limits. Report
issues through a private maintainer-approved channel; do not disclose secrets.
