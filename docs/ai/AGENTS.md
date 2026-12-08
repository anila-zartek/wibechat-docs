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
- **Calls:** the app asks *your own backend* for a call token. The backend checks who is logged in and whether they may join the room, asks WibeChat for a token with the call key, and returns `{"token": "...", "server_url": "..."}`. Only the token reaches the app.
- Take the user identity for a call token from the logged-in user, never from the request body. Each user needs a unique identity: the same identity joining a room twice drops the first connection.
- Webhooks: verify the `X-WibeChat-Signature` header (`t=<unix time>,v1=<hex HMAC-SHA256 of "<t>.<raw body>" with the endpoint's signing secret>`) with a constant-time compare, and refuse requests older than 5 minutes. Use `X-WibeChat-Delivery` to ignore duplicates.

## SDKs (use these; do not invent others)

| Platform | Package | Use |
|---|---|---|
| Python (Django, FastAPI, any backend) | `pip install "wibechat>=0.11.0"` | `from wibechat import WibechatChat, WibechatClient` — `WibechatChat(api_key=...)` for chat, `WibechatClient(api_key=...)` for calls (`get_token(room_name=..., user_identity=..., user_name=...)` returns `.access_token` and `.server_url`). The SDK is synchronous: in FastAPI call it through `run_in_threadpool`. Create each client once and reuse it. |
| React / Next.js | `npm install @wibechat/react @wibechat/core` | Browser: `WibeChatProvider` with `baseUrl` = your own site and a placeholder `apiKey`, plus a server route `app/api/gateway/[...path]/route.ts` that checks the login and forwards to `https://api.chat.zartek.in/api/gateway/...` with the real chat key; `ChatWindow` for chat. Calls: a server route creates the token with `@wibechat/core` and the page shows `CallRoom` (`token`, `serverUrl` = `wss://call.wibechat.com`, `onLeave`). Never use `NEXT_PUBLIC_` for keys; do not use `CallButton` in production (it needs the call key in the browser). Import `@wibechat/react/styles.css`. |
| JavaScript / Node.js | `npm install @wibechat/core` | `new WibeChatClient({ apiKey })`; `client.chat.sendMessage(...)`, `client.calls.createToken({ room, identity, name, ttl })`. |
| Flutter (calls) | `wibechat_flutter: ^0.2.0` | `WibeChatCall(tokenProvider: backendTokenProvider(Uri.parse('<your backend>/calls/token'), headers: ...))`, then `join(room, video: true)`, `leave()`. Needs camera/microphone permissions on Android and iOS. |
| Anything else (Swift, Kotlin, Go, Java, Ruby, React Native, Flutter chat) | REST API | `https://api.chat.zartek.in/api/gateway/` with `Authorization: Bearer <key>`. |

## REST API essentials

- Base URL: `https://api.chat.zartek.in/api/gateway/`
- Full machine-readable description (OpenAPI 3.1): https://developer.wibechat.com/openapi.json
- Call token: `POST calls/token/` with the call key, body `{"room": "...", "identity": "...", "name": "..."}`.
- Remove someone from a call (backend only): `DELETE calls/rooms/<room>/participants/<identity>/` with the call key (204; 404 if not in the room); `GET calls/rooms/<room>/participants/` lists who is there. Also stop issuing that user call tokens, or they can rejoin.
- Send a message: `POST chat/messages/` with the chat key, body `{"to": "<channel>", "content": "...", "topic": "..."}`.
- Limit: 1,000 requests an hour per key (HTTP 429 past it; use real-time events instead of polling).
- Errors are JSON, usually `{"detail": "..."}` (sometimes `{"error": "..."}`, or per-field messages on 400). 401 = missing/wrong key, 403 = wrong key for the service (chat key on a call endpoint or the reverse). Full table: https://developer.wibechat.com/api-reference/#errors

## When unsure

Read the matching docs page as Markdown (for example https://developer.wibechat.com/calling/index.md) instead of guessing method names or endpoints.
