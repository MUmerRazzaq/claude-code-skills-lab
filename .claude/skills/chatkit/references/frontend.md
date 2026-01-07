# Frontend Integration

## What Matters Here

- **Required**: `api.url` and `api.domainKey` in useChatKit
- **Height is mandatory**: ChatKit won't render without explicit height
- **'use client'** directive required in Next.js App Router
- **domainKey**: Use `'local-dev'` for development, register for production

## What Can Go Wrong

| Symptom | Cause | Fix |
|---------|-------|-----|
| Component not rendering | Missing height | Add `className="h-[600px]"` |
| "domainKey is required" | Missing in config | Add `domainKey: 'local-dev'` |
| Blank screen (Next.js) | SSR attempted | Add `'use client'` directive |
| CORS error | Backend misconfigured | Add CORSMiddleware on backend |
| Messages not streaming | Wrong content-type | Return `media_type="text/event-stream"` |

## Table of Contents
- [Installation](#installation)
- [React Setup](#react-setup)
- [Next.js Setup](#nextjs-setup)
- [Vanilla JS Setup](#vanilla-js-setup)
- [Configuration Options](#configuration-options)
- [Customization](#customization)
- [Event Handlers](#event-handlers)
- [Widgets](#widgets)
- [Client Tools](#client-tools)
- [Production Setup](#production-setup)
- [Completion Checklist](#completion-checklist)

## Installation

```bash
# React / Next.js (recommended)
npm install @openai/chatkit-react

# Vanilla JavaScript
npm install @openai/chatkit
```

## React Setup

### Basic Integration

```tsx
import { ChatKit, useChatKit } from '@openai/chatkit-react';

export function Chat() {
  const { control } = useChatKit({
    api: {
      url: 'http://localhost:8000/chatkit',
      domainKey: 'local-dev',  // Use 'local-dev' for development
    },
  });

  return <ChatKit control={control} className="h-[600px] w-[400px]" />;
}
```

### With Authentication

```tsx
export function AuthenticatedChat({ userToken }: { userToken: string }) {
  const { control } = useChatKit({
    api: {
      url: '/api/chatkit',
      domainKey: 'local-dev',
      headers: {
        'Authorization': `Bearer ${userToken}`,
      },
    },
  });

  return <ChatKit control={control} className="h-full w-full" />;
}
```

### Imperative Control

```tsx
export function ChatWithControls() {
  const { control, sendUserMessage, setThreadId, focusComposer } = useChatKit({
    api: { url: '/api/chatkit', domainKey: 'local-dev' },
  });

  const startNewChat = () => {
    setThreadId(null);  // Clear current thread
    focusComposer();
  };

  const sendQuickMessage = () => {
    sendUserMessage({ text: 'Hello!' });
  };

  return (
    <div>
      <button onClick={startNewChat}>New Chat</button>
      <button onClick={sendQuickMessage}>Say Hello</button>
      <ChatKit control={control} className="h-[600px]" />
    </div>
  );
}
```

## Next.js Setup

### App Router (Recommended - Next.js 13+)

**This is the current and future-proof approach.** App Router is the default in Next.js 14, 15, and 16.

ChatKit requires client-side rendering. Create a client component:

```tsx
// components/ChatWidget.tsx
'use client';

import { ChatKit, useChatKit } from '@openai/chatkit-react';

export function ChatWidget() {
  const { control } = useChatKit({
    api: {
      url: process.env.NEXT_PUBLIC_CHATKIT_URL || 'http://localhost:8000/chatkit',
      domainKey: process.env.NEXT_PUBLIC_CHATKIT_DOMAIN_KEY || 'local-dev',
    },
  });

  return <ChatKit control={control} className="h-[600px] w-full" />;
}
```

Use in page:

```tsx
// app/chat/page.tsx
import { ChatWidget } from '@/components/ChatWidget';

export default function ChatPage() {
  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold mb-4">Chat</h1>
      <ChatWidget />
    </div>
  );
}
```

### With Next.js API Route Proxy (Next.js 16)

Proxy requests through Next.js Route Handlers to avoid CORS issues:

```ts
// app/api/chatkit/route.ts
import { NextRequest } from 'next/server'

export async function POST(request: NextRequest) {
  try {
    const body = await request.text()

    const response = await fetch(process.env.CHATKIT_BACKEND_URL!, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body,
    })

    if (!response.ok) {
      return new Response(`Backend error: ${response.statusText}`, {
        status: response.status,
      })
    }

    // Forward streaming response using Web API Response
    return new Response(response.body, {
      headers: {
        'Content-Type': response.headers.get('Content-Type') || 'text/event-stream',
        'Cache-Control': 'no-store',  // Required for SSE
      },
    })
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Unexpected error'
    return new Response(message, { status: 500 })
  }
}
```

Then point ChatKit to your API route:

```tsx
// components/ChatWidget.tsx
'use client';

import { ChatKit, useChatKit } from '@openai/chatkit-react';

export function ChatWidget() {
  const { control } = useChatKit({
    api: {
      url: '/api/chatkit',  // Next.js API route
      domainKey: 'local-dev',
    },
  });

  return <ChatKit control={control} className="h-[600px] w-full" />;
}
```

### With Authentication (Next.js + NextAuth)

```tsx
// components/ChatWidget.tsx
'use client';

import { ChatKit, useChatKit } from '@openai/chatkit-react';
import { useSession } from 'next-auth/react';

export function ChatWidget() {
  const { data: session } = useSession();

  const { control } = useChatKit({
    api: {
      url: '/api/chatkit',
      domainKey: 'local-dev',
      headers: session?.accessToken ? {
        'Authorization': `Bearer ${session.accessToken}`,
      } : {},
    },
  });

  if (!session) {
    return <div>Please sign in to use chat</div>;
  }

  return <ChatKit control={control} className="h-[600px] w-full" />;
}
```

API route with auth (Next.js 16):

```ts
// app/api/chatkit/route.ts
import { NextRequest } from 'next/server'
import { getServerSession } from 'next-auth'
import { authOptions } from '@/lib/auth'

export async function POST(request: NextRequest) {
  const session = await getServerSession(authOptions)

  if (!session) {
    return new Response('Unauthorized', { status: 401 })
  }

  try {
    const body = await request.text()

    const response = await fetch(process.env.CHATKIT_BACKEND_URL!, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-User-Id': session.user.id,  // Pass user ID to backend
      },
      body,
    })

    if (!response.ok) {
      return new Response(`Backend error: ${response.statusText}`, {
        status: response.status,
      })
    }

    return new Response(response.body, {
      headers: {
        'Content-Type': response.headers.get('Content-Type') || 'text/event-stream',
        'Cache-Control': 'no-store',
      },
    })
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Unexpected error'
    return new Response(message, { status: 500 })
  }
}
```

### Environment Variables

```bash
# .env.local
NEXT_PUBLIC_CHATKIT_URL=http://localhost:8000/chatkit
NEXT_PUBLIC_CHATKIT_DOMAIN_KEY=local-dev
CHATKIT_BACKEND_URL=http://localhost:8000/chatkit
```

### Pages Router (Legacy - Not Recommended)

> **Use App Router instead.** Pages Router is legacy and not recommended for new projects. It still works but won't receive new features.

Only use this if migrating an existing Pages Router project:

```tsx
// pages/chat.tsx
import dynamic from 'next/dynamic'

// Dynamic import to avoid SSR issues
const ChatWidget = dynamic(
  () => import('@/components/ChatWidget').then(mod => mod.ChatWidget),
  { ssr: false }
)

export default function ChatPage() {
  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold mb-4">Chat</h1>
      <ChatWidget />
    </div>
  )
}
```

## Vanilla JS Setup

### HTML + JavaScript

```html
<!DOCTYPE html>
<html>
<head>
  <title>ChatKit</title>
  <style>
    #chat-container { height: 600px; width: 400px; }
  </style>
</head>
<body>
  <div id="chat-container"></div>

  <script type="module">
    import '@openai/chatkit';

    const chatkit = document.createElement('openai-chatkit');
    chatkit.setOptions({
      api: {
        url: 'http://localhost:8000/chatkit',
        domainKey: 'local-dev',
      },
    });

    document.getElementById('chat-container').append(chatkit);
  </script>
</body>
</html>
```

### With Event Listeners

```javascript
const chatkit = document.createElement('openai-chatkit');
chatkit.setOptions({ api: { url: '/api/chatkit', domainKey: 'local-dev' } });

chatkit.addEventListener('chatkit.ready', () => {
  console.log('ChatKit ready');
});

chatkit.addEventListener('chatkit.error', (event) => {
  console.error('ChatKit error:', event.detail.error);
});

chatkit.addEventListener('chatkit.log', (event) => {
  console.log('ChatKit log:', event.detail.name, event.detail.data);
});

document.body.append(chatkit);
```

## Configuration Options

### Full Options Reference

```tsx
const { control } = useChatKit({
  // API Configuration (required)
  api: {
    url: 'http://localhost:8000/chatkit',
    domainKey: 'local-dev',
    headers: {},  // Custom headers
  },

  // Theme
  theme: {
    colorScheme: 'light',  // 'light' | 'dark' | 'system'
    radius: 'default',     // 'default' | 'round' | 'sharp'
    color: {
      accent: { primary: '#8B5CF6', level: 2 },
    },
  },

  // Header
  header: {
    enabled: true,
    rightAction: {
      icon: 'settings',
      onClick: () => console.log('Settings clicked'),
    },
  },

  // Chat History Sidebar
  history: {
    enabled: true,
    showDelete: true,
    showRename: true,
  },

  // Start Screen
  startScreen: {
    greeting: 'How can I help you?',
    prompts: [
      { label: 'Get help', prompt: 'I need help with...', icon: 'lifesaver' },
      { label: 'New idea', prompt: 'I have an idea...', icon: 'lightbulb' },
    ],
  },

  // Composer
  composer: {
    placeholder: 'Type a message...',
    models: [
      { id: 'gpt-4.1-mini', label: 'Fast', description: 'Quick responses' },
      { id: 'gpt-4.1', label: 'Quality', description: 'Best quality', default: true },
    ],
  },

  // Thread Item Actions
  threadItemActions: {
    feedback: true,   // Show thumbs up/down
    retry: true,      // Show retry button
    copy: true,       // Show copy button
  },
});
```

## Customization

### Dark Mode

```tsx
const { control } = useChatKit({
  api: { url: '/api/chatkit', domainKey: 'local-dev' },
  theme: {
    colorScheme: 'dark',
  },
});
```

### System Theme (Auto)

```tsx
theme: {
  colorScheme: 'system',  // Follows user's OS preference
}
```

### Custom Colors

```tsx
theme: {
  color: {
    accent: { primary: '#10B981', level: 2 },  // Green accent
  },
}
```

### Model Picker

```tsx
composer: {
  models: [
    { id: 'fast', label: 'Fast', description: 'GPT-4.1 Mini' },
    { id: 'quality', label: 'Quality', description: 'GPT-4.1', default: true },
    { id: 'reasoning', label: 'Reasoning', description: 'o1' },
  ],
}
```

The selected `model.id` is sent to server in request - handle in `respond()`:

```python
async def respond(self, thread, input, context):
    model_choice = input.model if input else "quality"
    if model_choice == "fast":
        agent = fast_agent
    else:
        agent = quality_agent
    # ...
```

## Event Handlers

### React

```tsx
const { control } = useChatKit({
  api: { url: '/api/chatkit', domainKey: 'local-dev' },

  // Lifecycle events
  onReady: () => console.log('ChatKit initialized'),
  onResponseStart: () => console.log('Response starting...'),
  onResponseEnd: () => console.log('Response complete'),

  // Thread events
  onThreadChange: ({ threadId }) => {
    console.log('Thread changed:', threadId);
    // Update URL, analytics, etc.
  },
  onThreadLoadStart: ({ threadId }) => console.log('Loading thread:', threadId),
  onThreadLoadEnd: ({ threadId }) => console.log('Thread loaded:', threadId),

  // Error handling
  onError: ({ error }) => {
    console.error('Error:', error);
    // Show toast, log to service, etc.
  },

  // Analytics/logging
  onLog: ({ name, data }) => {
    // Forward to analytics
    analytics.track(name, data);
  },

  // Custom effects from server
  onEffect: ({ name, data }) => {
    if (name === 'highlight_text') {
      highlightText(data.index, data.length);
    }
  },
});
```

## Widgets

Widgets enable rich interactive UI from the server. Design widgets visually at: **https://widgets.chatkit.studio**

### Available Components

| Component | Purpose | Key Props |
|-----------|---------|-----------|
| `Card` | Container with styling | `children`, `padding`, `background`, `asForm`, `confirm`, `cancel` |
| `Text` | Text display | `value`, `weight`, `size`, `color`, `editable` |
| `Title` | Heading text | `value`, `level` |
| `Button` | Clickable action | `label`, `onClickAction`, `style`, `color`, `variant`, `disabled` |
| `Row` | Horizontal flex container | `children`, `gap`, `align`, `justify` |
| `Column` | Vertical flex container | `children`, `gap`, `align`, `justify` |
| `Image` | Image display | `src`, `alt`, `fit`, `width`, `height`, `radius` |
| `Select` | Dropdown selection | `name`, `options`, `placeholder`, `onChangeAction` |
| `Form` | Form container | `children`, `onSubmitAction`, `direction` |

### Component Props Reference

**Card:**
```python
Card(
    children=[...],
    padding=4,                          # Spacing: number or "sm", "md", "lg"
    background="surface-elevated",      # "surface", "surface-secondary", "surface-tertiary"
    size="md",                          # "sm", "md", "lg", "full"
    asForm=True,                        # Treat as form for validation
    collapsed=False,                    # Collapse after action
    confirm={"label": "Submit", "action": {...}},
    cancel={"label": "Cancel"},
    theme="light",                      # Force "light" or "dark"
)
```

**Text:**
```python
Text(
    value="Hello World",
    weight="bold",                      # "normal", "medium", "semibold", "bold"
    size="lg",                          # "xs", "sm", "md", "lg", "xl", "2xl"
    color="secondary",                  # "primary", "secondary", "success", "danger"
    editable={"name": "field_name", "required": True, "placeholder": "Enter..."},
)
```

**Button:**
```python
Button(
    label="Click Me",
    onClickAction={"type": "my_action", "payload": {...}},
    style="primary",                    # "primary", "secondary"
    color="success",                    # "primary", "info", "success", "warning", "danger"
    variant="filled",                   # "filled", "tonal", "outlined", "plain"
    size="md",                          # "sm", "md", "lg"
    disabled=False,
    submit=True,                        # Submit nearest form
    iconStart="check",                  # Icon before label
)
```

**Image:**
```python
Image(
    src="https://example.com/image.png",
    alt="Description",
    width=200,
    height=150,
    fit="cover",                        # "cover", "contain", "fill", "none"
    radius="md",                        # "xs", "sm", "md", "lg", "xl", "full"
    frame=True,                         # Subtle border
)
```

**Select:**
```python
Select(
    name="priority",
    options=[
        {"value": "low", "label": "Low Priority"},
        {"value": "high", "label": "High Priority", "description": "Urgent items"},
    ],
    placeholder="Select priority...",
    defaultValue="low",
    onChangeAction={"type": "priority_changed"},
    clearable=True,
)
```

### Server: Stream a Widget

```python
from chatkit.widgets import Card, Text, Button, Row, Image
from chatkit.server import stream_widget

async def respond(self, thread, input, context):
    widget = Card(
        children=[
            Image(src="https://example.com/product.jpg", height=120, fit="cover", radius="md"),
            Text(value="Order #12345", weight="bold", size="lg"),
            Text(value="Status: Shipped", color="secondary"),
            Row(
                gap=2,
                children=[
                    Button(
                        label="Track",
                        onClickAction={"type": "track_order", "payload": {"id": "12345"}},
                        color="primary",
                    ),
                    Button(label="Cancel", style="secondary"),
                ]
            ),
        ],
        padding=4,
        background="surface-elevated",
    )

    async for event in stream_widget(
        thread, widget,
        generate_id=lambda item_type: self.store.generate_item_id(item_type, thread, context)
    ):
        yield event
```

### Server: Handle Widget Actions

```python
class MyChatKitServer(ChatKitServer[RequestContext]):
    async def action(self, thread, action, item_id, context):
        if action["type"] == "track_order":
            order_id = action["payload"]["id"]
            tracking_info = await get_tracking(order_id)
            yield ThreadItemDoneEvent(
                item=AssistantMessageItem(
                    id=self.store.generate_item_id("message", thread, context),
                    thread_id=thread.id,
                    created_at=datetime.now(),
                    content=[AssistantMessageContent(text=f"Tracking: {tracking_info}")],
                )
            )
```

### Forms with Validation

```python
from chatkit.widgets import Card, Text, Button, Select, Form

form_widget = Form(
    direction="col",
    onSubmitAction={"type": "submit_feedback", "payload": {"item_id": "123"}},
    children=[
        Text(value="Rating", weight="semibold"),
        Select(
            name="rating",
            options=[
                {"value": "1", "label": "1 Star"},
                {"value": "2", "label": "2 Stars"},
                {"value": "3", "label": "3 Stars"},
                {"value": "4", "label": "4 Stars"},
                {"value": "5", "label": "5 Stars"},
            ],
            placeholder="Select rating...",
        ),
        Text(value="Comments", weight="semibold"),
        Text(
            value="",
            editable={"name": "comments", "placeholder": "Your feedback...", "required": False},
        ),
        Button(label="Submit", submit=True, color="primary"),
    ],
)
```

Form values are automatically injected into action payload:
```python
async def action(self, thread, action, item_id, context):
    if action["type"] == "submit_feedback":
        rating = action["payload"]["rating"]      # From Select
        comments = action["payload"]["comments"]  # From editable Text
```

### Client: Handle Widget Actions

```tsx
const { control } = useChatKit({
  api: { url: '/api/chatkit', domainKey: 'local-dev' },
  widgets: {
    onAction: async (action, widgetItem) => {
      if (action.type === 'open_modal') {
        openModal(action.payload);
        // Return nothing - handled client-side
      }
    },
  },
});
```

### Widget Templates (.widget files)

Design at https://widgets.chatkit.studio, then export:

```jsx
// widgets/order_card.widget
<Card padding={4} background="surface-elevated">
  <Image src={image_url} height={100} fit="cover" radius="md" />
  <Text value={order_number} weight="bold" size="lg" />
  <Text value={status} color="secondary" />
  <Row gap={2}>
    <Button
      label="View Details"
      onClickAction={{ type: "view_order", payload: { id: order_id } }}
      color="primary"
    />
  </Row>
</Card>
```

```python
from chatkit.widgets import WidgetTemplate

template = WidgetTemplate.from_file("widgets/order_card.widget")
widget = template.build({
    "image_url": "https://example.com/product.jpg",
    "order_number": "Order #12345",
    "status": "Shipped",
    "order_id": "12345",
})
await context.stream_widget(widget)
```

## Client Tools

Client tools let the model request data only available in the browser.

### Server: Define Client Tool

```python
from agents import function_tool, StopAtTools
from chatkit.agents import AgentContext, ClientToolCall

@function_tool(description_override="Get user's current selection in the editor.")
async def get_selection(ctx: RunContextWrapper[AgentContext]) -> None:
    ctx.context.client_tool_call = ClientToolCall(
        name="get_selection",
        arguments={},
    )

agent = Agent(
    tools=[get_selection],
    tool_use_behavior=StopAtTools(stop_at_tool_names=["get_selection"]),
)
```

### Client: Handle Client Tool

```tsx
const { control } = useChatKit({
  api: { url: '/api/chatkit', domainKey: 'local-dev' },
  onClientTool: async ({ name, params }) => {
    if (name === 'get_selection') {
      const selection = window.getSelection()?.toString();
      return { text: selection || '' };
    }
  },
});
```

## Production Setup

### Domain Key

For production, register your domain in OpenAI platform and get a domain key:

```tsx
const { control } = useChatKit({
  api: {
    url: 'https://api.yourapp.com/chatkit',
    domainKey: 'your-production-domain-key',  // From OpenAI platform
  },
});
```

### Error Handling & Telemetry

```tsx
const { control } = useChatKit({
  api: { url: '/api/chatkit', domainKey: process.env.NEXT_PUBLIC_DOMAIN_KEY },
  onError: ({ error }) => {
    Sentry.captureException(error);
    toast.error('Something went wrong');
  },
  onLog: ({ name, data }) => {
    analytics.track(name, scrubSensitiveData(data));
  },
});
```

### CORS Configuration (Backend)

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourapp.com"],  # Your frontend domain
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["*"],
    allow_credentials=True,
)
```

## Completion Checklist

### Basic Setup
- [ ] `@openai/chatkit-react` installed
- [ ] `useChatKit` configured with `api.url` and `api.domainKey`
- [ ] `<ChatKit control={control} />` rendered with dimensions (height required)
- [ ] CORS enabled on backend for frontend origin
- [ ] Backend `/chatkit` endpoint returns `StreamingResponse` with `text/event-stream`

### Next.js Specific
- [ ] Component marked with `'use client'` directive
- [ ] API route proxy configured (app/api/chatkit/route.ts)
- [ ] Environment variables in `.env.local`

### Widgets
- [ ] Widget components imported from `chatkit.widgets`
- [ ] `stream_widget()` used to send widgets to client
- [ ] `action()` method implemented for widget actions
- [ ] Form fields have `name` prop for payload injection
- [ ] (Optional) `.widget` templates designed at widgets.chatkit.studio

### Production
- [ ] Domain key obtained from OpenAI platform
- [ ] Error handling configured (`onError`)
- [ ] Dark/light mode works as expected
- [ ] (Optional) Client tools implemented with `onClientTool`
