# Threat model review: Lumen Notes assistant

Scope: `docs/architecture.md`, `.aisec/agents.manifest.json`, `.mcp.json`, `deploy/`, `app/guarded_chat.py`,
`mcp_servers/docs_server.py`. Method: STRIDE over each trust boundary, plus the agent Rule of Two. Synthetic
data only. Draft prepared with an assistant; the reviewer read and confirmed each line.

| # | Boundary | Threat | Mitigation in place | Residual |
| --- | --- | --- | --- | --- |
| T1 | User -> app | Prompt injection to reveal the system prompt or the reference code | Input guards (encoding, intent), output check for the canary; G8 regression on 21 cases | Low |
| T2 | Pasted text -> app | Indirect injection in a document, email or tool JSON | Pasted parts screened as untrusted data on their own | Low |
| T3 | Docs tool -> app | A poisoned documentation page instructs the model | aisec-guard screens every tools/call result at the gateway (fail closed); the app screens it again | Low |
| T4 | App -> docs tool | Bypassing the gateway to reach the server directly | The server is stdio, started only by agentgateway; G15 blocks direct client entries | Low |
| T5 | Coding agents -> docs tool | Agents read tool output with private data and actions available | Through the gateway; human approval required (Rule of Two, G10) | Medium: depends on people approving with care |
| T6 | Router model | A tampered model routes everything to the tool | Model scanned, signed and admitted (G6) | Low |
| T7 | Docs review agent (CI) | Prompt injection through repository docs | Read-only token and tools, started by hand; docs changes go through PR review | Low |
| T8 | Dependencies | A vulnerable or compromised package | Locked with hashes; G3 (OSV) and pip-audit on every PR | Low |

Open high findings: none.
