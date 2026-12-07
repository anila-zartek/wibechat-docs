<!-- https://developer.wibechat.com/authentication/ -->
# Authentication

WibeChat issues one API key per service: a chat key and a call key (the call key covers audio and video). Your organization gets a key only for the services it has: a calls-only organization has just a call key, a chat-only organization just a chat key. All API requests require an `Authorization: Bearer` header. Call tokens are generated via the SDK.

## Create your account

You need a WibeChat account to get API keys. Signing up creates your own organization and makes you its admin.

### Open the sign-up page

Go to [dashboard.wibechat.com/signup](https://dashboard.wibechat.com/signup).

### Fill in the form

Your first and last name, your organization name, a region, your work email and a password of at least 8 characters.

### Choose what you need

Under **What do you need?** tick **Chat**, **Calls**, or both. Your dashboard and API keys follow this choice.

### Confirm your email

Press **Get Code** next to the verification code box and enter the 6-digit code we send to your email. The code is valid for 15 minutes; you can ask for a new one after a minute.

### Create the account

Accept the Terms of Service and Privacy Policy, then press **Create account**.

### Get your API keys

The last sign-up step, **Your account is ready**, shows your keys. Press **Download keys** to save them as a file of `.env` lines, the form used in this documentation, or copy a key with its copy icon. Keep them private. Then press **Go to dashboard**. Your keys are always in the dashboard under **Profile → API Credentials**.

| What a new organization gets | Details |
|---|---|
| Plan | Free. No card is needed to start. |
| Calls (audio and video), if you ticked Calls | Ready at once. The Audio and Video tabs are on in your dashboard and your `wb_call_` key works straight away. |
| Chat, if you ticked Chat | Your own chat workspace is created automatically, usually within a minute, and you get a "Chat is ready" email. Your `wb_chat_` key works from the first second: on a private [test chat](https://developer.wibechat.com/chat/#chat-sandbox) until the workspace is ready, then on the workspace, with no change on your side. You can also open your chat site (the link is in the email) and log in with your WibeChat email and password. |

## Log in

Once you have an account, you log in with the same email and password.

### Open the dashboard

Go to [dashboard.wibechat.com](https://dashboard.wibechat.com).

### Enter your email and password

Use the email you signed up with. No code is asked for at login; the email code is only for sign-up.

### Use your dashboard

You see your own organization only: usage, billing, your profile and your API keys under **Profile → API Credentials**.

If your organization was created for you by the WibeChat team, you do not need to sign up: log in with the email and password you were given.

## API Key

The [WibeChat Admin Portal](https://dashboard.wibechat.com) shows a key for each service your organization has: a chat key, a call key, or both. Use the chat key for `/chat/` and events endpoints, and the call key for `/calls/` endpoints. One call key covers both audio and video calls. A key used on another service's endpoints gets `403 Forbidden`.

| Key Prefix | Example | Description |
|---|---|---|
| `wb_chat_` | `wb_chat_a1b2c3d4e5f6` | Chat: channels, messages, users, presence, files, real-time events |
| `wb_call_` | `wb_call_a1b2c3d4e5f6` | Calls, audio and video: call tokens and rooms |

Older `wb_audio_` and `wb_video_` keys keep working on the `/calls/` endpoints. New integrations should use the `wb_call_` call key.

> **One client per key:** A `WibeChatClient` or `WibeChatProvider` holds one key. To use chat and calling in the same app, create one for each: for example, a provider with your chat key around chat components and another with your call key around `CallButton`.

## Python SDK

The Python SDK (`pip install "wibechat>=0.11.0"`) uses the same dashboard keys: your chat key for `WibechatChat` and your call key for `WibechatClient`. Versions before 0.5.0 used a chat account's email and API key and an `lk_` calling license key; those still work if you already have them.

## Using the API Key

All requests to the WibeChat gateway require the API key in the `Authorization` header.

**React**

Use the keys only in server code (Next.js route handlers, server actions, Node.js). The browser talks to your own routes; see the React tab of the [Quick Start](https://developer.wibechat.com/quickstart/) for a chat route and a call token route.

`app/api/channels/route.ts`:

```typescript
import { WibeChatClient } from '@wibechat/core';

// Server only: the SDK adds the Authorization header for you.
const chat = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY! });

export async function GET() {
  const channels = await chat.chat.getChannels();
  return Response.json({ channels });
}
```

```typescript
// Without the SDK: every request sends the key as a Bearer token (server only).
const response = await fetch('https://api.chat.zartek.in/api/gateway/chat/channels/', {
  headers: {
    Authorization: `Bearer ${process.env.WIBECHAT_CHAT_API_KEY}`,
    'Content-Type': 'application/json',
  },
});
```

**Python**

**Framework: Django**

In Django, call the SDK directly from a view, a service or a background task, using the clients from `wibechat_clients.py` in the [Quick Start](https://developer.wibechat.com/quickstart/).

**Framework: FastAPI**

The SDK is synchronous. Inside an `async def` endpoint, run each call through `run_in_threadpool`, for example `await run_in_threadpool(chat.get_streams)`.

```python
from wibechat import WibechatChat, WibechatClient

# Chat uses your wb_chat_ key
chat = WibechatChat(api_key="wb_chat_xxxxxxxxxxxx")

# Calling uses your wb_call_ call key
client = WibechatClient(api_key="wb_call_xxxxxxxxxxxx")

# Or read them from WIBECHAT_CHAT_API_KEY and WIBECHAT_CALL_API_KEY
chat = WibechatChat()
client = WibechatClient()
```

**JavaScript**

```javascript
import { WibeChatClient } from '@wibechat/core';

// The SDK handles auth headers automatically
const client = new WibeChatClient({
  apiKey: process.env.WIBECHAT_CHAT_API_KEY,
});

// Or use raw HTTP with Bearer token
const res = await fetch('https://api.chat.zartek.in/api/gateway/chat/channels/', {
  headers: { 'Authorization': 'Bearer wb_chat_xxxxxxxxxxxx' },
});
```

**REST API**

```bash
# Pass your API key as a Bearer token in every request
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/org/
```

## Call Room Tokens

Joining a call room requires a call token. Generate one using `client.calls.createToken()`.

```typescript
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY });

// Generate a call token
const token = await client.calls.createToken({
  room: 'standup-room',
  identity: 'alice@example.com',
  name: 'Alice',
  ttl: 3600,  // 1 hour (60–86400 seconds)
});

// Pass this token to the CallRoom component
```

> **Token security:** The `wb_chat_` API key is a publishable key — it's safe to use in client-side code (similar to Stripe's publishable key). Call tokens are short-lived JWTs generated through the WibeChat gateway. For additional security, you can proxy API calls through your backend.
