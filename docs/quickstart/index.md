<!-- https://developer.wibechat.com/quickstart/ -->
# Quick Start

Get up and running with WibeChat in a few steps. Choose your platform to see tailored instructions.

## Choose your path

### I use an SDK

A package for your language does the requests for you. Each page has the install step, the keys, the set-up and every function.

[React](https://developer.wibechat.com/sdk-react/) [JavaScript](https://developer.wibechat.com/sdk-javascript/) [Flutter](https://developer.wibechat.com/sdk-flutter/) [Python](https://developer.wibechat.com/sdk-python/)

### I call the API directly

Any language that can send an HTTPS request. Every endpoint is listed in one place, with its inputs and a sample answer.

[API Reference](https://developer.wibechat.com/api-reference/) [Keys and authentication](https://developer.wibechat.com/authentication/)

Or follow the short walk-through below for your platform.

> **Before you start:** You need a WibeChat account and its API keys. [Sign up](https://dashboard.wibechat.com/signup) to create your organization, or [log in](https://dashboard.wibechat.com) if you already have one. See [Create your account](https://developer.wibechat.com/authentication/).

<!--wb:only react-->

**React**

> **Keep your keys on the server:** Never put a `wb_chat_` or `wb_call_` key in browser code or in a `NEXT_PUBLIC_` variable: anyone could copy it from your site. In this guide the browser signs in as one chat user, with that user's own chat login from your server, and asks your server for call tokens. Only your server uses the keys.

### Install the SDK

Install the WibeChat React SDK and the core client. The core client is also what your server uses. This guide needs `@wibechat/react` 2.6.0 and `@wibechat/core` 1.9.0 or later.

```bash
npm install @wibechat/react @wibechat/core
```

### Set your API keys on the server

Add your chat and call keys to `.env.local`. Copy them from the dashboard (Profile → API Credentials). Do not use the `NEXT_PUBLIC_` prefix.

`.env.local`:

```bash
# Server only: no NEXT_PUBLIC_ prefix, so Next.js never sends these to the browser.
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

### Create your users in chat and hand out their chat login

Each user of your app is one chat user. Create them once, when they sign up. Then add a route that gives the logged-in user **their own** chat login. Replace `getCurrentUser` with your own login check.

`lib/wibechat.ts`:

```typescript
import { WibeChatClient } from '@wibechat/core';

// Server only. Created once, with your chat key.
export const chat = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY! }).chat;

// Call this once when someone signs up in your app.
export async function createChatUser(user: { email: string; name: string }) {
  await chat.createUser({ email: user.email, full_name: user.name });
}
```

`app/api/chat/login/route.ts`:

```typescript
import { chat } from '@/lib/wibechat';
import { getCurrentUser } from '@/lib/auth'; // your own login check

export const dynamic = 'force-dynamic';

// The browser asks this route for the logged-in user's own chat login.
export async function GET(req: Request) {
  const user = await getCurrentUser(req);
  if (!user) return Response.json({ detail: 'Log in first.' }, { status: 401 });

  // The email comes from the login, never from the request.
  const login = await chat.getUserLogin(user.email);
  return Response.json({ email: login.email, api_key: login.api_key });
}
```

The login lets the browser act as that one user and nothing else. It is not your chat key.

### Sign the user in with WibeChatProvider

Fetch the chat login from your route and give it to the provider as `userLogin`. The provider connects live updates and shows the user as online while the page is open. Import the styles for the ready-made components.

`components/WibeChat.tsx`:

```tsx
'use client';

import { useEffect, useState } from 'react';
import { WibeChatProvider } from '@wibechat/react';
import '@wibechat/react/styles.css';

type ChatLogin = { email: string; api_key: string };

// Put this around the screens that use chat. It needs a logged-in user.
export default function WibeChat({ children }: { children: React.ReactNode }) {
  const [login, setLogin] = useState<ChatLogin | null>(null);

  useEffect(() => {
    fetch('/api/chat/login')
      .then((res) => (res.ok ? res.json() : null))
      .then(setLogin);
  }, []);

  if (!login) return null; // loading, or not logged in
  return <WibeChatProvider userLogin={login}>{children}</WibeChatProvider>;
}
```

### Add a chat window

`ChatWindow` is a complete chat screen: 1-to-1 conversations with unread counts, "New chat", channels with a "Join" button, the user's own messages on the right, sent and read ticks, "typing…", reactions, edit and delete, photos, files and recorded voice messages.

`app/chat/page.tsx`:

```tsx
'use client';

import { ChatWindow } from '@wibechat/react';
import WibeChat from '@/components/WibeChat';

export default function ChatPage() {
  return (
    <WibeChat>
      <ChatWindow height="100vh" />
    </WibeChat>
  );
}
```

For your own design, use the hooks instead: see [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app) and the [SDK Reference](https://developer.wibechat.com/sdk-reference/).

### Add calls

Your server creates the call token with the call key; the page only receives the token and shows the call with `CallRoom`: a complete call screen with microphone, camera, screen share, speaker and leave buttons. It does not need the chat provider.

`app/api/calls/token/route.ts`:

```typescript
import { WibeChatClient } from '@wibechat/core';
import { getCurrentUser } from '@/lib/auth'; // your own login check

// Created once, on the server, with your call key.
const wibechat = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY! });

