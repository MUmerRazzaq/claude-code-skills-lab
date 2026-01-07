# MCP Integration (Model Context Protocol)

Tools allow your AI agent to perform actions beyond just generating text - like searching databases, calling APIs, reading files, or interacting with external services.

## What Matters Here

- **Function tools** (`@function_tool`): Fastest path for custom logic
- **MCP servers**: For external services, use `MCPServerStreamableHttp` (HTTP) or `MCPServerStdio` (local process)
- **Always use `async with`**: MCP connections must be managed as context managers

## What Can Go Wrong

| Symptom | Cause | Fix |
|---------|-------|-----|
| Tool not called | Missing from `Agent(tools=[...])` | Add tool to agent |
| "Connection refused" | MCP server not running | Start server before agent |
| Tool timeout | Long operation | Increase `timeout` in params |
| Memory leak | Missing `async with` | Always use context manager |

## Table of Contents
- [Overview](#overview)
- [Function Tools](#function-tools)
- [MCP Server Types](#mcp-server-types)
- [Hosted MCP Tools](#hosted-mcp-tools)
- [ChatKit Integration](#chatkit-integration)

## Overview

Four ways to add tools to your agent:

| Method | Use Case |
|--------|----------|
| `@function_tool` | Custom Python functions as tools (fastest path) |
| `MCPServerStreamableHttp` | Remote MCP servers (recommended for HTTP) |
| `MCPServerStdio` | Local subprocess MCP servers |
| `HostedMCPTool` | OpenAI-hosted MCP tools (no local callbacks) |

## Function Tools

Create custom tools with the `@function_tool` decorator:

```python
from agents import Agent, Runner, function_tool

@function_tool
def get_weather(city: str) -> str:
    """Get weather for a city."""
    return f"Weather in {city}: sunny, 22C"

@function_tool
def search_database(query: str, limit: int = 10) -> str:
    """Search the database."""
    return f"Found {limit} results for: {query}"

agent = Agent(
    name="Assistant",
    instructions="You are helpful",
    tools=[get_weather, search_database]
)

result = await Runner.run(agent, "What's the weather in Tokyo?")
```

### With Type Hints (Pydantic)

```python
from typing import Annotated
from pydantic import BaseModel, Field
from agents import function_tool

class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str

@function_tool
def web_search(
    query: Annotated[str, "Search query"],
    num_results: Annotated[int, "Number of results"] = 5
) -> list[SearchResult]:
    """Search the web and return results."""
    return [SearchResult(title="Example", url="https://example.com", snippet="...")]
```

### Async Tools

```python
@function_tool
async def fetch_data(url: str) -> str:
    """Fetch data from URL."""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()
```

## MCP Server Types

### Streamable HTTP (Recommended)

For remote MCP servers using HTTP transport with streaming support:

```python
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp
from agents.model_settings import ModelSettings

async with MCPServerStreamableHttp(
    name="Remote MCP Server",
    params={
        "url": "http://localhost:8000/mcp",
        "headers": {"Authorization": "Bearer token"},
        "timeout": 30,
    },
    cache_tools_list=True,
    max_retry_attempts=3,
) as server:
    agent = Agent(
        name="Assistant",
        instructions="Use available tools to help users.",
        mcp_servers=[server],
        model_settings=ModelSettings(tool_choice="auto"),  # or "required" to force tool use
    )
    result = await Runner.run(agent, "Query the data")
    print(result.final_output)
```

**Parameters:**
- `name`: Server identifier
- `params`: dict with `url`, `headers`, `timeout`
- `cache_tools_list`: Cache tool list for better latency (recommended: True)
- `max_retry_attempts`: Automatic retries on failure
- `tool_filter`: Control which tools are exposed

### Stdio Server (Local Subprocess)

For MCP servers that run as local processes:

```python
from agents import Agent, Runner
from agents.mcp import MCPServerStdio

async with MCPServerStdio(
    name="Filesystem Server",
    params={
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/files"],
    },
) as server:
    agent = Agent(
        name="File Assistant",
        instructions="Use tools to read and manage files.",
        mcp_servers=[server]
    )
    result = await Runner.run(agent, "List the files")
    print(result.final_output)
```

### SSE Server (Legacy HTTP with Server-Sent Events)

For MCP servers using older HTTP/SSE transport:

```python
from agents import Agent, Runner
from agents.mcp import MCPServerSse

async with MCPServerSse(
    name="SSE MCP Server",
    params={
        "url": "http://localhost:8000/sse",
        "headers": {"Authorization": "Bearer token"},
    },
    cache_tools_list=True,
) as server:
    agent = Agent(
        name="Assistant",
        mcp_servers=[server]
    )
    result = await Runner.run(agent, "Query the data")
```

### Tool Filtering

Control which tools are exposed:

```python
from agents.mcp import MCPServerStreamableHttp, create_static_tool_filter

# Allow only specific tools
server = MCPServerStreamableHttp(
    name="Filtered Server",
    params={"url": "http://localhost:8000/mcp"},
    tool_filter=create_static_tool_filter(
        allowed_tool_names=["read_file", "write_file"]
    ),
)

# Dynamic filtering based on context
from agents.mcp import ToolFilterContext

async def filter_by_context(context: ToolFilterContext, tool) -> bool:
    if context.agent.name == "Reader" and tool.name.startswith("write_"):
        return False
    return True

server = MCPServerStreamableHttp(
    name="Context-Filtered Server",
    params={"url": "http://localhost:8000/mcp"},
    tool_filter=filter_by_context,
)
```

### Caching and Performance

```python
# Enable caching for better performance
server = MCPServerStreamableHttp(
    name="Cached Server",
    params={"url": "http://localhost:8000/mcp"},
    cache_tools_list=True,
)

# Invalidate cache when tools change
await server.invalidate_tools_cache()
```

## Hosted MCP Tools

For MCP servers hosted remotely (no local process):

```python
from agents import Agent, Runner, HostedMCPTool

agent = Agent(
    name="Git Assistant",
    tools=[
        HostedMCPTool(
            tool_config={
                "type": "mcp",
                "server_label": "gitmcp",
                "server_url": "https://gitmcp.io/openai/codex",
                "require_approval": "never"  # "always" for untrusted servers
            }
        )
    ]
)

result = await Runner.run(agent, "What languages is this repo written in?")
```

### With Connectors (OAuth)

```python
import os
from agents import HostedMCPTool

calendar_tool = HostedMCPTool(
    tool_config={
        "type": "mcp",
        "server_label": "google_calendar",
        "connector_id": "connector_googlecalendar",
        "authorization": os.environ["GOOGLE_CALENDAR_AUTH"],
        "require_approval": "never",
    }
)
```

## ChatKit Integration

### Agent with Function Tools

```python
from typing import AsyncIterator
from fastapi import FastAPI, Request
from fastapi.responses import Response, StreamingResponse

from agents import Agent, Runner, function_tool
from chatkit.server import ChatKitServer, StreamingResult
from chatkit.types import ThreadMetadata, UserMessageItem, ThreadStreamEvent
from chatkit.agents import AgentContext, stream_agent_response, simple_to_agent_input

@function_tool
def search_products(query: str, category: str | None = None) -> str:
    """Search product catalog."""
    return f"Found 5 products matching '{query}'"

@function_tool
def get_order_status(order_id: str) -> str:
    """Get order status."""
    return f"Order {order_id}: Shipped, arriving tomorrow"

class MyChatKitServer(ChatKitServer[dict]):
    agent = Agent[AgentContext](
        model="gpt-4.1",
        name="Shopping Assistant",
        instructions="Help users find products and track orders.",
        tools=[search_products, get_order_status]
    )

    async def respond(
        self, thread: ThreadMetadata, input: UserMessageItem | None, context: dict
    ) -> AsyncIterator[ThreadStreamEvent]:
        # Load recent conversation history
        items_page = await self.store.load_thread_items(thread.id, after=None, limit=20, order="desc", context=context)
        input_items = await simple_to_agent_input(list(reversed(items_page.data)))

        agent_context = AgentContext(thread=thread, store=self.store, request_context=context)
        result = Runner.run_streamed(self.agent, input_items, context=agent_context)
        async for event in stream_agent_response(agent_context, result):
            yield event
```

### Agent with MCP Server (Streamable HTTP)

```python
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp
from chatkit.server import ChatKitServer
from chatkit.agents import AgentContext, stream_agent_response, simple_to_agent_input

class MCPChatKitServer(ChatKitServer[dict]):
    def __init__(self, store, mcp_server):
        super().__init__(store=store)
        self.mcp_server = mcp_server
        self.agent = Agent[AgentContext](
            model="gpt-4.1",
            name="Assistant",
            instructions="Use available tools to help users.",
            mcp_servers=[mcp_server]
        )

    async def respond(self, thread, input, context):
        items_page = await self.store.load_thread_items(thread.id, after=None, limit=20, order="desc", context=context)
        input_items = await simple_to_agent_input(list(reversed(items_page.data)))

        agent_context = AgentContext(thread=thread, store=self.store, request_context=context)
        result = Runner.run_streamed(self.agent, input_items, context=agent_context)
        async for event in stream_agent_response(agent_context, result):
            yield event

# Usage with lifespan
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    async with MCPServerStreamableHttp(
        name="Remote Tools",
        params={"url": "http://mcp-server:8000/mcp"},
        cache_tools_list=True,
    ) as mcp_server:
        app.state.server = MCPChatKitServer(store=store, mcp_server=mcp_server)
        yield

app = FastAPI(lifespan=lifespan)

@app.post("/chatkit")
async def chatkit_endpoint(request: Request):
    result = await request.app.state.server.process(await request.body(), context={})
    if isinstance(result, StreamingResult):
        return StreamingResponse(result, media_type="text/event-stream")
    return Response(content=result.json, media_type="application/json")
```

### Agent with Local MCP Server (Stdio)

```python
from agents.mcp import MCPServerStdio

@asynccontextmanager
async def lifespan(app):
    async with MCPServerStdio(
        name="Filesystem",
        params={"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/data"]},
    ) as mcp_server:
        app.state.server = MCPChatKitServer(store=store, mcp_server=mcp_server)
        yield
```

### Combining Multiple Tool Sources

```python
from agents import Agent, function_tool, HostedMCPTool

@function_tool
def calculate(expression: str) -> str:
    """Evaluate math expression."""
    return str(eval(expression))

agent = Agent(
    name="Multi-Tool Assistant",
    instructions="Use available tools to help users.",
    tools=[
        calculate,
        HostedMCPTool(tool_config={
            "type": "mcp",
            "server_label": "github",
            "server_url": "https://gitmcp.io/owner/repo",
            "require_approval": "never"
        })
    ],
    mcp_servers=[filesystem_server]  # Additional MCP servers
)
```

## MCP Authentication

**Server-level auth** - Static API key for your service:

```python
MCPServerStreamableHttp(
    params={
        "url": "https://mcp-server.example.com/mcp",
        "headers": {"Authorization": f"Bearer {API_KEY}"},
    }
)
```

**User-level auth** - Create per-user MCP connection in `respond()`:

```python
class MyChatKitServer(ChatKitServer[RequestContext]):
    async def respond(self, thread, input, context):
        # Create MCP connection with user's token
        async with MCPServerStreamableHttp(
            params={
                "url": "https://mcp-server.example.com/mcp",
                "headers": {"Authorization": f"Bearer {context.user_token}"},
            }
        ) as user_mcp:
            agent = Agent(mcp_servers=[user_mcp])
            # MCP server receives verified user token, not LLM-provided ID
            result = Runner.run_streamed(agent, input_items, context=agent_context)
            async for event in stream_agent_response(agent_context, result):
                yield event
```

**Why per-request?** MCP headers are set at connection time. For user-specific auth, create connection per request with user's verified token from your auth system.

## Completion Checklist

### Function Tools
- [ ] `@function_tool` decorator applied
- [ ] Docstring describes what tool does (used by LLM)
- [ ] Type hints on all parameters
- [ ] Return type is string or serializable
- [ ] Tool added to `Agent(tools=[...])`

### MCP Servers
- [ ] MCP server started in `lifespan` context manager
- [ ] `async with` used for proper cleanup
- [ ] Server added to `Agent(mcp_servers=[...])`
- [ ] (Stdio) Command and args specified correctly
- [ ] (HTTP) URL accessible from server

### Hosted MCP Tools
- [ ] `HostedMCPTool` config has `type: "mcp"`
- [ ] `server_label` and `server_url` specified
- [ ] `require_approval` set appropriately
- [ ] Tool added to `Agent(tools=[...])`

### Progress Updates
- [ ] `ProgressUpdateEvent` yielded for long operations
- [ ] Icon and text provided for user feedback
- [ ] `ctx.context.stream()` used in tools
