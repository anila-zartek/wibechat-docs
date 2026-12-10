# WibeChat integration rules

This project uses WibeChat for chat and/or audio and video calls.
Full documentation for AI tools: https://developer.wibechat.com/llms-full.txt
Each docs page is also available as Markdown: add `index.md` to its address, for example https://developer.wibechat.com/calling/index.md
Docs MCP server (search and read the docs from your AI tool): https://developer.wibechat.com/mcp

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
| Python (Django, FastAPI, any backend) | `pip install "wibechat>=0.14.0"` | `from wibechat import WibechatChat, WibechatClient` — `WibechatChat(api_key=...)` for chat (`create_user`, `get_user_login`, and every chat action with `user=`), `WibechatClient(api_key=...)` for calls (`get_token(room_name=..., user_identity=..., user_name=...)` returns `.access_token` and `.server_url`; `list_participants`, `remove_participant`). The SDK is synchronous: in FastAPI call it through `run_in_threadpool`. Create each client once and reuse it. |
| React / Next.js | `npm install @wibechat/react @wibechat/core` (react 2.1.0+, core 1.4.0+) | Chat: `<WibeChatProvider userLogin={login}>` with the login from your backend; `ChatWindow`, or the hooks `useConversations`, `useMessages({ with })`, `useTyping`, `useReadBy`, `usePresence`, `useFileUrl`, `useConnectionState`. Calls: your backend creates the token and the page shows `CallRoom` (`token`, `serverUrl` = `wss://call.wibechat.com`, `onLeave`). Never use `NEXT_PUBLIC_` / `VITE_` for keys; do not use `CallButton` in production (it needs the call key in the browser). Import `@wibechat/react/styles.css`. |
| JavaScript in the browser (Vue, Angular, Svelte, plain) | `npm install @wibechat/core` (1.4.0+) | `const client = createUserClient(login)`; `client.chat.getConversations()`, `getMessages({ with })`, `sendMessage({ type: 'direct', to, content })`, `markRead`, `getReadBy`, `setTyping`, `setPresence`, `uploadFile`, `getFileUrl`, `editMessage`, `deleteMessage`, `addReaction`; `client.connectRealTime()` and `client.events.on(...)`. |
| JavaScript / Node.js (backend) | `npm install @wibechat/core` | `new WibeChatClient({ apiKey })`; `client.chat.createUser(...)`, `client.chat.getUserLogin(email)`, `client.calls.createToken({ room, identity, name, ttl })`, `client.calls.removeParticipant(room, identity)`. |
| Flutter | `wibechat_flutter: ^0.3.0` | Chat: `WibeChatChat(email: ..., apiKey: ...)` with the login from your backend; `getConversations()`, `getMessages(withUser: ...)`, `sendDirectMessage`, `markRead`, `getReadBy`, `setTyping`, `setPresence`, `uploadFile`, `getFileUrl`, `events`, `connectionState`. Calls: `WibeChatCall(tokenProvider: backendTokenProvider(Uri.parse('<your backend>/calls/token'), headers: ...))`, then `join(room, video: true)`, `leave()`. Needs camera/microphone permissions on Android and iOS. |
| Anything else (Swift, Kotlin, Go, Java, Ruby, React Native) | REST API | `https://api.chat.zartek.in/api/gateway/` with `Authorization: Bearer <key>` on a backend, or the user sign-in below in an app. |

## A chat app must have (do not ship without these)

- **1-to-1 conversations and an inbox**, not only channels: conversation list with last message and unread count; open one with `with=<other email>`.
- **Show a sent message at once** (marked sending), confirm it when the request returns, mark it failed with a retry on error. Do not show it twice when it also arrives through live updates (match by id).
- **Wrap long messages** inside the bubble (`overflow-wrap: anywhere`).
- **Ticks:** one when the send returns an id, two when read. Mark a conversation read when it is opened and when a message arrives while it is open. Read status is not pushed to the sender: ask `read-by` for the newest own message every 10 seconds while the conversation is open, and stop once it is read.
- **Typing:** send `start` at most every few seconds while typing, `stop` after 5 seconds idle or on send; hide the other person's indicator after 10 seconds without an update.
- **Online status:** set presence when the app opens and about once a minute; show a dot per user.
- **Files, photos, voice notes:** upload, then send `[name](uri)`. Uploaded files are private: ask for a viewable link (`chat/files/url/`) just before showing or playing, valid about a minute. Voice note = record audio in the app, upload, show an audio player.
- **Edit, delete, reactions** on messages, kept in sync from live events.
- **Connection:** show "Reconnecting..." only while live updates are really down; reconnect when the app returns to the screen or the network returns; reload the open conversation afterwards; never disable Send or Call buttons because of it.

## A calling app must have

- WibeChat connects the media. **Ringing is your app's job:** keep each call on your backend (caller, callee, room, voice/video, status: ringing, accepted, declined, cancelled, missed, ended) and push changes to both apps from your backend (server-sent events or a WebSocket).
- **Ringtone** for the callee and ringback for the caller while ringing; stop on accept, decline, cancel, or after 30 seconds (then missed).
- **Call notices** ("Call cancelled", "Call ended", "Missed call") show for 3 seconds, then disappear, worded for the person seeing them. Do not send call status as chat messages.
- Each user needs a unique call identity; the same identity joining twice drops the first connection.
- To end a call for the other person from the backend: `DELETE calls/rooms/<room>/participants/<identity>/`.

## REST API essentials

- Base URL: `https://api.chat.zartek.in/api/gateway/`
- Full machine-readable description (OpenAPI 3.1): https://developer.wibechat.com/openapi.json
- Call token: `POST calls/token/` with the call key, body `{"room": "...", "identity": "...", "name": "..."}`.
- Remove someone from a call (backend only): `DELETE calls/rooms/<room>/participants/<identity>/` with the call key (204; 404 if not in the room); `GET calls/rooms/<room>/participants/` lists who is there. Also stop issuing that user call tokens, or they can rejoin.
- **User sign-in (inside an app):** `Authorization: Bearer wbu_<base64url("email:api_key"), no padding>` where email and api_key are that user's chat login. Works for: `chat/messages/` (GET, POST), `chat/conversations/`, `chat/messages/read/`, `chat/messages/<id>/` (PATCH, DELETE), `chat/messages/<id>/reactions/`, `chat/messages/<id>/read-by/`, `chat/typing/`, `chat/presence/`, `chat/files/`, `chat/files/url/`, `chat/channels/` (GET), `chat/users/` (GET), `chat/me/`. No `user` field is needed. Everything else needs a key on the backend.
- With the chat key on a backend, the same chat endpoints take `user=<email>` to act as that user.
- Send a 1-to-1 message: `POST chat/messages/` with `{"type": "direct", "to": "<email>", "content": "..."}`. To a channel: `{"to": "<channel>", "content": "...", "topic": "..."}`.
- Live updates for one user: `GET events/stream/?email=<email>&user_key=<api_key>` (server-sent events: message, typing, presence, reaction, update_message, delete_message, read).
- Limit: 1,000 requests an hour per key, and per signed-in user (HTTP 429 past it; use real-time events instead of polling).
- Errors are JSON, usually `{"detail": "..."}` (sometimes `{"error": "..."}`, or per-field messages on 400). 401 = missing/wrong key, 403 = wrong key for the service (chat key on a call endpoint or the reverse). Full table: https://developer.wibechat.com/api-reference/#errors

## When unsure

Read the matching docs page as Markdown (for example https://developer.wibechat.com/calling/index.md) instead of guessing method names or endpoints.
