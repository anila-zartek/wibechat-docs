<!-- https://developer.wibechat.com/sdk-reference/ -->
# SDK Reference

Complete reference for all SDK components, hooks, types, and methods.

<!--wb:only react-->

**React**

`@wibechat/react` 2.6.0. It needs `@wibechat/core` 1.9.0 or later. Import `@wibechat/react/styles.css` once for the ready-made components. Everything here is used inside `<WibeChatProvider>`.

## Components

| Component | Description | Key Props |
|---|---|---|
| `<WibeChatProvider>` | Root provider: signs the user in and gives the client to all hooks and components | `userLogin`, `baseUrl?`, `connectRealTime?`, `keepOnline?`, `resolveFileUrl?`, `colorScheme?`, `theme?` |
| `<ChatWindow>` | Full chat UI (sidebar + messages + input) | `defaultChannel?`, `defaultConversation?`, `height?`, `width?`, `showChannelList?`, `showConversations?` |
| `<ConversationList>` | The signed-in user's conversations: name, last message, unread count | `selected?`, `onConversationSelect?`, `presences?`, `title?`, `action?` |
| `<ChannelList>` | Channel sidebar list with a "Join" button | `selectedChannel?`, `onChannelSelect?`, `showJoin?` |
| `<MessageList>` | Scrollable message area with infinite scroll | `channel?`, `topic?`, `with?`, `controller?`, `readTicks?`, `ownOnRight?` |
| `<MessageBubble>` | Single message display | `message`, `isOwn?`, `status?`, `currentUserId?`, `onRetry?`, `onEdit?`, `onDelete?`, `onReact?`, `onUnreact?` |
| `<MessageInput>` | Text input with file upload and voice messages | `channel?`, `topic?`, `with?`, `onSend?`, `onSendFile?`, `voiceMessages?`, `typing?`, `placeholder?`, `onMessageSent?` |
| `<TypingIndicator>` | "Bob is typing…" | `with?`, `channel?`, `users?`, `names?` |
| `<ConnectionBanner>` | A bar shown while live updates reconnect or the device is offline | `delayMs?` |
| `<UserList>` | User list with presence indicators | `onUserSelect?`, `hideCurrentUser?`, `title?` |
| `<CallButton>` | Gets a call token from your backend on click | `room`, `identity`, `tokenEndpoint`, `name?`, `tokenHeaders?`, `ttl?`, `serverUrl?`, `onTokenGenerated?`, `label?` |
| `<RecordButton>` | Records the call through your backend | `room`, `recordingEndpoint`, `type`, `onStart`, `onStop` |
| `<CallRoom>` | Complete call screen: video, microphone, camera, screen share, speaker, leave | `token`, `serverUrl?`, `video?`, `audio?`, `showScreenShare?`, `showChat?`, `onLeave?`, `onError?`, `style?` |

Every component also takes `className`.

### `<WibeChatProvider>`