export async function POST(req: Request) {
  const user = await getCurrentUser(req);
  if (!user) return Response.json({ detail: 'Log in first.' }, { status: 401 });

  const { room } = await req.json();
  if (!room) return Response.json({ detail: 'room is required.' }, { status: 400 });
  // Check here that this user may join this room.

  const token = await wibechat.calls.createToken({
    room,
    identity: String(user.id), // from the login, never from the request
    name: user.name,
  });
  return Response.json({ token, serverUrl: 'wss://call.wibechat.com' });
}
```

`components/Call.tsx`:

```tsx
'use client';

import { useState } from 'react';
import { CallRoom } from '@wibechat/react';

export default function Call({ room }: { room: string }) {
  const [call, setCall] = useState<{ token: string; serverUrl: string } | null>(null);
  const [error, setError] = useState('');

  async function join() {
    setError('');
    // Ask YOUR server for a call token; the call key stays there.
    const res = await fetch('/api/calls/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ room }),
    });
    if (!res.ok) return setError('Could not start the call. Try again.');
    setCall(await res.json());
  }

  if (call) {
    return (
      <CallRoom
        token={call.token}
        serverUrl={call.serverUrl}
        style={{ height: '100vh' }}
        onLeave={() => setCall(null)}
        onError={(error) => setError(error.message)}
      />
    );
  }
  return (
    <div>
      <button onClick={join}>Join call</button>
      {error && <p>{error}</p>}
    </div>
  );
}
```

<!--/wb:only-->

<!--wb:only python-->

**Python**

Choose your framework. The WibeChat SDK is the same in both; only the way you load settings and write endpoints differs.

**Framework: Django**

### Install the SDK

Install the WibeChat Python SDK. This guide reads the keys with `python-decouple`; use whatever your project already uses for settings.

```bash
pip install "wibechat>=0.19.0" python-decouple
```

### Set your API keys

Add your chat and call keys from the WibeChat dashboard (**Profile → API Credentials**) to your `.env` file.

`.env`:

```bash
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

### Load the keys and create the clients

Django settings do not put `.env` values into the process environment, so pass the keys to the SDK yourself. Create each client once and reuse it.

`settings.py`:

```python
from decouple import config

WIBECHAT_CHAT_API_KEY = config("WIBECHAT_CHAT_API_KEY")
WIBECHAT_CALL_API_KEY = config("WIBECHAT_CALL_API_KEY")
```

`wibechat_clients.py`:

```python
from django.conf import settings
from wibechat import WibechatChat, WibechatClient

# Create each client once and reuse it: it keeps an HTTP session open.
chat = WibechatChat(api_key=settings.WIBECHAT_CHAT_API_KEY)
calls = WibechatClient(api_key=settings.WIBECHAT_CALL_API_KEY)
```

### Add a call token endpoint

Your web or mobile app asks this endpoint for a call token. Take the identity from the logged-in user, never from the request, and check here that this user may join this room.

`calls/views.py`:

```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from wibechat import WibechatAPIError

from wibechat_clients import calls

class CallTokenView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        room = str(request.data.get("room", "")).strip()
        if not room:
            return Response({"detail": "room is required."}, status=400)
        try:
            token = calls.get_token(
                room_name=room,
                user_identity=str(request.user.pk),  # from the login, never from the request
                user_name=request.user.get_username(),
            )
        except WibechatAPIError:  # an error answer, or WibeChat could not be reached (wibechat 0.15.0+)
            return Response({"detail": "Calls are unavailable right now."}, status=503)
        return Response({"token": token.access_token, "server_url": token.server_url})
```

The reply, `{"token": "...", "server_url": "..."}`, is what `<CallRoom>` in React and `WibeChatCall` in Flutter need to join the call.

### Send a chat message

Call the SDK directly from a view, a service or a background task.

`chat/views.py`:

