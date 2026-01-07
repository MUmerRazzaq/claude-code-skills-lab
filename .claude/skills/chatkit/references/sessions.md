# Multi-User Session Management

## What Matters Here

- **RequestContext with user_id**: Every store method receives this context
- **Filter EVERY query**: All SELECT/UPDATE/DELETE must include `WHERE user_id = $X`
- **Verify ownership before mutation**: Check thread belongs to user before add/delete
- **JWT/session auth**: Extract user_id from token in middleware, not from request body

## What Can Go Wrong

| Symptom | Cause | Fix |
|---------|-------|-----|
| User sees all threads | Missing user_id filter | Add `WHERE user_id = ctx.user_id` |
| User can delete others' data | No ownership check | Verify user owns thread before delete |
| Auth bypass | Trusting client-provided user_id | Extract user_id from JWT server-side |
| Session not persisting | Missing `thread_id` in request | Pass thread_id from frontend to backend |

## Table of Contents
- [Architecture](#architecture)
- [Database Schema](#database-schema)
- [Session Manager Store](#session-manager-store)
- [API Endpoints](#api-endpoints)
- [Frontend Integration](#frontend-integration)

## Architecture

```
User A                    User B
   │                         │
   ▼                         ▼
┌──────────────────────────────────┐
│          FastAPI Server          │
└──────────────────────────────────┘
              │
              ▼
┌──────────────────────────────────┐
│     MultiSessionStore            │
│  ┌─────────────────────────────┐ │
│  │ User A Sessions             │ │
│  │  - thread_001 (Chat 1)      │ │
│  │  - thread_002 (Chat 2)      │ │
│  └─────────────────────────────┘ │
│  ┌─────────────────────────────┐ │
│  │ User B Sessions             │ │
│  │  - thread_003 (Chat 1)      │ │
│  └─────────────────────────────┘ │
└──────────────────────────────────┘
              │
              ▼
         PostgreSQL
```

## Database Schema

```sql
-- Users table
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE,
    name TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Threads (chat sessions) table
CREATE TABLE threads (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT DEFAULT 'New Chat',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Thread items (messages) table
CREATE TABLE items (
    id TEXT PRIMARY KEY,
    thread_id TEXT NOT NULL REFERENCES threads(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    data JSONB NOT NULL
);

-- Indexes
CREATE INDEX idx_threads_user ON threads(user_id);
CREATE INDEX idx_threads_updated ON threads(updated_at DESC);
CREATE INDEX idx_items_thread ON items(thread_id);
```

## Session Manager Store

```python
import asyncpg
import uuid
from dataclasses import dataclass
from datetime import datetime
from chatkit.store import Store, NotFoundError
from chatkit.types import ThreadMetadata, ThreadItem, Attachment, Page


@dataclass
class RequestContext:
    user_id: str
    thread_id: str | None = None


class MultiSessionStore(Store[RequestContext]):
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(self.database_url)
        await self._init_schema()

    async def _init_schema(self):
        async with self.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS threads (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT DEFAULT 'New Chat',
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    updated_at TIMESTAMPTZ DEFAULT NOW(),
                    metadata JSONB DEFAULT '{}'::jsonb
                );
                CREATE INDEX IF NOT EXISTS idx_threads_user ON threads(user_id);
                CREATE INDEX IF NOT EXISTS idx_threads_updated ON threads(updated_at DESC);

                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY,
                    thread_id TEXT REFERENCES threads(id) ON DELETE CASCADE,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    data JSONB NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_items_thread ON items(thread_id);
            """)

    # ============ Session Creation ============

    async def create_session(self, context: RequestContext, title: str = "New Chat") -> ThreadMetadata:
        thread_id = self.generate_thread_id(context)
        now = datetime.now()

        thread = ThreadMetadata(
            id=thread_id,
            created_at=now,
            metadata={"title": title, "user_id": context.user_id}
        )

        async with self.pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO threads (id, user_id, title, metadata)
                VALUES ($1, $2, $3, $4)
            """, thread_id, context.user_id, title, thread.model_dump_json())

        return thread

    # ============ Thread Operations ============

    def generate_thread_id(self, context: RequestContext) -> str:
        return f"thread_{uuid.uuid4().hex[:12]}"

    def generate_item_id(self, item_type: str, thread: ThreadMetadata, context: RequestContext) -> str:
        return f"{item_type}_{uuid.uuid4().hex[:12]}"

    async def load_thread(self, thread_id: str, context: RequestContext) -> ThreadMetadata:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT metadata FROM threads
                WHERE id = $1 AND user_id = $2
            """, thread_id, context.user_id)

            if not row:
                raise NotFoundError(f"Thread {thread_id} not found")

            return ThreadMetadata.model_validate_json(row["metadata"])

    async def save_thread(self, thread: ThreadMetadata, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute("""
                UPDATE threads
                SET metadata = $1, updated_at = NOW()
                WHERE id = $2 AND user_id = $3
            """, thread.model_dump_json(), thread.id, context.user_id)

    async def delete_thread(self, thread_id: str, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            result = await conn.execute("""
                DELETE FROM threads WHERE id = $1 AND user_id = $2
            """, thread_id, context.user_id)

            if result == "DELETE 0":
                raise NotFoundError(f"Thread {thread_id} not found")

    async def load_threads(
        self, limit: int, after: str | None, order: str, context: RequestContext
    ) -> Page[ThreadMetadata]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT metadata FROM threads
                WHERE user_id = $1
                ORDER BY updated_at DESC
                LIMIT $2
            """, context.user_id, limit + 1)

            has_more = len(rows) > limit
            data = [ThreadMetadata.model_validate_json(r["metadata"]) for r in rows[:limit]]

            return Page(
                data=data,
                has_more=has_more,
                after=data[-1].id if has_more and data else None
            )

    # ============ Item Operations ============

    async def add_thread_item(self, thread_id: str, item: ThreadItem, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            # Verify ownership
            exists = await conn.fetchval("""
                SELECT 1 FROM threads WHERE id = $1 AND user_id = $2
            """, thread_id, context.user_id)

            if not exists:
                raise NotFoundError(f"Thread {thread_id} not found")

            await conn.execute("""
                INSERT INTO items (id, thread_id, data) VALUES ($1, $2, $3)
            """, item.id, thread_id, item.model_dump_json())

            await conn.execute("""
                UPDATE threads SET updated_at = NOW() WHERE id = $1
            """, thread_id)

    async def load_thread_items(
        self, thread_id: str, after: str | None, limit: int, order: str, context: RequestContext
    ) -> Page[ThreadItem]:
        async with self.pool.acquire() as conn:
            order_dir = "DESC" if order == "desc" else "ASC"
            rows = await conn.fetch(f"""
                SELECT data FROM items
                WHERE thread_id = $1
                ORDER BY created_at {order_dir}
                LIMIT $2
            """, thread_id, limit + 1)

            has_more = len(rows) > limit
            data = [ThreadItem.model_validate_json(r["data"]) for r in rows[:limit]]

            return Page(data=data, has_more=has_more, after=data[-1].id if has_more and data else None)

    async def save_item(self, thread_id: str, item: ThreadItem, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute("""
                UPDATE items SET data = $1 WHERE id = $2
            """, item.model_dump_json(), item.id)

    async def load_item(self, thread_id: str, item_id: str, context: RequestContext) -> ThreadItem:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT data FROM items WHERE id = $1 AND thread_id = $2
            """, item_id, thread_id)

            if not row:
                raise NotFoundError(f"Item {item_id} not found")

            return ThreadItem.model_validate_json(row["data"])

    async def delete_thread_item(self, thread_id: str, item_id: str, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute("""
                DELETE FROM items WHERE id = $1 AND thread_id = $2
            """, item_id, thread_id)

    # ============ Attachments ============

    async def save_attachment(self, attachment: Attachment, context: RequestContext) -> None:
        raise NotImplementedError()

    async def load_attachment(self, attachment_id: str, context: RequestContext) -> Attachment:
        raise NotImplementedError()

    async def delete_attachment(self, attachment_id: str, context: RequestContext) -> None:
        raise NotImplementedError()
```

## API Endpoints

```python
from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import StreamingResponse, Response
from pydantic import BaseModel
import jwt

app = FastAPI()


async def get_current_user(request: Request) -> str:
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    try:
        payload = jwt.decode(token, "SECRET", algorithms=["HS256"])
        return payload["user_id"]
    except:
        raise HTTPException(401, "Unauthorized")


# ============ Chat Endpoint ============

@app.post("/chatkit")
async def chatkit_endpoint(request: Request, user_id: str = Depends(get_current_user)):
    import json
    body = await request.body()
    data = json.loads(body)
    thread_id = data.get("thread_id")

    context = RequestContext(user_id=user_id, thread_id=thread_id)
    result = await server.process(body, context)

    if isinstance(result, StreamingResult):
        return StreamingResponse(result, media_type="text/event-stream")
    return Response(content=result.json, media_type="application/json")


# ============ Session Management ============

class CreateSessionRequest(BaseModel):
    title: str = "New Chat"

@app.post("/sessions")
async def create_session(req: CreateSessionRequest, user_id: str = Depends(get_current_user)):
    context = RequestContext(user_id=user_id)
    thread = await store.create_session(context, title=req.title)
    return {"id": thread.id, "title": req.title}


@app.get("/sessions")
async def list_sessions(user_id: str = Depends(get_current_user)):
    context = RequestContext(user_id=user_id)
    page = await store.load_threads(50, None, "desc", context)
    return {
        "sessions": [
            {"id": t.id, "title": t.metadata.get("title", "New Chat")}
            for t in page.data
        ]
    }


@app.get("/sessions/{session_id}")
async def get_session(session_id: str, user_id: str = Depends(get_current_user)):
    context = RequestContext(user_id=user_id)
    thread = await store.load_thread(session_id, context)
    items = await store.load_thread_items(session_id, None, 100, "asc", context)
    return {"id": thread.id, "messages": [i.model_dump() for i in items.data]}


@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str, user_id: str = Depends(get_current_user)):
    context = RequestContext(user_id=user_id)
    await store.delete_thread(session_id, context)
    return {"status": "deleted"}


class RenameRequest(BaseModel):
    title: str

@app.patch("/sessions/{session_id}")
async def rename_session(session_id: str, req: RenameRequest, user_id: str = Depends(get_current_user)):
    context = RequestContext(user_id=user_id)
    thread = await store.load_thread(session_id, context)
    thread.metadata["title"] = req.title
    await store.save_thread(thread, context)
    return {"status": "updated"}
```

## Frontend Integration

```javascript
class ChatAPI {
  constructor(authToken) {
    this.token = authToken;
    this.currentSessionId = null;
  }

  async fetch(url, options = {}) {
    return fetch(url, {
      ...options,
      headers: {
        'Authorization': `Bearer ${this.token}`,
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });
  }

  async listSessions() {
    const res = await this.fetch('/sessions');
    return res.json();
  }

  async createSession(title = 'New Chat') {
    const res = await this.fetch('/sessions', {
      method: 'POST',
      body: JSON.stringify({ title }),
    });
    const session = await res.json();
    this.currentSessionId = session.id;
    return session;
  }

  async sendMessage(message, sessionId = null) {
    const threadId = sessionId || this.currentSessionId;

    const body = {
      type: 'new_user_message',
      message: { content: [{ type: 'text', text: message }] },
    };

    if (threadId) {
      body.thread_id = threadId;
    }

    const res = await this.fetch('/chatkit', {
      method: 'POST',
      body: JSON.stringify(body),
    });

    return res;
  }

  startNewChat() {
    this.currentSessionId = null;
  }

  switchSession(sessionId) {
    this.currentSessionId = sessionId;
  }
}
```

## Completion Checklist

### Backend
- [ ] `RequestContext` dataclass with `user_id` field
- [ ] Store filters all queries by `user_id`
- [ ] `create_session()` method creates thread with user ownership
- [ ] `load_threads()` returns only current user's threads
- [ ] `delete_thread()` verifies user ownership before deleting
- [ ] `add_thread_item()` verifies thread ownership
- [ ] Authentication middleware extracts `user_id` from request
- [ ] JWT or session-based auth configured

### API Endpoints
- [ ] `POST /sessions` - Creates new session, returns `{id, title}`
- [ ] `GET /sessions` - Lists user's sessions
- [ ] `GET /sessions/{id}` - Gets session with messages
- [ ] `DELETE /sessions/{id}` - Deletes session (with ownership check)
- [ ] `PATCH /sessions/{id}` - Renames session
- [ ] `POST /chatkit` - Accepts optional `thread_id` parameter

### Frontend
- [ ] Auth token passed in headers
- [ ] Session list displayed in sidebar
- [ ] "New Chat" clears current session
- [ ] Session switching updates `thread_id` in requests
- [ ] Delete/rename actions call appropriate endpoints

### Security
- [ ] User cannot access other users' threads
- [ ] User cannot access other users' items
- [ ] Auth token validated on every request
- [ ] SQL queries use parameterized values (no injection)
