<!-- https://developer.wibechat.com/realtime/ -->
# Real-time Events

Subscribe to live events via Server-Sent Events (SSE) for messages, typing indicators, presence changes, and more.

## Connecting

There are two kinds of live stream. Use the user's own stream in an app, and the organization's stream only on your server.

| Stream | Opened with | Where | What it carries |
|---|---|---|---|
| A user's own stream | That user's [chat login](https://developer.wibechat.com/chat/#chat-in-app): `userLogin`, `createUserClient(login)` or `?email=&user_key=` | In the user's app | The user's 1-to-1 and group messages, the messages of the channels they are a **member** of, typing, presence, reactions, edits, deletes and their own `read` updates |
| The organization's stream | Your chat key: `new WibeChatClient({ apiKey })` or `?api_key=` | On your server only | Channel messages and events of your organization. It does not carry users' 1-to-1 messages |

<!--wb:only react-->

```typescript
// Option 1, in a React app: the provider connects on mount when it has userLogin.
// `login` is the signed-in user's chat login, from your own backend.
<WibeChatProvider userLogin={login}>
  {children}
</WibeChatProvider>

// Option 2, in any JavaScript app: a client for one user
import { createUserClient } from '@wibechat/core';
const client = createUserClient(login);
client.connectRealTime();

// Option 3, on your server (Node.js): the core client with your chat key
const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY });
client.connectRealTime();
```

<!--/wb:only-->

The first event of every stream is `connected`. After that, events arrive as they happen, and a `heartbeat` about every 30 seconds keeps the stream open. Without an SDK, see [the event stream endpoint](https://developer.wibechat.com/api-reference/#ep-events-stream-get).

## Event Types

Subscribe to specific event types using `client.events.on()`. Each subscription returns an unsubscribe function.

| Event | Payload | Description |
|---|---|---|
| `connected` | `{ org }` | The first event of a stream, once it is open. `org` is your organization's short name |
| `message` | `{ message: Message }` | New message received. `content` is formatted HTML with emoji as real characters, the same as in the message list, so show both the same way. A 1-to-1 or group message has `type: "private"` and `display_recipient` as a list of people; a channel message has `type: "stream"` and the channel name |
| `update_message` | `{ message_id, content?, rendered_content?, subject?, edited, edit_timestamp }` | Message edited. `content` is the new text as typed, `rendered_content` the new HTML to show. `edited` is `true` and `edit_timestamp` is when (Unix seconds), so you can show "edited" |
| `delete_message` | `{ message_id, message_type }` | Message deleted |
| `read` | `{ op: 'add'\|'remove', message_ids }` | This user's messages marked read (or unread). Only on a [user's own stream](https://developer.wibechat.com/chat/#chat-app), and it goes to the reader, not to the sender |
| `typing` | `{ op: 'start'\|'stop', sender: { user_id, email }, message_type: 'direct'\|'channel', recipients?, channel_id?, topic? }` | Typing indicator. For `direct`, `recipients` is the emails in the conversation; for `channel`, `channel_id` and `topic` say where |
| `presence` | `{ user_email, presence: { status, timestamp } }` | User online/idle/offline (`active`, `idle`, `offline`) |
| `channel_created` | `{ channel: { stream_id, name, description } }` | New channel created |
| `channel_deleted` | `{ channel: { stream_id, name, description } }` | Channel deleted |
| `reaction` | `{ op: 'add'\|'remove', message_id, emoji_name, emoji_code, user_id }` | Reaction added/removed. It carries the `user_id` of who reacted, not their email |
| `heartbeat` | `{}` | Keep-alive signal, about every 30 seconds |

<!--wb:only react-->

```typescript
import { useChat } from '@wibechat/react';
import { useEffect } from 'react';

function RealtimeListener() {
  const client = useChat();

  useEffect(() => {
    // Subscribe to new messages
    const unsubMsg = client.events.on('message', (event) => {
      console.log('New message:', event.payload.message.content);
    });

    // Subscribe to typing events
    const unsubTyping = client.events.on('typing', (event) => {
      const { op, sender } = event.payload;
      console.log(`${sender.email} ${op === 'start' ? 'is typing...' : 'stopped typing'}`);
    });

    // Subscribe to presence changes
    const unsubPresence = client.events.on('presence', (event) => {
      const { user_email, presence } = event.payload;
      console.log(`${user_email} is ${presence.status}`);
    });

    // Monitor connection state
    const unsubState = client.events.onStateChange((state) => {
      console.log('Connection:', state);
      // 'disconnected' | 'connecting' | 'connected' | 'reconnecting'
    });

    return () => {
      unsubMsg();
      unsubTyping();
      unsubPresence();
      unsubState();
    };
  }, [client]);

  return null;
}
```

<!--/wb:only-->

> **Auto-reconnect:** The SSE connection automatically reconnects with exponential backoff (3s to 60s cap) if the connection drops. You don't need to handle reconnection logic manually.

## Webhooks

Webhooks tell **your server** when something happens, without keeping a connection open. Add an endpoint in the [dashboard](https://dashboard.wibechat.com/dashboard/webhooks) under **Webhooks**: a public `https://` address and the events you want. Each organization can have up to 5 endpoints.

| Event | Sent when | `data` fields |
|---|---|---|
| `call.participant_joined` | Someone joined a call | `room`, `room_id`, `call_type`, `participant`, `timestamp` |
| `call.participant_left` | Someone left a call | the same |
| `call.ended` | A call ended | `room`, `room_id`, `call_type`, `duration_seconds`, `timestamp` |
| `invoice.created` | A monthly invoice was created | `invoice_id`, `status`, `currency`, `total`, `period_start`, `period_end`, `due_date` |
| `invoice.paid` | An invoice was paid | the same |

Each event is a `POST` with a JSON body:

*Request body*:

```json
{
  "id": "evt_5c1f0a9b2e7d4c3a8b6f1e2d",
  "type": "call.ended",
  "created": 1764840000,
  "organization": { "id": 22, "name": "Acme Talk" },
  "data": { "room": "acmetalk_room1", "room_id": "RM_xxxxxxxx", "call_type": "video", "duration_seconds": 312, "timestamp": 1764840000 }
}
```

Headers: `X-WibeChat-Event` (the event name), `X-WibeChat-Delivery` (the event id, the same on every retry, so you can ignore duplicates) and `X-WibeChat-Signature`.

### Verify the signature

`X-WibeChat-Signature` looks like `t=1764840000,v1=5f8e…`. `v1` is an HMAC-SHA256, in hex, of `<t>.<raw body>` made with the endpoint's signing secret (shown in the dashboard). Compare it with your own, and refuse requests older than 5 minutes:

<!--wb:only python-->

```python
import hashlib, hmac, time

def is_from_wibechat(raw_body: bytes, signature_header: str, secret: str) -> bool:
    parts = dict(item.split("=", 1) for item in signature_header.split(","))
    timestamp = int(parts["t"])
    if abs(time.time() - timestamp) > 300:
        return False
    expected = hmac.new(secret.encode(), f"{timestamp}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, parts["v1"])
```

<!--/wb:only-->

Answer with any `2xx` status within 8 seconds. Any other answer, or no answer, is retried after 1 minute, 5 minutes and 30 minutes (4 attempts in total). Redirects are not followed. Use **Send test event** in the dashboard to try your endpoint.

For sample data of every event and complete endpoint examples, see the [Webhooks Guide](https://developer.wibechat.com/webhooks-guide/).