```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from wibechat_clients import chat

class SendMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        result = chat.send_message(
            to=request.data["channel"],
            content=request.data["content"],
            topic="general",
        )
        return Response({"id": result["id"]})
```

**Framework: FastAPI**

### Install the SDK

Install the WibeChat Python SDK with `pydantic-settings`, which reads your keys from `.env`.

```bash
pip install "wibechat>=0.19.0" pydantic-settings
```

### Set your API keys

Add your chat and call keys from the WibeChat dashboard (**Profile → API Credentials**) to your `.env` file.

`.env`:

```bash
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

### Load the keys and create the clients

Read the keys through your settings and pass them to the SDK. Create each client once and reuse it.

`config.py`:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    wibechat_chat_api_key: str
    wibechat_call_api_key: str

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
```

`wibechat_clients.py`:

```python
from wibechat import WibechatChat, WibechatClient

from config import settings

# Create each client once and reuse it: it keeps an HTTP session open.
chat = WibechatChat(api_key=settings.wibechat_chat_api_key)
calls = WibechatClient(api_key=settings.wibechat_call_api_key)
```

### Add a call token endpoint

Your web or mobile app asks this endpoint for a call token. Take the identity from the logged-in user, never from the request, and check here that this user may join this room.

`calls.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from wibechat import WibechatAPIError

from auth import current_user  # your own login dependency
from wibechat_clients import calls

router = APIRouter()

class CallTokenRequest(BaseModel):
    room: str

@router.post("/calls/token")
async def call_token(body: CallTokenRequest, user=Depends(current_user)):
    try:
        # The SDK is synchronous, so run it off the event loop.
        token = await run_in_threadpool(
            calls.get_token,
            room_name=body.room,
            user_identity=str(user.id),  # from the login, never from the request
            user_name=user.name,
        )
    except WibechatAPIError:  # an error answer, or WibeChat could not be reached (wibechat 0.15.0+)
        raise HTTPException(503, "Calls are unavailable right now.")
    return {"token": token.access_token, "server_url": token.server_url}
```

The reply, `{"token": "...", "server_url": "..."}`, is what `<CallRoom>` in React and `WibeChatCall` in Flutter need to join the call.

### Send a chat message

The SDK is synchronous, so run each call through `run_in_threadpool` inside an `async def` endpoint.

`messages.py`:

```python
from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel

from auth import current_user  # your own login dependency
from wibechat_clients import chat

router = APIRouter()

class MessageRequest(BaseModel):
    channel: str
    content: str

@router.post("/messages")
async def send_message(body: MessageRequest, user=Depends(current_user)):
    result = await run_in_threadpool(
        chat.send_message,
        to=body.channel,
        content=body.content,
        topic="general",
    )
    return {"id": result["id"]}
```

<!--/wb:only-->

<!--wb:only javascript node-->

**JavaScript**

### Install the SDK

Install the WibeChat core JavaScript SDK. Use it in your server code (Node.js, or the server side of Next.js, Remix and the like): the keys must not reach the browser.

```bash
npm install @wibechat/core
```

### Set your API keys

Add your WibeChat chat and call keys to your `.env` file.

`.env`:

```bash
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

### Initialize the client

Create a `WibeChatClient` instance and use it throughout your app.

`client.js`:

```javascript
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({
  apiKey: process.env.WIBECHAT_CHAT_API_KEY,
});
```

### Send a message

Send messages to channels using the chat namespace.

`send.js`:

```javascript
await client.chat.sendMessage({
  to: 'general',
  content: 'Hello from vanilla JS!',
  topic: 'greetings',
});
```

### Generate a call token

Get a call token for joining a call room. Calls need your call key, so create a second client with it.

`call.js`:

```javascript
const callClient = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY });

const token = await callClient.calls.createToken({
  room: 'standup-room',
  identity: 'alice@example.com',
  name: 'Alice',
  ttl: 3600,
});
console.log(token); // call token (a JWT string)
```

<!--/wb:only-->

<!--wb:only rest-->

**REST API**

### Get your API key

Retrieve your API key from the [WibeChat Admin Portal](https://dashboard.wibechat.com). It starts with `wb_chat_`.

### List channels

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/channels/
```

### Send a message

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"to":"general","content":"Hello!","topic":"greetings"}' \
  https://gateway.wibechat.com/api/gateway/chat/messages/
```

### Generate a call token

```bash
curl -X POST \
  -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"room":"standup-room","identity":"alice@example.com","name":"Alice"}' \
  https://gateway.wibechat.com/api/gateway/calls/token/
```

<!--/wb:only-->
