# Troubleshooting

## Fastest Diagnostic Path

```bash
# 1. Check server is running
curl http://localhost:8000/docs

# 2. Test ChatKit endpoint
curl -X POST http://localhost:8000/chatkit \
  -H "Content-Type: application/json" \
  -d '{"type":"new_thread"}'

# 3. Check environment
env | grep -E "(OPENAI|DATABASE|GEMINI)"

# 4. Check packages
uv pip list | grep -E "(chatkit|agents|fastapi)"
```

**Most common issues (in order):**
1. CORS not configured → Add CORSMiddleware
2. Missing domainKey → Set `domainKey: 'local-dev'`
3. API key not set → Export OPENAI_API_KEY
4. Wrong Runner method → Use `Runner.run_streamed()`

## Table of Contents
- [Server Issues](#server-issues)
- [Frontend Issues](#frontend-issues)
- [Database Issues](#database-issues)
- [Agent/LLM Issues](#agentllm-issues)
- [Streaming Issues](#streaming-issues)
- [Authentication Issues](#authentication-issues)

## Server Issues

### "ModuleNotFoundError: No module named 'chatkit'"

**Cause:** ChatKit SDK not installed.

**Fix:**
```bash
uv add openai-chatkit
uv sync
```

### "ModuleNotFoundError: No module named 'agents'"

**Cause:** OpenAI Agents SDK not installed.

**Fix:**
```bash
uv add openai-agents
uv sync
```

### "Address already in use" when starting server

**Cause:** Another process using port 8000.

**Fix:**
```bash
# Find process
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use different port
uv run uvicorn main:app --port 8001
```

### Server starts but no response

**Cause:** Missing `@app.post("/chatkit")` endpoint.

**Fix:** Ensure endpoint exists and matches frontend URL:
```python
@app.post("/chatkit")  # Must match api.url in frontend
async def chatkit_endpoint(request: Request):
    result = await server.process(await request.body(), context={})
    if isinstance(result, StreamingResult):
        return StreamingResponse(result, media_type="text/event-stream")
    return Response(content=result.json, media_type="application/json")
```

## Frontend Issues

### "CORS error" in browser console

**Cause:** Backend not configured for CORS.

**Fix:** Add CORS middleware:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### ChatKit component not rendering

**Cause 1:** Missing dimensions.

**Fix:**
```tsx
// Bad - no height
<ChatKit control={control} />

// Good - explicit height
<ChatKit control={control} className="h-[600px] w-[400px]" />
```

**Cause 2:** (Next.js) SSR attempting to render.

**Fix:** Add `'use client'` directive:
```tsx
'use client';

import { ChatKit, useChatKit } from '@openai/chatkit-react';
// ...
```

### "domainKey is required" error

**Cause:** Missing `domainKey` in configuration.

**Fix:**
```tsx
const { control } = useChatKit({
  api: {
    url: 'http://localhost:8000/chatkit',
    domainKey: 'local-dev',  // Required - use 'local-dev' for development
  },
});
```

### Chat loads but messages don't appear

**Cause:** Backend not returning correct content type.

**Fix:** Ensure `media_type="text/event-stream"` for streaming:
```python
if isinstance(result, StreamingResult):
    return StreamingResponse(result, media_type="text/event-stream")
return Response(content=result.json, media_type="application/json")
```

## Database Issues

### "NotFoundError: Thread not found"

**Cause 1:** Thread doesn't exist in store.

**Cause 2:** User isolation - wrong `user_id` in context.

**Fix:** Verify RequestContext has correct user_id:
```python
# Check that user_id matches when loading
async def load_thread(self, thread_id, ctx: RequestContext):
    row = await conn.fetchrow(
        "SELECT * FROM threads WHERE id = $1 AND user_id = $2",
        thread_id, ctx.user_id  # Both must match
    )
```

### "Connection refused" to PostgreSQL

**Cause:** PostgreSQL not running or wrong connection string.

**Fix:**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Start if needed
sudo systemctl start postgresql

# Verify connection string format
# postgresql://user:password@host:port/database
```

### Tables not created

**Cause:** `_init_schema()` not called.

**Fix:** Ensure `connect()` is called at startup:
```python
store = PostgresStore(database_url)

@app.on_event("startup")
async def startup():
    await store.connect()  # This calls _init_schema()
```

### "relation 'threads' does not exist"

**Cause:** Schema not initialized.

**Fix:** Call connect before first request:
```python
# In FastAPI
@app.on_event("startup")
async def startup():
    await store.connect()

# Or manually
await store._init_schema()
```

## Agent/LLM Issues

### "AuthenticationError: Invalid API key"

**Cause:** Missing or invalid OpenAI API key.

**Fix:**
```bash
# Check environment variable
echo $OPENAI_API_KEY

# Set it
export OPENAI_API_KEY="sk-..."

# Or in .env file
echo "OPENAI_API_KEY=sk-..." > .env
```

Then load in Python:
```python
from dotenv import load_dotenv
load_dotenv()
```

### "Model not found" error

**Cause:** Invalid model name.

**Fix:** Use correct model names:
```python
# OpenAI
Agent(model="gpt-4.1")       # Correct
Agent(model="gpt-4")         # Wrong for ChatKit

# Gemini via OpenAI-compatible
model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", ...)
```

### Agent not using tools

**Cause:** Tools not passed to Agent.

**Fix:**
```python
@function_tool
def my_tool(query: str) -> str:
    return "result"

agent = Agent(
    model="gpt-4.1",
    tools=[my_tool],  # Must include tools here
)
```

### "Rate limit exceeded"

**Cause:** Too many API requests.

**Fix:** Add retry logic or use different provider:
```python
# Use a provider with higher limits
# Or add exponential backoff
import asyncio

async def respond_with_retry(self, ...):
    for attempt in range(3):
        try:
            # ... make request
            break
        except RateLimitError:
            await asyncio.sleep(2 ** attempt)
```

## Streaming Issues

### Response comes all at once (not streaming)

**Cause 1:** Using `Runner.run()` instead of `Runner.run_streamed()`.

**Fix:**
```python
# Wrong - not streaming
result = await Runner.run(agent, input)

# Correct - streaming
result = Runner.run_streamed(agent, input, context=agent_ctx)
async for event in stream_agent_response(agent_ctx, result):
    yield event
```

**Cause 2:** Frontend not handling SSE.

**Fix:** Ensure using ChatKit component (handles SSE automatically).

### Stream disconnects mid-response

**Cause:** Timeout or network issue.

**Fix:** Increase uvicorn timeout:
```bash
uv run uvicorn main:app --timeout-keep-alive 120
```

### Progress updates not showing

**Cause:** Not yielding `ProgressUpdateEvent`.

**Fix:**
```python
from chatkit.types import ProgressUpdateEvent

@function_tool
async def slow_operation(ctx: RunContextWrapper[AgentContext]):
    await ctx.context.stream(ProgressUpdateEvent(icon="search", text="Searching..."))
    # ... do work
    await ctx.context.stream(ProgressUpdateEvent(icon="check", text="Done"))
```

## Authentication Issues

### "401 Unauthorized" from backend

**Cause:** Auth header not passed or invalid.

**Fix Frontend:**
```tsx
const { control } = useChatKit({
  api: {
    url: '/api/chatkit',
    domainKey: 'local-dev',
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  },
});
```

**Fix Backend:**
```python
def get_current_user(request: Request) -> str:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(401, "Missing token")
    token = auth.replace("Bearer ", "")
    # Validate token...
    return user_id
```

### User sees other users' threads

**Cause:** Not filtering by `user_id` in store queries.

**Fix:** Always include `user_id` in WHERE clause:
```python
async def load_threads(self, limit, after, order, ctx: RequestContext):
    rows = await conn.fetch("""
        SELECT * FROM threads
        WHERE user_id = $1  -- Critical: filter by user
        ORDER BY updated_at DESC
        LIMIT $2
    """, ctx.user_id, limit)
```

## Quick Diagnostic Commands

```bash
# Check if server is running
curl http://localhost:8000/docs

# Test ChatKit endpoint
curl -X POST http://localhost:8000/chatkit \
  -H "Content-Type: application/json" \
  -d '{"type":"new_user_message","message":{"content":[{"type":"text","text":"Hello"}]}}'

# Check PostgreSQL connection
psql $DATABASE_URL -c "SELECT 1"

# Check environment variables
env | grep -E "(OPENAI|DATABASE|GEMINI)"

# Check installed packages
uv pip list | grep -E "(chatkit|agents|fastapi)"
```

## Still Stuck?

1. Check server logs for full error traceback
2. Enable debug logging:
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```
3. Verify all environment variables are set
4. Test with InMemoryStore before PostgreSQL
5. Test backend with curl before connecting frontend
