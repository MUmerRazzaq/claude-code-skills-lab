#!/usr/bin/env python3
"""
Generate a PostgreSQL-based ChatKit Store implementation.

Usage:
    python create_postgres_store.py <output_file> [--multi-user]

Examples:
    python create_postgres_store.py store.py
    python create_postgres_store.py store.py --multi-user
"""

import argparse
from pathlib import Path

SINGLE_USER_STORE = '''"""
PostgreSQL-based ChatKit Store

Requires: uv add asyncpg
"""
import asyncpg
import uuid
from datetime import datetime
from chatkit.store import Store, NotFoundError
from chatkit.types import ThreadMetadata, ThreadItem, Attachment, Page


class PostgresStore(Store[dict]):
    """PostgreSQL store for ChatKit - single user mode."""

    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        """Initialize connection pool and create tables."""
        self.pool = await asyncpg.create_pool(self.database_url)
        await self._init_schema()

    async def close(self):
        """Close the connection pool."""
        if self.pool:
            await self.pool.close()

    async def _init_schema(self):
        async with self.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS threads (
                    id TEXT PRIMARY KEY,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    updated_at TIMESTAMPTZ DEFAULT NOW(),
                    metadata JSONB NOT NULL
                );

                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY,
                    thread_id TEXT REFERENCES threads(id) ON DELETE CASCADE,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    data JSONB NOT NULL
                );

                CREATE TABLE IF NOT EXISTS attachments (
                    id TEXT PRIMARY KEY,
                    data JSONB NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE INDEX IF NOT EXISTS idx_items_thread ON items(thread_id);
                CREATE INDEX IF NOT EXISTS idx_items_created ON items(thread_id, created_at);
            """)

    def generate_thread_id(self, context: dict) -> str:
        return f"thread_{uuid.uuid4().hex[:12]}"

    def generate_item_id(self, item_type: str, thread: ThreadMetadata, context: dict) -> str:
        return f"{item_type}_{uuid.uuid4().hex[:12]}"

    async def load_thread(self, thread_id: str, context: dict) -> ThreadMetadata:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT metadata FROM threads WHERE id = $1", thread_id
            )
            if not row:
                raise NotFoundError(f"Thread {thread_id} not found")
            return ThreadMetadata.model_validate_json(row["metadata"])

    async def save_thread(self, thread: ThreadMetadata, context: dict) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO threads (id, created_at, metadata)
                VALUES ($1, $2, $3)
                ON CONFLICT (id) DO UPDATE SET metadata = $3, updated_at = NOW()
            """, thread.id, thread.created_at, thread.model_dump_json())

    async def delete_thread(self, thread_id: str, context: dict) -> None:
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM threads WHERE id = $1", thread_id
            )
            if result == "DELETE 0":
                raise NotFoundError(f"Thread {thread_id} not found")

    async def load_threads(
        self, limit: int, after: str | None, order: str, context: dict
    ) -> Page[ThreadMetadata]:
        async with self.pool.acquire() as conn:
            order_dir = "DESC" if order == "desc" else "ASC"

            if after:
                cursor_row = await conn.fetchrow(
                    "SELECT updated_at FROM threads WHERE id = $1", after
                )
                if cursor_row:
                    rows = await conn.fetch(f"""
                        SELECT metadata FROM threads
                        WHERE updated_at < $1
                        ORDER BY updated_at {order_dir}
                        LIMIT $2
                    """, cursor_row["updated_at"], limit + 1)
                else:
                    rows = []
            else:
                rows = await conn.fetch(f"""
                    SELECT metadata FROM threads
                    ORDER BY updated_at {order_dir}
                    LIMIT $1
                """, limit + 1)

            has_more = len(rows) > limit
            data = [ThreadMetadata.model_validate_json(r["metadata"]) for r in rows[:limit]]
            return Page(data=data, has_more=has_more, after=data[-1].id if has_more and data else None)

    async def add_thread_item(self, thread_id: str, item: ThreadItem, context: dict) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO items (id, thread_id, created_at, data)
                VALUES ($1, $2, $3, $4)
            """, item.id, thread_id, item.created_at, item.model_dump_json())

            await conn.execute(
                "UPDATE threads SET updated_at = NOW() WHERE id = $1", thread_id
            )

    async def load_thread_items(
        self, thread_id: str, after: str | None, limit: int, order: str, context: dict
    ) -> Page[ThreadItem]:
        async with self.pool.acquire() as conn:
            order_dir = "DESC" if order == "desc" else "ASC"
            op = "<" if order == "desc" else ">"

            if after:
                cursor_row = await conn.fetchrow(
                    "SELECT created_at FROM items WHERE id = $1", after
                )
                if cursor_row:
                    rows = await conn.fetch(f"""
                        SELECT data FROM items
                        WHERE thread_id = $1 AND created_at {op} $2
                        ORDER BY created_at {order_dir}
                        LIMIT $3
                    """, thread_id, cursor_row["created_at"], limit + 1)
                else:
                    rows = []
            else:
                rows = await conn.fetch(f"""
                    SELECT data FROM items
                    WHERE thread_id = $1
                    ORDER BY created_at {order_dir}
                    LIMIT $2
                """, thread_id, limit + 1)

            has_more = len(rows) > limit
            data = [ThreadItem.model_validate_json(r["data"]) for r in rows[:limit]]
            return Page(data=data, has_more=has_more, after=data[-1].id if has_more and data else None)

    async def save_item(self, thread_id: str, item: ThreadItem, context: dict) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE items SET data = $1 WHERE id = $2",
                item.model_dump_json(), item.id
            )

    async def load_item(self, thread_id: str, item_id: str, context: dict) -> ThreadItem:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT data FROM items WHERE id = $1 AND thread_id = $2",
                item_id, thread_id
            )
            if not row:
                raise NotFoundError(f"Item {item_id} not found")
            return ThreadItem.model_validate_json(row["data"])

    async def delete_thread_item(self, thread_id: str, item_id: str, context: dict) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM items WHERE id = $1 AND thread_id = $2",
                item_id, thread_id
            )

    async def save_attachment(self, attachment: Attachment, context: dict) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO attachments (id, data) VALUES ($1, $2)",
                attachment.id, attachment.model_dump_json()
            )

    async def load_attachment(self, attachment_id: str, context: dict) -> Attachment:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT data FROM attachments WHERE id = $1", attachment_id
            )
            if not row:
                raise NotFoundError(f"Attachment {attachment_id} not found")
            return Attachment.model_validate_json(row["data"])

    async def delete_attachment(self, attachment_id: str, context: dict) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM attachments WHERE id = $1", attachment_id
            )
'''

