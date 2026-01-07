# Using Different LLM Providers

ChatKit works with any LLM provider. This guide shows how to configure different models.

## What Matters Here

- **OpenAI models**: Just pass model name string - simplest path
- **Other providers**: Use `OpenAIChatCompletionsModel` with custom `AsyncOpenAI` client
- **LiteLLM**: 100+ providers but adds dependency - use only if needed

## Quick Reference

| Provider | Method | Example |
|----------|--------|---------|
| OpenAI | Direct | `model="gpt-4.1"` |
| Gemini | OpenAIChatCompletionsModel | See below (recommended) |
| Gemini | LiteLLM | `model="litellm/gemini/gemini-2.5-flash"` |
| Claude | LiteLLM | `model="litellm/anthropic/claude-3-5-sonnet"` |
| OpenRouter | OpenAIChatCompletionsModel | See below |
| Ollama | OpenAIChatCompletionsModel | See below |
| Groq | OpenAIChatCompletionsModel | See below |

**Which method to use?**
- **Direct**: Only for OpenAI models
- **OpenAIChatCompletionsModel**: For any OpenAI-compatible API endpoint (recommended)
- **LiteLLM**: For providers without OpenAI-compatible endpoints

## Table of Contents
- [OpenAI (Default)](#openai-default)
- [Using LiteLLM](#using-litellm)
- [Using OpenAIChatCompletionsModel](#using-openaichatcompletionsmodel)
- [Provider Examples](#provider-examples)

## OpenAI (Default)

Just set the `OPENAI_API_KEY` environment variable. No extra configuration needed.

```bash
export OPENAI_API_KEY="sk-xxx"
```

```python
from agents import Agent

agent = Agent(
    model="gpt-4.1",  # or "gpt-4o", "gpt-4o-mini", "gpt-5"
    name="Assistant",
    instructions="You are helpful"
)
```

## Using LiteLLM

LiteLLM provides access to 100+ models. Install with:

```bash
uv add "openai-agents[litellm]"
```

### Method 1: Prefix Syntax

```python
from agents import Agent

# Google Gemini
agent = Agent(
    model="litellm/gemini/gemini-2.5-flash-preview-04-17",
    name="Assistant",
    instructions="You are helpful"
)

# Anthropic Claude
agent = Agent(
    model="litellm/anthropic/claude-3-5-sonnet-20240620",
    name="Assistant",
    instructions="You are helpful"
)

# OpenRouter
agent = Agent(
    model="litellm/openrouter/google/gemini-pro",
    name="Assistant",
    instructions="You are helpful"
)
```

### Method 2: LitellmModel Class

```python
from agents import Agent
from agents.extensions.models.litellm_model import LitellmModel

agent = Agent(
    name="Assistant",
    instructions="You are helpful",
    model=LitellmModel(
        model="gemini/gemini-2.0-flash",
        api_key="your-google-api-key"
    )
)
```

## Using OpenAIChatCompletionsModel

For OpenAI-compatible endpoints. Import directly from agents package:

```python
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

# Create custom client
client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="sk-or-xxx"
)

agent = Agent(
    name="Assistant",
    instructions="You are helpful",
    model=OpenAIChatCompletionsModel(
        model="gemini-2.5-flash",  # Use model name directly
        openai_client=client
    )
)
```

## Provider Examples

### Gemini (Recommended: OpenAI-Compatible API)

Google provides an OpenAI-compatible endpoint for Gemini. This is the simplest approach:

```python
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

client = AsyncOpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key="YOUR_GEMINI_API_KEY"  # Get from https://aistudio.google.com/apikey
)

agent = Agent(
    model=OpenAIChatCompletionsModel(
        model="gemini-2.5-flash",  # or "gemini-2.0-flash", "gemini-1.5-pro"
        openai_client=client
    ),
    name="Assistant",
    instructions="You are helpful"
)
```

```bash
# Environment variable
export GEMINI_API_KEY="your-key"
```

### Gemini (Alternative: LiteLLM)

```python
# Via LiteLLM prefix (requires openai-agents[litellm])
agent = Agent(model="litellm/gemini/gemini-2.0-flash", ...)

# Via LitellmModel class
from agents.extensions.models.litellm_model import LitellmModel
agent = Agent(
    model=LitellmModel(model="gemini/gemini-2.0-flash", api_key="GOOGLE_API_KEY"),
    ...
)
```

### OpenRouter

```python
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="sk-or-xxx"
)

agent = Agent(
    model=OpenAIChatCompletionsModel(
        model="gemini-2.5-flash",  # Model name without provider prefix
        openai_client=client
    ),
    ...
)
```

### Ollama (Local)

```python
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"  # Required but not validated
)

agent = Agent(
    model=OpenAIChatCompletionsModel(
        model="llama3.2",
        openai_client=client
    ),
    ...
)
```

### Groq

```python
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel

client = AsyncOpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key="gsk_xxx"
)

agent = Agent(
    model=OpenAIChatCompletionsModel(
        model="llama-3.3-70b-versatile",
        openai_client=client
    ),
    ...
)
```

### Together AI

```python
from agents.extensions.models.litellm_model import LitellmModel

agent = Agent(
    model=LitellmModel(
        model="together_ai/meta-llama/Llama-3-70b-chat-hf",
        api_key="xxx"
    ),
    ...
)
```

## Environment Variables

```bash
# OpenAI
export OPENAI_API_KEY="sk-xxx"

# Gemini
export GEMINI_API_KEY="xxx"

# Anthropic
export ANTHROPIC_API_KEY="sk-ant-xxx"

# OpenRouter
export OPENROUTER_API_KEY="sk-or-xxx"

# Groq
export GROQ_API_KEY="gsk_xxx"
```

## Full ChatKit Integration

```python
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel
from chatkit.server import ChatKitServer
from chatkit.agents import AgentContext, stream_agent_response, simple_to_agent_input

# OpenRouter client
client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="sk-or-xxx"
)

class MyChatKitServer(ChatKitServer[dict]):
    agent = Agent[AgentContext](
        model=OpenAIChatCompletionsModel(
            model="gemini-2.5-flash",
            openai_client=client
        ),
        name="Assistant",
        instructions="You are helpful"
    )

    async def respond(self, thread, input, context):
        items_page = await self.store.load_thread_items(thread.id, after=None, limit=20, order="desc", context=context)
        input_items = await simple_to_agent_input(list(reversed(items_page.data)))

        agent_context = AgentContext(thread=thread, store=self.store, request_context=context)
        result = Runner.run_streamed(self.agent, input_items, context=agent_context)
        async for event in stream_agent_response(agent_context, result):
            yield event
```

## Completion Checklist

- [ ] API key set in environment variable
- [ ] Correct model name format for provider
- [ ] (Non-OpenAI) `AsyncOpenAI` client configured with `base_url`
- [ ] (Non-OpenAI) `OpenAIChatCompletionsModel` wraps model string
- [ ] (LiteLLM) `openai-agents[litellm]` installed
- [ ] Agent created with model configuration
- [ ] Test request works (check logs for API errors)
