# WibeChat integration rules

This project uses WibeChat for chat and/or audio and video calls.
Full documentation for AI tools: https://developer.wibechat.com/llms-full.txt
Each docs page is also available as Markdown: add `index.md` to its address, for example https://developer.wibechat.com/calling/index.md
Docs MCP server (search and read the docs from your AI tool): https://developer.wibechat.com/mcp
A full prompt for building a chat and calling app, for every backend and app: https://developer.wibechat.com/ai/full-app-prompt.md

## Keys

- WibeChat issues two API keys per organization: a **chat key** (`wb_chat_...`) and a **call key** (`wb_call_...`). The call key covers audio and video.
- Use the chat key only for chat and real-time event endpoints, and the call key only for call endpoints. The chat key cannot create call tokens.
- Read the keys from environment variables named exactly `WIBECHAT_CHAT_API_KEY` and `WIBECHAT_CALL_API_KEY`. Never hard-code them and never commit them.
- Keys are on the WibeChat dashboard: https://dashboard.wibechat.com → Profile → API Credentials. Sign up at https://dashboard.wibechat.com/signup.

## Security

- **Keep keys on the server.** Never put a key in a mobile app, a browser bundle or any code that ships to users. Anyone who extracts it can use your account.
- **Chat:** the app never holds the chat key. Your backend creates each user once (`POST chat/users/`) and gives the logged-in user *their own* chat login (`POST chat/users/token/` → `{"email", "api_key"}`). The app signs in to WibeChat with that login and can only act as that user. Take the email from the logged-in user, never from the request.
- **Calls:** the app asks *your own backend* for a call token. The backend checks who is logged in and whether they may join the room, asks WibeChat for a token with the call key, and returns `{"token": "...", "server_url": "..."}`. Only the token reaches the app.
- Take the user identity for a call token from the logged-in user, never from the request body. Each user needs a unique identity: the same identity joining a room twice drops the first connection.
- Webhooks: verify the `X-WibeChat-Signature` header (`t=<unix time>,v1=<hex HMAC-SHA256 of "<t>.<raw body>" with the endpoint's signing secret>`) with a constant-time compare, and refuse requests older than 5 minutes. Use `X-WibeChat-Delivery` to ignore duplicates.

## SDKs (use these; do not invent others)

| Platform | Package | Use |
|---|---|---|
| Python (Django, FastAPI, any backend) | `pip install "wibechat>=0.15.0"` | `from wibechat import WibechatChat, WibechatClient` — `WibechatChat(api_key=...)` for chat (`create_user`, `get_user_login`, every chat action with `user=`, and channel members: `create_channel(members=[...])`, `add_channel_members`, `remove_channel_members`, `get_channel_members`), `WibechatClient(api_key=...)` for calls (`get_token(room_name=..., user_identity=..., user_name=...)` returns `.access_token` and `.server_url`; `list_participants`, `remove_participant`). The SDK is synchronous: in FastAPI call it through `run_in_threadpool`. Create each client once and reuse it. Errors: `except WibechatAPIError` (`.status_code`, `.message`); from 0.15.0 it also covers network failures (`WibechatConnectionError`, a `WibechatAPIError` with status 503). In tests raise `WibechatAPIError(status_code, message, response=None)` from the mock. |
| React / Next.js | `npm install @wibechat/react @wibechat/core` (react 2.2.0+, core 1.5.0+) | Chat: `<WibeChatProvider userLogin={login}>` with the login from your backend (never give it an `apiKey` in a browser). `ChatWindow` is a complete screen (1-to-1 conversations, channels with Join, own messages on the right, ticks, typing, reactions, files, voice messages). Or the hooks: `useConversations`, `useMessages({ with })` / `useMessages({ channel })` (returns `messages`, `sendMessage`, `sendFile`, `retry`, `editMessage`, `deleteMessage`, `addReaction`, `removeReaction`, `markRead`, `loadMore`, `refetch`; sent messages and files show at once as `pending`), `useChannels` (`isMember`, `joinChannel`, `leaveChannel`), `useTyping`, `useReadBy` (slows down by itself), `usePresence`, `useFileUrl`, `useConnectionState`, `useWibeChat` (`currentUser`, `currentUserId`). Full list with options: https://developer.wibechat.com/sdk-reference/index.md. Calls: your backend creates the token and the page shows `CallRoom` (`token`, `serverUrl` = `wss://call.wibechat.com`, `onLeave`, `onError`; it has microphone, camera, screen share, speaker and leave). `CallButton` and `useCallToken` are allowed **only with `tokenEndpoint`** pointing at your own backend (they POST `{ room, identity, name, ttl }` and expect `{ token }`); without it they would need the call key in the browser. Never use `NEXT_PUBLIC_` / `VITE_` for keys. Import `@wibechat/react/styles.css`. |
| JavaScript in the browser (Vue, Angular, Svelte, plain) | `npm install @wibechat/core` (1.5.0+) | `const client = createUserClient(login)`; `client.chat.getConversations()`, `getMessages({ with })`, `sendMessage({ type: 'direct', to, content })`, `markRead`, `getReadBy`, `setTyping`, `setPresence`, `uploadFile`, `getFileUrl`, `editMessage`, `deleteMessage`, `addReaction`, `getChannels()` (each has `is_member`), `joinChannel(name)`, `leaveChannel(name)`; `client.connectRealTime()` and `client.events.on(...)`. |
| JavaScript / Node.js (backend) | `npm install @wibechat/core` | `new WibeChatClient({ apiKey })`; `client.chat.createUser(...)`, `client.chat.getUserLogin(email)`, `client.chat.addChannelMembers(name, emails)` / `removeChannelMembers` / `getChannelMembers(name)`, `client.calls.createToken({ room, identity, name, ttl })`, `client.calls.removeParticipant(room, identity)`. |
| Flutter | `wibechat_flutter: ^0.3.0` | Chat: `WibeChatChat(email: ..., apiKey: ...)` with the login from your backend; `getConversations()`, `getMessages(withUser: ...)`, `sendDirectMessage`, `markRead`, `getReadBy`, `setTyping`, `setPresence`, `uploadFile`, `getFileUrl`, `events`, `connectionState`. Calls: `WibeChatCall(tokenProvider: backendTokenProvider(Uri.parse('<your backend>/calls/token'), headers: ...))`, then `join(room, video: true)`, `leave()`. Needs camera/microphone permissions on Android and iOS. |
| Anything else (Swift, Kotlin, Go, Java, Ruby, React Native) | REST API | `https://gateway.wibechat.com/api/gateway/` with `Authorization: Bearer <key>` on a backend, or the user sign-in below in an app. |

