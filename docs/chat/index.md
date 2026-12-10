<!-- https://developer.wibechat.com/chat/ -->
# Chat Integration

Embed full-featured messaging in your application: channels, messages, users, presence, and file uploads.

> **Pre-built components vs hooks:** Use pre-built components (`<ChatWindow>`, `<ChannelList>`, `<MessageList>`) for the fastest integration. Use hooks (`useChannels`, `useMessages`) when you need full control over the UI or want to build custom interfaces.

## Test Chat (Sandbox)

If you signed up on the website and chose chat, your own chat workspace is created automatically, usually within a minute. Until it is ready, your chat key works on a **private test chat**. If the workspace cannot be created automatically, the WibeChat team finishes it and you stay on the test chat meanwhile. It answers in the same format as the real chat, so the code you write now keeps working unchanged after the move.

| On the test chat | Details |
|---|---|
| Works | Channels (starts with `general`), sending and reading messages, users, presence, file uploads and [real-time events](https://developer.wibechat.com/realtime/). |
| Private | Only your organization's key can see it. Nothing is shared with other organizations. |
| One user | Every message is sent as your organization's owner account. [Creating chat users](https://developer.wibechat.com/api-reference/#ep-chat-users-post) and [user logins](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post) answer `503` until your workspace is connected. |
| Limits | Keeps your last 500 messages and up to 50 channels. Uploaded files are accepted (you get a `uri`) but not stored. |
| Moving to your workspace | Automatic; you keep the same key and get a "Chat is ready" email. Messages from the test chat are not copied over. |

To check which one your key is using, call [`GET /api/gateway/org/`](https://developer.wibechat.com/api-reference/#ep-org-get): `"chat_sandbox": true` means the test chat, `false` means your own workspace.

## Channels

Channels are group conversations. List, create, and select channels using the `useChannels` hook or pre-built components.

**React**

`components/ChannelSidebar.tsx`:

```tsx
import { ChannelList, useChannels } from '@wibechat/react';

// Option 1: Pre-built component
export default function Sidebar() {
  return (
    <ChannelList
      onChannelSelect={(name) => console.log(`Selected: ${name}`)}
    />
  );
}

// Option 2: Hook for custom UI
function CustomChannelList() {
  const { channels, loading, error, refetch } = useChannels();

  if (loading) return <p>Loading...</p>;
  if (error) return <p>Error: {error.message}</p>;

  return (
    <ul>
      {channels.map(ch => (
        <li key={ch.stream_id}>#{ch.name}</li>
      ))}
    </ul>
  );
}
```

**Python**

**Framework: Django**

In Django, call the SDK directly from a view, a service or a background task, using the clients from `wibechat_clients.py` in the [Quick Start](https://developer.wibechat.com/quickstart/).

**Framework: FastAPI**

The SDK is synchronous. Inside an `async def` endpoint, run each call through `run_in_threadpool`, for example `await run_in_threadpool(chat.get_streams)`.

`channels.py`:

```python
from wibechat import WibechatChat

chat = WibechatChat()  # uses WIBECHAT_CHAT_API_KEY

# List all channels
for s in chat.get_streams():
    print(f"#{s.name} (id={s.id}) — {s.description}")

# Create a channel
chat.create_channel(name="engineering", description="Engineering team")
```

**JavaScript**

```javascript
const channels = await client.chat.getChannels();
channels.forEach(ch => console.log(`#${ch.name}`));
```

**REST API**

```bash
# List channels
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/channels/
```

## Messages

Fetch message history with infinite scroll and send new messages using the `useMessages` hook.

**React**

`components/Messages.tsx`:

```tsx
import { useMessages, MessageList, MessageInput } from '@wibechat/react';

// Option 1: Pre-built components
function ChatView({ channel }) {
  return (
    <div>
      <MessageList channel={channel} />
      <MessageInput channel={channel} placeholder="Type a message..." />
    </div>
  );
}

// Option 2: Hook for custom UI
function CustomMessages({ channel }) {
  const {
    messages, loading, hasMore,
    loadMore, sendMessage,
  } = useMessages({ channel, pageSize: 50 });

  return (
    <div>
      {hasMore && <button onClick={loadMore}>Load older</button>}
      {messages.map(msg => (
        <div key={msg.id}>
          <strong>{msg.sender_full_name}</strong>: {msg.content}
        </div>
      ))}
      <button onClick={() => sendMessage('Hello!')}>Send</button>
    </div>
  );
}
```

**Python**

**Framework: Django**

In Django, call the SDK directly from a view, a service or a background task, using the clients from `wibechat_clients.py` in the [Quick Start](https://developer.wibechat.com/quickstart/).

**Framework: FastAPI**

The SDK is synchronous. Inside an `async def` endpoint, run each call through `run_in_threadpool`, for example `await run_in_threadpool(chat.get_streams)`.

`messages.py`:

```python
# Send a message to a channel
chat.send_message(
    to="general",
    content="Hello everyone!",
    topic="greetings",
)

# Send a direct message
chat.send_direct_message(
    to="alice@example.com",
    content="Hey, check this out.",
)

# Fetch message history
messages = chat.get_messages(
    stream="general",
    num_before=50,
)
for msg in messages:
    print(f"{msg.sender_name}: {msg.content}")  # content is rendered HTML
```

**JavaScript**

```javascript
// Send a message
await client.chat.sendMessage({
  to: 'general',
  content: 'Hello!',
  topic: 'greetings',
});

// Fetch message history
const messages = await client.chat.getMessages({
  channel: 'general',
  num_before: 50,
});
```

**REST API**

```bash
# Get messages
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://api.chat.zartek.in/api/gateway/chat/messages/?channel=general&num_before=50"

# Send a message
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"to":"general","content":"Hello!","topic":"greetings"}' \
  https://api.chat.zartek.in/api/gateway/chat/messages/
```

## Your App's Users

Your backend creates each of your app's users in chat and gets the login their app needs, with only your chat key. Do this on your server: the chat key must never be in an app.

1. When someone signs up in your app, create them: `POST /api/gateway/chat/users/`.
2. When they sign in, get their chat login: `POST /api/gateway/chat/users/token/` returns `email`, `api_key` and `server_url`.
3. Pass these to the user's app. It uses chat as that user at `server_url`.

*Python (wibechat 0.12.0 or later)*:

```
from wibechat import WibechatChat

chat = WibechatChat()  # reads WIBECHAT_CHAT_API_KEY

chat.create_user(email="asha@example.com", full_name="Asha")   # once, at sign-up
login = chat.get_user_login("asha@example.com")
# {"email": ..., "api_key": ..., "server_url": ...}  -> return this to the user's app

asha = chat.as_user("asha@example.com")  # or act as the user from your backend
asha.send_message(to="general", topic="hello", content="Hi!")

chat.deactivate_user("asha@example.com")  # when the user leaves
```

*JavaScript / Node.js (@wibechat/core 1.2.0 or later)*:

```
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY });

