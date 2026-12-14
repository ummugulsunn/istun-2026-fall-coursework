# Agents and MCP
difficulty: 1
hours: 1

## Agents
An agent combines an LLM with memory and tools. In the ReAct loop the model reasons, calls a tool, reads the observation and decides the next step. RAG only reads information, while an agent can also act.

## Model Context Protocol
The Model Context Protocol (MCP) is an open standard that connects AI applications to tools and data. The host is the application the user sees. The client is the component inside the host that performs the handshake and asks the server what it can do. The server exposes the capabilities and runs the code.

## Building blocks and transport
MCP servers expose resources (read-only data), tools (functions with typed parameters) and prompts (reusable templates). Tool parameters are described with JSON Schema. Local servers communicate over stdio and remote servers over HTTP.