## A chat app must have (do not ship without these)

- **1-to-1 conversations and an inbox**, not only channels: conversation list with last message and unread count; open one with `with=<other email>`.
- **Group chat** between a few people is a direct conversation with several emails (`to` / `with` = the other emails, comma-separated in REST). Everyone in it gets the messages live.
- **Channels:** only a **member** of a channel receives its messages live. A user sees and can read public channels without being a member, but gets nothing live from them. Add users from the backend (`POST chat/channels/members/` with `{channel, emails}`, or `members` when creating the channel), or let the signed-in user join a public channel (`POST chat/channels/members/` with `{channel}`). `GET chat/channels/` with a user sign-in gives `is_member` per channel.
- **Show a sent message at once** (marked sending), confirm it when the request returns, mark it failed with a retry on error. The same for a file: show it at once as uploading. Do not show it twice when it also arrives through live updates (match by id).
- **Wrap long messages** inside the bubble (`overflow-wrap: anywhere`).
- **Ticks:** one when the send returns an id, two when read. Mark a conversation read when it is opened and when a message arrives while it is open. Read status is not pushed to the sender: ask `read-by` for the newest own message of the open conversation, and slow down: every 10 seconds for the first minute, then every 30 seconds, then every 60 seconds; stop once it is read. `read-by` has its own allowance (1,000 an hour per user), separate from other requests. In React, `useReadBy` does this already: do not add another poller.
- **Typing:** send `start` at most every few seconds while typing, `stop` after 5 seconds idle or on send; hide the other person's indicator when they stop, when their message arrives, or after 10 seconds without an update.
- **Online status:** set presence when the app opens and about once a minute; show a dot per user.
- **Files, photos, voice notes:** upload, then send `[name](uri)`. Uploaded files are private: ask for a viewable link (`chat/files/url/`) just before showing or playing, valid about a minute. Voice note = record audio in the app, upload, show an audio player.
- **Edit, delete, reactions** on messages, kept in sync from live events. `update_message` carries `edited: true` and `edit_timestamp`: show "edited". A `reaction` event carries `user_id`, not an email.
- **Message fields:** a 1-to-1 or group message has `type: "private"` and `display_recipient` is a list of `{id, email, full_name}`; a channel message has `type: "stream"` and `display_recipient` is the channel name. You *send* with `type: "direct"`. `content` is HTML with emoji as real characters: show it as HTML.
- **Connection:** show "Reconnecting..." only while live updates are really down; reconnect when the app returns to the screen or the network returns; reload the open conversation afterwards; never disable Send or Call buttons because of it.

## A calling app must have

- WibeChat connects the media. **Ringing is your app's job:** keep each call on your backend (caller, callee, room, voice/video, status: ringing, accepted, declined, cancelled, missed, ended) and push changes to both apps from your backend (server-sent events or a WebSocket).
- **Ringtone** for the callee and ringback for the caller while ringing; stop on accept, decline, cancel, or after 30 seconds (then missed).
- **Call notices** ("Call cancelled", "Call ended", "Missed call") show for 3 seconds, then disappear, worded for the person seeing them. Do not send call status as chat messages.
- Each user needs a unique call identity; the same identity joining twice drops the first connection.
- To end a call for the other person from the backend: `DELETE calls/rooms/<room>/participants/<identity>/`.

