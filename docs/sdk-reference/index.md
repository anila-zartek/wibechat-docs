<!-- https://developer.wibechat.com/sdk-reference/ -->
# SDK Reference

Complete reference for all SDK components, hooks, types, and methods.

**React**

## Components

| Component | Description | Key Props |
|---|---|---|
| `<WibeChatProvider>` | Root provider — wraps your app | `apiKey`, `baseUrl?`, `connectRealTime?`, `colorScheme?`, `theme?` |
| `<ChatWindow>` | Full chat UI (sidebar + messages + input) | `defaultChannel?`, `height?`, `width?`, `showChannelList?` |
| `<ChannelList>` | Channel sidebar list | `selectedChannel?`, `onChannelSelect?` |
| `<MessageList>` | Scrollable message area with infinite scroll | `channel?`, `topic?` |
| `<MessageBubble>` | Single message display | `message` |
| `<MessageInput>` | Text input with file upload | `channel?`, `topic?`, `placeholder?`, `onMessageSent?` |
| `<UserList>` | User list with presence indicators | `className?` |
| `<CallButton>` | Generates a call token on click | `room`, `identity`, `name?`, `serverUrl?`, `ttl?`, `onTokenGenerated?`, `label?` |
| `<CallRoom>` | Complete call screen: video, microphone, camera, screen share, leave | `token`, `serverUrl?`, `video?`, `audio?`, `onLeave?`, `style?`, `className?` |

## Hooks

| Hook | Returns | Description |
|---|---|---|
| `useChat()` | `WibeChatClient` | Returns the core client instance from the provider |
| `useChannels()` | `{ channels, loading, error, refetch }` | Fetches channels with real-time updates |
| `useMessages(opts?)` | `{ messages, loading, error, hasMore, loadMore, sendMessage, refetch }` | Messages with infinite scroll and real-time |
| `useUsers()` | `{ users, loading, error, refetch }` | Fetches organization users |
| `usePresence()` | `{ presences, loading, error, refetch }` | User presence (online/idle/offline) |
| `useCallToken()` | `{ token, loading, error, generateToken }` | On-demand call token generation |

## Core Client (`@wibechat/core`)

```typescript
new WibeChatClient({
  apiKey: string,              // Required — your API key
  baseUrl?: string,            // Default: 'https://api.chat.zartek.in'
  timeout?: number,            // Default: 30000 (ms)
})
```

## Client Methods

| Method | Parameters | Returns |
|---|---|---|
| `getOrgInfo()` | — | `Promise<OrgInfo>` — organization, credentials, enabled services |
| `connectRealTime()` | — | `void` — connect to the SSE event stream |
| `disconnectRealTime()` | — | `void` — disconnect from the SSE event stream |

## client.chat — Chat Methods

| Method | Parameters | Returns |
|---|---|---|
| `getChannels()` | — | `Promise<Channel[]>` |
| `createChannel(opts)` | `{ name, description?, is_private? }` | `Promise<Channel>` |
| `getMessages(opts?)` | `{ anchor?, num_before?, num_after?, channel?, topic?, user?, with? }` | `Promise<Message[]>` |
| `sendMessage(opts)` | `{ type?, to, content, topic?, user? }` | `Promise<{ id: number }>` |
| `getUsers()` | — | `Promise<User[]>` |
| `createUser(opts)` | `{ email, full_name, password? }` | `Promise<{ user_id, email, full_name }>` |
| `getUserLogin(email, password?)` | `string, string?` | `Promise<{ email, api_key, server_url }>` |
| `deactivateUser(email)` | `string` | `Promise<void>` |
| `getConversations(opts)` | `{ user }` | `Promise<Conversation[]>` |
| `editMessage(id, opts)` | `number, { content?, topic?, user? }` | `Promise<{ id: number }>` |
| `deleteMessage(id, opts?)` | `number, { user? }` | `Promise<void>` |
| `addReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>` |
| `removeReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>` |
| `markRead(opts)` | `{ user, message_ids? \| with? \| channel? }` | `Promise<void>` |
| `getReadBy(id, opts)` | `number, { user }` | `Promise<Reader[]>` |
| `setTyping(opts)` | `{ user, op?, to? \| channel?, topic? }` | `Promise<void>` |
| `setPresence(opts?)` | `{ user?, status? }` | `Promise<void>` |
| `getFileUrl(uri, opts?)` | `string, { user? }` | `Promise<string>` (valid about a minute) |
| `getMe()` | user sign-in only | `Promise<{ user_id, email, full_name }>` |
| `uploadFile(file, filename?, opts?)` | `File \| Blob, string?, { user? }` | `Promise<{ uri: string }>` |
| `getPresence()` | — | `Promise<PresenceData>` |

