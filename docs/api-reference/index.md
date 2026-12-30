<!-- https://developer.wibechat.com/api-reference/ -->
# API Reference

Every WibeChat REST endpoint, grouped by what it does. Base URL: `https://gateway.wibechat.com`

> **OpenAPI file:** Every endpoint below is also in [`openapi.json`](https://developer.wibechat.com/openapi.json) (OpenAPI 3.1). Import it into Postman or Insomnia, give it to your AI tool, or generate a client for any language (Go, Java, Swift, Kotlin, Ruby and more) with a generator such as `openapi-generator`.

> **Authentication:** All API requests require an `Authorization` header: `Authorization: Bearer wb_chat_xxxxxxxxxxxx`. Chat and event endpoints take your `wb_chat_` key; calling endpoints take your `wb_call_` call key. Both keys are for your server. An app sends the logged-in user's own [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) instead (`Authorization: Bearer wbu_...`); the endpoints that accept it say so.

> **Error Responses:** Errors come back as JSON. Authentication and permission errors use `{"detail": "message"}`; validation errors list the problem per field, for example `{"content": ["This field is required."]}`; errors from the chat or calling servers use `{"error": "message"}`. Common status codes: `400` Bad Request, `401` invalid or missing key, `403` key is for another service or the service is disabled, `404` Not Found, `429` Rate Limited, `503` calling not configured for your organization, or chat called before your chat workspace is ready. See [Errors](https://developer.wibechat.com/api-reference/#errors) for each message and its fix.

## Organization

Retrieve your organization profile and check which services are enabled for your API key.

### GET `/api/gateway/org/` — Get organization info

Returns the organization profile, credential info, and enabled services. `chat_ready` is `false` for the few seconds after sign-up while your chat workspace is being created (chat requests answer `503` until then) and `true` once it is connected.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/org/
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
  "chat_ready": true
}
```

## Chat: Users

Create your app's users in the chat, get their chat login, and manage their accounts. With your chat key, from your server.

### GET `/api/gateway/chat/users/` — List users

Returns the users in the organization: all of them, or only those that match. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app). For the chats screen use [contacts](https://developer.wibechat.com/chat/#chat-contacts) instead: it is one small request.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `search` | `string` | Optional | Only people whose name or email contains this text |
| `emails` | `string` | Optional | Only these people: up to 100 emails separated by commas |

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/users/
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
  https://gateway.wibechat.com/api/gateway/chat/users/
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
| `password` | `string` | Optional | The user's chat password. Needed the first time for a user that was not created with `POST /chat/users/`; that request also links the user, so later requests need only the email. See [Users who already had a chat account](https://developer.wibechat.com/chat/#chat-existing-users) |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"email": "asha@example.com"}' \
  https://gateway.wibechat.com/api/gateway/chat/users/token/
```

*Response 200*:

```json
{
  "email": "asha@example.com",
  "api_key": "Xk2...user-chat-key",
  "server_url": "https://your-workspace-address"
}
```

Errors: `401` wrong password, `403` user deactivated, `404` user not created with the chat key (and not linked yet) and no password sent.

### GET `/api/gateway/chat/users/{email}/` — A user's profile

One chat user. For a deactivated user `is_active` is `false` and only the id, email and name are filled in. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app). `role` is `owner`, `admin`, `member` or `guest`. Answers `404` when there is no such user.

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/"
```

*Response 200*:

```json
{
  "user_id": 42,
  "email": "alice@example.com",
  "full_name": "Alice",
  "avatar_url": "https://example.com/avatars/alice.png",
  "is_active": true,
  "is_bot": false,
  "role": "member",
  "date_joined": "2026-12-01T10:00:00Z"
}
```

### PATCH `/api/gateway/chat/users/{email}/` — Change a user's name

Changes a chat user's profile name and answers their profile. Chat key only: a user sign-in is refused (`403`). For the picture use [the picture endpoint](https://developer.wibechat.com/api-reference/#ep-chat-me-avatar-post).

| Field | Type | Required | Description |
|---|---|---|---|
| `full_name` | string | Yes | The name shown in chat: 2 to 100 characters, without `` * ` \ > " @ ``. |

*Example Request*:

```bash
curl -X PATCH \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Alice Menon"}' \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/"
```

*Response 200*:

```json
{
  "user_id": 42,
  "email": "alice@example.com",
  "full_name": "Alice Menon",
  "avatar_url": "https://example.com/avatars/alice.png",
  "is_active": true,
  "is_bot": false,
  "role": "member",
  "date_joined": "2026-12-01T10:00:00Z"
}
```

Errors: `400` a name that is too short, too long, has a character that is not allowed, or is refused by the chat service, and for an administrator of the chat or a bot; `404` no chat user with that email; `409` the user is deactivated.

### DELETE `/api/gateway/chat/users/{email}/` — Deactivate or delete a chat user

Without a parameter the user is **deactivated**: they cannot use chat, their messages stay, and you can [reactivate](https://developer.wibechat.com/api-reference/#ep-chat-user-reactivate-post) them. With `permanent=true` the user is **deleted for good** with every message they sent and the 1-to-1 messages they received; this cannot be undone and can take a minute or two. Works for any user of your chat except its administrators and bots (`400`). **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `permanent` | `boolean` | Optional | `true` deletes the account and its messages for good. Default `false`: deactivate |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/?permanent=true"
```

Returns `204 No Content`. `404` when there is no such user.

### POST `/api/gateway/chat/users/{email}/reactivate/` — Reactivate a chat user

Lets a deactivated user use chat again, with their messages as they were. A deleted user cannot be brought back. Works for users created with [the chat key](https://developer.wibechat.com/api-reference/#ep-chat-users-post); for any other account it answers `409`. **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/users/alice@example.com/reactivate/"
```

*Response 200*:

```json
{
  "user_id": 42,
  "email": "alice@example.com",
  "full_name": "Alice",
  "avatar_url": "https://example.com/avatars/alice.png",
  "is_active": true,
  "is_bot": false,
  "role": "member",
  "date_joined": "2026-12-01T10:00:00Z"
}
```

## Chat: The Signed-in User

What a user does to their own account from inside your app: profile, picture, blocked people.

### GET `/api/gateway/chat/me/` — The signed-in user

For a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) only: who the login belongs to. Lets an app check its login when it starts. An organization key gets `400`.

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/me/"
```

*Response 200*:

```json
{ "user_id": 7, "email": "alice@example.com", "full_name": "Alice" }
```

### PATCH `/api/gateway/chat/me/` — Change my own name

The signed-in user changes their own profile name; answers their profile. Only with a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app): with the chat key use [`PATCH /chat/users/{email}/`](https://developer.wibechat.com/api-reference/#ep-chat-user-patch).

| Field | Type | Required | Description |
|---|---|---|---|
| `full_name` | string | Yes | The name shown in chat: 2 to 100 characters, without `` * ` \ > " @ ``. |

*Example Request*:

```bash
curl -X PATCH \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Alice Menon"}' \
  "https://gateway.wibechat.com/api/gateway/chat/me/"
```

*Response 200*:

```json
{
  "user_id": 42,
  "email": "alice@example.com",
  "full_name": "Alice Menon",
  "avatar_url": "https://example.com/avatars/alice.png",
  "is_active": true,
  "is_bot": false,
  "role": "member",
  "date_joined": "2026-12-01T10:00:00Z"
}
```