## REST API essentials

- Base URL: `https://gateway.wibechat.com/api/gateway/`
- Full machine-readable description (OpenAPI 3.1): https://developer.wibechat.com/openapi.json
- Call token: `POST calls/token/` with the call key, body `{"room": "...", "identity": "...", "name": "..."}`.
- Remove someone from a call (backend only): `DELETE calls/rooms/<room>/participants/<identity>/` with the call key (204; 404 if not in the room); `GET calls/rooms/<room>/participants/` lists who is there. Also stop issuing that user call tokens, or they can rejoin.
- Record a call (backend only, call key; optional): first switch on **Call recording** in the dashboard (Profile), or a start answers 403. `POST calls/recordings/` with `{"room": "<room>"}` (optional `"type": "audio"`) while a call is running (404 if no call, 409 if already recording) returns `recording.id`; `POST calls/recordings/<id>/stop/` stops it; `GET calls/recordings/<id>/` returns `status` (`starting`, `active`, `stopped`, `completed`, `failed`) and, once `completed`, `download_url`: an MP4 link valid for 15 minutes, so store the id and never the link; `GET calls/recordings/?room=<room>` lists; `DELETE calls/recordings/<id>/` deletes the file. SDKs: Python `wibechat>=0.16.0` `client.start_recording(room)`, `stop_recording(id)`, `get_recording(id)`, `list_recordings(room=)`, `delete_recording(id)`; JavaScript `@wibechat/core>=1.6.0` `client.calls.startRecording(room)`, `stopRecording(id)`, `getRecording(id)`, `listRecordings({ room })`, `deleteRecording(id)`. Never record from the app, and tell people they are being recorded.
- Record button in an app: the app never records with a key. Add a backend route (for example `POST /calls/recording`) taking `{"action": "start", "room", "type"}` or `{"action": "stop", "id"}` and answering `{"recording": ...}`; then use `<RecordButton room recordingEndpoint>` or `useCallRecording` (`@wibechat/react` 2.3.0+), or `WibeChatCallRecorder(endpoint)` with `start(room)` / `stop()` (`wibechat_flutter` 0.4.0+).
- **User sign-in (inside an app):** `Authorization: Bearer wbu_<base64url("email:api_key"), no padding>` where email and api_key are that user's chat login. Works for: `chat/messages/` (GET, POST), `chat/conversations/`, `chat/messages/read/`, `chat/messages/<id>/` (PATCH, DELETE), `chat/messages/<id>/reactions/`, `chat/messages/<id>/read-by/`, `chat/typing/`, `chat/presence/`, `chat/files/`, `chat/files/url/`, `chat/channels/` (GET), `chat/channels/members/` (GET; POST and DELETE with only `channel`: that user joins or leaves), `chat/users/` (GET), `chat/me/`. No `user` field is needed. Everything else needs a key on the backend.
- With the chat key on a backend, the same chat endpoints take `user=<email>` to act as that user.
- Send a 1-to-1 message: `POST chat/messages/` with `{"type": "direct", "to": "<email>", "content": "..."}` (several comma-separated emails in `to` for a group). To a channel: `{"to": "<channel>", "content": "...", "topic": "..."}`. The message you read back has `type: "private"`, not `"direct"`.
- Channel members (chat key, backend): `GET chat/channels/members/?channel=<name>`, `POST` / `DELETE chat/channels/members/` with `{"channel": "<name>", "emails": ["..."]}` (204). `POST chat/channels/` accepts `"members": ["..."]`.
- Live updates for one user: `GET events/stream/?email=<email>&user_key=<api_key>` (server-sent events, each `{"type", "payload"}`: `connected` first, then message, typing, presence, reaction, update_message, delete_message, read, channel_created, channel_deleted, and a heartbeat about every 30 seconds). The form `?api_key=<chat key>` is the organization's stream, for a backend only.
- Limit: 1,000 requests an hour per key, and per signed-in user; `read-by` has its own separate 1,000 an hour. Past a limit the answer is HTTP 429. The hour is a sliding window (the last 60 minutes), so a 429 can last up to an hour: the seconds in the message are only when the next single request is allowed. Use real-time events instead of polling.
- Errors are JSON, usually `{"detail": "..."}` (sometimes `{"error": "..."}`, or per-field messages on 400). 401 = missing/wrong key, 403 = wrong key for the service (chat key on a call endpoint or the reverse). Full table: https://developer.wibechat.com/api-reference/#errors

## When unsure

Read the matching docs page as Markdown (for example https://developer.wibechat.com/calling/index.md) instead of guessing method names or endpoints.
