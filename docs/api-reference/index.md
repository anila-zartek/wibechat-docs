<!-- https://developer.wibechat.com/api-reference/ -->
# API Reference

REST API endpoints for direct integration. Base URL: `https://api.chat.zartek.in`

> **OpenAPI file:** Every endpoint below is also in [`openapi.json`](https://developer.wibechat.com/openapi.json) (OpenAPI 3.1). Import it into Postman or Insomnia, give it to your AI tool, or generate a client for any language (Go, Java, Swift, Kotlin, Ruby and more) with a generator such as `openapi-generator`.

> **Authentication:** All API requests require an `Authorization` header: `Authorization: Bearer wb_chat_xxxxxxxxxxxx`. Chat and event endpoints take your `wb_chat_` key; calling endpoints take your `wb_call_` call key.

> **Error Responses:** Errors come back as JSON. Authentication and permission errors use `{"detail": "message"}`; validation errors list the problem per field, for example `{"content": ["This field is required."]}`; errors from the chat or calling servers use `{"error": "message"}`. Common status codes: `400` Bad Request, `401` invalid or missing key, `403` key is for another service or the service is disabled, `404` Not Found, `429` Rate Limited, `503` calling not configured for your organization, or a chat-user endpoint called while on the [test chat](https://developer.wibechat.com/chat/#chat-sandbox). See [Errors](https://developer.wibechat.com/api-reference/#errors) for each message and its fix.

## Organization

Retrieve your organization profile and check which services are enabled for your API key.

### GET `/api/gateway/org/` — Get organization info

Returns the organization profile, credential info, and enabled services. `chat_sandbox` is `true` while chat runs on your [test chat](https://developer.wibechat.com/chat/#chat-sandbox) and `false` once your own chat workspace is connected.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/org/
```

*Response 200*:

```json
{
  "organization": {
    "id": 16,
    "name": "Acme Corp",
    "slug": "acme-corp"
  },
  "credential": {
    "service": "CHAT",
    "key_prefix": "wb_chat_"
  },
  "services": {
    "chat": true,
    "audio": true,
    "video": true
  },
  "chat_sandbox": false
}
```

## Chat

Endpoints for managing channels, sending and retrieving messages, listing users, tracking presence, and uploading files.

### GET `/api/gateway/chat/channels/` — List channels

Returns all channels the organization has access to.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/channels/
```

*Response 200*:

```json
{
  "channels": [
    {
      "stream_id": 1,
      "name": "general",
      "description": "General discussion"
    }
  ]
}
```

### POST `/api/gateway/chat/channels/` — Create a channel

Create a new channel (stream) in the organization. All members will be able to subscribe to public channels.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `name` | `string` | Required | Channel name (lowercase, no spaces) |
| `description` | `string` | Optional | Channel description |
| `is_private` | `boolean` | Optional | Whether the channel is private (default: false) |

*Request Body*:

```json
{
  "name": "engineering",
  "description": "Engineering team discussions",
  "is_private": false
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"name":"engineering","description":"Engineering team discussions","is_private":false}' \
  https://api.chat.zartek.in/api/gateway/chat/channels/
```

*Response 201*:

```json
{
  "channel": {
    "name": "engineering",
    "description": "Engineering team discussions",
    "is_private": false
  }
}
```

### GET `/api/gateway/chat/messages/` — Get messages

Retrieve paginated message history. Use `anchor` for pagination and filter by channel or topic.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `anchor` | `string \| number` | Optional | Message anchor (default: `"newest"`) |
| `num_before` | `integer` | Optional | Messages before anchor (default: 50, max: 500) |
| `num_after` | `integer` | Optional | Messages after anchor (default: 0, max: 500) |
| `channel` | `string` | Optional | Filter by channel name |
| `topic` | `string` | Optional | Filter by topic (requires channel) |
| `user` | `string` | Optional | Read as this chat user (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |
| `with` | `string` | Optional | The 1-to-1 conversation between `user` and this email (comma-separated for a group). Needs `user`; not with `channel` |

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://api.chat.zartek.in/api/gateway/chat/messages/?channel=general&num_before=50"
```

*Response 200*:

```json
{
  "messages": [
    {
      "id": 12345,
      "type": "stream",
      "display_recipient": "general",
      "subject": "greetings",
      "content": "Hello everyone!",
      "sender_id": 42,
      "sender_email": "alice@example.com",
      "sender_full_name": "Alice",
      "timestamp": 1718456400,
      "avatar_url": "https://example.com/avatars/alice.png"
    }
  ]
}
```

### POST `/api/gateway/chat/messages/` — Send a message

Send a new message to a channel (stream) or as a direct message to one or more users.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `type` | `string` | Optional | `"stream"` (channel) or `"direct"` (DM). Default: `"stream"` |
| `to` | `string` | Required | Channel name or comma-separated emails for DM |
| `content` | `string` | Required | Message content (Markdown supported) |
| `topic` | `string` | Optional | Topic name (for stream messages) |
| `user` | `string` | Optional | Send as this chat user. For a 1-to-1 message use `"type": "direct"` and the other person's email in `to` |

*Request Body*:

```json
{
  "type": "stream",
  "to": "general",
  "content": "Hello everyone!",
  "topic": "greetings"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"type":"stream","to":"general","content":"Hello everyone!","topic":"greetings"}' \
  https://api.chat.zartek.in/api/gateway/chat/messages/
```

*Response 201*:

```json
{ "id": 12346 }
```

### GET `/api/gateway/chat/conversations/` — List a user's conversations

A chat user's 1-to-1 and group conversations, newest first: who it is with, the last message, and how many messages from the others they have not read. Use it for the conversation list (inbox) of your app.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://api.chat.zartek.in/api/gateway/chat/conversations/?user=alice@example.com"
```

*Response 200*:

```json
{
  "conversations": [
    {
      "with": [{ "email": "bob@example.com", "full_name": "Bob" }],
      "last_message": { "id": 12350, "content": "<p>See you at 5</p>", "sender_email": "bob@example.com", "sender_full_name": "Bob", "timestamp": 1765380000 },
      "unread_count": 2
    }
  ]
}
```

### PATCH `/api/gateway/chat/messages/{id}/` — Edit a message

Change the content or topic of a message. Users can edit their own messages, within the time limit of your chat settings.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `content` | `string` | Optional | New content (Markdown) |
| `topic` | `string` | Optional | New topic (channel messages) |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "content": "See you at 6"
}
```

*Example Request*:

```bash
curl -X PATCH \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","content":"See you at 6"}' \
  https://api.chat.zartek.in/api/gateway/chat/messages/12350/
```

*Response 200*:

```json
{ "id": 12350 }
```

### DELETE `/api/gateway/chat/messages/{id}/` — Delete a message

Delete a message. Users can delete their own messages if your chat settings allow it; otherwise the error explains why.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://api.chat.zartek.in/api/gateway/chat/messages/12350/?user=alice@example.com"
```

*Response 204*:

```
(empty)
```

### POST `/api/gateway/chat/messages/{id}/reactions/` — Add a reaction

Add an emoji reaction to a message. Remove it with `DELETE` on the same path, with `emoji` and `user` as query parameters.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `emoji` | `string` | Required | Emoji name, for example `thumbs_up`, `heart` or `smile` |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "emoji": "thumbs_up"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","emoji":"thumbs_up"}' \
  https://api.chat.zartek.in/api/gateway/chat/messages/12350/reactions/
```

*Response 204*:

```
(empty)
```

### POST `/api/gateway/chat/messages/read/` — Mark messages read

Mark messages read for a chat user, for example when they open a conversation. Give exactly one of `message_ids`, `with` or `channel`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |
| `message_ids` | `number[]` | Optional | These messages |
| `with` | `string` | Optional | Every message in the 1-to-1 conversation with this email |
| `channel` | `string` | Optional | Every message in this channel |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "with": "bob@example.com"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","with":"bob@example.com"}' \
  https://api.chat.zartek.in/api/gateway/chat/messages/read/
```

*Response 204*:

```
(empty)
```

### GET `/api/gateway/chat/messages/{id}/read-by/` — Who has read a message

The people who have read a message, for read ticks: one tick when the message is sent (it has an id), two when `read_by` is not empty. Ask as the sender.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://api.chat.zartek.in/api/gateway/chat/messages/12350/read-by/?user=alice@example.com"
```

*Response 200*:

```json
{
  "read_by": [{ "user_id": 9, "email": "bob@example.com", "full_name": "Bob" }]
}
```

### POST `/api/gateway/chat/typing/` — Show typing

Show the others that a chat user is typing. Send `start` while they type (again every few seconds) and `stop` when they send or clear the box. The others get a `typing` event. Give `to` for a 1-to-1 conversation or `channel`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |
| `op` | `string` | Optional | `"start"` or `"stop"`. Default: `"start"` |
| `to` | `string` | Optional | The other person's email (comma-separated for a group) |
| `channel` | `string` | Optional | Channel name |
| `topic` | `string` | Optional | Topic in the channel |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "to": "bob@example.com",
  "op": "start"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","to":"bob@example.com","op":"start"}' \
  https://api.chat.zartek.in/api/gateway/chat/typing/
```

*Response 204*:

```
(empty)
```

### GET `/api/gateway/chat/users/` — List users

Returns all users in the organization.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/users/
```

*Response 200*:

```json
{
  "users": [
    {
      "user_id": 42,
      "email": "alice@example.com",
      "full_name": "Alice",
      "is_active": true,
      "avatar_url": "https://example.com/avatars/alice.png"
    }
  ]
}
```

### POST `/api/gateway/chat/users/` — Create a chat user

Creates one of your app's users in your organization's chat. Call it once, when the user signs up in your app. An email that already has a chat account returns `409` and nothing is changed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `email` | `string` | Required | The user's email |
| `full_name` | `string` | Required | Name shown in chat |
| `password` | `string` | Optional | At least 8 characters. Leave it out and WibeChat makes one; the login then needs only the email. |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"email": "asha@example.com", "full_name": "Asha"}' \
  https://api.chat.zartek.in/api/gateway/chat/users/
```

*Response 201*:

```json
{ "user_id": 501, "email": "asha@example.com", "full_name": "Asha" }
```

### POST `/api/gateway/chat/users/token/` — Get a user's chat login

Returns what an app needs to use chat as one user: their `api_key` and the `server_url` to send it to. The app then calls the chat API at `server_url` with the user's email and `api_key` (HTTP basic auth). Call this from your backend and pass the result to the signed-in user's app; never put your `wb_chat_` key in an app.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `email` | `string` | Required | The user's email |
| `password` | `string` | Optional | Needed only for users that were not created with `POST /chat/users/` |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"email": "asha@example.com"}' \
  https://api.chat.zartek.in/api/gateway/chat/users/token/
```

*Response 200*:

```json
{
  "email": "asha@example.com",
  "api_key": "Xk2...user-chat-key",
  "server_url": "https://your-org.chat.zartek.in"
}
```

Errors: `401` wrong password, `403` user deactivated, `404` user not created with the chat key and no password sent.

### DELETE `/api/gateway/chat/users/{email}/` — Deactivate a chat user

Deactivates a user that was created with `POST /chat/users/`, for example when they delete their account in your app. Other chat accounts cannot be deactivated here (`404`).

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/users/asha@example.com/
```

Returns `204 No Content`.

### GET `/api/gateway/chat/presence/` — Get user presence

Returns presence status for all users (active, idle, or offline).

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/chat/presence/
```

*Response 200*:

```json
{
  "presences": {
    "alice@example.com": {
      "aggregated": {
        "status": "active",
        "timestamp": 1718456400
      }
    }
  }
}
```

### POST `/api/gateway/chat/presence/` — Set a user online

Mark a chat user online (`active`) or `idle`. Call it about once a minute while they use your app; without it they show as offline after a few minutes. Others see it in [Get user presence](https://developer.wibechat.com/api-reference/#ep-chat-presence-get) and the `presence` event.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |
| `status` | `string` | Optional | `"active"` or `"idle"`. Default: `"active"` |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "status": "active"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","status":"active"}' \
  https://api.chat.zartek.in/api/gateway/chat/presence/
```

*Response 204*:

```
(empty)
```

### POST `/api/gateway/chat/files/` — Upload a file

Upload a file via multipart form data. Returns a URI to include in messages. Maximum file size: **100 MB**. A larger file returns `413`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file` | `File` | Required | The file to upload (multipart/form-data), up to 100 MB |
| `user` | `string` | Optional | Upload as this chat user (photos, videos, voice notes) |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -F "file=@report.pdf" \
  https://api.chat.zartek.in/api/gateway/chat/files/
```

*Response 201*:

```json
{ "uri": "/user_uploads/1/abc123/report.pdf" }
```

### GET `/api/gateway/chat/files/url/` — Get a link to a file

Uploaded files are private. This returns an address that opens one without a chat login, to show a photo or play a voice note. It works for about a minute, so ask just before you use it. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `uri` | `string` | Required | The file's link: what upload returned, or the `/user_uploads/…` link inside a message |
| `user` | `string` | Optional | Open it as this chat user (needed for files in their 1-to-1 conversations) |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://api.chat.zartek.in/api/gateway/chat/files/url/?uri=/user_uploads/1/abc123/report.pdf&user=alice@example.com"
```

*Response 200*:

```json
{ "url": "https://your-workspace.example.com/user_uploads/temporary/…/report.pdf" }
```

### GET `/api/gateway/chat/me/` — The signed-in user

For a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) only: who the login belongs to. Lets an app check its login when it starts. An organization key gets `400`.

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://api.chat.zartek.in/api/gateway/chat/me/"
```

*Response 200*:

```json
{ "user_id": 7, "email": "alice@example.com", "full_name": "Alice" }
```

## Calling

Endpoints for generating call tokens and managing call rooms in your organization.

### POST `/api/gateway/calls/token/` — Generate a call token

Generates a short-lived call token (a JWT) for joining a call room. Pass the returned token to `<CallRoom>` in React or `WibeChatCall` in Flutter.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `room` | `string` | Required | Room name |
| `identity` | `string` | Required | Participant identity, e.g. email |
| `name` | `string` | Optional | Display name |
| `ttl` | `integer` | Optional | Token TTL in seconds (60–86400, default: 3600) |

*Request Body*:

```json
{
  "room": "standup-room",
  "identity": "alice@example.com",
  "name": "Alice",
  "ttl": 3600
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"room":"standup-room","identity":"alice@example.com","name":"Alice","ttl":3600}' \
  https://api.chat.zartek.in/api/gateway/calls/token/
```

*Response 200*:

```json
{ "token": "eyJhbGciOiJIUzI1NiIs..." }
```

### GET `/api/gateway/calls/rooms/` — List active rooms

Returns all currently active call rooms in your organization.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/calls/rooms/
```

*Response 200*:

```json
{
  "rooms": [
    {
      "name": "standup-room",
      "sid": "RM_abc123",
      "num_participants": 3,
      "creation_time": 1718456400
    }
  ]
}
```

### POST `/api/gateway/calls/rooms/` — Create a room

Creates a call room, or confirms it exists. Rooms are also created automatically when the first participant joins using a token.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `name` | `string` | Required | Room name |
| `empty_timeout` | `integer` | Optional | Seconds before empty room auto-closes (default: 300) |
| `max_participants` | `integer` | Optional | Max participants, 0 = unlimited (default: 0) |

*Request Body*:

```json
{
  "name": "standup-room",
  "max_participants": 10,
  "empty_timeout": 300
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"name":"standup-room","max_participants":10,"empty_timeout":300}' \
  https://api.chat.zartek.in/api/gateway/calls/rooms/
```

*Response 201*:

```json
{
  "room": {
    "name": "standup-room",
    "sid": "RM_abc123",
    "empty_timeout": 300,
    "max_participants": 10
  }
}
```

### GET `/api/gateway/calls/rooms/{room}/participants/` — List people in a room

Who is in one of your rooms right now. `room` is the room name you use in call tokens.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/calls/rooms/standup-room/participants/
```

*Response 200*:

```json
{
  "room": "standup-room",
  "participants": [
    {
      "identity": "user-42",
      "name": "Asha",
      "joined_at": 1764840000,
      "state": "active"
    }
  ]
}
```

`state` is `joining`, `joined`, `active` or `disconnected`. If no call is running in that room, `participants` is an empty list.

### DELETE `/api/gateway/calls/rooms/{room}/participants/{identity}/` — Remove from call

Removes one person from a running call. Use it from your backend only. `identity` is the identity in their call token; URL-encode it (an email works). They can join again with a call token that has not expired, so stop giving them tokens first.

*Example Request*:

```bash
curl -X DELETE -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://api.chat.zartek.in/api/gateway/calls/rooms/standup-room/participants/user-42/
```

| Status | Meaning |
|---|---|
| `204` | Removed. Their app is disconnected and `call.participant_left` is sent. |
| `404` | `{"error": "That person is not in this room."}` |
| `401` / `403` | Missing key, or not a call key. |
| `502` | The call server could not do it right now. Try again. |

## Events (SSE)

Server-Sent Events endpoint for receiving real-time updates without polling.

### GET `/api/gateway/events/stream/` — Real-time event stream (SSE)

Server-Sent Events stream. Pass your API key as a query parameter: `?api_key=wb_chat_xxxxxxxxxxxx`. The SDK handles this automatically via `client.connectRealTime()`.

Events are sent as JSON with `type` and `payload` fields. See the [Real-time Events](https://developer.wibechat.com/realtime/) section for all event types.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `api_key` | `string` | Required | Your organization API key, passed as a query parameter |

*Example Request*:

```bash
curl -N "https://api.chat.zartek.in/api/gateway/events/stream/?api_key=wb_chat_xxxxxxxxxxxx"
```

## Errors

Every error is JSON. Find the message you received in this table. The text is exactly what the API returns.

| Status | Response | What it means | What to do |
|---|---|---|---|
| `401` | `{"detail": "Authentication credentials were not provided."}` | No key was sent, or the header is not in the right form. | Send `Authorization: Bearer wb_chat_...` or `wb_call_...`. The key must start with `wb_`. |
| `401` | `{"detail": "Invalid or inactive API key."}` | The key is wrong, was regenerated, is disabled, or your organization is inactive. | Copy the current key from **Profile → API Credentials** in the [dashboard](https://dashboard.wibechat.com) and check it is enabled. |
| `403` | `{"detail": "You do not have permission to perform this action."}` | The key is for the other service (a chat key on `/calls/`, or a call key on `/chat/`), or that service is not switched on for your organization. | Use the chat key for chat and events, and the call key for calls. If you did not tick Chat when you signed up, ask the WibeChat team to switch it on. |
| `403` | `{"error": "Calling is not available for this organization."}` | Calls are not switched on for your organization. | Contact the WibeChat team to enable calls. |
| `400` | `{"content": ["This field is required."]}` | A field is missing or not valid. The response names each field with its problem. | Correct the named fields and send the request again. |
| `404` | `{"detail": "Not found."}` | The path or the item does not exist. | Check the URL and the ID. |
| `413` | `413 Request Entity Too Large` | The uploaded file is larger than 100 MB. | Send a smaller file, or compress or split it. |
| `429` | `{"detail": "Request was throttled. Expected available in 120 seconds."}` | The key passed the limit of 1,000 requests an hour. | Wait the number of seconds in the message, then retry. Use [real-time events](https://developer.wibechat.com/realtime/) instead of polling. |
| `502` | `{"error": "Chat error: ..."}` | The chat server refused the request. The reason follows the colon. | Read the reason: most often a channel or user that does not exist, or a name already in use. |
| `503` | `{"error": "Chat is not set up for this organization."}` | Chat is switched on but its set-up is not finished. | Contact the WibeChat team. |
| `503` | `{"error": "Your chat workspace is still being set up (usually within a minute). Try again shortly."}` | You called a chat-user endpoint while your organization is on the [test chat](https://developer.wibechat.com/chat/#chat-sandbox). | Retry in a minute: these work as soon as your chat workspace is ready, usually within a minute of signing up. If it lasts longer, contact the WibeChat team. |
| `503` | `{"error": "Calling is not set up on the server."}` | A problem on the WibeChat side. | Retry in a minute. If it continues, contact the WibeChat team. |