Errors: `400` a name that is too short, too long, has a character that is not allowed, or is refused by the chat service, and for an administrator of the chat or a bot; `404` no chat user with that email; `409` the user is deactivated.

### DELETE `/api/gateway/chat/me/` — Close the user's own account

For "deactivate my account" and "delete my account" in your app. **User sign-in only**: it always acts on the signed-in user. Without a parameter the account is deactivated (your server can [reactivate](https://developer.wibechat.com/api-reference/#ep-chat-user-reactivate-post) it). With `permanent=true` it is deleted for good with the user's messages. After either, the sign-in stops working (`401`). With the organization key use [`DELETE /chat/users/{email}/`](https://developer.wibechat.com/api-reference/#ep-chat-users-delete).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `permanent` | `boolean` | Optional | `true` deletes the account and its messages for good. Default `false`: deactivate |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/me/?permanent=true"
```

Returns `204 No Content`.

### POST `/api/gateway/chat/me/avatar/` — Set a profile picture

Upload a picture as `multipart/form-data`. With a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) it acts as that user. With the organization key, send `user`: a user created with [the chat key](https://developer.wibechat.com/api-reference/#ep-chat-users-post).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file` | `file` | Required | PNG, JPEG, GIF or WebP, up to 5 MB |
| `user` | `string` | Optional | Email of the chat user to act as. Needed with the organization key; not needed with a user sign-in |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  -F "file=@photo.jpg" \
  "https://gateway.wibechat.com/api/gateway/chat/me/avatar/"
```

*Response 200*:

```json
{
  "avatar_url": "https://example.com/avatars/alice.png"
}
```

### DELETE `/api/gateway/chat/me/avatar/` — Remove a profile picture

Goes back to the default picture and answers with its address. With a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) it acts as that user. With the organization key, send `user`: a user created with [the chat key](https://developer.wibechat.com/api-reference/#ep-chat-users-post).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user to act as. Needed with the organization key; not needed with a user sign-in |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/me/avatar/"
```

*Response 200*:

```json
{
  "avatar_url": "https://example.com/avatars/default.png"
}
```

### GET `/api/gateway/chat/blocked/` — List blocked people

The people a user has blocked, newest first. `blocked_at` is in Unix seconds. With a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) it acts as that user. With the organization key, send `user`: a user created with [the chat key](https://developer.wibechat.com/api-reference/#ep-chat-users-post).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user to act as. Needed with the organization key; not needed with a user sign-in |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/blocked/"
```

*Response 200*:

```json
{
  "blocked": [
    {
      "user_id": 43,
      "email": "bob@example.com",
      "full_name": "Bob",
      "blocked_at": 1798400000
    }
  ]
}
```

### POST `/api/gateway/chat/blocked/{email}/` — Block a person

New direct messages from `{email}` no longer notify the user and arrive already marked as read; they are still delivered. Blocking someone twice is fine. With a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) it acts as that user. With the organization key, send `user`: a user created with [the chat key](https://developer.wibechat.com/api-reference/#ep-chat-users-post).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user to act as. Needed with the organization key; not needed with a user sign-in |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/blocked/bob@example.com/"
```

Returns `204 No Content`. `404` when there is no such user, `400` for the user's own email.

### DELETE `/api/gateway/chat/blocked/{email}/` — Unblock a person

Unblocking someone who is not blocked is fine. With a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) it acts as that user. With the organization key, send `user`: a user created with [the chat key](https://developer.wibechat.com/api-reference/#ep-chat-users-post).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user to act as. Needed with the organization key; not needed with a user sign-in |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/blocked/bob@example.com/"
```

Returns `204 No Content`.

## Chat: Messages

Send, read, edit and delete messages; reactions, read ticks and typing.

### GET `/api/gateway/chat/messages/` — Get messages

Retrieve paginated message history. Use `anchor` for pagination and filter by channel or topic. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

A channel message has `type: "stream"` and `display_recipient` is the channel name. A 1-to-1 or group message has `type: "private"` and `display_recipient` is a list of the people in the conversation. `content` is formatted HTML, and emoji in it are real characters.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `anchor` | `string \| number` | Optional | Message anchor (default: `"newest"`) |
| `num_before` | `integer` | Optional | Messages before anchor (default: 50, max: 500) |
| `num_after` | `integer` | Optional | Messages after anchor (default: 0, max: 500) |
| `channel` | `string` | Optional | Filter by channel name |
| `topic` | `string` | Optional | Filter by topic (requires channel) |
| `user` | `string` | Optional | Read as this chat user (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |
| `with` | `string` | Optional | The 1-to-1 conversation between `user` and this email (comma-separated for a group). Needs `user`; not with `channel` |

If `with` names someone who is not a user of your project's chat, the answer is `404` with `code: "user_not_found"`. The usual cause is mixing projects, for example a test contact list with a live sign-in.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/?channel=general&num_before=50"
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
      "content": "<p>Hello everyone! 👍</p>",
      "sender_id": 42,
      "sender_email": "alice@example.com",
      "sender_full_name": "Alice",
      "timestamp": 1718456400,
      "avatar_url": "https://example.com/avatars/alice.png"
    },
    {
      "id": 12350,
      "type": "private",
      "display_recipient": [
        { "id": 42, "email": "alice@example.com", "full_name": "Alice" },
        { "id": 9, "email": "bob@example.com", "full_name": "Bob" }
      ],
      "subject": "",
      "content": "<p>See you at 5</p>",
      "sender_id": 9,
      "sender_email": "bob@example.com",
      "sender_full_name": "Bob",
      "timestamp": 1765380000
    }
  ]
}
```

### POST `/api/gateway/chat/messages/` — Send a message

Send a new message to a channel, or as a direct message to one person or to several (a group). Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed. Everyone in a direct conversation gets the message live; a channel message reaches live only the channel's members.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `type` | `string` | Optional | `"stream"` (channel) or `"direct"` (1-to-1 or group). Default: `"stream"`. You send `"direct"`; the message you read back has `type: "private"` |
| `to` | `string` | Required | Channel name, or the other person's email; several emails, comma-separated, for a group |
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
  https://gateway.wibechat.com/api/gateway/chat/messages/
```

*Response 201*:

```json
{ "id": 12346 }
```

### PATCH `/api/gateway/chat/messages/{id}/` — Edit a message

Change the content or topic of a message. Users can edit their own messages, within the time limit of your chat settings. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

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
  https://gateway.wibechat.com/api/gateway/chat/messages/12350/
```

*Response 200*:

```json
{ "id": 12350 }
```

### DELETE `/api/gateway/chat/messages/{id}/` — Delete a message

Delete a message for everyone. Users can delete their own messages if your chat settings allow it; otherwise the error explains why. With `for_me=true` the message is instead hidden only for that user ("Delete for me"), and the others still see it. To delete several at once, use [Delete several messages](https://developer.wibechat.com/api-reference/#ep-chat-messages-delete-post). Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `for_me` | `boolean` | Optional | `true` hides the message only for `user` (needed with the organization key). Default: `false`, delete for everyone |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/12350/?user=alice@example.com"

# Delete for me: hidden only for Alice
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/12350/?user=alice@example.com&for_me=true"
```

*Response 204*:

```
(empty)
```

### POST `/api/gateway/chat/messages/delete/` — Delete several messages

Delete up to 100 messages at once **for everyone**, for example after the user selects several messages. The same rules as [Delete a message](https://developer.wibechat.com/api-reference/#ep-chat-message-delete) apply to each one. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `message_ids` | `integer[]` | Required | The IDs of the messages to delete: 1 to 100 |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "message_ids": [12350, 12351, 12352]
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","message_ids":[12350,12351,12352]}' \
  https://gateway.wibechat.com/api/gateway/chat/messages/delete/
```

*Response 204*:

```
(empty)
```

### POST `/api/gateway/chat/messages/{id}/reactions/` — Add a reaction

Add an emoji reaction to a message. Remove it with `DELETE` on the same path, with `emoji` and `user` as query parameters. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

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
  https://gateway.wibechat.com/api/gateway/chat/messages/12350/reactions/
```

*Response 204*:

```
(empty)
```

### POST `/api/gateway/chat/messages/read/` — Mark messages read

Mark messages read for a chat user, for example when they open a conversation. Give exactly one of `message_ids`, `with` or `channel`. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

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
  https://gateway.wibechat.com/api/gateway/chat/messages/read/
```

*Response 204*:

```
(empty)
```

### GET `/api/gateway/chat/messages/{id}/read-by/` — Who has read a message

The people who have read a message, for read ticks: one tick when the message is sent (it has an id), two when `read_by` is not empty. Ask as the sender. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

This endpoint has its own allowance: 1,000 requests an hour per user (or per key), separate from the 1,000 an hour for everything else. So read checks cannot use up a user's other requests. Still ask only for the newest own message of the open conversation, and slow down: every 10 seconds for the first minute, then every 30 seconds, then every 60 seconds, and stop once it is read. See [Rate limits](https://developer.wibechat.com/api-reference/#rate-limits).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/12350/read-by/?user=alice@example.com"
```

*Response 200*:

```json
{
  "read_by": [{ "user_id": 9, "email": "bob@example.com", "full_name": "Bob" }]
}
```

### POST `/api/gateway/chat/typing/` — Show typing

Show the others that a chat user is typing. Send `start` while they type (again every few seconds) and `stop` when they send or clear the box. The others get a `typing` event. Give `to` for a 1-to-1 conversation or `channel`. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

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
  https://gateway.wibechat.com/api/gateway/chat/typing/
```

*Response 204*:

```
(empty)
```

## Chat: Conversations and Contacts

The chats screen: a user's conversations and contacts, pins, and clearing a chat.

### GET `/api/gateway/chat/contacts/` — List a user's contacts (chats screen)

The people a chat user has 1-to-1 chats with, in one call: pinned people first, then the newest conversation first, each with their unread count and the last message. Use it for the chats screen of your app instead of loading every user or looking people up by email one by one. Group conversations and channels are not in it: use [List a user's conversations](https://developer.wibechat.com/api-reference/#ep-chat-conversations-get) and [List channels](https://developer.wibechat.com/api-reference/#ep-chat-channels-get) for those. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)). Not needed with a user sign-in. |
| `search` | `string` | Optional | Only people whose name or email contains this text (up to 100 characters) |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/contacts/?user=alice@example.com"
```

*Response 200*:

```json
{
  "contacts": [
    {
      "user_id": 12,
      "email": "bob@example.com",
      "full_name": "Bob",
      "avatar_url": null,
      "unread_count": 2,
      "is_pinned": true,
      "last_message": { "id": 12350, "sender_email": "bob@example.com", "text": "See you at 5", "timestamp": 1765380000 }
    },
    {
      "user_id": 14,
      "email": "carol@example.com",
      "full_name": "Carol",
      "avatar_url": null,
      "unread_count": 0,
      "is_pinned": false,
      "last_message": null
    }
  ]
}
```

`last_message.text` is the message as it was typed (not HTML), for a one-line preview. `timestamp` is in seconds since 1970 (UTC). `last_message` is `null` when there is no message to show.

### POST `/api/gateway/chat/contacts/{email}/pin/` — Pin a contact

Pin a person to the top of a chat user's contacts. `{email}` is the person to pin. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as. Not needed with a user sign-in. |

*Request Body*:

```json
{
  "user": "alice@example.com"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com"}' \
  https://gateway.wibechat.com/api/gateway/chat/contacts/bob@example.com/pin/
```

*Response 204*:

```
(empty)
```

### DELETE `/api/gateway/chat/contacts/{email}/pin/` — Unpin a contact

Unpin a person. `user` is a query parameter. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as. Not needed with a user sign-in. |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/contacts/bob@example.com/pin/?user=alice@example.com"
```

*Response 204*:

```
(empty)
```

### GET `/api/gateway/chat/conversations/` — List a user's conversations

A chat user's 1-to-1 and group conversations, newest first: who it is with, the last message, and how many messages from the others they have not read. Use it for the conversation list (inbox) of your app. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as (one made with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/conversations/?user=alice@example.com"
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

### POST `/api/gateway/chat/conversations/clear/` — Clear a 1-to-1 chat

Hide every message of a 1-to-1 chat **for this user only**, for a "Clear chat" button. The other person still sees all of them. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user to act as. Not needed with a user sign-in. |
| `with` | `string` | Required | Email of the other person in the 1-to-1 chat |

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
  https://gateway.wibechat.com/api/gateway/chat/conversations/clear/
```

*Response 200*:

```json
{ "cleared": 42 }
```

`cleared` is how many messages were hidden.

## Chat: Reply Threads

Replies under one message, with reactions.

### GET `/api/gateway/chat/messages/{id}/replies/` — List the replies to a message

The reply thread under a message, oldest first. With neither `after_id` nor `before_id` you get the newest page. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `after_id` | `integer` | Optional | Only replies after this reply ID (newer ones) |
| `before_id` | `integer` | Optional | Only replies before this reply ID (older ones, for scrolling up) |
| `limit` | `integer` | Optional | How many replies: 1 to 200 (default: 50) |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/messages/12350/replies/?user=alice@example.com&limit=50"
```

*Response 200*:

```json
{
  "message_id": 12350,
  "reply_count": 1,
  "replies": [
    {
      "id": 501,
      "message_id": 12350,
      "sender_id": 12,
      "sender_full_name": "Bob",
      "avatar_url": null,
      "content": "Agreed, 5 works",
      "rendered_content": "<p>Agreed, 5 works</p>",
      "timestamp": 1765380300,
      "reactions": []
    }
  ],
  "found_oldest": true,
  "found_newest": true
}
```

`found_oldest` / `found_newest` say whether there are no more replies in that direction. `content` is the reply as typed; `rendered_content` is HTML with emoji as real characters. `timestamp` is in seconds since 1970 (UTC).

### POST `/api/gateway/chat/messages/{id}/replies/` — Reply to a message

Add a reply to the thread under a message. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `content` | `string` | Required | The reply (Markdown), up to 10,000 characters |

*Request Body*:

```json
{
  "user": "bob@example.com",
  "content": "Agreed, 5 works"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"bob@example.com","content":"Agreed, 5 works"}' \
  https://gateway.wibechat.com/api/gateway/chat/messages/12350/replies/
```

*Response 201*:

```json
{
  "reply": {
    "id": 501,
    "message_id": 12350,
    "sender_id": 12,
    "sender_full_name": "Bob",
    "avatar_url": null,
    "content": "Agreed, 5 works",
    "rendered_content": "<p>Agreed, 5 works</p>",
    "timestamp": 1765380300,
    "reactions": []
  },
  "reply_count": 1
}
```

### DELETE `/api/gateway/chat/replies/{id}/` — Delete a reply

Delete a reply. The person who wrote it, the sender of the message it replies to, or a workspace admin may delete it. `{id}` is the reply's `id`. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/replies/501/?user=bob@example.com"
```

*Response 204*:

```
(empty)
```

### POST `/api/gateway/chat/replies/{id}/reactions/` — React to a reply

Add an emoji reaction to a reply. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `emoji` | `string` | Required | Emoji name, for example `heart` or `thumbs_up` |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "emoji": "heart"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","emoji":"heart"}' \
  https://gateway.wibechat.com/api/gateway/chat/replies/501/reactions/
```

*Response 204*:

```
(empty)
```

### DELETE `/api/gateway/chat/replies/{id}/reactions/` — Remove a reaction from a reply

Remove an emoji reaction from a reply. `emoji` and `user` are query parameters. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Act as this chat user. Leave out to act as your organization. |
| `emoji` | `string` | Required | The emoji name to remove |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/replies/501/reactions/?user=alice@example.com&emoji=heart"
```

*Response 204*:

```
(empty)
```

## Chat: Channels

Channels (groups by topic) and their members.

### GET `/api/gateway/chat/channels/` — List channels

Returns the organization's channels. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app): each channel then has `is_member`, which is `true` when that user is a member of the channel. Only a member receives a channel's messages live.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/channels/
```

*Response 200*:

```json
{
  "channels": [
    {
      "stream_id": 1,
      "name": "general",
      "description": "General discussion",
      "is_member": true
    }
  ]
}
```

`is_member` is sent only with a user sign-in, not with the organization's key.

### POST `/api/gateway/chat/channels/` — Create a channel

Create a new channel in the organization. Give `members` to add chat users to it at once: only a member receives the channel's messages live. Add or remove people later with [Channel members](https://developer.wibechat.com/api-reference/#ep-chat-channels-members-post). Needs the organization's chat key.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `name` | `string` | Required | Channel name, up to 60 characters |
| `description` | `string` | Optional | Channel description |
| `is_private` | `boolean` | Optional | Whether the channel is private (default: false). A user can join a public channel by themselves; a private channel needs your key |
| `members` | `string[]` | Optional | Emails of the chat users to add to the new channel (up to 200) |

*Request Body*:

```json
{
  "name": "engineering",
  "description": "Engineering team discussions",
  "is_private": false,
  "members": ["alice@example.com", "bob@example.com"]
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"name":"engineering","description":"Engineering team discussions","is_private":false,"members":["alice@example.com","bob@example.com"]}' \
  https://gateway.wibechat.com/api/gateway/chat/channels/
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

### GET `/api/gateway/chat/channels/members/` — List channel members

Who is in a channel. Only a member receives the channel's messages live. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel` | `string` | Required | The channel's name, as a query parameter |

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/channels/members/?channel=engineering"
```

*Response 200*:

```json
{
  "members": [
    { "user_id": 9, "email": "alice@example.com", "full_name": "Alice" }
  ]
}
```

A channel that does not exist answers `404` with `{"error": "No channel named engineering."}`.

### POST `/api/gateway/chat/channels/members/` — Add channel members, or join

With the organization's chat key: adds the chat users in `emails` to the channel. With a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) and no `emails`: that user joins the channel (public channels only; a private channel needs your key). From then on they receive the channel's messages live.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel` | `string` | Required | The channel's name |
| `emails` | `string[]` | Optional | Emails of the chat users to add (up to 200). Required with the organization's key. Leave it out with a user sign-in: sending it there answers `403` |

*Request Body*:

```json
{
  "channel": "engineering",
  "emails": ["alice@example.com", "bob@example.com"]
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"channel":"engineering","emails":["alice@example.com","bob@example.com"]}' \
  https://gateway.wibechat.com/api/gateway/chat/channels/members/
```

*Response 204*:

```
(no content)
```

Errors: `404` when the channel or one of the emails does not exist; `400` with the organization's key and no `emails`; `403` when the chat server does not allow it (for example a user joining a private channel).

### DELETE `/api/gateway/chat/channels/members/` — Remove channel members, or leave

With the organization's chat key: removes the chat users in `emails` from the channel. With a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) and no `emails`: that user leaves the channel. The fields go in the JSON body, as for adding.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel` | `string` | Required | The channel's name |
| `emails` | `string[]` | Optional | Emails of the chat users to remove. Required with the organization's key; leave it out with a user sign-in |

*Request Body*:

```json
{
  "channel": "engineering",
  "emails": ["bob@example.com"]
}
```

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"channel":"engineering","emails":["bob@example.com"]}' \
  https://gateway.wibechat.com/api/gateway/chat/channels/members/
```

*Response 204*:

```
(no content)
```

## Chat: Files

Upload a file and get a link to show it.

### POST `/api/gateway/chat/files/` — Upload a file

Upload a file via multipart form data. Returns a URI to include in messages. Maximum file size: **100 MB**. A larger file returns `413`. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file` | `File` | Required | The file to upload (multipart/form-data), up to 100 MB |
| `user` | `string` | Optional | Upload as this chat user (photos, videos, voice notes) |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -F "file=@report.pdf" \
  https://gateway.wibechat.com/api/gateway/chat/files/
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
  "https://gateway.wibechat.com/api/gateway/chat/files/url/?uri=/user_uploads/1/abc123/report.pdf&user=alice@example.com"
```

*Response 200*:

```json
{ "url": "https://your-workspace.example.com/user_uploads/temporary/…/report.pdf" }
```

## Chat: Presence

Who is online.

### GET `/api/gateway/chat/presence/` — Get user presence

Returns presence status for all users (active, idle, or offline). Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app).

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/chat/presence/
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

Mark a chat user online (`active`) or `idle`. Call it about once a minute while they use your app; without it they show as offline after a few minutes. Others see it in [Get user presence](https://developer.wibechat.com/api-reference/#ep-chat-presence-get) and the `presence` event. Also accepts a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app); `user` is then not needed.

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
  https://gateway.wibechat.com/api/gateway/chat/presence/
```

*Response 204*:

```
(empty)
```

## Chat: Moderation

Message rules, caught messages, warnings and bans.

### POST `/api/gateway/chat/push/devices/` — Register a user's phone for notifications

Registers an Android phone for one chat user, so they get a notification for a new message while your app is closed. Call it after sign-in and whenever the phone's token changes; registering the same token again is fine. See [Notifications while the app is closed](https://developer.wibechat.com/chat/#chat-push).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user. Leave it out with a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app): it is filled in |
| `token` | `string` | Required | The phone's Firebase Cloud Messaging token |
| `platform` | `string` | Optional | `"android"` (the only value for now, and the default) |

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","token":"<fcm token>"}' \
  https://gateway.wibechat.com/api/gateway/chat/push/devices/
```

*Response 204*:

```
(empty)
```

### DELETE `/api/gateway/chat/push/devices/` — Remove a user's phone

Stops notifications to this phone. Call it when the user logs out, with the same token. A token that was never registered is not an error.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user. Leave it out with a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app): it is filled in |
| `token` | `string` | Required | The phone's Firebase Cloud Messaging token |
| `platform` | `string` | Optional | `"android"` (the only value for now, and the default) |

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user":"alice@example.com","token":"<fcm token>"}' \
  https://gateway.wibechat.com/api/gateway/chat/push/devices/
```

*Response 204*:

```
(empty)
```

### GET `/api/gateway/chat/moderation/status/` — Moderation status of a user

Whether a chat user can send messages now, and the warnings they were given. Made for the app: call it with the user's own [sign-in](https://developer.wibechat.com/chat/#chat-in-app) and no parameter. With the organization key, send `user`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user. Needed with the organization key; not needed with a user sign-in |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wbu_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/status/"
```

*Response 200*:

```json
{
  "can_send": false,
  "restriction": {
    "kind": "ban",
    "reason": "Sending the same link to everyone",
    "expires_at": "2026-12-29T07:15:00Z"
  },
  "warnings": [
    {
      "reason": "Please be polite",
      "created_at": "2026-12-27T19:33:20Z"
    }
  ]
}
```

### GET `/api/gateway/chat/moderation/` — Moderation rules

The moderation rules of your organization's chat. **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/"
```

*Response 200*:

```json
{
  "policy": {
    "enabled": true,
    "rules": {
      "words": {
        "enabled": true,
        "action": "block",
        "scope": "all",
        "words": ["badword", "another phrase"]
      },
      "phone": {
        "enabled": true,
        "action": "mask",
        "scope": "direct"
      },
      "email": {
        "enabled": false,
        "action": "flag",
        "scope": "all"
      },
      "link": {
        "enabled": true,
        "action": "flag",
        "scope": "all",
        "allowed_domains": ["yourapp.com"]
      },
      "handle": {
        "enabled": false,
        "action": "flag",
        "scope": "all"
      }
    }
  }
}
```

### PATCH `/api/gateway/chat/moderation/` — Change moderation rules

Changes only the settings that are sent; everything else stays as it is. Answers with the whole policy. **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `enabled` | `boolean` | Optional | Switch moderation on or off for the whole chat |
| `rules` | `object` | Optional | One entry per rule to change: `words`, `phone`, `email`, `link`, `handle` |
| `rules.*.enabled` | `boolean` | Optional | Switch this rule on or off |
| `rules.*.action` | `string` | Optional | `flag`, `mask` or `block` |
| `rules.*.scope` | `string` | Optional | `all`, `direct` or `channel` |
| `rules.words.words` | `string[]` | Optional | The whole list of blocked words and phrases: up to 2,000, each up to 100 characters. It replaces the list that was there |
| `rules.link.allowed_domains` | `string[]` | Optional | Sites that are always allowed, up to 200. It replaces the list that was there |

*Request Body*:

```json
{
  "enabled": true,
  "rules": {
    "words": {
      "enabled": true,
      "action": "block",
      "words": ["badword", "another phrase"]
    },
    "phone": {
      "enabled": true,
      "action": "mask",
      "scope": "direct"
    }
  }
}
```

*Example Request*:

```bash
curl -X PATCH \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"enabled": true, "rules": {"words": {"enabled": true, "action": "block", "words": ["badword", "another phrase"]}, "phone": {"enabled": true, "action": "mask", "scope": "direct"}}}' \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/"
```

*Response 200*:

```json
{
  "policy": {
    "enabled": true,
    "rules": {
      "words": {
        "enabled": true,
        "action": "block",
        "scope": "all",
        "words": ["badword", "another phrase"]
      },
      "phone": {
        "enabled": true,
        "action": "mask",
        "scope": "direct"
      },
      "email": {
        "enabled": false,
        "action": "flag",
        "scope": "all"
      },
      "link": {
        "enabled": true,
        "action": "flag",
        "scope": "all",
        "allowed_domains": ["yourapp.com"]
      },
      "handle": {
        "enabled": false,
        "action": "flag",
        "scope": "all"
      }
    }
  }
}
```

### GET `/api/gateway/chat/moderation/events/` — List caught messages

The messages a rule caught, newest first, each with the original text. A blocked message has no `message_id`, because it was never saved. **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `status` | `string` | Optional | `pending`, `reviewed` or `dismissed` |
| `action` | `string` | Optional | `block`, `mask` or `flag` |
| `rule` | `string` | Optional | `words`, `phone`, `email`, `link` or `handle` |
| `user` | `string` | Optional | Only messages from the chat user with this email |
| `before` | `integer` | Optional | `next_before` of the page before, to get the next, older page |
| `limit` | `integer` | Optional | 1 to 100. Default 50 |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/events/?status=pending"
```

*Response 200*:

```json
{
  "events": [
    {
      "id": 31,
      "user": {
        "id": 11,
        "name": "Alice",
        "email": "alice@example.com"
      },
      "message_id": 12360,
      "edited": false,
      "place": "direct",
      "action": "mask",
      "rules": ["phone"],
      "rule_labels": ["Phone numbers"],
      "matches": [
        {
          "rule": "phone",
          "text": "98765 43210"
        }
      ],
      "content": "call me on 98765 43210",
      "status": "pending",
      "reviewed_by": null,
      "created_at": "2026-12-28T07:10:00Z"
    }
  ],
  "has_more": false,
  "next_before": null,
  "pending_count": 1
}
```

### PATCH `/api/gateway/chat/moderation/events/{id}/` — Mark a caught message

Sets the status of a caught message once a person has looked at it. **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `status` | `string` | Required | `reviewed`, `dismissed` or `pending` |

*Request Body*:

```json
{
  "status": "reviewed"
}
```

*Example Request*:

```bash
curl -X PATCH \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"status": "reviewed"}' \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/events/31/"
```

*Response 200*:

```json
{
  "event": {
    "id": 31,
    "user": {
      "id": 11,
      "name": "Alice",
      "email": "alice@example.com"
    },
    "message_id": 12360,
    "edited": false,
    "place": "direct",
    "action": "mask",
    "rules": ["phone"],
    "rule_labels": ["Phone numbers"],
    "matches": [
      {
        "rule": "phone",
        "text": "98765 43210"
      }
    ],
    "content": "call me on 98765 43210",
    "status": "reviewed",
    "reviewed_by": "Your Server",
    "created_at": "2026-12-28T07:10:00Z"
  }
}
```

### GET `/api/gateway/chat/moderation/restrictions/` — List warnings and bans

Newest first. **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `active` | `boolean` | Optional | `true` for only the bans in force now |
| `kind` | `string` | Optional | `warn` or `ban` |
| `user` | `string` | Optional | Only the chat user with this email |
| `before` | `integer` | Optional | `next_before` of the page before |
| `limit` | `integer` | Optional | 1 to 100. Default 50 |

*Example Request*:

```bash
curl -X GET \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/restrictions/?active=true"
```

*Response 200*:

```json
{
  "restrictions": [
    {
      "id": 4,
      "user": {
        "id": 11,
        "name": "Alice",
        "email": "alice@example.com"
      },
      "kind": "ban",
      "reason": "Sending the same link to everyone",
      "active": true,
      "created_by": "Your Server",
      "created_at": "2026-12-28T07:15:00Z",
      "expires_at": "2026-12-29T07:15:00Z",
      "lifted_at": null,
      "lifted_by": null
    }
  ],
  "has_more": false,
  "next_before": null
}
```

### POST `/api/gateway/chat/moderation/restrictions/` — Warn or ban a user

A warning is recorded and shown to the user; they can still send. A ban stops them sending and editing messages until it ends or is lifted; their account and history stay. A new ban replaces the one in force. An administrator of the chat cannot be restricted (`400`). **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Required | Email of the chat user |
| `kind` | `string` | Required | `warn` or `ban` |
| `reason` | `string` | Optional | Up to 500 characters. Shown to the user. Required for a warning |
| `duration_minutes` | `integer` | Optional | How long a ban lasts. Without it the ban has no end |

*Request Body*:

```json
{
  "user": "alice@example.com",
  "kind": "ban",
  "duration_minutes": 1440,
  "reason": "Sending the same link to everyone"
}
```

*Example Request*:

```bash
curl -X POST \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"user": "alice@example.com", "kind": "ban", "duration_minutes": 1440, "reason": "Sending the same link to everyone"}' \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/restrictions/"
```

*Response 201*:

```json
{
  "restriction": {
    "id": 4,
    "user": {
      "id": 11,
      "name": "Alice",
      "email": "alice@example.com"
    },
    "kind": "ban",
    "reason": "Sending the same link to everyone",
    "active": true,
    "created_by": "Your Server",
    "created_at": "2026-12-28T07:15:00Z",
    "expires_at": "2026-12-29T07:15:00Z",
    "lifted_at": null,
    "lifted_by": null
  }
}
```

### DELETE `/api/gateway/chat/moderation/restrictions/{id}/` — Lift a ban

The user can send messages again at once. **Organization key only**, from your server: a [user sign-in](https://developer.wibechat.com/chat/#chat-in-app) gets `403`.

*Example Request*:

```bash
curl -X DELETE \
  -H "Authorization: Bearer wb_chat_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/moderation/restrictions/4/"
```

*Response 200*:

```json
{
  "restriction": {
    "id": 4,
    "user": {
      "id": 11,
      "name": "Alice",
      "email": "alice@example.com"
    },
    "kind": "ban",
    "reason": "Sending the same link to everyone",
    "active": false,
    "created_by": "Your Server",
    "created_at": "2026-12-28T07:15:00Z",
    "expires_at": "2026-12-29T07:15:00Z",
    "lifted_at": "2026-12-28T09:00:00Z",
    "lifted_by": "Your Server"
  }
}
```

## Chat: Admin Reading

Read your users' conversations for an admin screen. Admin key only.

### GET `/api/gateway/chat/admin/users/` — Admin: list users

Your chat users, sorted by name, for the first screen of an admin view. System accounts are left out. **Admin key only** (`wb_admin_`), from your server; see [Admin: read users' conversations](https://developer.wibechat.com/chat/#chat-admin-read).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `search` | `string` | Optional | Only users whose name or email contains this text |

*Example Request*:

```bash
curl \
  -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/admin/users/?search=ash"
```

*Response 200*:

```json
{
  "users": [
    {
      "user_id": 1234,
      "email": "asha@example.com",
      "full_name": "Asha",
      "avatar_url": "https://...",
      "is_active": true
    }
  ]
}
```

### GET `/api/gateway/chat/admin/conversations/` — Admin: list a user's conversations

The 1-to-1 and group conversations of one chat user, newest first. For a `direct` conversation use `with[0].email` as `with_user` in the next call; for a `group` use `group_id`. **Admin key only** (`wb_admin_`), from your server; see [Admin: read users' conversations](https://developer.wibechat.com/chat/#chat-admin-read).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user whose conversations are read. Send `user` or `user_id`, not both |
| `user_id` | `integer` | Optional | Instead of `user`, for a deactivated user |
| `scan` | `integer` | Optional | How many of the user's latest messages to look through. Default 1000, most 5000 |

*Example Request*:

```bash
curl \
  -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/admin/conversations/?user=asha@example.com"
```

*Response 200*:

```json
{
  "conversations": [
    {
      "type": "direct",
      "group_id": null,
      "with": [
        { "user_id": 5678, "full_name": "Ravi", "email": "ravi@example.com", "is_bot": false, "is_active": true }
      ],
      "last_message": {
        "id": 90123,
        "content": "Hi",
        "sender_user_id": 5678,
        "sender_email": "ravi@example.com",
        "sent_at": "2026-12-27T20:33:20Z"
      },
      "message_count": 14
    }
  ]
}
```

### GET `/api/gateway/chat/admin/messages/` — Admin: read a conversation

The messages of one conversation, oldest first; the first page is the newest part. Send exactly one of `with_user`, `with_user_id` or `group_id`. A picture or file is inside `content` as `[name](/user_uploads/...)`. **Admin key only** (`wb_admin_`), from your server; see [Admin: read users' conversations](https://developer.wibechat.com/chat/#chat-admin-read).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user whose conversations are read. Send `user` or `user_id`, not both |
| `user_id` | `integer` | Optional | Instead of `user`, for a deactivated user |
| `with_user` | `string` | Optional | Email of the other user, for a 1-to-1 conversation |
| `with_user_id` | `integer` | Optional | Instead of `with_user`, when the other user is deactivated |
| `group_id` | `integer` | Optional | The group, for a group conversation |
| `limit` | `integer` | Optional | Messages per page. Default 50, most 200 |
| `before` | `integer` | Optional | A message id: only older messages. Send `next_before` of the page before |

*Example Request*:

```bash
curl \
  -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/chat/admin/messages/?user=asha@example.com&with_user=ravi@example.com&limit=50"
```

*Response 200*:

```json
{
  "messages": [
    {
      "id": 90121,
      "sender_user_id": 5678,
      "sender_email": "ravi@example.com",
      "sender_full_name": "Ravi",
      "content": "[photo.jpg](/user_uploads/27/b0/AbCdEf/photo.jpg)",
      "sent_at": "2026-12-27T20:30:41Z",
      "edited": false,
      "has_attachment": true
    }
  ],
  "has_more": true,
  "next_before": 90120
}
```

### GET `/api/gateway/chat/admin/files/` — Admin: open a file

A picture or file that was sent in one of the user's conversations. The answer is the file itself, not JSON: `Content-Type` is the file's type. A file that was not sent in that user's conversations answers `404`. **Admin key only** (`wb_admin_`), from your server; see [Admin: read users' conversations](https://developer.wibechat.com/chat/#chat-admin-read).

| Parameter | Type | Required | Description |
|---|---|---|---|
| `user` | `string` | Optional | Email of the chat user whose conversations are read. Send `user` or `user_id`, not both |
| `user_id` | `integer` | Optional | Instead of `user`, for a deactivated user |
| `path` | `string` | Required | The path from the message, for example `/user_uploads/27/b0/AbCdEf/photo.jpg`. URL-encode it |

*Example Request*:

```bash
curl \
  -H "Authorization: Bearer wb_admin_xxxxxxxxxxxx" \
  -G "https://gateway.wibechat.com/api/gateway/chat/admin/files/" \
  --data-urlencode "user=asha@example.com" \
  --data-urlencode "path=/user_uploads/27/b0/AbCdEf/photo.jpg" \
  -o photo.jpg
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
  https://gateway.wibechat.com/api/gateway/calls/token/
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
  https://gateway.wibechat.com/api/gateway/calls/rooms/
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
  https://gateway.wibechat.com/api/gateway/calls/rooms/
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
  https://gateway.wibechat.com/api/gateway/calls/rooms/standup-room/participants/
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
  https://gateway.wibechat.com/api/gateway/calls/rooms/standup-room/participants/user-42/
```

| Status | Meaning |
|---|---|
| `204` | Removed. Their app is disconnected and `call.participant_left` is sent. |
| `404` | `{"error": "That person is not in this room."}` |
| `401` / `403` | Missing key, or not a call key. |
| `502` | The call server could not do it right now. Try again. |

## Call recordings

Record calls from your backend with the call key. See [Record a call](https://developer.wibechat.com/calling/#record-a-call) for the full flow.

### POST `/api/gateway/calls/recordings/` — Start a recording

Starts recording a room that has a call in progress. Recording must be switched on for your organization in the dashboard.

| Field | Type | Required | Description |
|---|---|---|---|
| `room` | string | Yes | Room name, as used in call tokens |
| `type` | string | No | `video` (default) or `audio` for sound only |

*Example Request*:

```bash
curl -X POST -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"room": "standup-room", "type": "video"}' \
  https://gateway.wibechat.com/api/gateway/calls/recordings/
```

*Response 201*:

```json
{
  "recording": {
    "id": "6354c21c-f34e-4275-9d07-5ba6351b4101",
    "room": "standup-room",
    "type": "video",
    "status": "active",
    "started_at": "2026-12-15T10:00:00Z",
    "ended_at": null,
    "duration_seconds": null,
    "file_size_bytes": null,
    "download_url": null,
    "error": null
  }
}
```

| Status | Meaning |
|---|---|
| `201` | Recording started. |
| `403` | Call recording is switched off for your organization. Switch it on in the dashboard. |
| `404` | No call was found in this room. Start the call first. |
| `409` | This room is already being recorded. |
| `401` / `403` | Missing key, or not a call key. |
| `502` | The call server could not do it right now. Try again. |

### GET `/api/gateway/calls/recordings/` — List recordings

Your recordings, newest first. The list does not include download links: fetch one recording to get its link.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `room` | string | No | Only recordings of this room |
| `status` | string | No | `starting`, `active`, `completed`, `failed`, `stopped` |
| `page` | integer | No | Page number, from 1 |
| `page_size` | integer | No | 1 to 100, default 20 |

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  "https://gateway.wibechat.com/api/gateway/calls/recordings/?room=standup-room&status=completed"
```

*Response 200*:

```json
{
  "recordings": [
    {
      "id": "6354c21c-f34e-4275-9d07-5ba6351b4101",
      "room": "standup-room",
      "type": "video",
      "status": "completed",
      "started_at": "2026-12-15T10:00:00Z",
      "ended_at": "2026-12-15T10:01:01Z",
      "duration_seconds": 61,
      "file_size_bytes": 1123429,
      "download_url": null,
      "error": null
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

### GET `/api/gateway/calls/recordings/{id}/` — Get a recording and its download link

One recording. When `status` is `completed`, `download_url` is a link to the MP4 file that works for 15 minutes. Call again for a fresh link.

*Example Request*:

```bash
curl -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/calls/recordings/6354c21c-f34e-4275-9d07-5ba6351b4101/
```

*Response 200*:

```json
{
  "recording": {
    "id": "6354c21c-f34e-4275-9d07-5ba6351b4101",
    "room": "standup-room",
    "type": "video",
    "status": "completed",
    "started_at": "2026-12-15T10:00:00Z",
    "ended_at": "2026-12-15T10:01:01Z",
    "duration_seconds": 61,
    "file_size_bytes": 1123429,
    "download_url": "https://files.wibechat.com/…/recording.mp4?signature=…",
    "error": null
  }
}
```

| Status | Meaning |
|---|---|
| `200` | The recording. |
| `404` | Recording not found. |
| `401` / `403` | Missing key, or not a call key. |
| `502` | The call server could not do it right now. Try again. |

### POST `/api/gateway/calls/recordings/{id}/stop/` — Stop a recording

Stops a running recording. The answer usually has `status` `stopped`; it becomes `completed` a few seconds later, when the file is saved.

*Example Request*:

```bash
curl -X POST -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/calls/recordings/6354c21c-f34e-4275-9d07-5ba6351b4101/stop/
```

| Status | Meaning |
|---|---|
| `200` | Stopped. |
| `404` | Recording not found. |
| `401` / `403` | Missing key, or not a call key. |
| `502` | The call server could not do it right now. Try again. |

### DELETE `/api/gateway/calls/recordings/{id}/` — Delete a recording

Deletes the recording and its file for good.

*Example Request*:

```bash
curl -X DELETE -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/calls/recordings/6354c21c-f34e-4275-9d07-5ba6351b4101/
```

| Status | Meaning |
|---|---|
| `204` | Deleted. |
| `404` | Recording not found. |
| `409` | The recording is still running. Stop it first. |
| `401` / `403` | Missing key, or not a call key. |
| `502` | The call server could not do it right now. Try again. |

## Events (SSE)

Server-Sent Events endpoint for receiving real-time updates without polling.

### GET `/api/gateway/events/stream/` — Real-time event stream (SSE)

Server-Sent Events stream of live updates. A browser's `EventSource` cannot send headers, so the sign-in goes in the address. There are two forms:

| Form | Address | Use |
|---|---|---|
| A user's own stream | `?email=<email>&user_key=<api_key>` | In the user's app. `email` and `api_key` are that user's chat login from [Get a user's chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post). Carries their 1-to-1 and group messages, the channels they are a member of, typing, presence, reactions, edits, deletes and their own `read` updates |
| The organization's stream | `?api_key=wb_chat_xxxxxxxxxxxx` | On your server only: the key must never be in an app. It does not carry users' 1-to-1 messages |

The SDKs build the address for you: `createUserClient(login)` or `<WibeChatProvider userLogin>` for a user, `client.connectRealTime()` with your key on a server.

Each event is one `data:` line of JSON with `type` and `payload`. The first event is `connected`; a `heartbeat` follows about every 30 seconds while nothing else happens. The other types are `message`, `update_message`, `delete_message`, `read`, `typing`, `presence`, `reaction`, `channel_created` and `channel_deleted`: see [Real-time Events](https://developer.wibechat.com/realtime/) for each payload.

| Parameter | Type | Required | Description |
|---|---|---|---|
| `email` | `string` | Optional | A user's own stream: the chat user's email. Give it together with `user_key` |
| `user_key` | `string` | Optional | A user's own stream: that user's `api_key` from their chat login |
| `api_key` | `string` | Optional | The organization's stream: your chat key. Server only. Give either this, or `email` and `user_key` |

*Example Request*:

```
# A user's own stream (in the user's app)
curl -N "https://gateway.wibechat.com/api/gateway/events/stream/?email=alice@example.com&user_key=USER_API_KEY"

# The organization's stream (on your server)
curl -N "https://gateway.wibechat.com/api/gateway/events/stream/?api_key=wb_chat_xxxxxxxxxxxx"
```

*Response 200*:

```
data: {"type": "connected", "payload": {"org": "acme-corp"}}

data: {"type": "message", "payload": {"message": {"id": 12350, "type": "private", "display_recipient": [{"id": 42, "email": "alice@example.com", "full_name": "Alice"}, {"id": 9, "email": "bob@example.com", "full_name": "Bob"}], "content": "<p>See you at 5 👍</p>", "sender_email": "bob@example.com", "sender_full_name": "Bob", "timestamp": 1765380000}}}

data: {"type": "update_message", "payload": {"message_id": 12350, "content": "See you at 6", "rendered_content": "<p>See you at 6</p>", "subject": null, "edited": true, "edit_timestamp": 1765380300}}

data: {"type": "read", "payload": {"op": "add", "message_ids": [12350]}}

data: {"type": "heartbeat", "payload": {}}
```

Errors answer as JSON before the stream opens: `401` for a missing or wrong key or user login, `503` while your chat workspace is still being set up.

## Errors

Every error is JSON. Find the message you received in this table. The text is exactly what the API returns.

| Status | Response | What it means | What to do |
|---|---|---|---|
| `401` | `{"detail": "Authentication credentials were not provided."}` | No key was sent, or the header is not in the right form. | Send `Authorization: Bearer wb_chat_...` or `wb_call_...`. The key must start with `wb_`. |
| `401` | `{"detail": "Invalid or inactive API key."}` | The key is wrong, was regenerated, is disabled, or your organization is inactive. | Copy the current key from **Profile → API Credentials** in the [dashboard](https://dashboard.wibechat.com) and check it is enabled. |
| `402` | `{"detail": "An invoice is unpaid past its due date, so calls and chat are paused. Pay it at https://dashboard.wibechat.com to turn them back on."}` | An invoice of your organization is unpaid past its due date, so its keys are paused. | Pay the invoice on the Billing page of the [dashboard](https://dashboard.wibechat.com). The keys are turned back on after the payment. |
| `403` | `{"detail": "You do not have permission to perform this action."}` | The key is for the other service (a chat key on `/calls/`, or a call key on `/chat/`), or that service is not switched on for your organization. | Use the chat key for chat and events, and the call key for calls. If you did not tick Chat when you signed up, ask the WibeChat team to switch it on. |
| `403` | `{"error": "Calling is not available for this organization."}` | Calls are not switched on for your organization. | Contact the WibeChat team to enable calls. |
| `400` | `{"content": ["This field is required."]}` | A field is missing or not valid. The response names each field with its problem. | Correct the named fields and send the request again. |
| `400` | `{"error": "Give the emails of the users to add or remove."}` | Channel members was called with the organization's key and no `emails`. | Send `emails`. Only a user sign-in may leave it out (that user then joins or leaves). |
| `403` | `{"detail": "Adding or removing other users needs your organization's key, from your server."}` | A user sign-in sent `emails` to channel members. | From an app, leave out `emails` (the user joins or leaves). Add other people from your server with the chat key. |
| `403` | `{"detail": "This needs your organization's key, from your server."}` | A user sign-in called an endpoint that only your server may use, for example [Get moderation rules](https://developer.wibechat.com/api-reference/#ep-chat-moderation-get). | Call it from your server with the `wb_chat_` key. |
| `422` | `{"error": "This message can't be sent.", "code": "message_blocked"}` | A [moderation](https://developer.wibechat.com/chat/#chat-moderation) rule of your organization blocked the message. It was not saved. | Show the user the `error` text and let them change the message. |
| `403` | `{"error": "You can't send messages right now.", "code": "sending_restricted", "restriction": "ban", "restricted_until": "2026-12-29T07:15:00Z"}` | The sender is banned by your organization. | Show the text, and the end time when there is one. Read the [moderation status](https://developer.wibechat.com/api-reference/#ep-chat-moderation-status-get) for the reason. |
| `403` | `{"detail": "A user sign-in can only act as that user."}` | A user sign-in sent `user` with someone else's email. | Leave out `user` in the app: it is filled in from the sign-in. |
| `400` | `{"non_field_errors": ["for_me needs a user."]}` | Delete for me was called with the organization key and no `user`. | Send `user`: the message is hidden for that user. |
| `403` | `{"error": "Could not add to the channel engineering: ..."}` | The chat server refused the change. The reason follows the colon. Most often a user tried to join a private channel. | Add the user from your server with the chat key. |
| `404` | `{"error": "No channel named engineering."}` | The channel does not exist. | Check the name, or create the channel first. |
| `404` | `{"error": "No chat user with the email bob@example.com."}` | That email is not a chat user of your organization. | Create the user first with [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post). |
| `404` | `{"detail": "Not found."}` | The path or the item does not exist. | Check the URL and the ID. |
| `413` | `413 Request Entity Too Large` | The uploaded file is larger than 100 MB. | Send a smaller file, or compress or split it. |
| `429` | `{"detail": "Request was throttled. Expected available in 120 seconds."}` | The key, or the signed-in user, passed the limit of 1,000 requests an hour. | Wait, then retry. The number of seconds in the message is only when the *next* request will be allowed: full use can take up to an hour to come back. See [Rate limits](https://developer.wibechat.com/api-reference/#rate-limits). Use [real-time events](https://developer.wibechat.com/realtime/) instead of polling. |
| `502` | `{"error": "Chat error: ..."}` | The chat server refused the request. The reason follows the colon. | Read the reason: most often a channel or user that does not exist, or a name already in use. |
| `503` | `{"error": "Chat is not set up for this organization."}` | Chat is switched on but its set-up is not finished. | Contact the WibeChat team. |
| `503` | `{"error": "Your chat workspace is still being set up (usually within a minute). Try again shortly."}` | You called a chat endpoint, or opened live updates, before your chat workspace was ready. | Retry in a minute: chat works as soon as your workspace is ready, usually within a minute of signing up. If it lasts longer, contact the WibeChat team. |
| `503` | `{"error": "Calling is not set up on the server."}` | A problem on the WibeChat side. | Retry in a minute. If it continues, contact the WibeChat team. |

## Rate limits

| What is counted | Limit | Counted for |
|---|---|---|
| Every request except read checks | 1,000 an hour | Each key, and each signed-in user, on their own. One user's app cannot use up your organization's allowance or another user's |
| Read checks: `GET /chat/messages/{id}/read-by/` | 1,000 an hour, separate from the line above | The same: each key, and each signed-in user |

Past a limit the answer is `429` until old requests drop out of the count.

**How long a 429 lasts.** The hour is a sliding window: it always covers the last 60 minutes, and each request stops counting 60 minutes after it was made. The message says when the next single request will be allowed, for example `Expected available in 120 seconds`. After that wait only the oldest requests have dropped out, so an app that carries on as before is refused again after a few requests. If the 1,000 requests were made quickly, a user can be short of requests for up to an hour.

To stay well inside the limits: use [live updates](https://developer.wibechat.com/realtime/) instead of asking again and again for new messages, ask for read status only for the newest own message of the open conversation and slow down while it stays unread (10 seconds for the first minute, then 30 seconds, then 60 seconds; stop once it is read), and set presence about once a minute.
