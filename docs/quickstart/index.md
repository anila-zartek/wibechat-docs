<!-- https://developer.wibechat.com/quickstart/ -->
# Quick Start

Get up and running with WibeChat in 5 steps. Choose your platform to see tailored instructions.

> **Before you start:** You need a WibeChat account and its API keys. [Sign up](https://dashboard.wibechat.com/signup) to create your organization, or [log in](https://dashboard.wibechat.com) if you already have one. See [Create your account](https://developer.wibechat.com/authentication/).

**React**

### Install the SDK

Install the WibeChat React SDK. The core client (`@wibechat/core`) is included automatically as a dependency.

```bash
npm install @wibechat/react
```

### Set your API key

Add your chat and call keys to `.env.local`. You get them from the WibeChat Admin Portal.

`.env.local`:

```bash
NEXT_PUBLIC_WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
NEXT_PUBLIC_WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

### Wrap your app with WibeChatProvider

The provider initializes the SDK client and provides context to all child components. Import the styles CSS for pre-built component styling.

`app/layout.tsx`:

```tsx
import { WibeChatProvider } from '@wibechat/react';
import '@wibechat/react/styles.css';

export default function RootLayout({ children }) {
  return (
    <WibeChatProvider
      apiKey={process.env.NEXT_PUBLIC_WIBECHAT_CHAT_API_KEY}
    >
      {children}
    </WibeChatProvider>
  );
}
```

### Add a chat window

Drop in a fully-featured chat UI with channels, messages, and input — all in one component.

`components/Chat.tsx`:

```tsx
import { ChatWindow } from '@wibechat/react';

export default function Chat() {
  return (
    <ChatWindow
      defaultChannel="general"
      height="600px"
      showChannelList
    />
  );
}
```

### Add a call button

Generate a call token with `CallButton`, then show the call with `CallRoom`. Both come with `@wibechat/react`; the call screen's styles are in the stylesheet you imported above.

`components/Call.tsx`:

```tsx
import { useState } from 'react';
import { CallButton, CallRoom, WibeChatProvider } from '@wibechat/react';

export default function Call() {
  const [callState, setCallState] = useState(null);

  if (callState) {
    return (
      <CallRoom
        token={callState.token}
        serverUrl={callState.serverUrl}
        style={{ height: '100vh' }}
        onLeave={() => setCallState(null)}
      />
    );
  }

  // Calls need your call key, so CallButton gets its own provider.
  return (
    <WibeChatProvider apiKey={process.env.NEXT_PUBLIC_WIBECHAT_CALL_API_KEY}>
      <CallButton
        room="standup-room"
        identity="alice@example.com"
        name="Alice"
        onTokenGenerated={(token, serverUrl, room) => {
          setCallState({ token, serverUrl, room });
        }}
      />
    </WibeChatProvider>
  );
}
```

**Python**

Choose your framework. The WibeChat SDK is the same in both; only the way you load settings and write endpoints differs.

**Framework: Django**

### Install the SDK

Install the WibeChat Python SDK. This guide reads the keys with `python-decouple`; use whatever your project already uses for settings.

```bash
pip install "wibechat>=0.11.0" python-decouple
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
        except WibechatAPIError:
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
pip install "wibechat>=0.11.0" pydantic-settings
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
    except WibechatAPIError:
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

**JavaScript**

### Install the SDK

Install the WibeChat core JavaScript SDK. Works in any browser or Node.js environment.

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
  apiKey: 'wb_chat_xxxxxxxxxxxx',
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
const callClient = new WibeChatClient({ apiKey: 'wb_call_xxxxxxxxxxxx' });

const token = await callClient.calls.createToken({
  room: 'standup-room',
  identity: 'alice@example.com',
  name: 'Alice',
  ttl: 3600,
});
console.log(token); // call token (a JWT string)
```

**REST API**

### Get your API key

Retrieve your API key from the [WibeChat Admin Portal](https://dashboard.wibechat.com). It starts with `wb_chat_`.

### List channels

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/channels/
```

### Send a message

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"to":"general","content":"Hello!","topic":"greetings"}' \
  https://api.chat.zartek.in/api/gateway/chat/messages/
```

### Generate a call token

```bash
curl -X POST \
  -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"room":"standup-room","identity":"alice@example.com","name":"Alice"}' \
  https://api.chat.zartek.in/api/gateway/calls/token/
```
