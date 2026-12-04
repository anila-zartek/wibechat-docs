<!-- https://developer.wibechat.com/realtime/ -->
# Real-time Events

Subscribe to live events via Server-Sent Events (SSE) for messages, typing indicators, presence changes, and more.

## Connecting

Enable real-time events either via the provider prop or manually via the client.

```typescript
// Option 1, in the browser: via the provider (connects on mount). Requests go
// through your own /api/gateway route, which adds the key (see the Quick Start).
<WibeChatProvider
  apiKey="wb_proxy"
  baseUrl={window.location.origin}
  connectRealTime={true}
>
  {children}
</WibeChatProvider>

// Option 2, on your server (Node.js): the core client with your chat key
const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY });
client.connectRealTime();
```

## Event Types

Subscribe to specific event types using `client.events.on()`. Each subscription returns an unsubscribe function.

| Event | Payload | Description |
|---|---|---|
| `message` | `{ message: Message }` | New message received |
| `update_message` | `{ message_id, content?, subject? }` | Message edited |
| `delete_message` | `{ message_id, message_type }` | Message deleted |
| `typing` | `{ op: 'start'\|'stop', sender: { user_id, email } }` | Typing indicator |
| `presence` | `{ user_email, presence: { status, timestamp } }` | User online/idle/offline |
| `channel_created` | `{ channel: { stream_id, name, description } }` | New channel created |
| `channel_deleted` | `{ channel: { stream_id, name, description } }` | Channel deleted |
| `reaction` | `{ op: 'add'\|'remove', message_id, emoji_name, user_id }` | Reaction added/removed |
| `heartbeat` | `{}` | Keep-alive signal |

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
| `chat.message.created` | A chat message was sent | `message`: `id`, `type` (`channel` or `direct`), `channel`, `channel_id`, `topic`, `recipients` (direct only), `content` (HTML), `sender` (`id`, `email`, `name`), `sent_by_api`, `timestamp` |
| `chat.message.updated` | A chat message was edited, or moved to another topic | `message_id`, `message_ids`, `content`, `topic`, `previous_topic`, `channel_id`, `edited_by`, `edited_at` |
| `chat.message.deleted` | A chat message was deleted | `message_ids`, `type`, `channel_id`, `topic` |
| `chat.channel.created` | A chat channel was created | `channel`: `id`, `name`, `description`, `private` |

### Chat events

Chat events cover what your organization's chat account can see: messages in public channels and in channels it belongs to, and direct messages to or from it. Messages your own server sends through the API arrive too, with `"sent_by_api": true`: check it before replying to a message, or a reply would trigger itself. Events are sent within seconds; if WibeChat is restarting, events from those seconds may not be sent, so use [Get messages](https://developer.wibechat.com/api-reference/) to catch up when you need every message.

`chat.message.created`:

```json
{
  "id": "evt_9a2b7c4d1e0f3a6b5c8d7e2f",
  "type": "chat.message.created",
  "created": 1764840000,
  "organization": { "id": 22, "name": "Acme Talk" },
  "data": {
    "message": {
      "id": 12346,
      "type": "channel",
      "channel": "general",
      "channel_id": 3,
      "topic": "greetings",
      "recipients": null,
      "content": "<p>Hello everyone!</p>",
      "sender": { "id": 42, "email": "alice@example.com", "name": "Alice" },
      "sent_by_api": false,
      "timestamp": 1764840000
    }
  }
}
```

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

Answer with any `2xx` status within 8 seconds. Any other answer, or no answer, is retried after 1 minute, 5 minutes and 30 minutes (4 attempts in total). Redirects are not followed. Use **Send test event** in the dashboard to try your endpoint.
