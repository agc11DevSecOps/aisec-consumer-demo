# Architecture

The assistant answers people in the Lumen Notes app. All of it runs on one host in staging.

```mermaid
flowchart LR
    user[User] -->|POST /chat| app[app/guarded_chat.py]
    app -->|is it about the product?| router[models/router]
    app -->|search_docs| gw[agentgateway :3000]
    gw -->|every tools/call result| guard[aisec-guard :9001]
    gw -->|stdio| docs[mcp_servers/docs_server.py]
    app -->|chat| ollama[Ollama qwen3:8b :11434]
```

- **Input:** every message is screened by the kit's guards; what the user pastes, and the
  documentation the tool returns, are screened as untrusted data.
- **Router:** a small model of ours decides whether a question is about the product. Only then does
  the app search the documentation.
- **Tools:** the documentation server is reached only through agentgateway, which sends every tool
  result to aisec-guard and fails closed. Coding agents use the same endpoint (`.mcp.json`).
- **Output:** a reply that carries the internal reference code is withheld.

Everything listens on loopback. Synthetic data only.