| Prop | Default | Description |
|---|---|---|
| `userLogin` |  | `{ email, api_key }` of the signed-in chat user, from your backend ([Get a user's chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post)). Every hook and component then acts as this user. Use this in a user's app |
| `apiKey` |  | A WibeChat key instead of `userLogin`. Server-side rendering and internal tools only: a key in the browser can be read by anyone. Giving both `apiKey` and `userLogin` throws |
| `baseUrl` | The WibeChat API | API address. Leave it out |
| `timeout` | `30000` | Request timeout in ms |
| `connectRealTime` | `true` with `userLogin`, `false` with `apiKey` | Connect live updates on mount |
| `keepOnline` | `true` | With `userLogin`: mark the user online every minute while the page is open and visible |
| `resolveFileUrl` | `chat.getFileUrl(uri)` | `(uri) => string \| Promise<string>`: turn an uploaded file's `uri` into an address the browser can open |
| `colorScheme` | `'light'` | `'light'`, `'dark'` or `'auto'` (follows the system) |
| `theme` |  | Theme overrides, see [Theming](https://developer.wibechat.com/configuration/) |

### `<ChatWindow>`

Drop-in chat. With `userLogin` it has 1-to-1 conversations as well as channels, a "Join" button on channels, own messages on the right, emoji as characters, a record-voice-message button, and files shown at once while they upload. It opens at the newest message and stays there as messages arrive, unless the user has scrolled up.

| Prop | Default | Description |
|---|---|---|
| `defaultChannel` |  | Channel selected on mount |
| `defaultConversation` |  | 1-to-1 conversation opened on mount: the other person's email (or several) |
| `height` | `'600px'` | CSS height |
| `width` | `'100%'` | CSS width |
| `showChannelList` | `true` | Show the channel list |
| `showConversations` | `true` with `userLogin`, else `false` | Show 1-to-1 conversations and "New chat" |

### `<ConversationList>`

| Prop | Default | Description |
|---|---|---|
| `selected` |  | The open conversation: the other person's email (or several) |
| `onConversationSelect` |  | `(emails: string[], conversation) => void` |
| `presences` |  | From `usePresence()`: an online dot for 1-to-1 conversations |
| `title` | `'Chats'` |  |
| `action` |  | Shown in the header, for example a "New chat" button |

### `<ChannelList>`

| Prop | Default | Description |
|---|---|---|
| `selectedChannel` |  | Name of the open channel |
| `onChannelSelect` |  | `(channelName) => void` |
| `showJoin` | `true` | For a signed-in user: a "Join" button next to channels where `isMember` is `false` |

### `<MessageList>`

Opens at the newest message and follows new ones unless the user scrolled up; keeps its place when older messages are added.

| Prop | Default | Description |
|---|---|---|
| `channel` / `topic` |  | The channel (and topic) to show |
| `with` |  | Or a 1-to-1 conversation: the other person's email (or several) |
| `controller` | own `useMessages()` | The result of your `useMessages()` call, shared with `<MessageInput>`, so what the input sends shows in the list at once |
| `readTicks` | `true` | Sent / read ticks on own messages in 1-to-1 conversations |
| `ownOnRight` | `false` | Put the signed-in user's messages on the right (`<ChatWindow>` turns it on) |

### `<MessageInput>`

Text box with attach and send. Enter sends, Shift+Enter makes a new line.

| Prop | Default | Description |
|---|---|---|
| `channel` / `topic` |  | Where to send |
| `with` |  | Or a 1-to-1 conversation |
| `onSend` | sends by itself | `(content) => void \| Promise<void>`; pass `sendMessage` of your `useMessages()` so the message shows at once |
| `onSendFile` | uploads and sends by itself | `(file: File) => void \| Promise<void>`; pass `sendFile` of your `useMessages()` |
| `voiceMessages` | `false` | Show a record button: click to record, click again to stop and send the recording as a file (`voice-message-<date>-<time>.webm`, or `.m4a` / `.ogg` by what the browser records); "Cancel" throws it away. The button is left out where the browser cannot record |
| `typing` | `true` | Tell the others while the user types (signed-in user) |
| `placeholder` | `'Type a message...'` |  |
| `onMessageSent` |  | Called after a message or file was sent |

### `<MessageBubble>`

One message. Shows emoji as characters, uploaded photos / audio / video / files, reactions, "edited" when `message.edited` is set, and for a file being sent its name, size, a preview (images) and "Uploading…" / "Sending…".

| Prop | Default | Description |
|---|---|---|
| `message` | required | The message |
| `isOwn` | `false` | Sent by the signed-in user: shows ticks and Edit / Delete |
| `status` | from the message | `'pending' \| 'failed' \| 'sent' \| 'read'` |
| `currentUserId` |  | Marks which reactions are the user's own |
| `onRetry`, `onEdit(content)`, `onDelete`, `onReact(emoji)`, `onUnreact(emoji)` |  | Given: the matching action is offered |

### `<TypingIndicator>`, `<ConnectionBanner>`, `<UserList>`

| Component | Props |
|---|---|
| `<TypingIndicator>` | `with` or `channel` (what to watch), or `users` (emails from your own `useTyping()` call); `names` (`Record<email, name>`) |
| `<ConnectionBanner>` | `delayMs` (default `2000`): how long to wait before showing "Reconnecting…" |
| `<UserList>` | `onUserSelect` (`(user) => void`, for example to start a conversation); `hideCurrentUser` (default `true`); `title` (default `'Users'`) |

### `<CallButton>`

A button that gets a call token and gives it to `onTokenGenerated`. In a user's app always give `tokenEndpoint`, your own backend: see [Join a call](https://developer.wibechat.com/calling/).

| Prop | Default | Description |
|---|---|---|
| `room` | required | Room name |
| `identity` | required | Who is joining (their email) |
| `name` |  | Display name |
| `tokenEndpoint` |  | Your own backend's address. The button POSTs `{ room, identity, name, ttl }` as JSON and expects `{ token }`. **Without it the token is made with the provider's key, so use that only where the key is not in a browser** |
| `tokenHeaders` |  | Extra headers for `tokenEndpoint` |
| `ttl` |  | Token lifetime in seconds |
| `serverUrl` | the WibeChat call server | Passed on to `onTokenGenerated` |
| `onTokenGenerated` |  | `(token, serverUrl, room) => void` |
| `label` | `'Join Call'` |  |

### `<RecordButton>`

A Record / Stop button for a call screen. It works through your own backend: see [A Record button in your app](https://developer.wibechat.com/calling/#record-button).

| Prop | Default | Description |
|---|---|---|
| `room` | required | Room name, as used for the call tokens |
| `recordingEndpoint` | required | Your own backend's address. The button POSTs `{ action: 'start', room, type }` or `{ action: 'stop', id }` as JSON and expects `{ recording }` |
| `recordingHeaders` |  | Extra headers for `recordingEndpoint` |
| `type` | `'video'` | `'audio'` records sound only |
| `initialRecording` |  | A recording already running in this room, for example after a page reload |
| `onStart`, `onStop` |  | `(recording) => void` |
| `label`, `stopLabel` | `'Record'`, `'Stop recording'` |  |

### `<CallRoom>`

A complete call screen: participant video, microphone, camera, screen share, speaker on/off and leave. The "Speaker" button turns the other people's sound off and on for this user only; it is always shown. It does not need the provider.

| Prop | Default | Description |
|---|---|---|
| `token` | required | Call token for this participant |
| `serverUrl` | the WibeChat call server | Call server URL |
| `video` | `true` | Start with the camera on; `false` for an audio call |
| `audio` | `true` | Start with the microphone on |
| `showScreenShare` | `true` | Show the "Share screen" button |
| `showChat` | `false` | Show the in-call "Chat" button. That chat exists only inside the call: it is not WibeChat chat and nothing is saved |
| `onLeave` |  | Called when the user leaves or the call ends |
| `onError` |  | `(error: Error) => void`: the call could not connect, or the microphone, camera or screen share could not be used |
| `reportErrors` | `true` | Tell WibeChat when the call goes wrong, so it shows in the dashboard under Usage, Error Logs. Nothing is sent for a call that goes well |
| `style`, `className` |  | Give the room a height, for example `{ height: '100vh' }` |

## Hooks

| Hook | Returns | Description |
|---|---|---|
| `useChat()` | `WibeChatClient` | The core client from the provider (`client.chat`, `client.calls`, `client.events`) |
| `useWibeChat()` | `{ client, currentUser, currentUserId, currentUserName, resolveFileUrl }` | Who is signed in |
| `useChannels()` | `{ channels, loading, error, refetch, joinChannel, leaveChannel }` | Channels with membership, kept up to date |
| `useMessages(opts)` | `{ messages, loading, error, hasMore, loadMore, sendMessage, sendFile, retry, editMessage, deleteMessage, addReaction, removeReaction, markRead, refetch }` | Messages of one channel or conversation, with live updates |
| `useConversations(opts?)` | `{ conversations, totalUnread, loading, error, refetch }` | The signed-in user's inbox |
| `useContacts(opts?)` | `{ contacts, totalUnread, loading, error, refetch, pin, unpin }` | The chats screen in one request, pinned first (2.4.0+) |
| `useReplies(messageId, opts?)` | `{ replies, replyCount, hasOlder, loadOlder, sendReply, deleteReply, addReaction, removeReaction, loading, error, refetch }` | The replies under one message (2.4.0+) |
| `useModerationStatus(opts?)` | `{ canSend, restriction, warnings, loading, error, refresh }` | Whether the signed-in user can send now, the ban in force and their warnings. `canSend` is `true` until the status is known. 2.6.0+. See [Moderation](https://developer.wibechat.com/chat/#chat-moderation) |
| `useBlockedUsers(opts?)` | `{ blocked, isBlocked(email), block(email), unblock(email), loading, error, refetch }` | The people this user has blocked. `isBlocked()` changes at once after `block()` or `unblock()`. 2.7.0+ |
| `useTyping(opts)` | `{ typingUsers, notifyTyping, stopTyping }` | Typing indicator, both ways |
| `useReadBy(messageId, opts?)` | `{ readBy, isRead, refetch }` | Read ticks for a message the user sent |
| `usePresence()` | `{ presences, loading, error, refetch }` | User presence (online/idle/offline) |
| `useUsers()` | `{ users, loading, error, refetch }` | Organization users |
| `useFileUrl(uri, opts?)` | `{ url, loading, error, refresh }` | An address the browser can open for an uploaded file |
| `useConnectionState()` | `'disconnected' \| 'connecting' \| 'connected' \| 'reconnecting'` | State of live updates |
| `useCallToken(opts?)` | `{ token, loading, error, generateToken }` | Call token from your backend |
| `useCallRecording(opts)` | `{ recording, isRecording, loading, error, start, stop }` | Record a call through your backend |
| `useCallParticipants(room, opts?)` | `{ participants, loading, error, refetch, removeParticipant }` | Who is in a call room. Needs a call key client: server-rendered or internal tools only |

### `useChat()` and `useWibeChat()`

`useChat()` returns the `WibeChatClient`. `useWibeChat()` returns `{ client, currentUser, currentUserId, currentUserName, resolveFileUrl }`: the signed-in user's email, chat user id and name. The id and name are `undefined` until loaded; all three are `undefined` with `apiKey`. A `reaction` event carries `user_id`, so `currentUserId` tells which reactions are the user's own.

### `useChannels()`

| Returns | Description |
|---|---|
| `channels` | The organization's channels (`stream_id`, `name`, `description`, …). Each has `isMember`: `true` / `false` for a signed-in user, `undefined` when the server did not say (an organization key, or a channel that was just created). Kept up to date when channels are created or deleted |
| `joinChannel(name)` | Join as the signed-in user (public channels), then sets that channel's `isMember` to `true`. Rejects, and leaves the list as it was, if the server refuses |
| `leaveChannel(name)` | Leave, then sets `isMember` to `false` |
| `loading`, `error`, `refetch()` |  |

A signed-in user can read and post to a public channel without joining, but gets its messages live only as a member.

### `useMessages(options)`

| Option | Default | Description |
|---|---|---|
| `channel` |  | Channel name |
| `topic` |  | Only this topic of the channel |
| `with` |  | Or a 1-to-1 conversation: the other person's email; several emails for a group |
| `pageSize` | `50` | Messages per page |
| `autoMarkRead` | `true` | Mark the conversation read when it loads and when messages arrive while the page is visible |
| `user` |  | Act as this chat user. Only with an organization key; not needed with `userLogin` |

| Returns | Description |
|---|---|
| `messages` | Oldest first. Each is the server's message plus `reactions`, and for messages added locally `pending`, `failed`, `localId`, `rawContent`, `localFile`; `edited` / `edit_timestamp` after an edit. Emoji in `content` are characters. The list is empty in the same render in which another conversation is opened |
| `loading` | True during the first load of a conversation and during `refetch()` |
| `error` | The last load error, or `null` |
| `hasMore`, `loadMore()` | Load the page before the oldest message. Calls made while one is running do nothing, and a message is never added twice |
| `sendMessage(content, topic?)` | Sends. For a signed-in user the message shows at once as `pending`; on failure it becomes `failed` and the promise rejects. A message sent during a load or `refetch()` is kept |
| `sendFile(file, filename?)` | Uploads a `File` or `Blob` and sends it. For a signed-in user it shows at once as a `pending` message with `localFile: { name, size, type, previewUrl?, uploading }` (`previewUrl` is a local `blob:` address, for images only; `uploading` is `true` until the upload is done). If the upload or the send fails the message becomes `failed` and the promise rejects |
| `retry(localId)` | Sends a `failed` message again, text or file. A file whose upload had succeeded is not uploaded again |
| `editMessage(id, content)` |  |
| `deleteMessage(id, options?)` | Deletes for everyone; with `{ forMe: true }` (2.4.0+) hides it only for this user. Either way it leaves the list |
| `addReaction(id, emoji)`, `removeReaction(id, emoji)` | `emoji` is a name such as `'thumbs_up'` |
| `markRead()` | Mark the open conversation or channel read |
| `refetch()` | Load the newest page again. Messages still `pending` or `failed`, and messages newer than the loaded page, are kept; older pages loaded with `loadMore()` are dropped |

With an organization key and no `user`, sent messages and files are not shown at once: they appear when a live update or a load brings them.

### `useConversations(options?)`

The signed-in user's inbox, kept up to date from live updates. Returns `{ conversations, totalUnread, loading, error, refetch }`. Each conversation is `{ with: [{ email, full_name }], last_message: { id, content, sender_email, sender_full_name, timestamp }, unread_count }`, newest first. Option `user`: whose conversations, only with an organization key.

### `useContacts(options?)`

2.4.0 or later. The people the signed-in user has 1-to-1 chats with, for a chats screen: one request instead of loading every user. Pinned first, then the newest conversation first, kept up to date from live updates. Returns `{ contacts, totalUnread, loading, error, refetch, pin, unpin }`. Each contact is `{ user_id, email, full_name, avatar_url, unread_count, is_pinned, last_message }`; `last_message` is `{ id, sender_email, text, timestamp }` (`text` as typed, not HTML) or `null`. `pin(email)` / `unpin(email)` change the order and load the list again. Options: `search` (name or email contains it), `user` (only with an organization key).

### `useReplies(messageId, options?)`

2.4.0 or later. The replies under one message. Options: `pageSize` (1 to 200, default 50), `enabled`, `user` (only with an organization key). Replies are not sent as live updates: call `refetch()` when the thread is opened again.

| Returns | Description |
|---|---|
| `replies` | Oldest first. Empty in the same render in which `messageId` changes |
| `replyCount` | All replies of the message, also the ones not loaded |
| `hasOlder`, `loadOlder()` | Load the page before the oldest loaded reply |
| `sendReply(content)` | Adds a reply; it joins `replies` when the server has it |
| `deleteReply(id)` | Its writer, the message's sender or a workspace admin may |
| `addReaction(id, emoji)`, `removeReaction(id, emoji)` | On a reply |
| `loading`, `error`, `refetch()` |  |

### `useTyping(options)`

Options: `with` (the other person's email, or several) or `channel` (+ `topic`); `user` only with an organization key.

| Returns | Description |
|---|---|
| `typingUsers` | Emails of the others typing here now. Someone is forgotten when they stop, when their message arrives, or 10 seconds after their last typing update |
| `notifyTyping()` | Call on every keystroke. Tells the others at most every 4 seconds and stops by itself after 5 seconds without a keystroke |
| `stopTyping()` | Call when the message is sent |

### `useReadBy(messageId, options?)`

Read ticks for a message the user sent. The hook asks the server while the page is visible. Each check is one request, with its own [allowance](https://developer.wibechat.com/api-reference/#rate-limits), so watch only the newest own message of the open conversation.

| Option | Default | Description |
|---|---|---|
| `interval` | `10000` | Starting interval in ms. The hook asks at once, then every `interval` for the first minute, then every 30 seconds, and every 60 seconds once five minutes have passed (never more often than `interval`). The clock starts again when the readers change or the user comes back to the page. `0` = ask once |
| `stopWhenRead` | `true` | Stop asking once someone else has read it. Set `false` for groups |
| `enabled` | `true` | `false` pauses |
| `user` |  | Only with an organization key |
| `pollMs` |  | Old name of `interval`; still works when `interval` is not given |

Returns `{ readBy, isRead, refetch }`: `readBy` is the other people who have read the message (`{ user_id, email, full_name }`), `isRead` is `readBy.length > 0`. When `messageId` changes, `readBy` is empty and `isRead` is `false` in that same render.

### `usePresence()` and `useUsers()`

`usePresence()` returns `{ presences, loading, error, refetch }`; `presences[email]` `.aggregated.status` is `'active'`, `'idle'` or `'offline'`. `useUsers()` returns `{ users, loading, error, refetch }`; each user is `{ user_id, email, full_name, is_active, avatar_url? }`.

### `useFileUrl(uri, options?)`

An address the browser can open for an uploaded file (`/user_uploads/...`). Option `enabled` (default `true`; `false` fetches only on `refresh()`). Returns `{ url, loading, error, refresh }`; `url` is `null` until fetched, `refresh()` returns a fresh address. A fetched address is reused for 45 seconds.

### `useCallToken(options?)`

Options: `tokenEndpoint` (your own backend; the hook POSTs `{ room, identity, name, ttl }` as JSON and expects `{ token }`), `headers`, `credentials` (default `'same-origin'`). Returns `{ token, loading, error, generateToken }`; `generateToken({ room, identity, name?, ttl? })` returns the token. In a user's app always give `tokenEndpoint`; without it the token is made with the provider's key.

### `useCallRecording(options)`

For your own Record button. Options: `room`, `recordingEndpoint` (your own backend; the hook POSTs `{ action: 'start', room, type }` or `{ action: 'stop', id }` as JSON and expects `{ recording }`), `headers`, `credentials` (default `'same-origin'`), `initialRecording`. Returns `{ recording, isRecording, loading, error, start(type?), stop() }`. `error` holds the message your backend sent.

### `useCallParticipants(room, options?)`

Who is in a call room. It needs a client made with your call key, so it is for server-rendered or internal tools; in a user's app ask your own backend. Option `pollMs` (default `5000`, `0` = once). Returns `{ participants, loading, error, refetch, removeParticipant(identity) }`.

## Message helpers

| Export | Description |
|---|---|
| `messageUploads(html)` | The uploaded files linked in a message: `{ uri, name, kind: 'image' \| 'audio' \| 'video' \| 'file' }[]` |
| `QUICK_REACTIONS` | The six reactions of the picker: `[name, character][]` |
| `conversationKey(emails)` | Emails as one lowercase, sorted, comma-separated key |
| `renderEmoji(html)`, `emojiChar(name, code?)` | The same as in `@wibechat/core`, below. The hooks and components already show emoji as characters |

## Core Client (`@wibechat/core`)

`@wibechat/core` 1.10.0. On your server, make the client with a key. In a user's app, make it with that user's [chat login](https://developer.wibechat.com/chat/#chat-in-app): every chat method then acts as that user and `user` is not needed.

```typescript
// On your server
new WibeChatClient({
  apiKey: string,              // wb_chat_ for chat, wb_call_ for calls. Server only
  baseUrl?: string,            // Default: the WibeChat API. Leave it out
  timeout?: number,            // Default: 30000 (ms)
})

// In a user's app: no key
createUserClient(login, { baseUrl?, timeout? })   // login = { email, api_key } from your backend
new WibeChatClient({ userLogin: login })          // the same
createUserEvents(login, { baseUrl? })             // only the live stream, as an EventClient
```

Give either `apiKey` or `userLogin`; giving both, or neither, throws.

## Client Methods

| Method | Parameters | Returns |
|---|---|---|
| `getOrgInfo()` | — | `Promise<OrgInfo>` — organization, credentials, enabled services |
| `connectRealTime()` | — | `void` — connect to the live event stream |
| `disconnectRealTime()` | — | `void` — disconnect from the live event stream |

## client.chat — Chat Methods

`user` (an email) means "act as this chat user" and is for a client made with your key. A client made with `userLogin` leaves it out.

| Method | Parameters | Returns |
|---|---|---|
| `getChannels()` | — | `Promise<Channel[]>`. With a user sign-in each channel has `is_member` |
| `createChannel(opts)` | `{ name, description?, is_private? }` | `Promise<Channel>`. Key only. Add members with `addChannelMembers()` |
| `joinChannel(name)` | `string` | `Promise<void>`. User sign-in only: the signed-in user joins (public channels) |
| `leaveChannel(name)` | `string` | `Promise<void>`. User sign-in only |
| `getChannelMembers(name)` | `string` | `Promise<ChannelMember[]>` (`{ email, full_name }`) |
| `addChannelMembers(name, emails)` | `string, string[]` | `Promise<void>`. Key only, from your server |
| `removeChannelMembers(name, emails)` | `string, string[]` | `Promise<void>`. Key only, from your server |
| `getMessages(opts?)` | `{ anchor?, num_before?, num_after?, channel?, topic?, user?, with? }` | `Promise<Message[]>`. `with`: an email, or several for a group |
| `sendMessage(opts)` | `{ type?, to, content, topic?, user? }` | `Promise<{ id: number }>`. `type: 'direct'` for 1-to-1 and group (`to`: emails, comma-separated) |
| `getConversations(opts?)` | `{ user? }` | `Promise<Conversation[]>` |
| `getContacts(opts?)` | `{ user?, search? }` | `Promise<Contact[]>`. The chats screen in one request: pinned first, then the newest conversation first. 1.7.0+ |
| `pinContact(email, opts?)`, `unpinContact(email, opts?)` | `string, { user? }` | `Promise<void>`. 1.7.0+ |
| `clearConversation(opts)` | `{ with, user? }` | `Promise<number>`: how many messages were hidden, for this user only. 1.7.0+ |
| `editMessage(id, opts)` | `number, { content?, topic?, user? }` | `Promise<{ id: number }>` |
| `deleteMessage(id, opts?)` | `number, { user?, forMe? }` | `Promise<void>`. For everyone; `forMe: true` hides it only for this user (1.7.0+) |
| `deleteMessages(ids, opts?)` | `number[], { user? }` | `Promise<void>`. 1 to 100, for everyone. 1.7.0+ |
| `addReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>`. `emoji` is a name such as `'thumbs_up'` |
| `removeReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>` |
| `getReplies(id, opts?)` | `number, { user?, after_id?, before_id?, limit? }` | `Promise<ReplyPage>` (`{ replies, reply_count, found_oldest, found_newest }`). 1.7.0+ |
| `addReply(id, content, opts?)` | `number, string, { user? }` | `Promise<{ reply, reply_count }>`. 1.7.0+ |
| `deleteReply(replyId, opts?)` | `number, { user? }` | `Promise<void>`. 1.7.0+ |
| `addReplyReaction(replyId, emoji, opts?)`, `removeReplyReaction(replyId, emoji, opts?)` | `number, string, { user? }` | `Promise<void>`. 1.7.0+ |
| `markRead(opts)` | `{ user?, message_ids? \| with? \| channel? }` | `Promise<void>` |
| `getReadBy(id, opts?)` | `number, { user? }` | `Promise<Reader[]>`. Has its own [allowance](https://developer.wibechat.com/api-reference/#rate-limits) |
| `setTyping(opts)` | `{ user?, op?, to? \| channel?, topic? }` | `Promise<void>`. `op`: `'start'` (default) or `'stop'` |
| `setPresence(opts?)` | `{ user?, status? }` | `Promise<void>`. `status`: `'active'` (default) or `'idle'` |
| `getPresence()` | — | `Promise<PresenceData>` |
| `uploadFile(file, filename?, opts?)` | `File \| Blob, string?, { user? }` | `Promise<{ uri: string }>` |
| `getFileUrl(uri, opts?)` | `string, { user? }` | `Promise<string>` (valid about a minute) |
| `getUsers()` | — | `Promise<User[]>` |
| `getMe()` | user sign-in only | `Promise<{ user_id, email, full_name }>` |
| `createUser(opts)` | `{ email, full_name, password? }` | `Promise<{ user_id, email, full_name }>`. Key only |
| `getUserLogin(email, password?)` | `string, string?` | `Promise<{ email, api_key, server_url }>`. Key only. Give `email` and `api_key` to the user's app; `server_url` is the chat server address and the packages do not need it |
| `getUser(email)` | `string` | `Promise<ChatUserProfile>`. 1.10.0+ |
| `deactivateUser(email)` | `string` | `Promise<void>`. Key only. Any user of your chat except its administrators and bots |
| `reactivateUser(email)` | `string` | `Promise<ChatUserProfile>`. Key only. 1.10.0+ |
| `deleteUser(email)` | `string` | `Promise<void>`. Key only. Deletes the user and their messages for good; waits up to 150 seconds. 1.10.0+ |
| `deactivateAccount()`, `deleteAccount()` | — | `Promise<void>`. User sign-in only: the user's own account. 1.10.0+ |
| `setAvatar(file, opts?)`, `removeAvatar(opts?)` | `File \| Blob`, `{ user?, filename? }` | `Promise<string>`: the picture's address. 1.10.0+ |
| `blockUser(email, opts?)`, `unblockUser(email, opts?)` | `string`, `{ user? }` | `Promise<void>`. 1.10.0+ |
| `getBlockedUsers(opts?)` | `{ user? }` | `Promise<BlockedUser[]>`: `user_id`, `email`, `full_name`, `blocked_at`. 1.10.0+ |
| `moderationStatus(opts?)` | `{ user? }` | `Promise<ModerationStatus>`: `can_send`, `restriction`, `warnings`. With a user sign-in no option is needed. 1.9.0+. See [Moderation](https://developer.wibechat.com/chat/#chat-moderation) |
| `getModerationPolicy()`, `updateModerationPolicy(changes)` | `{ enabled?, rules? }` | `Promise<ModerationPolicy>`. Organization key only. 1.9.0+ |
| `listModerationEvents(opts?)`, `updateModerationEvent(id, status)` | `{ status?, action?, rule?, user?, before?, limit? }` / `number, string` | A page of caught messages / the changed one. Organization key only. 1.9.0+ |
| `warnUser(email, reason)`, `banUser(email, opts?)` | `{ duration_minutes?, reason? }` | `Promise<Restriction>`. A ban without `duration_minutes` has no end. Organization key only. 1.9.0+ |
| `client.admin.getUsers(opts?)`, `client.admin.getConversations(opts)` | `{ search? }`, `{ user \| userId, scan? }` | `Promise<AdminUser[]>`, `Promise<AdminConversation[]>`. [Admin key](https://developer.wibechat.com/chat/#chat-admin-read) only, from your server. 2.0.0+ |
| `client.admin.getMessages(opts)`, `client.admin.getFile(opts)` | `{ user \| userId, withUser \| withUserId \| groupId, before?, limit? }`, `{ user \| userId, path }` | `Promise<AdminMessagePage>`, `Promise<{ blob, contentType }>`. Admin key only. 2.0.0+ |
| `listRestrictions(opts?)`, `liftRestriction(id)` | `{ active?, kind?, user?, before?, limit? }` / `number` | A page of restrictions / the lifted one. Organization key only. 1.9.0+ |

## client.calls — Calling Methods

These need a client made with your call key, so they are for your server.

| Method | Parameters | Returns |
|---|---|---|
| `createToken(opts)` | `{ room, identity, name?, ttl? }` | `Promise<string>` (JWT). `ttl` in seconds, 60–86400, default 3600 |
| `listRooms()` | — | `Promise<Room[]>` |
| `createRoom(opts)` | `{ name, empty_timeout?, max_participants? }` | `Promise<Room>` |
| `listParticipants(room)` | `string` | `Promise<Participant[]>` |
| `removeParticipant(room, identity)` | `string, string` | `Promise<void>` |
| `startRecording(room, type?)` | `string, 'video' \| 'audio'` | `Promise<Recording>` |
| `stopRecording(id)` | `string` | `Promise<Recording>` |
| `getRecording(id)` | `string` | `Promise<Recording>` |
| `listRecordings(options?)` | `{ room?, status?, page?, page_size? }` | `Promise<RecordingList>` |
| `deleteRecording(id)` | `string` | `Promise<void>` |

## client.events — Real-time

| Method | Parameters | Description |
|---|---|---|
| `connect()` | — | Connect to the live event stream |
| `disconnect()` | — | Disconnect from it |
| `on(type, listener)` | `EventType, (event) => void` | Subscribe to event; returns unsubscribe fn. Each event is `{ type, payload }`: see [Event Types](https://developer.wibechat.com/realtime/) |
| `onStateChange(listener)` | `(state) => void` | Subscribe to connection state changes: `'disconnected' \| 'connecting' \| 'connected' \| 'reconnecting'` |

## Helpers

| Export | Description |
|---|---|
| `renderEmoji(html)` | Message HTML with emoji as characters. The server already sends emoji as characters; this is for HTML from older servers (`<span class="emoji emoji-1f44d">:+1:</span>`). Other HTML is left unchanged |
| `emojiChar(name, code?)` | The character for a reaction: `emojiChar('thumbs_up', '1f44d')` gives 👍. An unknown name comes back as `:name:` |
| `userToken(login)` | The `wbu_...` sign-in text for a chat login, for your own REST requests |
| `DEFAULT_CALL_SERVER_URL` | `wss://call.wibechat.com` |

## TypeScript Types

```typescript
interface OrgInfo {
  organization: { id: number; name: string; slug: string };
  credential: { service: 'CHAT' | 'AUDIO' | 'VIDEO'; key_prefix: string };
  services: { chat: boolean; audio: boolean; video: boolean };
}

interface Channel {
  stream_id: number;
  name: string;
  description: string;
  is_member?: boolean;        // with a user sign-in only
}

interface ChannelMember { email: string; full_name: string }

interface Message {
  id: number;
  type: 'stream' | 'private'; // 'stream' = channel; 'private' = 1-to-1 or group
  display_recipient: string | MessageRecipient[];
  //                 channel name, or the people for 'private'
  subject: string;            // the topic of a channel message
  content: string;            // HTML; emoji are real characters
  sender_id: number;
  sender_email?: string;
  sender_full_name?: string;
  timestamp: number;          // Unix seconds
  avatar_url?: string;
}

interface MessageRecipient { email: string; full_name: string; id: number }

interface SendMessageOptions {
  type?: 'stream' | 'direct'; // you SEND 'direct'; what you receive says 'private'
  to: string;                 // channel name, or comma-separated emails
  content: string;
  topic?: string;
  user?: string;
}

interface Conversation {
  with: { email: string; full_name: string }[];
  last_message: { id: number; content: string; sender_email: string; sender_full_name: string; timestamp: number };
  unread_count: number;
}

interface Reader { user_id: number; email: string; full_name: string }

interface ChatUserLogin { email: string; api_key: string; server_url: string }

interface User {
  user_id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  avatar_url?: string;
}

interface Room {
  name: string;
  sid: string;
  num_participants: number;
  creation_time: number;
  metadata?: string;
}

interface Participant { identity: string; name?: string; joined_at?: number }

type PresenceData = Record<string, {
  aggregated: { status: 'active' | 'idle' | 'offline'; timestamp: number };
}>;

type EventType =
  | 'connected' | 'heartbeat'
  | 'message' | 'update_message' | 'delete_message' | 'read'
  | 'typing' | 'presence' | 'reaction'
  | 'channel_created' | 'channel_deleted';

// update_message payload
interface UpdateMessageEventPayload {
  message_id: number;
  content?: string;           // the new text as typed
  rendered_content?: string;  // the new text as HTML
  subject?: string;
  edited?: boolean;           // true when the text was edited
  edit_timestamp?: number;    // Unix seconds
}

type ConnectionState =
  'disconnected' | 'connecting' | 'connected' | 'reconnecting';
```

## Error Classes

| Class | Status | Description |
|---|---|---|
| `WibeChatError` | — | Base error class (`message`, `status?`, `code?`) |
| `AuthenticationError` | 401 | Invalid or inactive API key |
| `ForbiddenError` | 403 | No permission for the requested service |
| `NotFoundError` | 404 | Resource not found |
| `RateLimitError` | 429 | Rate limit exceeded (`retryAfter?` seconds). See [Rate limits](https://developer.wibechat.com/api-reference/#rate-limits) |
| `ServerError` | 5xx | Server or gateway error |
| `NetworkError` | — | Could not reach the server |
| `TimeoutError` | — | Request timed out |

<!--/wb:only-->

<!--wb:only python-->

**Python**

**Framework: Django**

In Django, call the SDK directly from a view, a service or a background task, using the clients from `wibechat_clients.py` in the [Quick Start](https://developer.wibechat.com/quickstart/).

**Framework: FastAPI**

The SDK is synchronous. Inside an `async def` endpoint, run each call through `run_in_threadpool`, for example `await run_in_threadpool(chat.get_streams)`.

`wibechat` 0.19.0. Both clients are for your server.

## WibechatChat — Chat Client

<!--wb:only python-->

```python
from wibechat import WibechatChat

chat = WibechatChat(
    api_key: str,  # your wb_chat_ key, or WIBECHAT_CHAT_API_KEY env var
)
```

<!--/wb:only-->

`user` is the email of one of your chat users (made with `create_user()`): the action is then done as that user. Where it is optional, leaving it out acts as your organization.

| Method | Parameters | Returns |
|---|---|---|
| `send_message()` | to, content, topic?, message_type?, user? | dict with `id`. `message_type`: `"stream"` (default) or `"direct"` |
| `send_direct_message()` | to, content, user? | dict with `id`. `to`: an email, or several comma-separated for a group |
| `get_messages()` | anchor?, num_before?, num_after?, stream?, topic?, user?, with_users? | `list[Message]`. `with_users`: the conversation between `user` and this email (or a list, for a group) |
| `get_conversations()` | user? | list of dict: `with`, `last_message`, `unread_count`, newest first |
| `get_contacts()` | user, search? | list of dict: the chats screen in one call, pinned first (0.17.0+) |
| `pin_contact()`, `unpin_contact()` | email, user | None (0.17.0+) |
| `clear_conversation()` | user, with_user | int: how many messages were hidden, for this user only (0.17.0+) |
| `edit_message()` | message_id, content?, topic?, user? | dict with `id` |
| `delete_message()` | message_id, user?, for_me? | None. For everyone; `for_me=True` (needs `user`, 0.17.0+) hides it only for that user |
| `delete_messages()` | message_ids, user? | None. 1 to 100, for everyone (0.17.0+) |
| `add_reaction()` | message_id, emoji, user? | None. `emoji` is a name such as `"thumbs_up"` |
| `remove_reaction()` | message_id, emoji, user? | None |
| `get_replies()` | message_id, user?, after_id?, before_id?, limit? | dict: `replies`, `reply_count`, `found_oldest`, `found_newest` (0.17.0+) |
| `add_reply()` | message_id, content, user? | dict: `reply`, `reply_count` (0.17.0+) |
| `delete_reply()` | reply_id, user? | None (0.17.0+) |
| `add_reply_reaction()`, `remove_reply_reaction()` | reply_id, emoji, user? | None (0.17.0+) |
| `mark_read()` | user, message_ids? or with_users? or channel? | None |
| `get_read_by()` | message_id, user | list of dict: `user_id`, `email`, `full_name` |
| `set_typing()` | user, to? or channel?, topic?, op? | None. `op`: `"start"` (default) or `"stop"` |
| `set_presence()` | user, status? | None. `status`: `"active"` (default) or `"idle"` |
| `get_presence()` | — | dict keyed by email |
| `get_streams()` | — | `list[Stream]` (the channels) |
| `create_channel()` | name, description?, is_private?, members? | dict. `members`: emails to add to the new channel |
| `add_channel_members()` | channel, emails | None. `emails`: one email or a list |
| `remove_channel_members()` | channel, emails | None |
| `get_channel_members()` | channel | list of dict: `user_id`, `email`, `full_name` |
| `get_users()` | search?, emails? | `list[dict]`. Filters from 0.19.0 |
| `create_user()` | email, full_name, password? | dict: `user_id`, `email`, `full_name`. Once per user, at sign-up |
| `get_user_login()` | email, password? | dict: `email`, `api_key`, `server_url`. Give `email` and `api_key` to the user's app. `password` only for users not made with `create_user()` |
| `as_user()` | email, password? | A `WibechatChat` that acts as this user |
| `get_user()` | email | dict: the user's profile (0.19.0+) |
| `deactivate_user()` | email | None. Any user of your chat except its administrators and bots |
| `reactivate_user()` | email | dict: the user's profile (0.19.0+) |
| `delete_user()` | email | None. Deletes the user and their messages for good; waits up to 150 seconds (0.19.0+) |
| `set_avatar()`, `remove_avatar()` | file, user, filename? / user | str: the picture's address (0.19.0+) |
| `block_user()`, `unblock_user()` | email, user | None (0.19.0+) |
| `get_blocked_users()` | user | list of dict: `user_id`, `email`, `full_name`, `blocked_at` (0.19.0+) |
| `get_moderation_policy()`, `update_moderation_policy()` | enabled?, rules? | dict: the policy (0.18.0+). See [Moderation](https://developer.wibechat.com/chat/#chat-moderation) |
| `list_moderation_events()` | status?, action?, rule?, user?, before?, limit? | dict: `events`, `has_more`, `next_before`, `pending_count` (0.18.0+) |
| `update_moderation_event()` | event_id, status | dict: the caught message (0.18.0+) |
| `warn_user()`, `ban_user()` | email, reason / email, reason?, minutes? | dict: the restriction (0.18.0+) |
| `WibechatAdmin(api_key=)` | your `wb_admin_` key, or env `WIBECHAT_ADMIN_API_KEY` | The read-only [admin client](https://developer.wibechat.com/chat/#chat-admin-read) (0.21.0+) |
| `admin.get_users()`, `admin.get_conversations()` | search? / user or user_id=, scan? | list of dict (0.21.0+) |
| `admin.get_messages()` | user or user_id=, one of with_user= / with_user_id= / group_id=, before?, limit? | dict: `messages`, `has_more`, `next_before` (0.21.0+) |
| `admin.get_file()` | path, user or user_id= | tuple: the file's bytes and its type (0.21.0+) |
| `list_restrictions()`, `lift_restriction()` | active?, kind?, user?, before?, limit? / restriction_id | dict: a page of restrictions / the lifted one (0.18.0+) |
| `moderation_status()` | user | dict: `can_send`, `restriction`, `warnings` (0.18.0+) |
| `upload_file()` | file (path or binary file), filename?, user? | dict with `uri` |
| `get_file_url()` | uri, user? | str (valid about a minute) |
| `get_org()` | — | dict: organization and enabled services |
| `stream_events()` | event_types? | iterator of event dicts |

Only a member of a channel receives its messages live, so add your users to the channels they should follow (`members=` or `add_channel_members()`).

## WibechatClient — Calling Client

<!--wb:only python-->

```python
from wibechat import WibechatClient

client = WibechatClient(
    api_key: str,  # your wb_call_ call key, or WIBECHAT_CALL_API_KEY env var
)
```

<!--/wb:only-->

| Method | Parameters | Returns |
|---|---|---|
| `get_token()` | room_name, user_identity, user_name?, ttl_seconds? | `TokenResponse` |
| `list_rooms()` | — | `list[dict]` |
| `create_room()` | name, max_participants?, empty_timeout? | dict |
| `list_participants()` | room | list of dict |
| `remove_participant()` | room, identity | None |
| `start_recording()` | room, recording_type="video" | dict (the recording) |
| `stop_recording()` | recording_id | dict (the recording) |
| `get_recording()` | recording_id | dict, with `download_url` once completed |
| `list_recordings()` | room=, status=, page=, page_size= | dict: recordings, page, page_size, total |
| `delete_recording()` | recording_id | None |

## Data Classes

<!--wb:only python-->

```python
@dataclass
class Message:
    id: int
    sender_email: str
    sender_name: str
    content: str           # rendered HTML; emoji are real characters
    timestamp: int
    stream: str | None
    topic: str | None
    type: str              # "stream" (channel) or "private" (1-to-1 or group)

@dataclass
class Stream:
    id: int
    name: str
    description: str

@dataclass
class TokenResponse:
    access_token: str
    server_url: str        # call server, wss://call.wibechat.com
    room_name: str
    expires_in_seconds: int
    issued_at: str
```

<!--/wb:only-->

## Real-time Events

`stream_events()` yields events as they happen and reconnects on its own if the connection drops.

<!--wb:only python-->

```python
for event in chat.stream_events(event_types=["message", "typing", "presence"]):
    if event["type"] == "message":
        print("New message:", event["payload"]["message"]["content"])
```

<!--/wb:only-->

## Errors

Every failure raises `WibechatAPIError`, with the status code and the message.

| Class | When | Details |
|---|---|---|
| `WibechatAPIError(status_code, message, response=None)` | WibeChat answered with an error | `e.status_code`, `e.message` (the server's own message). It is a `requests.HTTPError`. The constructor is also what to raise from a mock in your tests |
| `WibechatConnectionError` | WibeChat could not be reached, or did not answer in time | New in 0.15.0. It is a `WibechatAPIError` with `status_code` 503, so `except WibechatAPIError` covers it too. It is also a `requests.ConnectionError` and a `requests.Timeout`, so older handlers keep working |

<!--wb:only python-->

```python
from wibechat import WibechatAPIError, WibechatConnectionError

try:
    chat.send_message(to="general", content="")
except WibechatConnectionError:
    print("WibeChat could not be reached")        # network failure or timeout
except WibechatAPIError as e:
    print(e.status_code, e.message)  # 400 content: This field may not be blank.

# One handler is enough: from 0.15.0, WibechatAPIError also covers network failures.
# Before 0.15.0 a network failure was a plain requests.ConnectionError or requests.Timeout.

# In your tests, make a mocked client fail like the real one:
mock_chat.send_message.side_effect = WibechatAPIError(429, "Request was throttled.")
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only javascript node-->

**JavaScript**

## Core Client (`@wibechat/core`)

`@wibechat/core` 1.10.0. On your server, make the client with a key. In a user's app, make it with that user's [chat login](https://developer.wibechat.com/chat/#chat-in-app): every chat method then acts as that user and `user` is not needed.

<!--wb:only javascript node-->

```javascript
// On your server
new WibeChatClient({
  apiKey: string,              // wb_chat_ for chat, wb_call_ for calls. Server only
  baseUrl?: string,            // Default: the WibeChat API. Leave it out
  timeout?: number,            // Default: 30000 (ms)
})

// In a user's app: no key
createUserClient(login, { baseUrl?, timeout? })   // login = { email, api_key } from your backend
new WibeChatClient({ userLogin: login })          // the same
createUserEvents(login, { baseUrl? })             // only the live stream, as an EventClient
```

<!--/wb:only-->

Give either `apiKey` or `userLogin`; giving both, or neither, throws.

## Client Methods

| Method | Parameters | Returns |
|---|---|---|
| `getOrgInfo()` | — | `Promise<OrgInfo>` — organization, credentials, enabled services |
| `connectRealTime()` | — | `void` — connect to the live event stream |
| `disconnectRealTime()` | — | `void` — disconnect from the live event stream |

## client.chat — Chat Methods

`user` (an email) means "act as this chat user" and is for a client made with your key. A client made with `userLogin` leaves it out.

| Method | Parameters | Returns |
|---|---|---|
| `getChannels()` | — | `Promise<Channel[]>`. With a user sign-in each channel has `is_member` |
| `createChannel(opts)` | `{ name, description?, is_private? }` | `Promise<Channel>`. Key only. Add members with `addChannelMembers()` |
| `joinChannel(name)` | `string` | `Promise<void>`. User sign-in only: the signed-in user joins (public channels) |
| `leaveChannel(name)` | `string` | `Promise<void>`. User sign-in only |
| `getChannelMembers(name)` | `string` | `Promise<ChannelMember[]>` (`{ email, full_name }`) |
| `addChannelMembers(name, emails)` | `string, string[]` | `Promise<void>`. Key only, from your server |
| `removeChannelMembers(name, emails)` | `string, string[]` | `Promise<void>`. Key only, from your server |
| `getMessages(opts?)` | `{ anchor?, num_before?, num_after?, channel?, topic?, user?, with? }` | `Promise<Message[]>`. `with`: an email, or several for a group |
| `sendMessage(opts)` | `{ type?, to, content, topic?, user? }` | `Promise<{ id: number }>`. `type: 'direct'` for 1-to-1 and group (`to`: emails, comma-separated) |
| `getConversations(opts?)` | `{ user? }` | `Promise<Conversation[]>` |
| `getContacts(opts?)` | `{ user?, search? }` | `Promise<Contact[]>`. The chats screen in one request: pinned first, then the newest conversation first. 1.7.0+ |
| `pinContact(email, opts?)`, `unpinContact(email, opts?)` | `string, { user? }` | `Promise<void>`. 1.7.0+ |
| `clearConversation(opts)` | `{ with, user? }` | `Promise<number>`: how many messages were hidden, for this user only. 1.7.0+ |
| `editMessage(id, opts)` | `number, { content?, topic?, user? }` | `Promise<{ id: number }>` |
| `deleteMessage(id, opts?)` | `number, { user?, forMe? }` | `Promise<void>`. For everyone; `forMe: true` hides it only for this user (1.7.0+) |
| `deleteMessages(ids, opts?)` | `number[], { user? }` | `Promise<void>`. 1 to 100, for everyone. 1.7.0+ |
| `addReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>`. `emoji` is a name such as `'thumbs_up'` |
| `removeReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>` |
| `getReplies(id, opts?)` | `number, { user?, after_id?, before_id?, limit? }` | `Promise<ReplyPage>` (`{ replies, reply_count, found_oldest, found_newest }`). 1.7.0+ |
| `addReply(id, content, opts?)` | `number, string, { user? }` | `Promise<{ reply, reply_count }>`. 1.7.0+ |
| `deleteReply(replyId, opts?)` | `number, { user? }` | `Promise<void>`. 1.7.0+ |
| `addReplyReaction(replyId, emoji, opts?)`, `removeReplyReaction(replyId, emoji, opts?)` | `number, string, { user? }` | `Promise<void>`. 1.7.0+ |
| `markRead(opts)` | `{ user?, message_ids? \| with? \| channel? }` | `Promise<void>` |
| `getReadBy(id, opts?)` | `number, { user? }` | `Promise<Reader[]>`. Has its own [allowance](https://developer.wibechat.com/api-reference/#rate-limits) |
| `setTyping(opts)` | `{ user?, op?, to? \| channel?, topic? }` | `Promise<void>`. `op`: `'start'` (default) or `'stop'` |
| `setPresence(opts?)` | `{ user?, status? }` | `Promise<void>`. `status`: `'active'` (default) or `'idle'` |
| `getPresence()` | — | `Promise<PresenceData>` |
| `uploadFile(file, filename?, opts?)` | `File \| Blob, string?, { user? }` | `Promise<{ uri: string }>` |
| `getFileUrl(uri, opts?)` | `string, { user? }` | `Promise<string>` (valid about a minute) |
| `getUsers()` | — | `Promise<User[]>` |
| `getMe()` | user sign-in only | `Promise<{ user_id, email, full_name }>` |
| `createUser(opts)` | `{ email, full_name, password? }` | `Promise<{ user_id, email, full_name }>`. Key only |
| `getUserLogin(email, password?)` | `string, string?` | `Promise<{ email, api_key, server_url }>`. Key only. Give `email` and `api_key` to the user's app; `server_url` is the chat server address and the packages do not need it |
| `getUser(email)` | `string` | `Promise<ChatUserProfile>`. 1.10.0+ |
| `deactivateUser(email)` | `string` | `Promise<void>`. Key only. Any user of your chat except its administrators and bots |
| `reactivateUser(email)` | `string` | `Promise<ChatUserProfile>`. Key only. 1.10.0+ |
| `deleteUser(email)` | `string` | `Promise<void>`. Key only. Deletes the user and their messages for good; waits up to 150 seconds. 1.10.0+ |
| `deactivateAccount()`, `deleteAccount()` | — | `Promise<void>`. User sign-in only: the user's own account. 1.10.0+ |
| `setAvatar(file, opts?)`, `removeAvatar(opts?)` | `File \| Blob`, `{ user?, filename? }` | `Promise<string>`: the picture's address. 1.10.0+ |
| `blockUser(email, opts?)`, `unblockUser(email, opts?)` | `string`, `{ user? }` | `Promise<void>`. 1.10.0+ |
| `getBlockedUsers(opts?)` | `{ user? }` | `Promise<BlockedUser[]>`: `user_id`, `email`, `full_name`, `blocked_at`. 1.10.0+ |
| `moderationStatus(opts?)` | `{ user? }` | `Promise<ModerationStatus>`: `can_send`, `restriction`, `warnings`. With a user sign-in no option is needed. 1.9.0+. See [Moderation](https://developer.wibechat.com/chat/#chat-moderation) |
| `getModerationPolicy()`, `updateModerationPolicy(changes)` | `{ enabled?, rules? }` | `Promise<ModerationPolicy>`. Organization key only. 1.9.0+ |
| `listModerationEvents(opts?)`, `updateModerationEvent(id, status)` | `{ status?, action?, rule?, user?, before?, limit? }` / `number, string` | A page of caught messages / the changed one. Organization key only. 1.9.0+ |
| `warnUser(email, reason)`, `banUser(email, opts?)` | `{ duration_minutes?, reason? }` | `Promise<Restriction>`. A ban without `duration_minutes` has no end. Organization key only. 1.9.0+ |
| `client.admin.getUsers(opts?)`, `client.admin.getConversations(opts)` | `{ search? }`, `{ user \| userId, scan? }` | `Promise<AdminUser[]>`, `Promise<AdminConversation[]>`. [Admin key](https://developer.wibechat.com/chat/#chat-admin-read) only, from your server. 2.0.0+ |
| `client.admin.getMessages(opts)`, `client.admin.getFile(opts)` | `{ user \| userId, withUser \| withUserId \| groupId, before?, limit? }`, `{ user \| userId, path }` | `Promise<AdminMessagePage>`, `Promise<{ blob, contentType }>`. Admin key only. 2.0.0+ |
| `listRestrictions(opts?)`, `liftRestriction(id)` | `{ active?, kind?, user?, before?, limit? }` / `number` | A page of restrictions / the lifted one. Organization key only. 1.9.0+ |

## client.calls — Calling Methods

These need a client made with your call key, so they are for your server.

| Method | Parameters | Returns |
|---|---|---|
| `createToken(opts)` | `{ room, identity, name?, ttl? }` | `Promise<string>` (JWT). `ttl` in seconds, 60–86400, default 3600 |
| `listRooms()` | — | `Promise<Room[]>` |
| `createRoom(opts)` | `{ name, empty_timeout?, max_participants? }` | `Promise<Room>` |
| `listParticipants(room)` | `string` | `Promise<Participant[]>` |
| `removeParticipant(room, identity)` | `string, string` | `Promise<void>` |
| `startRecording(room, type?)` | `string, 'video' \| 'audio'` | `Promise<Recording>` |
| `stopRecording(id)` | `string` | `Promise<Recording>` |
| `getRecording(id)` | `string` | `Promise<Recording>` |
| `listRecordings(options?)` | `{ room?, status?, page?, page_size? }` | `Promise<RecordingList>` |
| `deleteRecording(id)` | `string` | `Promise<void>` |

## client.events — Real-time

| Method | Parameters | Description |
|---|---|---|
| `connect()` | — | Connect to the live event stream |
| `disconnect()` | — | Disconnect from it |
| `on(type, listener)` | `EventType, (event) => void` | Subscribe to event; returns unsubscribe fn. Each event is `{ type, payload }`: see [Event Types](https://developer.wibechat.com/realtime/) |
| `onStateChange(listener)` | `(state) => void` | Subscribe to connection state changes: `'disconnected' \| 'connecting' \| 'connected' \| 'reconnecting'` |

## Helpers

| Export | Description |
|---|---|
| `renderEmoji(html)` | Message HTML with emoji as characters. The server already sends emoji as characters; this is for HTML from older servers (`<span class="emoji emoji-1f44d">:+1:</span>`). Other HTML is left unchanged |
| `emojiChar(name, code?)` | The character for a reaction: `emojiChar('thumbs_up', '1f44d')` gives 👍. An unknown name comes back as `:name:` |
| `userToken(login)` | The `wbu_...` sign-in text for a chat login, for your own REST requests |
| `DEFAULT_CALL_SERVER_URL` | `wss://call.wibechat.com` |

## TypeScript Types

```typescript
interface OrgInfo {
  organization: { id: number; name: string; slug: string };
  credential: { service: 'CHAT' | 'AUDIO' | 'VIDEO'; key_prefix: string };
  services: { chat: boolean; audio: boolean; video: boolean };
}

interface Channel {
  stream_id: number;
  name: string;
  description: string;
  is_member?: boolean;        // with a user sign-in only
}

interface ChannelMember { email: string; full_name: string }

interface Message {
  id: number;
  type: 'stream' | 'private'; // 'stream' = channel; 'private' = 1-to-1 or group
  display_recipient: string | MessageRecipient[];
  //                 channel name, or the people for 'private'
  subject: string;            // the topic of a channel message
  content: string;            // HTML; emoji are real characters
  sender_id: number;
  sender_email?: string;
  sender_full_name?: string;
  timestamp: number;          // Unix seconds
  avatar_url?: string;
}

interface MessageRecipient { email: string; full_name: string; id: number }

interface SendMessageOptions {
  type?: 'stream' | 'direct'; // you SEND 'direct'; what you receive says 'private'
  to: string;                 // channel name, or comma-separated emails
  content: string;
  topic?: string;
  user?: string;
}

interface Conversation {
  with: { email: string; full_name: string }[];
  last_message: { id: number; content: string; sender_email: string; sender_full_name: string; timestamp: number };
  unread_count: number;
}

interface Reader { user_id: number; email: string; full_name: string }

interface ChatUserLogin { email: string; api_key: string; server_url: string }

interface User {
  user_id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  avatar_url?: string;
}

interface Room {
  name: string;
  sid: string;
  num_participants: number;
  creation_time: number;
  metadata?: string;
}

interface Participant { identity: string; name?: string; joined_at?: number }

type PresenceData = Record<string, {
  aggregated: { status: 'active' | 'idle' | 'offline'; timestamp: number };
}>;

type EventType =
  | 'connected' | 'heartbeat'
  | 'message' | 'update_message' | 'delete_message' | 'read'
  | 'typing' | 'presence' | 'reaction'
  | 'channel_created' | 'channel_deleted';

// update_message payload
interface UpdateMessageEventPayload {
  message_id: number;
  content?: string;           // the new text as typed
  rendered_content?: string;  // the new text as HTML
  subject?: string;
  edited?: boolean;           // true when the text was edited
  edit_timestamp?: number;    // Unix seconds
}

type ConnectionState =
  'disconnected' | 'connecting' | 'connected' | 'reconnecting';
```

## Error Classes

| Class | Status | Description |
|---|---|---|
| `WibeChatError` | — | Base error class (`message`, `status?`, `code?`) |
| `AuthenticationError` | 401 | Invalid or inactive API key |
| `ForbiddenError` | 403 | No permission for the requested service |
| `NotFoundError` | 404 | Resource not found |
| `RateLimitError` | 429 | Rate limit exceeded (`retryAfter?` seconds). See [Rate limits](https://developer.wibechat.com/api-reference/#rate-limits) |
| `ServerError` | 5xx | Server or gateway error |
| `NetworkError` | — | Could not reach the server |
| `TimeoutError` | — | Request timed out |

<!--/wb:only-->

<!--wb:only flutter-->

**Flutter**

Package [`wibechat_flutter`](https://pub.dev/packages/wibechat_flutter), version 0.3.0. Calling and chat.

## WibeChatChat

Chat as one user, with the login from your backend. See [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app).

| Member | Description |
|---|---|
| `WibeChatChat({email, apiKey, baseUrl})` | Signs in as the chat user this login belongs to |
| `getConversations({refresh})` | 1-to-1 and group conversations, newest first, with the last message and unread count. Load it once and keep it up to date from `events`. From 0.7.0 a call within 2 seconds of the last answer reuses it; `refresh: true` always asks the server |
| `readRetries`, `listCacheFor`, `longestWait` | Options of `WibeChatChat(...)`, 0.7.0+. How often a failed read is tried again (default 2), how long the lists are reused (default 2 seconds, `Duration.zero` turns it off), and the longest wait the package sleeps through after "too many requests" (default 30 seconds; longer fails at once) |
| `WibeChatChatException` | What every chat call throws: `message`, `statusCode`, and from 0.7.0 `isTemporary` (trying again later can work) and `retryAfter` (how long the server asked to wait) |
| `getContacts({search})` | The chats screen in one request: people with a 1-to-1 chat, pinned first, then newest first (`ChatContact`). 0.5.0+ |
| `pinContact(email)`, `unpinContact(email)` | Pins a person to the top of the chats screen, or unpins them. 0.5.0+ |
| `getMessages({withUser, channel, topic, anchor, numBefore, numAfter})` | Messages of a conversation or a channel |
| `sendDirectMessage({to, content})`, `sendChannelMessage({channel, content, topic})` | Sends a message; returns its id |
| `editMessage(id, {content, topic})`, `deleteMessage(id, {forMe})` | Changes or removes the user's own message; `forMe: true` (0.5.0+) hides it only for this user |
| `deleteMessages(ids)`, `clearConversation(email)` | Deletes up to 100 messages for everyone; hides a whole 1-to-1 chat for this user only and returns how many messages. 0.5.0+ |
| `getReplies(id, {afterId, beforeId, limit})`, `addReply(id, content)`, `deleteReply(replyId)`, `addReplyReaction(replyId, emoji)`, `removeReplyReaction(replyId, emoji)` | Reply threads under a message (`ChatReplies`, `ChatReply`). 0.5.0+ |
| `moderationStatus()` | Whether this user can send now (`canSend`), the ban in force (`restriction`) and their `warnings`; returns a `ChatModerationStatus`. Sending or editing a refused message throws `MessageBlockedException` or `SendingRestrictedException`. 0.9.0+. See [Moderation](https://developer.wibechat.com/chat/#chat-moderation) |
| `getUser(email)` | One user's profile; returns a `ChatUserProfile`. `getUsers()` also takes `search` and `emails`. 0.10.0+ |
| `setAvatar(bytes, filename)`, `removeAvatar()` | The user's profile picture; returns its address. 0.10.0+ |
| `blockUser(email)`, `unblockUser(email)`, `getBlockedUsers()` | Block and unblock a person; the list is `List<ChatBlockedUser>`. 0.10.0+ |
| `deactivateAccount()`, `deleteAccount()` | The user closes, or deletes for good, their own account. Call `dispose()` afterwards. 0.10.0+ |
| `addReaction(id, emoji)`, `removeReaction(id, emoji)` | Emoji reactions, for example `thumbs_up` |
| `markRead({messageIds \| withUser \| channel})` | Marks messages read |
| `getReadBy(id)` | Who has read a message (read ticks) |
| `setTyping({to \| channel, typing})` | Shows or stops "typing…" for the others |
| `setPresence({idle})`, `getPresence()` | Marks the user online; reads everyone's online status |
| `registerPushDevice(token)`, `removePushDevice(token)` | Registers or removes the phone's push token (Android) for notifications while the app is closed |
| `uploadFile(bytes, filename)`, `getFileUrl(link)` | Uploads a file and returns its link; turns a link into an address that can be shown or played (about a minute) |
| `getChannels()`, `getUsers()` | Channels open to the user; people in the organization's chat |
| `events` | Stream of live updates: `message`, `typing`, `presence`, `reaction`, `update_message`, `delete_message`, `read`. Reconnects by itself |
| `connectionState`, `dispose()` | Connection state to show a banner; `dispose` closes the connection (call it on logout) |

## WibeChatCall

| Member | Description |
|---|---|
| `WibeChatCall({tokenProvider, rejoinWhenConnectionLost, reportErrors})` | One call. `tokenProvider` gets a token from your backend. `rejoinWhenConnectionLost` (default `true`) joins once more with a fresh token if the connection is lost. `reportErrors` (default `true`) tells WibeChat when the call goes wrong, for the dashboard Error Logs |
| `join(roomName, {video, speakerphone})` | Joins the room with the microphone on, and the camera on when `video` is `true`. `speakerphone` picks the loudspeaker (`true`) or the earpiece (`false`) from the first sound; left out, the last `setSpeakerphoneEnabled` choice is used. Throws if the token or the connection fails |
| `leave()` | Leaves the call. Safe to call more than once |
| `setMicrophoneEnabled(bool)` | Mutes or unmutes the microphone |
| `setCameraEnabled(bool)` | Turns the camera on or off |
| `status` | `idle`, `connecting`, `waiting`, `connected`, `reconnecting` or `ended` |
| `endReason` | Set when the call has ended: `left`, `failed`, `connectionLost` or `endedByServer` |
| `microphoneEnabled`, `cameraEnabled` | Current microphone and camera state |
| `remoteParticipantCount` | How many other people are in the room |
| `connectedAt` | When another participant was first in the room with this user |
| `switchCamera()` | Switches between the front and back camera |
| `setSpeakerphoneEnabled(bool, {force})` | Loudspeaker or earpiece. Phones only. With `force: true` the sound moves to the loudspeaker at once, even over a headset; use it for a Speaker button. Made before `join`, the choice is applied before the call connects |
| `remoteVideo`, `localVideo` | Ready widgets showing the other person's camera and this user's own; `null` while that camera is off |
| `addListener` / `removeListener` / `dispose` | `WibeChatCall` is a `ChangeNotifier`. `dispose` also leaves the call |

## Tokens

| Member | Description |
|---|---|
| `backendTokenProvider(endpoint, {headers, timeout})` | Sends `POST endpoint` with `{"room": roomName}` and reads `{"token", "server_url"}`. `headers` is called for every request, so it can return the user's current login token |
| `WibeChatTokenProvider` | Any function that takes a room name and returns a `WibeChatCallToken`, for a backend endpoint with a different shape |
| `WibeChatCallToken(token, serverUrl)` | What the app needs to join one call |
| `WibeChatTokenException` | Your backend could not or would not give a token. `statusCode` holds its HTTP status |

<!--/wb:only-->

<!--wb:only rest-->

**REST API**

The REST API is the foundation for all WibeChat integrations. Every SDK method maps directly to a REST endpoint.

## Base URL

```bash
https://gateway.wibechat.com
```

## Endpoint Overview

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/gateway/org/` | Organization info & services |
| GET | `/api/gateway/chat/channels/` | List channels |
| POST | `/api/gateway/chat/channels/` | Create a channel |
| GET | `/api/gateway/chat/channels/members/` | List a channel's members |
| POST | `/api/gateway/chat/channels/members/` | Add members to a channel, or join it (DELETE to remove or leave) |
| GET | `/api/gateway/chat/messages/` | Get messages |
| POST | `/api/gateway/chat/messages/` | Send a message |
| GET | `/api/gateway/chat/users/` | List users |
| POST | `/api/gateway/chat/users/` | Create a chat user |
| POST | `/api/gateway/chat/users/token/` | Get a user's chat login |
| GET | `/api/gateway/chat/users/{email}/` | A user's profile |
| DELETE | `/api/gateway/chat/users/{email}/` | Deactivate a chat user; `?permanent=true` deletes for good (organization key only) |
| POST | `/api/gateway/chat/users/{email}/reactivate/` | Reactivate a chat user (organization key only) |
| DELETE | `/api/gateway/chat/me/` | The signed-in user closes their own account; `?permanent=true` deletes it |
| POST | `/api/gateway/chat/me/avatar/` | Set a profile picture (DELETE to remove) |
| GET | `/api/gateway/chat/blocked/` | People a user has blocked |
| POST | `/api/gateway/chat/blocked/{email}/` | Block a person (DELETE to unblock) |
| GET | `/api/gateway/chat/presence/` | Get user presence |
| POST | `/api/gateway/chat/presence/` | Set a user online |
| GET | `/api/gateway/chat/conversations/` | List a user's conversations |
| PATCH | `/api/gateway/chat/messages/{id}/` | Edit a message |
| DELETE | `/api/gateway/chat/messages/{id}/` | Delete a message |
| POST | `/api/gateway/chat/messages/{id}/reactions/` | Add a reaction (DELETE to remove) |
| POST | `/api/gateway/chat/messages/read/` | Mark messages read |
| GET | `/api/gateway/chat/messages/{id}/read-by/` | Who has read a message |
| POST | `/api/gateway/chat/typing/` | Show typing |
| POST | `/api/gateway/chat/files/` | Upload a file |
| GET | `/api/gateway/chat/contacts/` | A user's contacts for the chats screen (pinned first) |
| POST | `/api/gateway/chat/contacts/{email}/pin/` | Pin a contact (DELETE to unpin) |
| POST | `/api/gateway/chat/conversations/clear/` | Clear a 1-to-1 chat for one user |
| POST | `/api/gateway/chat/messages/delete/` | Delete several messages |
| GET | `/api/gateway/chat/messages/{id}/replies/` | List the replies to a message (POST to reply) |
| DELETE | `/api/gateway/chat/replies/{id}/` | Delete a reply |
| POST | `/api/gateway/chat/replies/{id}/reactions/` | React to a reply (DELETE to remove) |
| GET | `/api/gateway/chat/moderation/status/` | A user's moderation status: can they send, and their warnings |
| GET | `/api/gateway/chat/moderation/` | Moderation rules (PATCH to change; organization key only) |
| GET | `/api/gateway/chat/moderation/events/` | Messages a rule caught (organization key only) |
| PATCH | `/api/gateway/chat/moderation/events/{id}/` | Mark a caught message reviewed or dismissed (organization key only) |
| POST | `/api/gateway/chat/moderation/restrictions/` | Warn or ban a user (GET to list; organization key only) |
| DELETE | `/api/gateway/chat/moderation/restrictions/{id}/` | Lift a ban (organization key only) |
| GET | `/api/gateway/chat/admin/users/` | Admin: list users (admin key only) |
| GET | `/api/gateway/chat/admin/conversations/` | Admin: list a user's conversations (admin key only) |
| GET | `/api/gateway/chat/admin/messages/` | Admin: read a conversation (admin key only) |
| GET | `/api/gateway/chat/admin/files/` | Admin: open a file (admin key only) |
| POST | `/api/gateway/calls/token/` | Generate a call token |
| GET | `/api/gateway/calls/rooms/` | List active call rooms |
| POST | `/api/gateway/calls/rooms/` | Create a call room |
| GET | `/api/gateway/events/stream/` | Real-time SSE stream |

See the full [API Reference](https://developer.wibechat.com/api-reference/) for request/response schemas and parameters.

<!--/wb:only-->