## client.calls — Calling Methods

| Method | Parameters | Returns |
|---|---|---|
| `createToken(opts)` | `{ room, identity, name?, ttl? }` | `Promise<string>` (JWT) |
| `listRooms()` | — | `Promise<Room[]>` |
| `createRoom(opts)` | `{ name, empty_timeout?, max_participants? }` | `Promise<Room>` |
| `listParticipants(room)` | `string` | `Promise<Participant[]>` |
| `removeParticipant(room, identity)` | `string, string` | `Promise<void>` |

## client.events — Real-time

| Method | Parameters | Description |
|---|---|---|
| `connect()` | — | Connect to SSE stream |
| `disconnect()` | — | Disconnect from SSE stream |
| `on(type, listener)` | `EventType, (event) => void` | Subscribe to event; returns unsubscribe fn |
| `onStateChange(listener)` | `(state) => void` | Subscribe to connection state changes |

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
}

interface Message {
  id: number;
  type: 'stream' | 'direct';
  display_recipient: string;
  subject: string;
  content: string;
  sender_id: number;
  sender_email?: string;
  sender_full_name?: string;
  timestamp: number;          // Unix seconds
  avatar_url?: string;
}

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

type PresenceData = Record<string, {
  aggregated: { status: 'active' | 'idle' | 'offline'; timestamp: number };
}>;

type EventType =
  | 'message' | 'update_message' | 'delete_message'
  | 'typing' | 'presence'
  | 'channel_created' | 'channel_deleted'
  | 'reaction' | 'heartbeat';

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
| `RateLimitError` | 429 | Rate limit exceeded (`retryAfter?` seconds) |
| `ServerError` | 5xx | Server or gateway error |
| `NetworkError` | — | Could not reach the server |
| `TimeoutError` | — | Request timed out |

**Python**

**Framework: Django**