await client.chat.createUser({ email: 'asha@example.com', full_name: 'Asha' });  // once
const login = await client.chat.getUserLogin('asha@example.com');
// { email, api_key, server_url }  -> return this to the user's app

await client.chat.deactivateUser('asha@example.com');  // when the user leaves
```

Users who already had a chat account before you used these endpoints can still get a login: send their `password` too. These endpoints never change or deactivate those accounts.

On the [test chat](https://developer.wibechat.com/chat/#chat-sandbox) these user endpoints answer `503`; they work once your own chat workspace is connected.

## Build a Chat App (1-to-1, Ticks, Typing)

Everything a chat app needs works **as one of your users**: pass `user` (their email) and the action is done by that user, not by your organization. The user must be one you made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post). Your chat key stays on your server: your app calls your backend, and your backend calls WibeChat.

| Feature | How |
|---|---|
| 1-to-1 chat | `sendMessage({ type: 'direct', to, user })`, `getMessages({ user, with })` |
| Conversation list with unread counts | `getConversations({ user })` |
| Sent and read ticks | Sent: the message has an `id`. Read: `getReadBy(id, { user })` is not empty. Mark read with `markRead()` |
| "Typing…" | `setTyping()` to send; the `typing` event to show |
| Online / offline | `setPresence()` about once a minute; `getPresence()` and the `presence` event to show |
| Photos, videos, files | `uploadFile(file, name, { user })`, then send `[name](uri)` as the message |
| Voice messages | Record audio in your app, then the same as a file |
| Edit and delete | `editMessage()`, `deleteMessage()`; the others get `update_message` / `delete_message` |
| Emoji reactions | `addReaction()`, `removeReaction()`; the `reaction` event |
| Messages arriving live | `createUserEvents(login)` in the user's app |

**On your server** (JavaScript method names shown; Python and REST have the same actions):

*JavaScript / Node.js (@wibechat/core 1.3.0 or later)*:

```
import { WibeChatClient } from '@wibechat/core';

const chat = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY }).chat;
const me = 'alice@example.com';    // the signed-in user of YOUR app
const other = 'bob@example.com';

// 1. Conversation list (inbox): who, last message, unread count
const conversations = await chat.getConversations({ user: me });

// 2. Open a conversation and mark it read
const messages = await chat.getMessages({ user: me, with: other, num_before: 50 });
await chat.markRead({ user: me, with: other });

// 3. Send a 1-to-1 message as the user
const { id } = await chat.sendMessage({ type: 'direct', to: other, content: 'Hi Bob!', user: me });

// 4. Read ticks: sent = it has an id; read = someone is in read_by
const readBy = await chat.getReadBy(id, { user: me });

// 5. Typing and online status
await chat.setTyping({ user: me, to: other });              // again every few seconds while typing
await chat.setTyping({ user: me, to: other, op: 'stop' });
await chat.setPresence({ user: me });                       // about once a minute while the app is open

// 6. Photo, file or voice note: upload it, then send the link
const { uri } = await chat.uploadFile(file, 'voice-note.webm', { user: me });
await chat.sendMessage({ type: 'direct', to: other, content: `[voice-note.webm](${uri})`, user: me });

