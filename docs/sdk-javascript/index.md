<!-- https://developer.wibechat.com/sdk-javascript/ -->
# JavaScript SDK

Use WibeChat from JavaScript or TypeScript with `@wibechat/core`: on a Node.js server with your keys, or in a web app (Vue, Angular, Svelte, plain JavaScript) as one signed-in user.

| At a glance |  |
|---|---|
| Package | [`@wibechat/core`](https://www.npmjs.com/package/@wibechat/core) 2.1.0 on npm |
| Works with | Node.js 18 or later and every modern browser. TypeScript types included, no other dependencies |
| Features | Chat, call tokens and rooms, call recording, moderation, admin reading, live events |
| Using React? | Use the [React SDK](https://developer.wibechat.com/sdk-react/), which has ready components and hooks on top of this package |

## Two ways to use it

| Where | How you create the client | What it can do |
|---|---|---|
| Your server (Node.js) | `new WibeChatClient({ apiKey })` with a `wb_chat_`, `wb_call_` or `wb_admin_` key | Everything that key allows, for any of your users |
| A user's app (browser) | `createUserClient(login)` with that user's chat login, which your server hands out | Only what that one user may do: their own messages, profile and chats |

> **Your keys stay on your server:** The `wb_chat_`, `wb_call_` and `wb_admin_` keys are never placed in browser code: anyone can read them there. The browser only gets one user's chat login and a call token for one room.

## Set up in 3 steps

### 1. Install the package

<!--wb:only javascript node-->

`Terminal`:

```
npm install @wibechat/core
```

<!--/wb:only-->

### 2. On your server: create users, hand out logins and call tokens

<!--wb:only node-->

*Node.js, your server*:

```
import { WibeChatClient } from '@wibechat/core';

const chat = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY }).chat;
const calls = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY }).calls;

// When someone signs up in your app, create them in chat
await chat.createUser({ email: 'asha@example.com', full_name: 'Asha Nair' });

// When they open the app, send the app their chat login
const login = await chat.getUserLogin('asha@example.com');   // { email, api_key, server_url }

// When they start or accept a call, send the app a call token
const token = await calls.createToken({ room: 'room-42', identity: 'asha@example.com', name: 'Asha' });
```

<!--/wb:only-->

### 3. In the app: sign the user in and chat

<!--wb:only javascript node-->

*JavaScript, in the app*:

```
import { createUserClient } from '@wibechat/core';

const login = await fetch('/api/chat/login').then((r) => r.json());   // from your server
const client = createUserClient(login);

const chats = await client.chat.getContacts();
await client.chat.sendMessage({ type: 'direct', to: 'ravi@example.com', content: 'Hi Ravi' });

client.connectRealTime();
client.events.on('message', (e) => console.log(e.payload.message));
```

<!--/wb:only-->

## Every function

Grouped the same way as the [API Reference](https://developer.wibechat.com/api-reference/). The **Where** column says who may call it: **Server** (a client made with your key), **App** (a client made with `createUserClient`), or **Both**. On the server, functions marked Both take `user` (the email of the chat user the action is done for) in their options.

### Users

On `client.chat`. REST: [Users endpoints](https://developer.wibechat.com/api-reference/#api-chat-users).

| Function | Where | What it does |
|---|---|---|
| `createUser({ email, full_name })` | Server | Create a chat user. Call it when someone signs up |
| `getUserLogin(email)` | Server | The chat login the app needs for this user |
| `getUsers({ search?, emails? })` | Both | List users |
| `getUser(email)` | Both | One user's profile |
| `updateUser(email, { fullName })` | Server | Change a user's name |
| `deactivateUser(email)`, `reactivateUser(email)` | Server | Switch a user off (messages stay) and back on |
| `deleteUser(email)` | Server | Delete a user for good, with their messages. Cannot be undone |

### The signed-in user

What a user does to their own account. REST: [The signed-in user endpoints](https://developer.wibechat.com/api-reference/#api-chat-me).

| Function | Where | What it does |
|---|---|---|
| `getMe()` | App | The signed-in user's profile |
| `updateProfile({ fullName })` | App | Change their own name |
| `setAvatar(file)`, `removeAvatar()` | Both | Set or remove the profile picture; returns its address |
| `blockUser(email)`, `unblockUser(email)`, `getBlockedUsers()` | Both | The blocked list |
| `deactivateAccount()`, `deleteAccount()` | App | Close their own account; delete is for good |

<!--wb:only javascript node-->

*JavaScript, in the app*:

```
const me = await client.chat.getMe();
await client.chat.updateProfile({ fullName: 'Asha Menon' });
const pictureUrl = await client.chat.setAvatar(fileInput.files[0]);
await client.chat.blockUser('spammer@example.com');
```

<!--/wb:only-->

### Messages

Send and read messages. REST: [Messages endpoints](https://developer.wibechat.com/api-reference/#api-chat-messages).

| Function | Where | What it does |
|---|---|---|
| `sendMessage({ type: 'direct', to, content })` | Both | Send a 1-to-1 or group message. `type: 'stream'` with `to` a channel name and `topic` sends to a channel |
| `getMessages({ with, num_before? })` | Both | Read a conversation; `channel` for a channel. `anchor` pages back |
| `editMessage(id, { content })` | Both | Change a message's text |
| `deleteMessage(id, { forMe? })` | Both | Delete for everyone, or with `forMe: true` hide it for this user only |
| `deleteMessages(ids)` | Both | Delete 1 to 100 messages for everyone |
| `addReaction(id, emoji)`, `removeReaction(id, emoji)` | Both | Emoji reactions, for example `'heart'` |
| `markRead({ message_ids \| with \| channel })` | Both | Mark messages read (read ticks) |
| `getReadBy(id)` | Both | Who has read a message |
| `setTyping({ to \| channel, op })` | Both | Show or stop the typing sign |

<!--wb:only javascript node-->

*JavaScript, in the app*:

```
await client.chat.sendMessage({ type: 'direct', to: 'ravi@example.com', content: 'Hi Ravi' });
const messages = await client.chat.getMessages({ with: 'ravi@example.com', num_before: 50 });
await client.chat.markRead({ with: 'ravi@example.com' });
await client.chat.addReaction(messages[messages.length - 1].id, 'heart');
```

<!--/wb:only-->

### Conversations and contacts

What the chats screen needs. REST: [Conversations and contacts endpoints](https://developer.wibechat.com/api-reference/#api-chat-conversations).

| Function | Where | What it does |
|---|---|---|
| `getConversations()` | Both | 1-to-1 and group conversations, newest first, with the last message and unread count |
| `getContacts({ search? })` | Both | The people a user chats with, pinned first |
| `pinContact(email)`, `unpinContact(email)` | Both | Pin a person to the top |
| `clearConversation({ with })` | Both | Hide a whole 1-to-1 chat for this user only |

### Reply threads

Replies under one message. REST: [Reply threads endpoints](https://developer.wibechat.com/api-reference/#api-chat-replies).

| Function | Where | What it does |
|---|---|---|
| `getReplies(messageId, { limit?, before_id?, after_id? })` | Both | A page of replies, oldest first |
| `addReply(messageId, content)`, `deleteReply(replyId)` | Both | Reply to a message; delete a reply |
| `addReplyReaction(replyId, emoji)`, `removeReplyReaction(replyId, emoji)` | Both | Emoji reactions on a reply |

### Channels

Group chats by topic. REST: [Channels endpoints](https://developer.wibechat.com/api-reference/#api-chat-channels).

| Function | Where | What it does |
|---|---|---|
| `getChannels()` | Both | List the channels; in the app each has `is_member` |
| `createChannel({ name, description? })` | Both | Create a channel |
| `joinChannel(name)`, `leaveChannel(name)` | App | The signed-in user joins or leaves |
| `addChannelMembers(name, emails)`, `removeChannelMembers(name, emails)` | Server | Change who is in a channel |
| `getChannelMembers(name)` | Both | Who is in a channel |

### Files and presence

Pictures, voice notes, documents, and who is online. REST: [Files and presence endpoints](https://developer.wibechat.com/api-reference/#api-chat-files).

| Function | Where | What it does |
|---|---|---|
| `uploadFile(file, filename?)` | Both | Upload a file; returns `{ uri }`. Send it in a message as `[name](uri)` |
| `getFileUrl(uri)` | Both | A short-lived link that opens an uploaded file |
| `setPresence({ status? })` | Both | Mark a user online. Call about every minute while they use the app |
| `getPresence()` | Both | Presence for every user |

<!--wb:only javascript node-->

*JavaScript, in the app*:

```
const { uri } = await client.chat.uploadFile(file, 'photo.jpg');
await client.chat.sendMessage({ type: 'direct', to: 'ravi@example.com', content: `[photo.jpg](${uri})` });
```

<!--/wb:only-->

### Moderation

Message rules, caught messages, warnings and bans. The same is in the dashboard under Moderation. REST: [Moderation endpoints](https://developer.wibechat.com/api-reference/#api-chat-moderation).

| Function | Where | What it does |
|---|---|---|
| `moderationStatus()` | Both | Whether a user can send now, and their warnings |
| `getModerationPolicy()`, `updateModerationPolicy(changes)` | Server | Read and change the rules |
| `listModerationEvents({ status? })`, `updateModerationEvent(id, status)` | Server | Messages the rules caught, and marking them reviewed |
| `warnUser(email, reason)` | Server | Give a warning; the user sees the reason |
| `banUser(email, { duration_minutes?, reason? })` | Server | Stop a user sending; without `duration_minutes` the ban has no end |
| `liftRestriction(id)`, `listRestrictions({ active? })` | Server | End a ban; list warnings and bans |

<!--wb:only javascript node-->

*JavaScript, in the app*:

```
import { MessageBlockedError, SendingRestrictedError } from '@wibechat/core';

try {
  await client.chat.sendMessage({ type: 'direct', to: 'ravi@example.com', content: text });
} catch (error) {
  if (error instanceof MessageBlockedError) showNotice(error.message);          // a rule blocked it
  else if (error instanceof SendingRestrictedError) showNotice(error.message);  // the sender is banned
  else throw error;
}
```

<!--/wb:only-->

### Admin reading

Read your users' conversations for an admin screen. On `client.admin`, with a client made with the admin key. See [Admin: read users' conversations](https://developer.wibechat.com/chat/#chat-admin-read). REST: [Admin reading endpoints](https://developer.wibechat.com/api-reference/#api-chat-admin).

| Function | Where | What it does |
|---|---|---|
| `admin.getUsers({ search? })` | Server | Your chat users, sorted by name |
| `admin.getConversations({ user })` | Server | One user's conversations, newest first |
| `admin.getMessages({ user, withUser \| groupId, before?, limit? })` | Server | One conversation, a page at a time |
| `admin.getFile({ user, path })` | Server | A picture or file from a message: `{ blob, contentType }` |

<!--wb:only node-->

*Node.js, your server*:

```
const admin = new WibeChatClient({ apiKey: process.env.WIBECHAT_ADMIN_API_KEY }).admin;
const chats = await admin.getConversations({ user: 'asha@example.com' });
const page = await admin.getMessages({ user: 'asha@example.com', withUser: 'ravi@example.com', limit: 50 });
```

<!--/wb:only-->

### Calls

On `client.calls`, with a client made with the call key. To show the call itself in a web app, use the [React SDK](https://developer.wibechat.com/sdk-react/)'s call components or see [Calling Integration](https://developer.wibechat.com/calling/). REST: [Calls endpoints](https://developer.wibechat.com/api-reference/#api-calling).

| Function | Where | What it does |
|---|---|---|
| `calls.createToken({ room, identity, name? })` | Server | A call token for one user in one room |
| `calls.listRooms()`, `calls.createRoom({ name })` | Server | Active rooms. A room is also created when the first person joins |
| `calls.listParticipants(room)` | Server | Who is in a room now |
| `calls.removeParticipant(room, identity)` | Server | End the call for one person |

### Call recordings

Recording must be switched on for your project in the dashboard. REST: [Call recordings endpoints](https://developer.wibechat.com/api-reference/#api-call-recordings).

| Function | Where | What it does |
|---|---|---|
| `calls.startRecording(room, type?)` | Server | Start recording a room with a call in progress; `type` is `'video'` or `'audio'` |
| `calls.stopRecording(id)` | Server | Stop it; the file is ready when the status is `completed` |
| `calls.getRecording(id)` | Server | One recording; `download_url` is valid for 15 minutes |
| `calls.listRecordings({ room?, status? })`, `calls.deleteRecording(id)` | Server | List and delete recordings |

### Live events

New messages, typing, presence, reactions and read ticks as they happen. The connection is restored by itself.

<!--wb:only javascript node-->

```javascript
client.connectRealTime();
client.events.on('message', (e) => addToScreen(e.payload.message));
client.events.on('typing', (e) => showTyping(e.payload.sender.email, e.payload.op));   // 'start' | 'stop'
client.events.onStateChange((state) => console.log(state));   // connecting | connected | reconnecting | disconnected
client.disconnectRealTime();   // when the user leaves
```

<!--/wb:only-->

The full list of events is on [Real-time Events](https://developer.wibechat.com/realtime/).

## Errors

Every error is a `WibeChatError` with `status` and a `message` you can show.

| Error | Status | When |
|---|---|---|
| `AuthenticationError` | 401 | Wrong or switched-off key or login |
| `ForbiddenError` | 403 | This key or user may not do this |
| `NotFoundError` | 404 | No such user, message or room |
| `MessageBlockedError` | 422 | A moderation rule blocked the message |
| `SendingRestrictedError` | 403 | The sender is banned; has `restrictedUntil` |
| `RateLimitError` | 429 | More than 1,000 requests in an hour for one key |
| `ServerError` | 5xx | A problem on the server; try again |
| `NetworkError`, `TimeoutError` |  | WibeChat could not be reached, or did not answer in time |

## Next steps

- [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app): how the user's chat sign-in works, and the chats screen.
- [Chat Integration](https://developer.wibechat.com/chat/) and [Calling Integration](https://developer.wibechat.com/calling/): how each feature works, with examples.
- [SDK Reference](https://developer.wibechat.com/sdk-reference/) (JavaScript tab): every option and type.
- [Changelog](https://developer.wibechat.com/changelog/): what changed in each version.
- [Integrate with AI](https://developer.wibechat.com/ai/): a ready prompt that builds this set-up in your project.
