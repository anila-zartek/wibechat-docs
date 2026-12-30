<!-- https://developer.wibechat.com/chat/ -->
# Chat Integration

Embed full-featured messaging in your application: channels, messages, users, presence, and file uploads.

> **Pre-built components vs hooks:** Use pre-built components (`<ChatWindow>`, `<ChannelList>`, `<MessageList>`) for the fastest integration. Use hooks (`useChannels`, `useMessages`) when you need full control over the UI or want to build custom interfaces.

## Channels

Channels are group conversations with a name. List, create, join and select channels using the `useChannels` hook or pre-built components.

> **Only members get a channel's messages live:** A chat user sees your organization's public channels, and can read and post to them. But a channel's messages arrive **live** only for its **members**. Add your users to the channels they should follow: from your server with the organization's chat key (`add_channel_members`, `addChannelMembers`, or `members` when you create the channel), or let the signed-in user join a public channel from the app (`joinChannel`). See [Channel members](https://developer.wibechat.com/api-reference/#ep-chat-channels-members-post).

For a group chat between a few people you do not need a channel: send a direct message to several emails. Everyone in it gets the messages live, with unread counts. See [Build a Chat App](https://developer.wibechat.com/chat/#chat-app).

<!--wb:only react-->

**React**

`components/ChannelSidebar.tsx`:

```tsx
import { ChannelList, useChannels } from '@wibechat/react';

// Option 1: Pre-built component. It shows a "Join" button next to
// channels the signed-in user is not a member of.
export default function Sidebar() {
  return (
    <ChannelList
      onChannelSelect={(name) => console.log(`Selected: ${name}`)}
    />
  );
}

// Option 2: Hook for custom UI
function CustomChannelList() {
  const { channels, loading, error, joinChannel, leaveChannel } = useChannels();

  if (loading) return <p>Loading...</p>;
  if (error) return <p>Error: {error.message}</p>;

  return (
    <ul>
      {channels.map(ch => (
        <li key={ch.stream_id}>
          #{ch.name}
          {/* isMember: only members get the channel's messages live */}
          {ch.isMember === false && <button onClick={() => joinChannel(ch.name)}>Join</button>}
          {ch.isMember === true && <button onClick={() => leaveChannel(ch.name)}>Leave</button>}
        </li>
      ))}
    </ul>
  );
}
```

<!--/wb:only-->

<!--wb:only python-->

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

# Create a channel with its members. Only a member gets its messages live.
chat.create_channel(
    name="engineering",
    description="Engineering team",
    members=["alice@example.com"],
)

# Add, remove and list members later
chat.add_channel_members("engineering", ["bob@example.com"])
chat.remove_channel_members("engineering", "bob@example.com")
members = chat.get_channel_members("engineering")
# [{"user_id": 9, "email": "alice@example.com", "full_name": "Alice"}]
```

<!--/wb:only-->

<!--wb:only javascript node-->

**JavaScript**

<!--wb:only javascript node-->

```javascript
// On your server, with your chat key
const channels = await client.chat.getChannels();
channels.forEach(ch => console.log(`#${ch.name}`));

await client.chat.createChannel({ name: 'engineering', description: 'Engineering team' });
await client.chat.addChannelMembers('engineering', ['alice@example.com']);
await client.chat.removeChannelMembers('engineering', ['alice@example.com']);
const members = await client.chat.getChannelMembers('engineering'); // [{ email, full_name }]

// In a user's app, signed in with createUserClient(login)
const mine = await userClient.chat.getChannels();   // each has is_member: true | false
await userClient.chat.joinChannel('engineering');   // public channels
await userClient.chat.leaveChannel('engineering');
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only rest-->

**REST API**

```bash
# List channels
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/channels/

# Create a channel with its members
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"name":"engineering","members":["alice@example.com"]}' \
  https://gateway.wibechat.com/api/gateway/chat/channels/

# Add members to a channel (DELETE with the same body removes them)
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"channel":"engineering","emails":["bob@example.com"]}' \
  https://gateway.wibechat.com/api/gateway/chat/channels/members/
```

<!--/wb:only-->

## Messages

Fetch message history with infinite scroll and send new messages using the `useMessages` hook.

What a message looks like:

| Field | Channel message | 1-to-1 or group message |
|---|---|---|
| `type` | `"stream"` | `"private"` |
| `display_recipient` | The channel name (a string) | The people in the conversation: a list of `{ id, email, full_name }` |
| `subject` | The topic | Empty |
| `content` | Formatted HTML. Emoji are real characters (`👍`), so you can show the HTML as it is | The same |

You **send** a 1-to-1 or group message with `type: "direct"`; the message you **receive** has `type: "private"`.

<!--wb:only react-->

**React**

`components/Messages.tsx`:

```tsx
import { useMessages, MessageList, MessageInput } from '@wibechat/react';

// Option 1: Pre-built components. Give both the same useMessages() result,
// so what the input sends shows in the list at once.
function ChatView({ channel }) {
  const chat = useMessages({ channel });
  return (
    <div>
      <MessageList channel={channel} controller={chat} ownOnRight />
      <MessageInput
        channel={channel}
        onSend={chat.sendMessage}
        onSendFile={chat.sendFile}
        voiceMessages
        placeholder="Type a message..."
      />
    </div>
  );
}

// Option 2: Hook for custom UI
function CustomMessages({ channel }) {
  const {
    messages, loading, hasMore,
    loadMore, sendMessage, retry,
  } = useMessages({ channel, pageSize: 50 });

  return (
    <div>
      {hasMore && <button onClick={loadMore}>Load older</button>}
      {messages.map(msg => (
        <div key={msg.localId ?? msg.id} style={{ opacity: msg.pending ? 0.6 : 1 }}>
          <strong>{msg.sender_full_name}</strong>:{' '}
          {/* content is HTML */}
          <span dangerouslySetInnerHTML={{ __html: msg.content }} />
          {msg.failed && <button onClick={() => retry(msg.localId)}>Not sent. Try again</button>}
        </div>
      ))}
      <button onClick={() => sendMessage('Hello!')}>Send</button>
    </div>
  );
}
```

For a 1-to-1 conversation give `with` (the other person's email) instead of `channel`; for a group give several emails: `useMessages({ with: ['bob@example.com', 'carol@example.com'] })`.

<!--/wb:only-->

<!--wb:only python-->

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

<!--/wb:only-->

<!--wb:only javascript node-->

**JavaScript**

<!--wb:only javascript node-->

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

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only rest-->

**REST API**

```bash
# Get messages
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/?channel=general&num_before=50"

# Send a message
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"to":"general","content":"Hello!","topic":"greetings"}' \
  https://gateway.wibechat.com/api/gateway/chat/messages/
```

<!--/wb:only-->

## Your App's Users

Your backend creates each of your app's users in chat and gets the login their app needs, with only your chat key. Do this on your server: the chat key must never be in an app.

1. When someone signs up in your app, create them: `POST /api/gateway/chat/users/`.
2. When they sign in, get their chat login: `POST /api/gateway/chat/users/token/` returns `email`, `api_key` and `server_url`.
3. Pass `email` and `api_key` to the user's app. It signs in with them and uses chat as that user. `server_url` is the address of the chat server; the React, JavaScript and Flutter packages do not need it.

<!--wb:only python-->

*Python (wibechat 0.12.0 or later)*:

```
from wibechat import WibechatChat

chat = WibechatChat()  # reads WIBECHAT_CHAT_API_KEY

chat.create_user(email="asha@example.com", full_name="Asha")   # once, at sign-up
login = chat.get_user_login("asha@example.com")
# {"email": ..., "api_key": ..., "server_url": ...}  -> return email and api_key to the user's app

asha = chat.as_user("asha@example.com")  # or act as the user from your backend
asha.send_message(to="general", topic="hello", content="Hi!")

chat.deactivate_user("asha@example.com")  # when the user leaves
```

<!--/wb:only-->

<!--wb:only node-->

*JavaScript / Node.js (@wibechat/core 1.2.0 or later)*:

```
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY });

await client.chat.createUser({ email: 'asha@example.com', full_name: 'Asha' });  // once
const login = await client.chat.getUserLogin('asha@example.com');
// { email, api_key, server_url }  -> return email and api_key to the user's app

await client.chat.deactivateUser('asha@example.com');  // when the user leaves
```

<!--/wb:only-->

Creating a user never changes an account that already exists. To deactivate, reactivate or delete any user of your chat, see [Manage users](https://developer.wibechat.com/chat/#chat-user-management).

### Users who already had a chat account

If your app used chat before you started using these endpoints, your users already exist in the chat workspace. Do not create them again (that answers `409`). There are two ways to bring them in, and nothing is changed in their account either way.

**1. Your app already holds the user's chat login.** If your app already has the user's email and their own chat API key (from the way it signed in before), pass those to the package's sign-in as they are. WibeChat checks the login with your chat workspace the first time, links the user to your project, and the request goes through. There is nothing to add on your server and no extra step for the user.

**2. Your backend hands out the login.** Ask for the user's login **with their chat password**, once:

<!--wb:only python-->

*Python, your server*:

```
# The first time: send the password your backend already uses for this user's chat account.
login = chat.get_user_login("asha@example.com", password=chat_password)

# After that, the email alone is enough, like for a user you created here.
login = chat.get_user_login("asha@example.com")
```

<!--/wb:only-->

<!--wb:only node-->

*Node.js, your server*:

```
// The first time: send the password your backend already uses for this user's chat account.
const login = await client.chat.getUserLogin('asha@example.com', chatPassword);

// After that, the email alone is enough, like for a user you created here.
const again = await client.chat.getUserLogin('asha@example.com');
```

<!--/wb:only-->

```bash
curl -X POST https://gateway.wibechat.com/api/gateway/chat/users/token/ \
  -H "Authorization: Bearer $WIBECHAT_CHAT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "asha@example.com", "password": "<their chat password>"}'
```

Either way, the first request links the user to your project. From then on they can sign in inside your app with the React, JavaScript and Flutter packages (see [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app)), and you can manage them like any other user. Nothing is changed in their account: messages, contacts and history stay as they are.

- A practical way to move a live app over: in your "get chat login" route, try the email alone first; if the answer is `404`, send it again with the password. Each user is linked the first time they open the updated app.
- A user's own login that the workspace does not accept answers `401`. The same login is not checked again for five minutes, so correct it before retrying.
- Bots and workspace administrators are not linked. They still get their login, but the packages' app sign-in is not available for them.
- A wrong password answers `401` and links nothing.

## Build a Chat App (1-to-1, Ticks, Typing)

Everything a chat app needs works **as one of your users**: pass `user` (their email) and the action is done by that user, not by your organization. The user must be one you made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post), or one who [already had a chat account](https://developer.wibechat.com/chat/#chat-existing-users) and has been linked. Your chat key stays on your server: your app calls your backend, and your backend calls WibeChat.

| Feature | How |
|---|---|
| 1-to-1 chat | `sendMessage({ type: 'direct', to, user })`, `getMessages({ user, with })` |
| Group chat without a channel | The same, with several emails: `to: 'bob@example.com,carol@example.com'`, `with: ['bob@example.com', 'carol@example.com']`. Everyone in it gets the messages live |
| Channels | Only members get a channel's messages live. On your server: `addChannelMembers(name, emails)`. In the app: `joinChannel(name)` (public channels); `getChannels()` gives `is_member` |
| Conversation list with unread counts | `getConversations({ user })` |
| Sent and read ticks | Sent: the message has an `id`. Read: `getReadBy(id, { user })` is not empty. Mark read with `markRead()`. Read checks have their own allowance, see below |
| "Typing…" | `setTyping()` to send; the `typing` event to show |
| Online / offline | `setPresence()` about once a minute; `getPresence()` and the `presence` event to show |
| Photos, videos, files | `uploadFile(file, name, { user })`, then send `[name](uri)` as the message |
| Voice messages | Record audio in your app, then the same as a file |
| Edit and delete | `editMessage()`, `deleteMessage()`; the others get `update_message` (with `edited: true` and `edit_timestamp`, to show "edited") / `delete_message` |
| Emoji reactions | `addReaction()`, `removeReaction()`; the `reaction` event |
| Messages arriving live | `createUserEvents(login)` in the user's app |
| Chats screen with pinned people | [Contacts](https://developer.wibechat.com/chat/#chat-contacts): one call, pinned first, with unread counts and the last message |
| Delete for me, delete several, clear chat | [Delete and clear](https://developer.wibechat.com/chat/#chat-delete-clear) |
| Replies under a message | [Reply threads](https://developer.wibechat.com/chat/#chat-replies), with their own reactions |
| Profile picture, block a person, delete my account | [Manage users](https://developer.wibechat.com/chat/#chat-user-management) |
| An admin screen that shows what users wrote to each other | [Admin: read users' conversations](https://developer.wibechat.com/chat/#chat-admin-read), with the admin key |
| Blocked words, contact details filter, warn and ban | [Moderation](https://developer.wibechat.com/chat/#chat-moderation): rules you switch on, and two errors your app shows |

**On your server** (JavaScript method names shown; Python and REST have the same actions):

<!--wb:only node-->

*JavaScript / Node.js (@wibechat/core 1.5.0 or later)*:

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

// 8. Channels: add the people who should get its messages live
await chat.addChannelMembers('general', [me, other]);
```

<!--/wb:only-->

<!--wb:only python-->

*Python (wibechat 0.15.0 or later)*:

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

chat.add_channel_members("general", [me, other])  # only members get a channel's messages live
```

<!--/wb:only-->

**In the user's app**, open their own live updates with the login from [Get a user's chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post). This stream carries the user's 1-to-1 and group messages, which the organization stream does not, and the messages of the channels the user is a member of. The login is that user's own; your chat key is never in the app.

<!--wb:only javascript node-->

*JavaScript (the user's app)*:

```
import { createUserEvents } from '@wibechat/core';

// `login` comes from YOUR server: chat.getUserLogin('alice@example.com')
const events = createUserEvents(login);

events.on('message', (e) => showMessage(e.payload.message));        // 1-to-1, group, and channels they are a member of
events.on('typing', (e) => showTyping(e.payload.sender, e.payload.op));
events.on('presence', (e) => showOnline(e.payload.user_email, e.payload.presence.status));
events.on('update_message', (e) => replaceMessage(e.payload.message_id, e.payload.rendered_content)); // e.payload.edited is true: show "edited"
events.on('delete_message', (e) => removeMessage(e.payload.message_id));
events.on('reaction', (e) => showReaction(e.payload));
events.on('read', (e) => clearUnread(e.payload.message_ids));
events.onStateChange((state) => showConnection(state));             // 'connected' | 'reconnecting' | ...

events.connect();
```

<!--/wb:only-->

Three things make the app feel right:

- **Show a sent message at once.** Add it to the screen when the user presses Send, then replace it when `sendMessage` returns the `id`. Do not wait for the server first.
- **Read ticks are asked for, not pushed.** The `read` event goes only to the reader. For the sender, call `getReadBy()` for the newest own message of the open conversation, and slow down by yourself: every 10 seconds for the first minute, then every 30 seconds, then every 60 seconds, and stop once it is read. Read checks have their own allowance of 1,000 requests an hour per user, separate from all other requests, so they cannot lock a user out of chat. The React hook `useReadBy` does all of this for you.
- **Typing.** Send `start` at most every few seconds while the user types, and `stop` after 5 seconds without a keystroke or when the message is sent. Hide the other person's "typing…" when they stop, when their message arrives, or 10 seconds after their last update.
- **Emoji are real characters.** Message `content` is HTML with emoji as characters, in lists and in live updates, so show it as it is.
- **Calls ring in your app.** WibeChat connects the call; playing a ringtone and showing "calling…" or "call ended" for a few seconds is part of your app's screen.

## Chat Inside Your App (React, JavaScript, Flutter)

An app in a browser or on a phone must never hold your `wb_chat_` key. Instead it signs in as **one chat user**, with that user's own chat login. A signed-in app can do everything a chat user does (read and send messages, conversations, joining public channels, ticks, typing, reactions, files, live updates) and nothing else: it cannot act as another user, create users or use your key's other powers.

### Your backend hands out the login

Add one endpoint for logged-in users that returns their chat login from [Get a user's chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post).

<!--wb:only node-->

*JavaScript / Node.js (your backend)*:

```
// Your backend, for logged-in users only. Never take the email from the request.
app.get('/chat/login', requireLogin, async (req, res) => {
  const login = await chat.getUserLogin(req.user.email);   // chat = new WibeChatClient({ apiKey: WIBECHAT_CHAT_API_KEY }).chat
  res.json({ email: login.email, api_key: login.api_key });
});
```

<!--/wb:only-->

<!--wb:only python-->

*Python (your backend)*:

```
# Django REST Framework (FastAPI and Flask are the same idea)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def chat_login(request):
    login = chat.get_user_login(request.user.email)   # chat = WibechatChat()
    return Response({"email": login["email"], "api_key": login["api_key"]})
```

<!--/wb:only-->

### The app signs in with it

<!--wb:only react-->

**React** (`@wibechat/react` 2.6.0 or later, with `@wibechat/core` 1.9.0 or later). The provider connects live updates and keeps the user online. `ChatWindow` is a complete screen: 1-to-1 conversations with unread counts, "New chat", channels with a "Join" button, own messages on the right, sent and read ticks, "typing…", reactions, edit and delete, photos, files and recorded voice messages, online status and a "Reconnecting…" bar. It opens at the newest message and stays there as messages arrive, unless the user has scrolled up.

<!--wb:only react-->

`React`:

```
import { WibeChatProvider, ChatWindow } from '@wibechat/react';
import '@wibechat/react/styles.css';

export default function Chat({ login }) {      // login = the reply of GET /chat/login
  return (
    <WibeChatProvider userLogin={login} colorScheme="auto">
      <ChatWindow height="100vh" />
    </WibeChatProvider>
  );
}
```

<!--/wb:only-->

For your own design use the hooks. Each one is described in the [SDK Reference](https://developer.wibechat.com/sdk-reference/).

<!--wb:only react-->

*React (your own screens)*:

```
const { conversations, totalUnread } = useConversations();
const { channels, joinChannel } = useChannels();           // channels[i].isMember
const chat = useMessages({ with: 'bob@example.com' });      // or { channel: 'general' }
const { typingUsers, notifyTyping, stopTyping } = useTyping({ with: 'bob@example.com' });
const { isRead } = useReadBy(lastOwnMessageId);             // read tick for a message you sent
const { presences } = usePresence();
const state = useConnectionState();                         // 'connected' | 'reconnecting' | ...
const { url } = useFileUrl('/user_uploads/…/voice-note.webm');
const { currentUser, currentUserId } = useWibeChat();       // who is signed in

await chat.sendMessage('Hi Bob!');     // shows at once
await chat.sendFile(file);             // photo, document or recorded voice message: shows at once
await chat.addReaction(id, 'thumbs_up');
await chat.editMessage(id, 'Hi Bob 👋');
await chat.deleteMessage(id);
```

<!--/wb:only-->

- **Sent messages show at once.** `sendMessage` adds the message as `pending`; if it fails it becomes `failed` and `retry(localId)` sends it again. A message sent while the conversation is still loading is kept.
- **Files show at once too.** `sendFile(file)` adds a `pending` message with `localFile` (`name`, `size`, `type`, `previewUrl` for images, `uploading`) while it uploads. If the upload or the send fails the message becomes `failed`, and `retry` works for it.
- **Emoji are characters.** `content` is HTML with emoji as real characters. `renderEmoji(html)` is there for HTML from other places.
- **Typing.** Call `notifyTyping()` on every keystroke: it tells the others at most every 4 seconds and stops by itself after 5 seconds. `typingUsers` forgets someone when they stop, when their message arrives, or 10 seconds after their last update.
- **Read ticks.** `useReadBy(id)` asks at once, then every 10 seconds for the first minute, every 30 seconds after that and every 60 seconds once five minutes have passed, and stops when the message is read. `isRead` is `false` at once when you give it another message. Watch only the newest own message of the open conversation.
- **Channels.** `useChannels()` gives `isMember` for each channel and `joinChannel(name)` / `leaveChannel(name)`. The user gets a channel's messages live only after joining.
- **After reconnecting**, call `chat.refetch()`: it loads the newest page again and keeps messages that are still being sent.

<!--/wb:only-->

<!--wb:only javascript-->

**Any JavaScript app** (`@wibechat/core` 1.9.0 or later): Vue, Angular, Svelte or plain JavaScript.

<!--wb:only javascript node-->

*JavaScript (the browser)*:

```
import { createUserClient } from '@wibechat/core';

const login = await fetch('/chat/login', { credentials: 'include' }).then((r) => r.json());
const client = createUserClient(login);
client.connectRealTime();

const conversations = await client.chat.getConversations();
const messages = await client.chat.getMessages({ with: 'bob@example.com', num_before: 50 });
await client.chat.markRead({ with: 'bob@example.com' });

const { id } = await client.chat.sendMessage({ type: 'direct', to: 'bob@example.com', content: 'Hi Bob!' });
const readBy = await client.chat.getReadBy(id);           // read ticks
await client.chat.setTyping({ to: 'bob@example.com' });
await client.chat.setPresence();                          // about once a minute

const { uri } = await client.chat.uploadFile(file, 'photo.jpg');
await client.chat.sendMessage({ type: 'direct', to: 'bob@example.com', content: `[photo.jpg](${uri})` });
const viewable = await client.chat.getFileUrl(uri);       // to show it: valid about a minute

client.events.on('message', (e) => showMessage(e.payload.message));
client.events.on('typing', (e) => showTyping(e.payload.sender, e.payload.op));
client.events.onStateChange((state) => showConnection(state));

// Channels: the user gets a channel's messages live only as a member
const channels = await client.chat.getChannels();        // each has is_member
await client.chat.joinChannel('general');                 // public channels
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only flutter-->

**Flutter** (`wibechat_flutter: ^0.14.0`).

```dart
import 'package:wibechat_flutter/wibechat_flutter.dart';

// login = the reply of GET /chat/login on your backend
final chat = WibeChatChat(email: login['email'], apiKey: login['api_key']);

final conversations = await chat.getConversations();
final messages = await chat.getMessages(withUser: 'bob@example.com', numBefore: 50);
await chat.markRead(withUser: 'bob@example.com');

final id = await chat.sendDirectMessage(to: 'bob@example.com', content: 'Hi Bob!');
final readBy = await chat.getReadBy(id);                    // read ticks
await chat.setTyping(to: 'bob@example.com');
await chat.setPresence();                                   // about once a minute

final link = await chat.uploadFile(bytes, 'voice-note.m4a');
await chat.sendDirectMessage(to: 'bob@example.com', content: '[voice-note.m4a]($link)');
final address = await chat.getFileUrl(link);                // to play it: valid about a minute

chat.events.listen((event) {
  if (event.type == 'message') showMessage(event.message!);
});
chat.connectionState.addListener(showConnection);
// On logout: chat.dispose();
```

<!--/wb:only-->

### Load once, and wait before trying again

Load the conversation list **once**, when chat opens, and keep it up to date from live updates. Do not reload it on a timer, on every screen build, or in a loop when a request fails. An app that reloads in a loop is slowed down for its own users: the answer becomes `429` (too many requests), and the chat list stays empty until the app stops.

- **One load at a time.** Do not start a second load while the first is still running.
- **Wait before trying again.** After a failed request wait 2 seconds, then 4, then 8, up to a minute. When the answer has a `Retry-After` header, wait at least that long.
- **Do not repeat a wrong request.** A `400`, `401`, `403` or `404` will fail again; show the error.
- **Keep the sign-in.** Ask your backend for the user's chat login once and reuse it; do not sign in again before every request.

The **Flutter package** (0.7.0 and later) does this for you: loads made at the same moment share one request, the conversation, contact, user and channel lists are reused for 2 seconds (pass `refresh: true` for pull to refresh), a failed read is tried again up to 2 times with a growing wait, sending is never repeated, and after a `429` every request waits as long as the server asked. When a call still fails, `WibeChatChatException` has `isTemporary` (trying later can work) and `retryAfter`.

**Other platforms** (Swift, Kotlin, React Native) use the same sign-in over REST: send `Authorization: Bearer wbu_<token>`, where the token is the text `email:api_key` encoded as URL-safe base64 without padding. No `user` field is needed. The chat endpoints that accept it are marked "user sign-in" in the [API Reference](https://developer.wibechat.com/api-reference/). Each signed-in user has their own limit of 1,000 requests an hour, plus a separate 1,000 an hour for read checks (`read-by`). See [Rate limits](https://developer.wibechat.com/api-reference/#rate-limits).

**Uploaded files are private.** A message holds a link such as `/user_uploads/…/photo.jpg`. To show the photo or play the voice note, ask for a viewable address with [Get a link to a file](https://developer.wibechat.com/api-reference/#ep-chat-files-url-get) just before; it works for about a minute.

### Notifications while the app is closed (Android)

The live connection only runs while the app is open. For a notification when the app is closed, WibeChat sends it through **your own Firebase project**. There are two things to do, once each:

1. **Connect your Firebase project (dashboard, once per project).** In the [Firebase console](https://console.firebase.google.com) open your project, then Project settings, Service accounts, and choose *Generate new private key*. That downloads a `.json` file. In the WibeChat dashboard open **Profile**, find **Push notifications**, and upload the file. The card then shows "Connected to Firebase project ...". Use the same Firebase project your Android app is built with, or the notifications are refused.
2. **Register each phone (app, after sign-in).** Give WibeChat the phone's Firebase Cloud Messaging token, as below.

Your app still gets the token and shows the notification itself (for example with `firebase_messaging`); WibeChat only needs to know where to send it. Until a key is uploaded, phones can be registered but no notification is sent. Keep the key file private: upload it only in the dashboard and never put it in an app.

<!--wb:only flutter-->

`Flutter`:

```
final token = await FirebaseMessaging.instance.getToken();
if (token != null) await chat.registerPushDevice(token);          // after sign-in
FirebaseMessaging.instance.onTokenRefresh.listen(chat.registerPushDevice);  // when the token changes

await chat.removePushDevice(token);                             // when the user logs out
```

<!--/wb:only-->

Other apps call [Register a user's phone](https://developer.wibechat.com/api-reference/#ep-chat-push-devices-post) and [Remove a user's phone](https://developer.wibechat.com/api-reference/#ep-chat-push-devices-delete) with the user sign-in. Android only for now. If your app already registered phones with the chat server directly, those registrations keep working.

## Chats Screen: Contacts and Pins

For the list of people on your app's chats screen, ask for the user's **contacts**: everyone they have a 1-to-1 chat with, in **one call**, pinned people first and then the newest conversation first, each with the unread count and a one-line preview of the last message. Do not load every user of your organization, and do not look people up by email one by one: both are slow with many users and use up the request limit.

- [List contacts](https://developer.wibechat.com/api-reference/#ep-chat-contacts-get): `GET /chat/contacts/`, with `search` to filter by name or email.
- [Pin](https://developer.wibechat.com/api-reference/#ep-chat-contact-pin-post) and [unpin](https://developer.wibechat.com/api-reference/#ep-chat-contact-pin-delete) a person: `POST` / `DELETE /chat/contacts/{email}/pin/`.
- Load the list when the screen opens and after reconnecting. While it is open, update it from live `message` and `read` events instead of asking again.
- Contacts are 1-to-1 chats only. Group conversations are in [conversations](https://developer.wibechat.com/api-reference/#ep-chat-conversations-get) and channels in [channels](https://developer.wibechat.com/api-reference/#ep-chat-channels-get). To start a chat with someone new, let the user pick a person (from your own app's users, or [List users](https://developer.wibechat.com/api-reference/#ep-chat-users-get) once) and send the first message.

<!--wb:only rest apprest-->

*REST (inside the user's app, with their sign-in)*:

```
# The chats screen: one call
curl -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/contacts/

# Pin Bob to the top, and unpin him
curl -X POST -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/contacts/bob@example.com/pin/
curl -X DELETE -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/contacts/bob@example.com/pin/
```

<!--/wb:only-->

<!--wb:only rest-->

*REST (your server, chat key)*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/contacts/?user=alice@example.com&search=bo"
```

<!--/wb:only-->

**With the packages:**

<!--wb:only react-->

*React (@wibechat/react 2.5.0 or later)*:

```
import { useContacts } from '@wibechat/react';

const { contacts, totalUnread, loading, pin, unpin, refetch } = useContacts({ search });
// contacts[i]: { email, full_name, avatar_url, unread_count, is_pinned, last_message }
// kept up to date from live updates; pin(email) / unpin(email) reorder the list
```

<!--/wb:only-->

<!--wb:only javascript-->

*JavaScript, the user's app (@wibechat/core 1.8.0 or later)*:

```
const client = createUserClient(login);                  // login from your backend

const contacts = await client.chat.getContacts();         // or getContacts({ search: 'bo' })
await client.chat.pinContact('bob@example.com');
await client.chat.unpinContact('bob@example.com');
```

<!--/wb:only-->

<!--wb:only flutter-->

*Flutter (wibechat_flutter 0.5.0 or later)*:

```
final contacts = await chat.getContacts();                // or getContacts(search: 'bo')
for (final c in contacts) {
  print('${c.fullName} ${c.unreadCount} ${c.lastMessage?.text}');   // text as typed, not HTML
}
await chat.pinContact('bob@example.com');
await chat.unpinContact('bob@example.com');
```

<!--/wb:only-->

<!--wb:only python-->

*Python, your server (wibechat 0.17.0 or later)*:

```
contacts = chat.get_contacts(user="alice@example.com", search="bo")
chat.pin_contact("bob@example.com", user="alice@example.com")
chat.unpin_contact("bob@example.com", user="alice@example.com")
```

<!--/wb:only-->

<!--wb:only node-->

*JavaScript / Node.js, your server (@wibechat/core 1.8.0 or later)*:

```
const contacts = await chat.getContacts({ user: 'alice@example.com' });
await chat.pinContact('bob@example.com', { user: 'alice@example.com' });
await chat.unpinContact('bob@example.com', { user: 'alice@example.com' });
```

<!--/wb:only-->

## Delete for Me, Delete Several, Clear Chat

| Button in your app | Request | Who stops seeing it |
|---|---|---|
| Delete (for everyone) | [`DELETE /chat/messages/{id}/`](https://developer.wibechat.com/api-reference/#ep-chat-message-delete) | Everyone; the others get a `delete_message` event |
| Delete for me | [`DELETE /chat/messages/{id}/?for_me=true`](https://developer.wibechat.com/api-reference/#ep-chat-message-delete) | Only this user |
| Delete selected messages | [`POST /chat/messages/delete/`](https://developer.wibechat.com/api-reference/#ep-chat-messages-delete-post) with `message_ids` (up to 100) | Everyone |
| Clear chat | [`POST /chat/conversations/clear/`](https://developer.wibechat.com/api-reference/#ep-chat-conversations-clear-post) with `with` | Only this user: every message of that 1-to-1 chat |

"Delete for me" and "Clear chat" change only what this user sees, so the app removes those messages from its own screen when the request succeeds. The others are not told.

<!--wb:only rest apprest-->

*REST (inside the user's app, with their sign-in)*:

```
# Delete for me
curl -X DELETE -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/12350/?for_me=true"

# Delete several messages for everyone
curl -X POST -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"message_ids":[12350,12351,12352]}' \
  https://gateway.wibechat.com/api/gateway/chat/messages/delete/

# Clear the chat with Bob (only for me)
curl -X POST -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"with":"bob@example.com"}' \
  https://gateway.wibechat.com/api/gateway/chat/conversations/clear/
```

<!--/wb:only-->

**With the packages:**

<!--wb:only react-->

*React (@wibechat/react 2.5.0 or later)*:

```
const chat = useMessages({ with: 'bob@example.com' });
await chat.deleteMessage(id);                    // for everyone
await chat.deleteMessage(id, { forMe: true });   // hidden only for this user

const { client } = useWibeChat();                // acts as the signed-in user
await client.chat.deleteMessages([12350, 12351]);
await client.chat.clearConversation({ with: 'bob@example.com' });
```

<!--/wb:only-->

<!--wb:only javascript-->

*JavaScript, the user's app (@wibechat/core 1.8.0 or later)*:

```
await client.chat.deleteMessage(12350, { forMe: true });            // delete for me
await client.chat.deleteMessages([12350, 12351, 12352]);            // for everyone, up to 100
const cleared = await client.chat.clearConversation({ with: 'bob@example.com' });   // for me only
```

<!--/wb:only-->

<!--wb:only flutter-->

*Flutter (wibechat_flutter 0.5.0 or later)*:

```
await chat.deleteMessage(id, forMe: true);                 // delete for me
await chat.deleteMessages([id1, id2, id3]);                // for everyone, up to 100
final cleared = await chat.clearConversation('bob@example.com');   // for me only
```

<!--/wb:only-->

<!--wb:only python-->

*Python, your server (wibechat 0.17.0 or later)*:

```
me = "alice@example.com"
chat.delete_message(12350, user=me, for_me=True)
chat.delete_messages([12350, 12351, 12352], user=me)
cleared = chat.clear_conversation(user=me, with_user="bob@example.com")
```

<!--/wb:only-->

## Reply Threads

Any message can have a thread of replies under it, with its own reactions. Show a "2 replies" link under the message and open the thread when it is tapped.

- [List replies](https://developer.wibechat.com/api-reference/#ep-chat-message-replies-get): `GET /chat/messages/{id}/replies/`, oldest first, the newest page when you give no `after_id` / `before_id`. Use `before_id` (the oldest reply you have) to load older ones, and `after_id` (the newest you have) to catch up.
- [Reply](https://developer.wibechat.com/api-reference/#ep-chat-message-replies-post): `POST /chat/messages/{id}/replies/` with `content`. The answer has the new `reply` and the new `reply_count`.
- [Delete a reply](https://developer.wibechat.com/api-reference/#ep-chat-reply-delete): `DELETE /chat/replies/{id}/`. Its writer, the sender of the message, or a workspace admin may.
- [React to a reply](https://developer.wibechat.com/api-reference/#ep-chat-reply-reactions-post) and [remove the reaction](https://developer.wibechat.com/api-reference/#ep-chat-reply-reactions-delete): `POST` / `DELETE /chat/replies/{id}/reactions/` with `emoji`.

<!--wb:only rest apprest-->

*REST (inside the user's app, with their sign-in)*:

```
# Open the thread under message 12350
curl -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/12350/replies/?limit=50"

# Reply
curl -X POST -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"content":"Agreed, 5 works"}' \
  https://gateway.wibechat.com/api/gateway/chat/messages/12350/replies/

# React to reply 501, then remove the reaction
curl -X POST -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"emoji":"heart"}' \
  https://gateway.wibechat.com/api/gateway/chat/replies/501/reactions/
curl -X DELETE -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/replies/501/reactions/?emoji=heart"

# Delete reply 501
curl -X DELETE -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/replies/501/
```

<!--/wb:only-->

Replies do not arrive as live updates: load the thread when it is opened, and again after the user sends a reply or comes back to it.

**With the packages:**

<!--wb:only react-->

*React (@wibechat/react 2.5.0 or later)*:

```
import { useReplies } from '@wibechat/react';

const thread = useReplies(messageId);
// thread.replies (oldest first), thread.replyCount, thread.hasOlder, thread.loadOlder()
await thread.sendReply('Agreed, 5 works');
await thread.addReaction(replyId, 'heart');
await thread.removeReaction(replyId, 'heart');
await thread.deleteReply(replyId);
```

<!--/wb:only-->

<!--wb:only javascript-->

*JavaScript, the user's app (@wibechat/core 1.8.0 or later)*:

```
const page = await client.chat.getReplies(12350);          // { replies, reply_count, found_oldest, found_newest }
const older = await client.chat.getReplies(12350, { before_id: page.replies[0].id });
const { reply } = await client.chat.addReply(12350, 'Agreed, 5 works');
await client.chat.addReplyReaction(reply.id, 'heart');
await client.chat.removeReplyReaction(reply.id, 'heart');
await client.chat.deleteReply(reply.id);
```

<!--/wb:only-->

<!--wb:only flutter-->

*Flutter (wibechat_flutter 0.5.0 or later)*:

```
final page = await chat.getReplies(messageId);             // newest page, oldest first
if (!page.foundOldest) {
  final older = await chat.getReplies(messageId, beforeId: page.replies.first.id);
}
final reply = await chat.addReply(messageId, 'Agreed, 5 works');
await chat.addReplyReaction(reply.id, 'heart');
await chat.removeReplyReaction(reply.id, 'heart');
await chat.deleteReply(reply.id);
```

<!--/wb:only-->

<!--wb:only python-->

*Python, your server (wibechat 0.17.0 or later)*:

```
me = "bob@example.com"
reply = chat.add_reply(12350, "Agreed, 5 works", user=me)["reply"]
page = chat.get_replies(12350, user=me, limit=50)
chat.add_reply_reaction(reply["id"], "heart", user=me)
chat.remove_reply_reaction(reply["id"], "heart", user=me)
chat.delete_reply(reply["id"], user=me)
```

<!--/wb:only-->

## Moderation

Moderation checks every message when it is sent or edited, before anyone else sees it. It is off until you switch it on, in the [dashboard](https://dashboard.wibechat.com) under **Moderation** or from your server with the endpoints below. Nothing changes in your app until then.

| Rule | What it catches |
|---|---|
| `words` | Your own list of words and phrases (up to 2,000), in any language. A word matches only as a whole word. |
| `phone` | Phone numbers of 8 to 15 digits, with or without spaces, dashes or a country code. |
| `email` | Email addresses. |
| `link` | Web links and site names. Sites in `allowed_domains` are let through. Files and pictures sent in chat are never counted. |
| `handle` | Names written as `@name`. Mentions inside chat are not counted. |

Each rule has an `action` and a `scope`:

| Setting | Value | What happens |
|---|---|---|
| `action` | `flag` | The message is delivered unchanged and listed for review. This is the default. |
| `mask` | The message is delivered with the matching part shown as `***`, and listed for review. |  |
| `block` | The message is refused. The sender gets the `message_blocked` error below. |  |
| `scope` | `all` | Every message. |
| `direct` | 1-to-1 and group direct messages only. |  |
| `channel` | Channel messages only. |  |

> **Who is not checked:** Messages your server sends with the chat key and no `user` are sent as your organization, which is an administrator of its chat, and administrators are never checked. Messages sent as a user (with `user`, or with a user sign-in) are checked.

### What your app must handle

When moderation refuses a message, [sending](https://developer.wibechat.com/api-reference/#ep-chat-messages-post) or [editing](https://developer.wibechat.com/api-reference/#ep-chat-message-patch) it answers with one of these two errors. Show the user the `error` text; it does not say which word matched, so people cannot learn their way around your list.

| Status | Response | What it means |
|---|---|---|
| `422` | `{"error": "This message can't be sent.", "code": "message_blocked"}` | A rule with the `block` action matched. The message was not saved. |
| `403` | `{"error": "You can't send messages right now.", "code": "sending_restricted", "restriction": "ban", "restricted_until": "2026-12-29T07:15:00Z"}` | The sender is banned. `restriction` is `ban`; `restricted_until` is `null` for a ban with no end. |

A masked message is a normal success: the message is saved and delivered with `***` in place of the match, also for the sender. To show a user why they cannot send, or the warnings they were given, read their [moderation status](https://developer.wibechat.com/api-reference/#ep-chat-moderation-status-get) with their own sign-in.

The WibeChat packages turn the two errors into their own error types, and read the status for you:

<!--wb:only react-->

*React (@wibechat/react 2.6.0 or later)*:

```
import { useMessages, useModerationStatus, MessageBlockedError, SendingRestrictedError } from '@wibechat/react';

const { sendMessage } = useMessages({ with: 'bob@example.com' });
const { canSend, restriction, warnings, refresh } = useModerationStatus();

async function send(text) {
  try {
    await sendMessage(text);
  } catch (err) {
    if (err instanceof MessageBlockedError) showNotice(err.message);          // This message can't be sent.
    else if (err instanceof SendingRestrictedError) {
      showNotice(err.message, err.restrictedUntil);                          // ISO time, or null for no end
      refresh();
    } else throw err;
  }
}
// canSend === false: switch off the message box and show restriction.reason
```

<!--/wb:only-->

<!--wb:only javascript node-->

*JavaScript in the browser (@wibechat/core 1.9.0 or later)*:

```
import { createUserClient, MessageBlockedError, SendingRestrictedError } from '@wibechat/core';

const client = createUserClient(login);
const status = await client.chat.moderationStatus();   // { can_send, restriction, warnings }

try {
  await client.chat.sendMessage({ type: 'direct', to: 'bob@example.com', content: text });
} catch (err) {
  if (err instanceof MessageBlockedError) showNotice(err.message);
  else if (err instanceof SendingRestrictedError) showNotice(err.message, err.restrictedUntil);
  else throw err;
}
```

<!--/wb:only-->

<!--wb:only flutter-->

*Flutter (wibechat_flutter 0.9.0 or later)*:

```
final status = await chat.moderationStatus();   // canSend, restriction, warnings

try {
  await chat.sendDirectMessage(to: 'bob@example.com', content: text);
} on MessageBlockedException catch (e) {
  showNotice(e.message);                              // This message can't be sent.
} on SendingRestrictedException catch (e) {
  showNotice(e.message, until: e.restrictedUntil);    // DateTime, or null for no end
}
```

<!--/wb:only-->

### Rules, review and restrictions from your server

Everything on the dashboard's Moderation page is also available to your server with the chat key, so you can build moderation into your own admin tools:

1. **Rules:** [read](https://developer.wibechat.com/api-reference/#ep-chat-moderation-get) and [change](https://developer.wibechat.com/api-reference/#ep-chat-moderation-patch) them. A change sends only the settings that change.
2. **Caught messages:** [list](https://developer.wibechat.com/api-reference/#ep-chat-moderation-events-get) what the rules caught, with the original text, and [mark](https://developer.wibechat.com/api-reference/#ep-chat-moderation-event-patch) each as `reviewed` or `dismissed`.
3. **Warn, ban:** [restrict](https://developer.wibechat.com/api-reference/#ep-chat-moderation-restrictions-post) a user, [list](https://developer.wibechat.com/api-reference/#ep-chat-moderation-restrictions-get) restrictions and [lift](https://developer.wibechat.com/api-reference/#ep-chat-moderation-restriction-delete) one. A warning is recorded and shown to the user. A ban stops the user sending and editing messages, for a set time or with no end; their account and history stay.

<!--wb:only rest-->

*REST (your server, chat key)*:

```bash
curl -X PATCH \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"enabled": true, "rules": {"phone": {"enabled": true, "action": "mask", "scope": "direct"}}}' \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/"

curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user": "alice@example.com", "kind": "ban", "duration_minutes": 1440, "reason": "Sending the same link to everyone"}' \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/restrictions/"
```

<!--/wb:only-->

<!--wb:only python-->

*Python, your server (wibechat 0.18.0 or later)*:

```
from wibechat import WibechatChat, MessageBlockedError, SendingRestrictedError

chat = WibechatChat(api_key=settings.WIBECHAT_CHAT_API_KEY)

chat.update_moderation_policy(enabled=True, rules={
    "words": {"enabled": True, "action": "block", "words": ["badword"]},
    "phone": {"enabled": True, "action": "mask", "scope": "direct"},
})
page = chat.list_moderation_events(status="pending")        # events, has_more, next_before, pending_count
chat.update_moderation_event(page["events"][0]["id"], "reviewed")

chat.warn_user("alice@example.com", "Please be polite")
ban = chat.ban_user("alice@example.com", reason="Sending the same link to everyone", minutes=1440)   # no minutes = no end
chat.lift_restriction(ban["id"])
status = chat.moderation_status("alice@example.com")

try:
    chat.send_direct_message(to=["bob@example.com"], content=text, user="alice@example.com")
except MessageBlockedError as e:
    ...  # answer your app with 422 and str(e)
except SendingRestrictedError as e:
    ...  # answer with 403, e.restriction and e.restricted_until
```

<!--/wb:only-->

<!--wb:only node-->

*JavaScript / Node.js, your server (@wibechat/core 1.9.0 or later)*:

```
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY });

await client.chat.updateModerationPolicy({ enabled: true, rules: { phone: { enabled: true, action: 'mask', scope: 'direct' } } });
const page = await client.chat.listModerationEvents({ status: 'pending' });
await client.chat.updateModerationEvent(page.events[0].id, 'reviewed');

await client.chat.warnUser('alice@example.com', 'Please be polite');
const ban = await client.chat.banUser('alice@example.com', { duration_minutes: 1440, reason: 'Sending the same link to everyone' });   // no duration_minutes = no end
await client.chat.liftRestriction(ban.id);
```

<!--/wb:only-->

> **Caught messages keep their original text:** The review list holds what the sender wrote, including direct messages, so that a person can judge it. Keep it inside your admin tools, and say in your own privacy policy that messages are checked.

## Manage Users: Profile, Picture, Block, Delete

Everything you need to look after your chat users. What an app may do for its own user, and what only your server may do, are kept apart: your chat key never goes into the app.

No code needed for a one-off: the **Users** page of your [dashboard](https://dashboard.wibechat.com/dashboard/users) lists the people in your chat, with search, and lets you deactivate, reactivate or delete a user.

| What you want | In the app (user sign-in) | On your server (chat key) |
|---|---|---|
| Find people by name or email | [`GET /chat/users/?search=`](https://developer.wibechat.com/api-reference/#ep-chat-users-get), or only some people with `emails=` |  |
| One person's profile | [`GET /chat/users/{email}/`](https://developer.wibechat.com/api-reference/#ep-chat-user-get) |  |
| Change the name | [`PATCH /chat/me/`](https://developer.wibechat.com/api-reference/#ep-chat-me-patch): their own name only | [`PATCH /chat/users/{email}/`](https://developer.wibechat.com/api-reference/#ep-chat-user-patch) |
| Profile picture | [`POST /chat/me/avatar/`](https://developer.wibechat.com/api-reference/#ep-chat-me-avatar-post), [`DELETE`](https://developer.wibechat.com/api-reference/#ep-chat-me-avatar-delete) to remove | The same, with `user` |
| Block and unblock a person | [`POST`](https://developer.wibechat.com/api-reference/#ep-chat-blocked-post) / [`DELETE /chat/blocked/{email}/`](https://developer.wibechat.com/api-reference/#ep-chat-blocked-delete), list with [`GET /chat/blocked/`](https://developer.wibechat.com/api-reference/#ep-chat-blocked-get) | The same, with `user` |
| Deactivate a user (can be undone) | [`DELETE /chat/me/`](https://developer.wibechat.com/api-reference/#ep-chat-me-delete): their own account only | [`DELETE /chat/users/{email}/`](https://developer.wibechat.com/api-reference/#ep-chat-users-delete), and [reactivate](https://developer.wibechat.com/api-reference/#ep-chat-user-reactivate-post) |
| Delete a user for good | [`DELETE /chat/me/?permanent=true`](https://developer.wibechat.com/api-reference/#ep-chat-me-delete): their own account only | [`DELETE /chat/users/{email}/?permanent=true`](https://developer.wibechat.com/api-reference/#ep-chat-users-delete) |

> **Deleting for good cannot be undone:** It removes the account, every message the user sent, and the 1-to-1 messages they received, so the people they chatted with lose those conversations too. Group conversations keep the other people's messages. Use it for "delete my account and data" requests. For someone who simply leaves, or whom you remove, deactivate instead: their messages stay and you can reactivate them. A delete can take a minute or two in a busy chat: give the request 150 seconds.

> **What blocking does:** New direct messages from a blocked person no longer notify the user and arrive already marked as read. They are still delivered, so to hide them, load the [blocked list](https://developer.wibechat.com/api-reference/#ep-chat-blocked-get) and leave those people out of your chats screen and message list. To stop someone sending at all, [ban](https://developer.wibechat.com/chat/#chat-moderation-server) them from your server.

<!--wb:only rest apprest-->

*REST (inside the user's app, with their sign-in)*:

```bash
curl -X POST \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -F "file=@photo.jpg" \
  "https://gateway.wibechat.com/api/gateway/chat/me/avatar/"

curl -X POST \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/blocked/bob@example.com/"

curl -X PATCH \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Alice Menon"}' \
  "https://gateway.wibechat.com/api/gateway/chat/me/"

curl -X DELETE \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/me/?permanent=true"
```

<!--/wb:only-->

<!--wb:only rest-->

*REST (your server, chat key)*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/users/?search=ali"

curl -X PATCH \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Alice Menon"}' \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/"

curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/"

curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/reactivate/"

curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/?permanent=true"
```

<!--/wb:only-->

<!--wb:only python-->

*Python, your server (wibechat 0.20.0 or later)*:

```
people = chat.get_users(search="ali")            # or emails=[...]
profile = chat.get_user("alice@example.com")     # user_id, full_name, avatar_url, is_active, role…

chat.update_user("alice@example.com", full_name="Alice Menon")   # change the name
chat.deactivate_user("alice@example.com")        # messages stay
chat.reactivate_user("alice@example.com")
chat.delete_user("alice@example.com")            # for good, with their messages; can take a minute or two

# For one of your users (user = the person acting)
url = chat.set_avatar("photo.jpg", user="alice@example.com")
chat.block_user("bob@example.com", user="alice@example.com")
chat.unblock_user("bob@example.com", user="alice@example.com")
blocked = chat.get_blocked_users(user="alice@example.com")
```

<!--/wb:only-->

<!--wb:only javascript node-->

*JavaScript, in the app (@wibechat/core 1.11.0 or later)*:

```
// In the user's app (user sign-in)
const people = await client.chat.getUsers({ search: 'ali' });
const profile = await client.chat.getUser('bob@example.com');

const me = await client.chat.updateProfile({ fullName: 'Alice Menon' });   // my own name
const avatarUrl = await client.chat.setAvatar(file);       // a File from an <input type="file">
await client.chat.blockUser('bob@example.com');
await client.chat.unblockUser('bob@example.com');
const blocked = await client.chat.getBlockedUsers();

await client.chat.deactivateAccount();   // close my account; your server can reactivate it
await client.chat.deleteAccount();       // delete my account and messages for good
```

<!--/wb:only-->

<!--wb:only react-->

*React (@wibechat/react 2.7.0 or later)*:

```
import { useBlockedUsers, useChat } from '@wibechat/react';

function BlockButton({ email }) {
  const { isBlocked, block, unblock } = useBlockedUsers();
  return isBlocked(email)
    ? <button onClick={() => unblock(email)}>Unblock</button>
    : <button onClick={() => block(email)}>Block</button>;
}

// The signed-in user's own name (needs @wibechat/core 1.11.0 or later)
const client = useChat();
await client.chat.updateProfile({ fullName: 'Alice Menon' });
```

<!--/wb:only-->

<!--wb:only node-->

*Node.js, your server (@wibechat/core 1.11.0 or later)*:

```
// On your server (chat key)
await client.chat.updateUser('alice@example.com', { fullName: 'Alice Menon' });   // change the name
await client.chat.deactivateUser('alice@example.com');   // messages stay
await client.chat.reactivateUser('alice@example.com');
await client.chat.deleteUser('alice@example.com');       // for good, with their messages
```

<!--/wb:only-->

<!--wb:only flutter-->

*Flutter (wibechat_flutter 0.11.0 or later)*:

```
final people = await chat.getUsers(search: 'ali');
final profile = await chat.getUser('bob@example.com');   // ChatUserProfile

final me = await chat.updateProfile(fullName: 'Alice Menon');   // my own name
final avatarUrl = await chat.setAvatar(bytes, 'photo.jpg');
await chat.blockUser('bob@example.com');
await chat.unblockUser('bob@example.com');
final blocked = await chat.getBlockedUsers();              // List<ChatBlockedUser>

await chat.deactivateAccount();   // close my account; your server can reactivate it
await chat.deleteAccount();       // delete my account and messages for good
chat.dispose();                        // after either, sign the user out
```

<!--/wb:only-->

An administrator of your chat (your organization's own chat account is one) and bots cannot be changed, deactivated or deleted with these endpoints (`400`). A name is 2 to 100 characters and cannot contain `` * ` \ > " @ ``.

## Admin: Read Users' Conversations

For your own admin screen: an administrator of your project can read the 1-to-1 and group conversations of your chat users. It is read only. Nothing can be sent, changed or deleted this way.

It uses a separate key, the **admin key**, which starts with `wb_admin_`. WibeChat switches this on per project: once it is on, the key is on the dashboard's Profile page under API Credentials. If you do not see it, ask WibeChat support.

> **Keep the admin key on your server.** It can read every private conversation in your project. Your admin screen should call your own backend, which checks that the person is an administrator and then calls WibeChat with the key. Never put it in an app your users install. Tell your users in your terms or privacy policy that an administrator can read their chats.

1. **List the users:** [`GET /chat/admin/users/`](https://developer.wibechat.com/api-reference/#ep-chat-admin-users-get), with an optional `search`.
2. **List one user's conversations:** [`GET /chat/admin/conversations/`](https://developer.wibechat.com/api-reference/#ep-chat-admin-conversations-get), newest first.
3. **Read a conversation:** [`GET /chat/admin/messages/`](https://developer.wibechat.com/api-reference/#ep-chat-admin-messages-get), a page at a time. While `has_more` is true, ask again with `before` set to `next_before`.
4. **Open a picture or file:** a file is in a message's `content` as `[name](/user_uploads/...)`. Fetch it with [`GET /chat/admin/files/`](https://developer.wibechat.com/api-reference/#ep-chat-admin-files-get).

<!--wb:only rest-->

`REST`:

```
# 1. Users
curl -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/admin/users/?search=ash"

# 2. One user's conversations
curl -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/admin/conversations/?user=asha@example.com"

# 3. One conversation (use group_id=... for a group)
curl -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/admin/messages/?user=asha@example.com&with_user=ravi@example.com&limit=50"

# 4. A picture or file from a message
curl -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  -G "https://gateway.wibechat.com/api/gateway/chat/admin/files/" \
  --data-urlencode "user=asha@example.com" \
  --data-urlencode "path=/user_uploads/27/b0/AbCdEf/photo.jpg" \
  -o photo.jpg
```

<!--/wb:only-->

<!--wb:only python-->

*Python, your server (wibechat 0.21.0 or later)*:

```
from wibechat import WibechatAdmin

admin = WibechatAdmin(api_key=settings.WIBECHAT_ADMIN_API_KEY)

users = admin.get_users(search="ash")
chats = admin.get_conversations("asha@example.com")          # newest first
page = admin.get_messages("asha@example.com", with_user="ravi@example.com", limit=50)
if page["has_more"]:
    older = admin.get_messages("asha@example.com", with_user="ravi@example.com", before=page["next_before"])
group = admin.get_messages("asha@example.com", group_id=chats[0]["group_id"])   # when chats[0] is a group

content, content_type = admin.get_file("/user_uploads/27/b0/AbCdEf/photo.jpg", "asha@example.com")
```

<!--/wb:only-->

<!--wb:only node-->

*JavaScript / Node.js, your server (@wibechat/core 2.0.0 or later)*:

```
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_ADMIN_API_KEY });

const users = await client.admin.getUsers({ search: 'ash' });
const chats = await client.admin.getConversations({ user: 'asha@example.com' });   // newest first
const page = await client.admin.getMessages({ user: 'asha@example.com', withUser: 'ravi@example.com', limit: 50 });
if (page.has_more) {
  await client.admin.getMessages({ user: 'asha@example.com', withUser: 'ravi@example.com', before: page.next_before });
}

const { blob, contentType } = await client.admin.getFile({ user: 'asha@example.com', path: '/user_uploads/27/b0/AbCdEf/photo.jpg' });
```

<!--/wb:only-->

- Messages come oldest first; the first page is the newest part of the conversation.
- For a deactivated user, send `user_id` instead of the email.
- Channel messages are not included, only 1-to-1 and group conversations. System messages are left out.
- Do not poll. Load a conversation when the administrator opens it. The key has the usual limit of 1,000 requests an hour.
- The admin key works only on these four calls. A chat key, a call key or a user sign-in gets `403` on them, and so does a project where this is not switched on (`"code": "admin_read_off"`).

## Users & Presence

Show online/idle/offline status for users in your organization.

<!--wb:only react-->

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

<!--/wb:only-->

<!--wb:only python-->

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

<!--/wb:only-->

<!--wb:only javascript node-->

**JavaScript**

<!--wb:only javascript node-->

```javascript
const users = await client.chat.getUsers();
const presence = await client.chat.getPresence();
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only rest-->

**REST API**

```bash
# List users
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/users/

# Get presence
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/presence/
```

<!--/wb:only-->

## File Uploads

Upload files and include them in messages. Each file can be up to **100 MB**; a larger file is refused with `413`.

In React, `sendFile` of `useMessages()` uploads a file and sends it. The file shows in the list at once, marked as uploading; if it fails, the message is marked failed and `retry` sends it again.

<!--wb:only react-->

`components/FileUpload.tsx`:

```tsx
import { useMessages } from '@wibechat/react';

function FileUploader() {
  const chat = useMessages({ with: 'bob@example.com' });  // or { channel: 'general' }

  // A photo, a document or a recorded voice message (a File or a Blob)
  const handleUpload = (file) => chat.sendFile(file).catch(() => {
    // the message is now `failed`: offer chat.retry(message.localId)
  });

  return <input type="file" onChange={e => handleUpload(e.target.files[0])} />;
}
```

<!--/wb:only-->

The ready-made `<MessageInput>` has an attach button, and with `voiceMessages` a record button. Without React, upload first and then send the link as the message: `uploadFile(file, name)` returns `{ uri }`; send `[name](uri)`.
