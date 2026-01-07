# ChatKit Store Implementation Guide

## What Matters Here

- **Store is required**: ChatKitServer needs a Store implementation
- **InMemoryStore for dev**: Fast iteration, data lost on restart
- **PostgreSQL for prod**: Call `connect()` at startup, tables auto-created
- **Multi-user**: Filter ALL queries by `user_id` in RequestContext

## What Can Go Wrong

| Symptom | Cause | Fix |
|---------|-------|-----|
| "Thread not found" | Wrong user_id filter | Verify RequestContext.user_id matches |
| "relation does not exist" | Schema not initialized | Call `await store.connect()` at startup |
| Data lost on restart | Using InMemoryStore | Switch to PostgreSQL store |
| User sees other's threads | Missing user_id WHERE clause | Add `AND user_id = $X` to all queries |

## Table of Contents
- [Store Interface](#store-interface)
- [In-Memory Store](#in-memory-store)
- [PostgreSQL Store](#postgresql-store)
- [SQLite Store](#sqlite-store)
- [Multi-User Sessions](#multi-user-sessions)

## Store Interface

The `Store` abstract class defines all required methods:

```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Literal
from chatkit.types import ThreadMetadata, ThreadItem, Attachment, Page

TContext = TypeVar("TContext")

class Store(ABC, Generic[TContext]):
    # ID Generation
    def generate_thread_id(self, context: TContext) -> str: ...
    def generate_item_id(self, item_type: Literal["message", "tool_call", "task", "workflow", "attachment"],
                         thread: ThreadMetadata, context: TContext) -> str: ...

    # Thread Operations
    @abstractmethod
    async def load_thread(self, thread_id: str, context: TContext) -> ThreadMetadata: ...
    @abstractmethod
    async def save_thread(self, thread: ThreadMetadata, context: TContext) -> None: ...
    @abstractmethod
    async def delete_thread(self, thread_id: str, context: TContext) -> None: ...
    @abstractmethod
    async def load_threads(self, limit: int, after: str | None, order: str, context: TContext) -> Page[ThreadMetadata]: ...

    # Item Operations
    @abstractmethod
    async def load_thread_items(self, thread_id: str, after: str | None, limit: int, order: str, context: TContext) -> Page[ThreadItem]: ...
    @abstractmethod
    async def add_thread_item(self, thread_id: str, item: ThreadItem, context: TContext) -> None: ...
    @abstractmethod
    async def save_item(self, thread_id: str, item: ThreadItem, context: TContext) -> None: ...
    @abstractmethod
    async def load_item(self, thread_id: str, item_id: str, context: TContext) -> ThreadItem: ...
    @abstractmethod
    async def delete_thread_item(self, thread_id: str, item_id: str, context: TContext) -> None: ...

    # Attachments
    @abstractmethod
    async def save_attachment(self, attachment: Attachment, context: TContext) -> None: ...
    @abstractmethod
    async def load_attachment(self, attachment_id: str, context: TContext) -> Attachment: ...
    @abstractmethod
    async def delete_attachment(self, attachment_id: str, context: TContext) -> None: ...
```

## In-Memory Store

For development and testing:

```python
from collections import defaultdict
from chatkit.store import Store, NotFoundError
from chatkit.types import ThreadMetadata, ThreadItem, Attachment, Page
import uuid

class InMemoryStore(Store[dict]):
    def __init__(self):
        self.threads: dict[str, ThreadMetadata] = {}
        self.items: dict[str, list[ThreadItem]] = defaultdict(list)
        self.attachments: dict[str, Attachment] = {}

    def generate_thread_id(self, context: dict) -> str:
        return f"thread_{uuid.uuid4().hex[:12]}"

    def generate_item_id(self, item_type: str, thread: ThreadMetadata, context: dict) -> str:
        return f"{item_type}_{uuid.uuid4().hex[:12]}"

    async def load_thread(self, thread_id: str, context: dict) -> ThreadMetadata:
        if thread_id not in self.threads:
            raise NotFoundError(f"Thread {thread_id} not found")
        return self.threads[thread_id]

    async def save_thread(self, thread: ThreadMetadata, context: dict) -> None:
        self.threads[thread.id] = thread

    async def load_thread_items(
        self, thread_id: str, after: str | None, limit: int, order: str, context: dict
    ) -> Page[ThreadItem]:
        items = self.items.get(thread_id, [])
        sorted_items = sorted(items, key=lambda i: i.created_at, reverse=(order == "desc"))

        start = 0
        if after:
            for idx, item in enumerate(sorted_items):
                if item.id == after:
                    start = idx + 1
                    break

        data = sorted_items[start:start + limit]
        has_more = start + limit < len(sorted_items)
        return Page(data=data, has_more=has_more, after=data[-1].id if has_more and data else None)

    async def add_thread_item(self, thread_id: str, item: ThreadItem, context: dict) -> None:
        self.items[thread_id].append(item)

    async def save_item(self, thread_id: str, item: ThreadItem, context: dict) -> None:
        items = self.items[thread_id]
        for idx, existing in enumerate(items):
            if existing.id == item.id:
                items[idx] = item
                return
        items.append(item)

    async def load_item(self, thread_id: str, item_id: str, context: dict) -> ThreadItem:
        for item in self.items.get(thread_id, []):
            if item.id == item_id:
                return item
        raise NotFoundError(f"Item {item_id} not found")

    async def delete_thread(self, thread_id: str, context: dict) -> None:
        self.threads.pop(thread_id, None)
        self.items.pop(thread_id, None)

    async def delete_thread_item(self, thread_id: str, item_id: str, context: dict) -> None:
        self.items[thread_id] = [i for i in self.items.get(thread_id, []) if i.id != item_id]

    async def load_threads(self, limit: int, after: str | None, order: str, context: dict) -> Page[ThreadMetadata]:
        threads = list(self.threads.values())
        return Page(data=threads[:limit], has_more=len(threads) > limit, after=None)

    async def save_attachment(self, attachment: Attachment, context: dict) -> None:
        self.attachments[attachment.id] = attachment

    async def load_attachment(self, attachment_id: str, context: dict) -> Attachment:
        if attachment_id not in self.attachments:
            raise NotFoundError(f"Attachment {attachment_id} not found")
        return self.attachments[attachment_id]

    async def delete_attachment(self, attachment_id: str, context: dict) -> None:
        self.attachments.pop(attachment_id, None)
```

## PostgreSQL Store

For production with asyncpg:

```python
import asyncpg
import uuid
from dataclasses import dataclass
from chatkit.store import Store, NotFoundError
from chatkit.types import ThreadMetadata, ThreadItem, Attachment, Page

@dataclass
class RequestContext:
    user_id: str

class PostgresStore(Store[RequestContext]):
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        # min_size=2 pre-creates connections to avoid cold start latency
        self.pool = await asyncpg.create_pool(self.database_url, min_size=2, max_size=10)
        await self._init_schema()

    async def _init_schema(self):
        async with self.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS threads (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    updated_at TIMESTAMPTZ DEFAULT NOW(),
                    metadata JSONB NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_threads_user ON threads(user_id);

                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY,
                    thread_id TEXT REFERENCES threads(id) ON DELETE CASCADE,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    data JSONB NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_items_thread ON items(thread_id);

                CREATE TABLE IF NOT EXISTS attachments (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    data JSONB NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)

    def generate_thread_id(self, context: RequestContext) -> str:
        return f"thread_{uuid.uuid4().hex[:12]}"

    def generate_item_id(self, item_type: str, thread: ThreadMetadata, context: RequestContext) -> str:
        return f"{item_type}_{uuid.uuid4().hex[:12]}"

    async def load_thread(self, thread_id: str, context: RequestContext) -> ThreadMetadata:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT metadata FROM threads WHERE id = $1 AND user_id = $2",
                thread_id, context.user_id
            )
            if not row:
                raise NotFoundError(f"Thread {thread_id} not found")
            return ThreadMetadata.model_validate_json(row["metadata"])

    async def save_thread(self, thread: ThreadMetadata, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO threads (id, user_id, metadata)
                VALUES ($1, $2, $3)
                ON CONFLICT (id) DO UPDATE SET metadata = $3, updated_at = NOW()
            """, thread.id, context.user_id, thread.model_dump_json())

    async def add_thread_item(self, thread_id: str, item: ThreadItem, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO items (id, thread_id, data) VALUES ($1, $2, $3)",
                item.id, thread_id, item.model_dump_json()
            )
            await conn.execute(
                "UPDATE threads SET updated_at = NOW() WHERE id = $1",
                thread_id
            )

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

    # Implement remaining methods similarly...
```

## SQLite Store

Lightweight alternative:

```python
import sqlite3
import uuid
from chatkit.store import Store, NotFoundError
from chatkit.types import ThreadMetadata, ThreadItem, Page

class SQLiteStore(Store[dict]):
    def __init__(self, db_path: str = "chatkit.db"):
        self.db_path = db_path
        self._init_schema()

    def _init_schema(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS threads (
                id TEXT PRIMARY KEY,
                created_at TEXT,
                metadata TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id TEXT PRIMARY KEY,
                thread_id TEXT,
                created_at TEXT,
                data TEXT
            )
        """)
        conn.commit()
        conn.close()

    async def load_thread(self, thread_id: str, context: dict) -> ThreadMetadata:
        conn = sqlite3.connect(self.db_path)
        row = conn.execute("SELECT metadata FROM threads WHERE id = ?", (thread_id,)).fetchone()
        conn.close()
        if not row:
            raise NotFoundError(f"Thread {thread_id} not found")
        return ThreadMetadata.model_validate_json(row[0])

    # Implement other methods...
```

## Multi-User Sessions

For multi-user support, use RequestContext:

```python
from dataclasses import dataclass

@dataclass
class RequestContext:
    user_id: str
    thread_id: str | None = None

# In your store, filter by user_id:
async def load_threads(self, limit: int, after: str | None, order: str, context: RequestContext) -> Page[ThreadMetadata]:
    async with self.pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT metadata FROM threads
            WHERE user_id = $1
            ORDER BY updated_at DESC
            LIMIT $2
        """, context.user_id, limit)
        # ...
```

See `sessions.md` for complete multi-session management.

## Generate Store with Script

Use the provided script for production-ready PostgreSQL stores:

```bash
# Single-user store
python scripts/create_postgres_store.py store.py

# Multi-user store with session management
python scripts/create_postgres_store.py store.py --multi-user
```

## Database Setup

ChatKit creates **tables only**, not the database. Create database first:

```bash
# PostgreSQL
createdb myapp_chat

# Connection string format
DATABASE_URL="postgresql://user:password@localhost:5432/myapp_chat"
```

## Completion Checklist

- [ ] Store class extends `Store[TContext]`
- [ ] All abstract methods implemented
- [ ] `connect()` called at app startup (for async stores)
- [ ] Tables created (verify with `\dt` in psql)
- [ ] `generate_thread_id()` returns unique IDs
- [ ] `generate_item_id()` returns unique IDs
- [ ] `NotFoundError` raised when thread/item not found
- [ ] (Multi-user) `user_id` filtered in all queries
- [ ] (Multi-user) `ON DELETE CASCADE` on items → threads FK
- [ ] Indexes created for performance (`user_id`, `thread_id`, `created_at`)
