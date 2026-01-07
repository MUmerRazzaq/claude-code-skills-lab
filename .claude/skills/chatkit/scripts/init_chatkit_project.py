#!/usr/bin/env python3
"""
Initialize a new ChatKit project with UV.

Usage:
    python init_chatkit_project.py <project_name> [--provider <provider>]

Examples:
    python init_chatkit_project.py my-chatbot
    python init_chatkit_project.py my-chatbot --provider gemini
    python init_chatkit_project.py my-chatbot --provider openrouter
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

PYPROJECT_TEMPLATE = '''[project]
name = "{project_name}"
version = "0.1.0"
description = "ChatKit-powered chat application"
requires-python = ">=3.11"
dependencies = [
    "openai-chatkit",
    "openai-agents{litellm_extra}",
    "fastapi",
    "uvicorn[standard]",
]

[project.optional-dependencies]
dev = ["pytest", "pytest-asyncio"]
postgres = ["asyncpg"]
'''

MAIN_PY_TEMPLATE = '''"""
ChatKit Server - {project_name}

Run with: uv run uvicorn main:app --reload
"""
from datetime import datetime
from typing import AsyncIterator
from collections import defaultdict

from fastapi import FastAPI, Request
from fastapi.responses import Response, StreamingResponse

from agents import Agent, Runner
{model_imports}
from chatkit.server import ChatKitServer, StreamingResult
from chatkit.store import Store, NotFoundError
from chatkit.types import (
    ThreadMetadata, ThreadItem, Page, Attachment,
    UserMessageItem, ThreadStreamEvent,
)
from chatkit.agents import AgentContext, stream_agent_response, simple_to_agent_input

app = FastAPI(title="{project_name}")


# ============ In-Memory Store ============

class InMemoryStore(Store[dict]):
    def __init__(self):
        self.threads: dict[str, ThreadMetadata] = {{}}
        self.items: dict[str, list[ThreadItem]] = defaultdict(list)
        self.attachments: dict[str, Attachment] = {{}}

    async def load_thread(self, thread_id: str, context: dict) -> ThreadMetadata:
        if thread_id not in self.threads:
            raise NotFoundError(f"Thread {{thread_id}} not found")
        return self.threads[thread_id]

    async def save_thread(self, thread: ThreadMetadata, context: dict) -> None:
        self.threads[thread.id] = thread

    async def load_thread_items(
        self, thread_id: str, after: str | None, limit: int, order: str, context: dict
    ) -> Page[ThreadItem]:
        items = self.items.get(thread_id, [])
        sorted_items = sorted(items, key=lambda i: i.created_at, reverse=(order == "desc"))
        data = sorted_items[:limit]
        return Page(data=data, has_more=len(sorted_items) > limit, after=None)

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
        raise NotFoundError(f"Item {{item_id}} not found")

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
            raise NotFoundError(f"Attachment {{attachment_id}} not found")
        return self.attachments[attachment_id]

    async def delete_attachment(self, attachment_id: str, context: dict) -> None:
        self.attachments.pop(attachment_id, None)


# ============ ChatKit Server ============

{model_setup}

class MyChatKitServer(ChatKitServer[dict]):
    agent = Agent[AgentContext](
        model={model_config},
        name="Assistant",
        instructions="You are a helpful assistant."
    )

    async def respond(
        self,
        thread: ThreadMetadata,
        input_message: UserMessageItem | None,
        context: dict,
    ) -> AsyncIterator[ThreadStreamEvent]:
        # Load recent conversation history
        items_page = await self.store.load_thread_items(thread.id, after=None, limit=20, order="desc", context=context)
        input_items = await simple_to_agent_input(list(reversed(items_page.data)))

        agent_context = AgentContext(thread=thread, store=self.store, request_context=context)
        result = Runner.run_streamed(self.agent, input_items, context=agent_context)
        async for event in stream_agent_response(agent_context, result):
            yield event


store = InMemoryStore()
server = MyChatKitServer(store=store)


@app.post("/chatkit")
async def chatkit_endpoint(request: Request):
    """Main ChatKit endpoint"""
    result = await server.process(await request.body(), context={{}})
    if isinstance(result, StreamingResult):
        return StreamingResponse(result, media_type="text/event-stream")
    return Response(content=result.json, media_type="application/json")


@app.get("/health")
async def health():
    return {{"status": "ok"}}
'''

PROVIDERS = {
    "openai": {
        "litellm_extra": "",
        "model_imports": "",
        "model_setup": "",
        "model_config": '"gpt-4.1"',
    },
    "gemini": {
        "litellm_extra": "",
        "model_imports": """from agents import AsyncOpenAI, OpenAIChatCompletionsModel""",
        "model_setup": '''import os

# Set GEMINI_API_KEY environment variable
# Get your API key from https://aistudio.google.com/apikey
gemini_client = AsyncOpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.getenv("GEMINI_API_KEY", "")
)''',
        "model_config": '''OpenAIChatCompletionsModel(
        model="gemini-2.5-flash",
        openai_client=gemini_client
    )''',
    },
    "gemini-litellm": {
        "litellm_extra": "[litellm]",
        "model_imports": "from agents.extensions.models.litellm_model import LitellmModel",
        "model_setup": '# Set GEMINI_API_KEY environment variable',
        "model_config": 'LitellmModel(model="gemini/gemini-2.0-flash")',
    },
    "openrouter": {
        "litellm_extra": "",
        "model_imports": """from agents import AsyncOpenAI, OpenAIChatCompletionsModel""",
        "model_setup": '''import os

# Set OPENROUTER_API_KEY environment variable
openrouter_client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY", "")
)''',
        "model_config": '''OpenAIChatCompletionsModel(
        model="gemini-2.5-flash",
        openai_client=openrouter_client
    )''',
    },
    "ollama": {
        "litellm_extra": "",
        "model_imports": """from agents import AsyncOpenAI, OpenAIChatCompletionsModel""",
        "model_setup": '''# Ollama must be running locally
ollama_client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)''',
        "model_config": '''OpenAIChatCompletionsModel(
        model="llama3.2",
        openai_client=ollama_client
    )''',
    },
}

ENV_TEMPLATE = '''# Environment variables for {project_name}

# OpenAI
OPENAI_API_KEY=

# Gemini
GEMINI_API_KEY=

# OpenRouter
OPENROUTER_API_KEY=

# Groq
GROQ_API_KEY=
'''


def run_command(cmd: list[str], cwd: Path | None = None) -> bool:
    """Run a command and return success status."""
    try:
        result = subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running {' '.join(cmd)}: {e.stderr}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Initialize a ChatKit project with UV")
    parser.add_argument("project_name", help="Name of the project")
    parser.add_argument(
        "--provider",
        choices=list(PROVIDERS.keys()),
        default="openai",
        help="LLM provider (default: openai)"
    )
    args = parser.parse_args()

    project_name = args.project_name
    provider = args.provider
    project_path = Path.cwd() / project_name

    print(f"🚀 Creating ChatKit project: {project_name}")
    print(f"   Provider: {provider}")

    # Create project directory
    project_path.mkdir(exist_ok=True)
    print(f"✅ Created directory: {project_path}")

    # Get provider config
    config = PROVIDERS[provider]

    # Create pyproject.toml
    pyproject_content = PYPROJECT_TEMPLATE.format(
        project_name=project_name,
        litellm_extra=config["litellm_extra"]
    )
    (project_path / "pyproject.toml").write_text(pyproject_content)
    print("✅ Created pyproject.toml")

    # Create main.py
    main_content = MAIN_PY_TEMPLATE.format(
        project_name=project_name,
        model_imports=config["model_imports"],
        model_setup=config["model_setup"],
        model_config=config["model_config"]
    )
    (project_path / "main.py").write_text(main_content)
    print("✅ Created main.py")

    # Create .env.example
    (project_path / ".env.example").write_text(ENV_TEMPLATE.format(project_name=project_name))
    print("✅ Created .env.example")

    # Create .gitignore
    gitignore = """.venv/
__pycache__/
*.pyc
.env
.DS_Store
"""
    (project_path / ".gitignore").write_text(gitignore)
    print("✅ Created .gitignore")

    # Initialize with UV
    print("\n📦 Installing dependencies with UV...")
    if run_command(["uv", "sync"], cwd=project_path):
        print("✅ Dependencies installed")
    else:
        print("⚠️  UV sync failed. Run 'uv sync' manually in the project directory.")

    # Print next steps
    print(f"""
✅ ChatKit project '{project_name}' created successfully!

Next steps:
  cd {project_name}

  # Set your API key
  export {'GEMINI_API_KEY' if provider == 'gemini' else 'OPENROUTER_API_KEY' if provider == 'openrouter' else 'OPENAI_API_KEY'}="your-key"

  # Run the server
  uv run uvicorn main:app --reload --port 8000

  # Test the endpoint
  curl -X POST http://localhost:8000/chatkit \\
    -H "Content-Type: application/json" \\
    -d '{{"type": "new_thread"}}'
""")


if __name__ == "__main__":
    main()