MULTI_USER_STORE = '''"""
PostgreSQL-based ChatKit Store with Multi-User Support

Requires: uv add asyncpg
"""
import asyncpg
import uuid
from dataclasses import dataclass
from datetime import datetime
from chatkit.store import Store, NotFoundError
from chatkit.types import ThreadMetadata, ThreadItem, Attachment, Page


@dataclass
class RequestContext:
    """Per-request context with user information."""
    user_id: str
    thread_id: str | None = None


class MultiUserPostgresStore(Store[RequestContext]):
    """PostgreSQL store for ChatKit with multi-user session support."""

    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        """Initialize connection pool and create tables."""
        self.pool = await asyncpg.create_pool(self.database_url)
        await self._init_schema()

    async def close(self):
        """Close the connection pool."""
        if self.pool:
            await self.pool.close()

    async def _init_schema(self):
        async with self.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS threads (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT DEFAULT 'New Chat',
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    updated_at TIMESTAMPTZ DEFAULT NOW(),
                    metadata JSONB NOT NULL
                );

                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY,
                    thread_id TEXT REFERENCES threads(id) ON DELETE CASCADE,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    data JSONB NOT NULL
                );

                CREATE TABLE IF NOT EXISTS attachments (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    data JSONB NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE INDEX IF NOT EXISTS idx_threads_user ON threads(user_id);
                CREATE INDEX IF NOT EXISTS idx_threads_updated ON threads(user_id, updated_at DESC);
                CREATE INDEX IF NOT EXISTS idx_items_thread ON items(thread_id);
                CREATE INDEX IF NOT EXISTS idx_items_created ON items(thread_id, created_at);
            """)

    # ============ Session Management ============

    async def create_session(self, context: RequestContext, title: str = "New Chat") -> ThreadMetadata:
        """Create a new chat session for the user."""
        thread_id = self.generate_thread_id(context)
        now = datetime.now()

        thread = ThreadMetadata(
            id=thread_id,
            created_at=now,
            metadata={"title": title, "user_id": context.user_id}
        )

        async with self.pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO threads (id, user_id, title, created_at, metadata)
                VALUES ($1, $2, $3, $4, $5)
            """, thread_id, context.user_id, title, now, thread.model_dump_json())

        return thread

    async def rename_session(self, thread_id: str, title: str, context: RequestContext) -> None:
        """Rename a chat session."""
        thread = await self.load_thread(thread_id, context)
        thread.metadata["title"] = title

        async with self.pool.acquire() as conn:
            await conn.execute("""
                UPDATE threads SET title = $1, metadata = $2, updated_at = NOW()
                WHERE id = $3 AND user_id = $4
            """, title, thread.model_dump_json(), thread_id, context.user_id)

    # ============ ID Generation ============

    def generate_thread_id(self, context: RequestContext) -> str:
        return f"thread_{uuid.uuid4().hex[:12]}"

    def generate_item_id(self, item_type: str, thread: ThreadMetadata, context: RequestContext) -> str:
        return f"{item_type}_{uuid.uuid4().hex[:12]}"

    # ============ Thread Operations ============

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
                INSERT INTO threads (id, user_id, metadata)
                VALUES ($1, $2, $3)
                ON CONFLICT (id) DO UPDATE
                SET metadata = $3, updated_at = NOW()
            """, thread.id, context.user_id, thread.model_dump_json())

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
        """Load all threads for the current user."""
        async with self.pool.acquire() as conn:
            order_dir = "DESC" if order == "desc" else "ASC"

            if after:
                cursor_row = await conn.fetchrow(
                    "SELECT updated_at FROM threads WHERE id = $1 AND user_id = $2",
                    after, context.user_id
                )
                if cursor_row:
                    op = "<" if order == "desc" else ">"
                    rows = await conn.fetch(f"""
                        SELECT metadata FROM threads
                        WHERE user_id = $1 AND updated_at {op} $2
                        ORDER BY updated_at {order_dir}
                        LIMIT $3
                    """, context.user_id, cursor_row["updated_at"], limit + 1)
                else:
                    rows = []
            else:
                rows = await conn.fetch(f"""
                    SELECT metadata FROM threads
                    WHERE user_id = $1
                    ORDER BY updated_at {order_dir}
                    LIMIT $2
                """, context.user_id, limit + 1)

            has_more = len(rows) > limit
            data = [ThreadMetadata.model_validate_json(r["metadata"]) for r in rows[:limit]]
            return Page(data=data, has_more=has_more, after=data[-1].id if has_more and data else None)

    # ============ Item Operations ============

    async def add_thread_item(self, thread_id: str, item: ThreadItem, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            # Verify user owns the thread
            exists = await conn.fetchval("""
                SELECT 1 FROM threads WHERE id = $1 AND user_id = $2
            """, thread_id, context.user_id)

            if not exists:
                raise NotFoundError(f"Thread {thread_id} not found")

            await conn.execute("""
                INSERT INTO items (id, thread_id, created_at, data)
                VALUES ($1, $2, $3, $4)
            """, item.id, thread_id, item.created_at, item.model_dump_json())

            await conn.execute(
                "UPDATE threads SET updated_at = NOW() WHERE id = $1", thread_id
            )

    async def load_thread_items(
        self, thread_id: str, after: str | None, limit: int, order: str, context: RequestContext
    ) -> Page[ThreadItem]:
        async with self.pool.acquire() as conn:
            # Verify user owns the thread
            exists = await conn.fetchval("""
                SELECT 1 FROM threads WHERE id = $1 AND user_id = $2
            """, thread_id, context.user_id)

            if not exists:
                raise NotFoundError(f"Thread {thread_id} not found")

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
            await conn.execute(
                "UPDATE items SET data = $1 WHERE id = $2",
                item.model_dump_json(), item.id
            )

    async def load_item(self, thread_id: str, item_id: str, context: RequestContext) -> ThreadItem:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT data FROM items WHERE id = $1 AND thread_id = $2",
                item_id, thread_id
            )
            if not row:
                raise NotFoundError(f"Item {item_id} not found")
            return ThreadItem.model_validate_json(row["data"])

    async def delete_thread_item(self, thread_id: str, item_id: str, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM items WHERE id = $1 AND thread_id = $2",
                item_id, thread_id
            )

    # ============ Attachments ============

    async def save_attachment(self, attachment: Attachment, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO attachments (id, user_id, data) VALUES ($1, $2, $3)",
                attachment.id, context.user_id, attachment.model_dump_json()
            )

    async def load_attachment(self, attachment_id: str, context: RequestContext) -> Attachment:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT data FROM attachments WHERE id = $1 AND user_id = $2",
                attachment_id, context.user_id
            )
            if not row:
                raise NotFoundError(f"Attachment {attachment_id} not found")
            return Attachment.model_validate_json(row["data"])

    async def delete_attachment(self, attachment_id: str, context: RequestContext) -> None:
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM attachments WHERE id = $1 AND user_id = $2",
                attachment_id, context.user_id
            )
'''


def main():
    parser = argparse.ArgumentParser(description="Generate PostgreSQL Store for ChatKit")
    parser.add_argument("output_file", help="Output file path")
    parser.add_argument("--multi-user", action="store_true", help="Generate multi-user store")
    args = parser.parse_args()

    output_path = Path(args.output_file)
    content = MULTI_USER_STORE if args.multi_user else SINGLE_USER_STORE

    output_path.write_text(content)
    print(f"✅ Generated {'multi-user ' if args.multi_user else ''}PostgreSQL store: {output_path}")
    print(f"\nDon't forget to install asyncpg:")
    print(f"  uv add asyncpg")


if __name__ == "__main__":
    main()