// 7. Edit, delete, react
await chat.editMessage(id, { content: 'Hi Bob 👋', user: me });
await chat.addReaction(id, 'thumbs_up', { user: other });
await chat.deleteMessage(id, { user: me });
```

*Python (wibechat 0.13.0 or later)*:

```
from wibechat import WibechatChat

chat = WibechatChat()  # reads WIBECHAT_CHAT_API_KEY
me, other = "alice@example.com", "bob@example.com"

conversations = chat.get_conversations(user=me)
messages = chat.get_messages(user=me, with_users=other, num_before=50)
chat.mark_read(user=me, with_users=other)

sent = chat.send_direct_message(to=other, content="Hi Bob!", user=me)
read_by = chat.get_read_by(sent["id"], user=me)

chat.set_typing(user=me, to=other)
chat.set_presence(user=me)

upload = chat.upload_file("voice-note.webm", user=me)
chat.send_direct_message(to=other, content=f"[voice-note.webm]({upload['uri']})", user=me)

chat.edit_message(sent["id"], content="Hi Bob 👋", user=me)
chat.add_reaction(sent["id"], "thumbs_up", user=other)
chat.delete_message(sent["id"], user=me)
```

**In the user's app**, open their own live updates with the login from [Get a user's chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post). This stream carries the user's 1-to-1 messages, which the organization stream does not. The login is that user's own; your chat key is never in the app.

*JavaScript (the user's app)*:

```
import { createUserEvents } from '@wibechat/core';

// `login` comes from YOUR server: chat.getUserLogin('alice@example.com')
const events = createUserEvents(login);

events.on('message', (e) => showMessage(e.payload.message));        // channels AND their 1-to-1 messages
events.on('typing', (e) => showTyping(e.payload.sender, e.payload.op));
events.on('presence', (e) => showOnline(e.payload.user_email, e.payload.presence.status));
events.on('update_message', (e) => replaceMessage(e.payload.message_id, e.payload.content));
events.on('delete_message', (e) => removeMessage(e.payload.message_id));
events.on('reaction', (e) => showReaction(e.payload));
events.on('read', (e) => clearUnread(e.payload.message_ids));
events.onStateChange((state) => showConnection(state));             // 'connected' | 'reconnecting' | ...

events.connect();
```

Three things make the app feel right:

- **Show a sent message at once.** Add it to the screen when the user presses Send, then replace it when `sendMessage` returns the `id`. Do not wait for the server first.
- **Read ticks are asked for, not pushed.** The `read` event goes only to the reader. For the sender, call `getReadBy()` when the conversation is open (for example every few seconds for the newest message).
- **Calls ring in your app.** WibeChat connects the call; playing a ringtone and showing "calling…" or "call ended" for a few seconds is part of your app's screen.

## Users & Presence

Show online/idle/offline status for users in your organization.

**React**

`components/UserSidebar.tsx`:

```tsx
import { UserList, useUsers, usePresence } from '@wibechat/react';

// Option 1: Pre-built component with presence indicators
<UserList />

// Option 2: Hooks for custom UI
function OnlineUsers() {
  const { users, loading } = useUsers();
  const { presences } = usePresence();

  return (
    <ul>
      {users.map(user => {
        const status = presences[user.email]?.aggregated?.status ?? 'offline';
        return (
          <li key={user.user_id}>
            {user.full_name} — {status}
          </li>
        );
      })}
    </ul>
  );
}
```

**Python**

**Framework: Django**

In Django, call the SDK directly from a view, a service or a background task, using the clients from `wibechat_clients.py` in the [Quick Start](https://developer.wibechat.com/quickstart/).

**Framework: FastAPI**

The SDK is synchronous. Inside an `async def` endpoint, run each call through `run_in_threadpool`, for example `await run_in_threadpool(chat.get_streams)`.

`users.py`:

```python
# List all users
for u in chat.get_users():
    print(f"{u['full_name']} ({u['email']})")

# Presence for everyone, keyed by email
for email, p in chat.get_presence().items():
    print(f"{email}: {p['aggregated']['status']}")
```

**JavaScript**

```javascript
const users = await client.chat.getUsers();
const presence = await client.chat.getPresence();
```

**REST API**

```bash
# List users
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/users/

# Get presence
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/presence/
```

## File Uploads

Upload files and include them in messages. Each file can be up to **100 MB**; a larger file is refused with `413`.

`components/FileUpload.tsx`:

```tsx
import { useChat } from '@wibechat/react';

function FileUploader() {
  const client = useChat();  // returns the WibeChatClient instance

  const handleUpload = async (file) => {
    // Upload a file
    const { uri } = await client.chat.uploadFile(file);

    // Send a message with the file link
    await client.chat.sendMessage({
      to: 'general',
      content: `Shared a file: [${file.name}](${uri})`,
      topic: 'files',
    });
  };

  return <input type="file" onChange={e => handleUpload(e.target.files[0])} />;
}
```