In Django, call the SDK directly from a view, a service or a background task, using the clients from `wibechat_clients.py` in the [Quick Start](https://developer.wibechat.com/quickstart/).

**Framework: FastAPI**

The SDK is synchronous. Inside an `async def` endpoint, run each call through `run_in_threadpool`, for example `await run_in_threadpool(chat.get_streams)`.

## WibechatChat — Chat Client

```python
from wibechat import WibechatChat

chat = WibechatChat(
    api_key: str,  # your wb_chat_ key, or WIBECHAT_CHAT_API_KEY env var
)
```

| Method | Parameters | Returns |
|---|---|---|
| `send_message()` | to, content, topic?, message_type? | dict with `id` |
| `send_direct_message()` | to, content | dict with `id` |
| `get_messages()` | anchor?, num_before?, num_after?, stream?, topic? | `list[Message]` |
| `get_streams()` | — | `list[Stream]` |
| `create_channel()` | name, description?, is_private? | dict |
| `get_users()` | — | `list[dict]` |
| `get_presence()` | — | dict keyed by email |
| `upload_file()` | file (path or binary file), filename?, user? | dict with `uri` |
| `get_file_url()` | uri, user? | str (valid about a minute) |
| `get_org()` | — | dict: organization and enabled services |
| `stream_events()` | event_types? | iterator of event dicts |

## WibechatClient — Calling Client

```python
from wibechat import WibechatClient

client = WibechatClient(
    api_key: str,  # your wb_call_ call key, or WIBECHAT_CALL_API_KEY env var
)
```

| Method | Parameters | Returns |
|---|---|---|
| `get_token()` | room_name, user_identity, user_name?, ttl_seconds? | `TokenResponse` |
| `list_rooms()` | — | `list[dict]` |
| `create_room()` | name, max_participants?, empty_timeout? | dict |
| `list_participants()` | room | list of dict |
| `remove_participant()` | room, identity | None |

## Data Classes

```python
@dataclass
class Message:
    id: int
    sender_email: str
    sender_name: str
    content: str           # rendered HTML
    timestamp: int
    stream: str | None
    topic: str | None
    type: str              # "stream" or "direct"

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

## Real-time Events

`stream_events()` yields events as they happen and reconnects on its own if the connection drops.

```python
for event in chat.stream_events(event_types=["message", "typing", "presence"]):
    if event["type"] == "message":
        print("New message:", event["payload"]["message"]["content"])
```

## Errors

API errors raise `WibechatAPIError`, a `requests.HTTPError` with the status code and the server's message.

```python
from wibechat import WibechatAPIError

try:
    chat.send_message(to="general", content="")
except WibechatAPIError as e:
    print(e.status_code, e.message)  # 400 content: This field may not be blank.
```

**JavaScript**

## Core Client (`@wibechat/core`)

```javascript
new WibeChatClient({
  apiKey: string,       // Required — your API key
  baseUrl?: string,     // Default: 'https://api.chat.zartek.in'
  timeout?: number,     // Default: 30000 (ms)
})
```

## Client Methods

| Method | Parameters | Returns |
|---|---|---|
| `getOrgInfo()` | — | `Promise<OrgInfo>` |
| `connectRealTime()` | — | `void` |
| `disconnectRealTime()` | — | `void` |

## client.chat — Chat Methods

| Method | Parameters | Returns |
|---|---|---|
| `getChannels()` | — | `Promise<Channel[]>` |
| `createChannel(opts)` | `{ name, description?, is_private? }` | `Promise<Channel>` |
| `getMessages(opts?)` | `{ anchor?, num_before?, num_after?, channel?, topic?, user?, with? }` | `Promise<Message[]>` |
| `sendMessage(opts)` | `{ type?, to, content, topic?, user? }` | `Promise<{ id: number }>` |
| `getUsers()` | — | `Promise<User[]>` |
| `createUser(opts)` | `{ email, full_name, password? }` | `Promise<{ user_id, email, full_name }>` |
| `getUserLogin(email, password?)` | `string, string?` | `Promise<{ email, api_key, server_url }>` |
| `deactivateUser(email)` | `string` | `Promise<void>` |
| `getConversations(opts)` | `{ user }` | `Promise<Conversation[]>` |
| `editMessage(id, opts)` | `number, { content?, topic?, user? }` | `Promise<{ id: number }>` |
| `deleteMessage(id, opts?)` | `number, { user? }` | `Promise<void>` |
| `addReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>` |
| `removeReaction(id, emoji, opts?)` | `number, string, { user? }` | `Promise<void>` |
| `markRead(opts)` | `{ user, message_ids? \| with? \| channel? }` | `Promise<void>` |
| `getReadBy(id, opts)` | `number, { user }` | `Promise<Reader[]>` |
| `setTyping(opts)` | `{ user, op?, to? \| channel?, topic? }` | `Promise<void>` |
| `setPresence(opts?)` | `{ user?, status? }` | `Promise<void>` |
| `getFileUrl(uri, opts?)` | `string, { user? }` | `Promise<string>` (valid about a minute) |
| `getMe()` | user sign-in only | `Promise<{ user_id, email, full_name }>` |
| `getPresence()` | — | `Promise<PresenceData>` |
| `uploadFile(file, filename?, opts?)` | `File \| Blob, string?, { user? }` | `Promise<{ uri: string }>` |

## client.calls — Calling Methods

| Method | Parameters | Returns |
|---|---|---|
| `createToken(opts)` | `{ room, identity, name?, ttl? }` | `Promise<string>` (JWT) |
| `listRooms()` | — | `Promise<Room[]>` |
| `createRoom(opts)` | `{ name, empty_timeout?, max_participants? }` | `Promise<Room>` |
| `listParticipants(room)` | `string` | `Promise<Participant[]>` |
| `removeParticipant(room, identity)` | `string, string` | `Promise<void>` |

## client.events — Real-time

| Method | Parameters | Description |
|---|---|---|
| `connect()` | — | Connect to SSE stream |
| `disconnect()` | — | Disconnect from SSE stream |
| `on(type, listener)` | `EventType, (event) => void` | Subscribe; returns unsubscribe fn |
| `onStateChange(listener)` | `(state) => void` | Subscribe to connection state changes |

**Flutter**

Package [`wibechat_flutter`](https://pub.dev/packages/wibechat_flutter), version 0.3.0. Calling and chat.

## WibeChatChat

Chat as one user, with the login from your backend. See [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app).

| Member | Description |
|---|---|
| `WibeChatChat({email, apiKey, baseUrl})` | Signs in as the chat user this login belongs to |
| `getConversations()` | 1-to-1 and group conversations, newest first, with the last message and unread count |
| `getMessages({withUser, channel, topic, anchor, numBefore, numAfter})` | Messages of a conversation or a channel |
| `sendDirectMessage({to, content})`, `sendChannelMessage({channel, content, topic})` | Sends a message; returns its id |
| `editMessage(id, {content, topic})`, `deleteMessage(id)` | Changes or removes the user's own message |
| `addReaction(id, emoji)`, `removeReaction(id, emoji)` | Emoji reactions, for example `thumbs_up` |
| `markRead({messageIds \| withUser \| channel})` | Marks messages read |
| `getReadBy(id)` | Who has read a message (read ticks) |
| `setTyping({to \| channel, typing})` | Shows or stops "typing…" for the others |
| `setPresence({idle})`, `getPresence()` | Marks the user online; reads everyone's online status |
| `uploadFile(bytes, filename)`, `getFileUrl(link)` | Uploads a file and returns its link; turns a link into an address that can be shown or played (about a minute) |
| `getChannels()`, `getUsers()` | Channels open to the user; people in the organization's chat |
| `events` | Stream of live updates: `message`, `typing`, `presence`, `reaction`, `update_message`, `delete_message`, `read`. Reconnects by itself |
| `connectionState`, `dispose()` | Connection state to show a banner; `dispose` closes the connection (call it on logout) |

## WibeChatCall

| Member | Description |
|---|---|
| `WibeChatCall({tokenProvider, rejoinWhenConnectionLost})` | One call. `tokenProvider` gets a token from your backend. `rejoinWhenConnectionLost` (default `true`) joins once more with a fresh token if the connection is lost |
| `join(roomName, {video})` | Joins the room with the microphone on, and the camera on when `video` is `true`. Throws if the token or the connection fails |
| `leave()` | Leaves the call. Safe to call more than once |
| `setMicrophoneEnabled(bool)` | Mutes or unmutes the microphone |
| `setCameraEnabled(bool)` | Turns the camera on or off |
| `status` | `idle`, `connecting`, `waiting`, `connected`, `reconnecting` or `ended` |
| `endReason` | Set when the call has ended: `left`, `failed`, `connectionLost` or `endedByServer` |
| `microphoneEnabled`, `cameraEnabled` | Current microphone and camera state |
| `remoteParticipantCount` | How many other people are in the room |
| `connectedAt` | When another participant was first in the room with this user |
| `switchCamera()` | Switches between the front and back camera |
| `setSpeakerphoneEnabled(bool)` | Loudspeaker or earpiece. Phones only |
| `remoteVideo`, `localVideo` | Ready widgets showing the other person's camera and this user's own; `null` while that camera is off |
| `addListener` / `removeListener` / `dispose` | `WibeChatCall` is a `ChangeNotifier`. `dispose` also leaves the call |

## Tokens

| Member | Description |
|---|---|
| `backendTokenProvider(endpoint, {headers, timeout})` | Sends `POST endpoint` with `{"room": roomName}` and reads `{"token", "server_url"}`. `headers` is called for every request, so it can return the user's current login token |
| `WibeChatTokenProvider` | Any function that takes a room name and returns a `WibeChatCallToken`, for a backend endpoint with a different shape |
| `WibeChatCallToken(token, serverUrl)` | What the app needs to join one call |
| `WibeChatTokenException` | Your backend could not or would not give a token. `statusCode` holds its HTTP status |

**REST API**

The REST API is the foundation for all WibeChat integrations. Every SDK method maps directly to a REST endpoint.

## Base URL

```bash
https://api.chat.zartek.in
```

## Endpoint Overview

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/gateway/org/` | Organization info & services |
| GET | `/api/gateway/chat/channels/` | List channels |
| POST | `/api/gateway/chat/channels/` | Create a channel |
| GET | `/api/gateway/chat/messages/` | Get messages |
| POST | `/api/gateway/chat/messages/` | Send a message |
| GET | `/api/gateway/chat/users/` | List users |
| POST | `/api/gateway/chat/users/` | Create a chat user |
| POST | `/api/gateway/chat/users/token/` | Get a user's chat login |
| DELETE | `/api/gateway/chat/users/{email}/` | Deactivate a chat user |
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
| POST | `/api/gateway/calls/token/` | Generate a call token |
| GET | `/api/gateway/calls/rooms/` | List active call rooms |
| POST | `/api/gateway/calls/rooms/` | Create a call room |
| GET | `/api/gateway/events/stream/` | Real-time SSE stream |

See the full [API Reference](https://developer.wibechat.com/api-reference/) for request/response schemas and parameters.
