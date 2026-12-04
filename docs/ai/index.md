<!-- https://developer.wibechat.com/ai/ -->
# Build with AI

Use Claude, ChatGPT, Cursor, GitHub Copilot or any AI coding tool to add WibeChat to your project. Give it the docs, add our rules file, and start from a ready prompt.

## Give your AI the docs

Paste one of these links into your AI tool, or tell it to read them before it writes code.

| Link | What it is |
|---|---|
| [`developer.wibechat.com/llms-full.txt`](https://developer.wibechat.com/llms-full.txt) | All of the documentation in one plain-text file. The best single link to give an AI. |
| [`developer.wibechat.com/llms.txt`](https://developer.wibechat.com/llms.txt) | A short index of the pages, for tools that read one page at a time. |
| `developer.wibechat.com/<page>/index.md` | Any page as Markdown, for example [`/calling/index.md`](https://developer.wibechat.com/calling/index.md). |

Every page also has **Copy for AI**, **Open in ChatGPT** and **Open in Claude** buttons under its title.

## Add WibeChat rules to your project

A rules file tells your AI tool how to use WibeChat correctly every time: which key to use, to keep keys on the server, which SDK calls exist. Save it where your tool looks for it.

| Tool | Save the file as |
|---|---|
| Claude Code | `CLAUDE.md` in your project (or add a line `@AGENTS.md` to it) |
| Cursor | `.cursor/rules/wibechat.mdc` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| OpenAI Codex, Windsurf, Gemini CLI and others | `AGENTS.md` in your project |

Download: [`AGENTS.md`](https://developer.wibechat.com/ai/AGENTS.md) · [`wibechat.mdc`](https://developer.wibechat.com/ai/wibechat.mdc) (Cursor). Or from your project folder:

```bash
# Codex, Windsurf, Gemini CLI and others
curl -o AGENTS.md https://developer.wibechat.com/ai/AGENTS.md

# Cursor
mkdir -p .cursor/rules && curl -o .cursor/rules/wibechat.mdc https://developer.wibechat.com/ai/wibechat.mdc

# Claude Code
curl -o AGENTS.md https://developer.wibechat.com/ai/AGENTS.md && echo "@AGENTS.md" >> CLAUDE.md

# GitHub Copilot
mkdir -p .github && curl -o .github/copilot-instructions.md https://developer.wibechat.com/ai/AGENTS.md
```

> **If you already have a rules file:** Add the contents of `AGENTS.md` to it instead of replacing it.

## Ready prompts

Copy a prompt into your AI tool and change the parts that differ in your project. Each prompt asks the AI to read the right page first, so it uses real method names instead of guessing.

### Calls: Flutter app with a Django backend

```text
Add WibeChat audio and video calls to my project. My backend is Django (Django REST Framework) and my app is Flutter.
First read https://developer.wibechat.com/calling/index.md and https://developer.wibechat.com/quickstart/index.md (Python tab, Django).

Backend:
- Install `wibechat>=0.11.0`. Read the call key from the environment variable WIBECHAT_CALL_API_KEY (add it to .env and .env.example; never hard-code it).
- Create one WibechatClient(api_key=...) and reuse it.
- Add POST /calls/token for logged-in users only. Take the identity from request.user (never from the request body), check that the user may join the room, call get_token(room_name=..., user_identity=..., user_name=...) and return {"token": token.access_token, "server_url": token.server_url}. Return 503 on WibechatAPIError.
- Add a test for the endpoint (logged-out user gets 401, logged-in user gets a token; mock the SDK).

Flutter:
- Add wibechat_flutter ^0.2.0 and the Android and iOS camera/microphone permissions from the docs.
- Use WibeChatCall with backendTokenProvider pointing at my /calls/token endpoint and my login token in the headers.
- Build a call screen: join, mute, camera on/off, switch camera, speaker, leave, and show call.status and call.remoteVideo.
- The call key must never be in the Flutter app.

Show me every file you change and how to test a call between two devices.
```

### Calls: React or Next.js web app

```text
Add WibeChat video calls to my React (Next.js) app. Read https://developer.wibechat.com/calling/index.md first.

- Keep the call key (WIBECHAT_CALL_API_KEY, starts with wb_call_) on the server. Do not use a NEXT_PUBLIC_ variable for it.
- Add a server route POST /api/calls/token that checks the logged-in user, creates a call token with @wibechat/core (new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY }).calls.createToken({ room, identity, name })) using the user's own id as identity, and returns { token, serverUrl: "wss://call.wibechat.com" }.
- In the page, install @wibechat/react, import '@wibechat/react/styles.css', fetch a token from my route and show <CallRoom token={...} serverUrl={...} onLeave={...} />.
- Add a "Join call" button and a simple error message if the token request fails.

List the files you change and how to test it with two browser windows.
```

### Chat: send and show messages from my backend

```text
Add WibeChat chat to my Python backend (tell me if you need Django or FastAPI details). Read https://developer.wibechat.com/chat/index.md and https://developer.wibechat.com/realtime/index.md first.

- Install wibechat>=0.11.0 and read the chat key from WIBECHAT_CHAT_API_KEY (never hard-code it).
- Create one WibechatChat(api_key=...) and reuse it. In FastAPI, call it through run_in_threadpool.
- Add endpoints for logged-in users: list channels, list messages in a channel, and send a message.
- Use real-time events for new messages instead of polling (the API allows 1,000 requests an hour per key).
- Handle errors as documented at https://developer.wibechat.com/api-reference/#errors.

Show the changed files and a curl command to test each endpoint.
```

### Webhooks: receive call and invoice events

```text
Add a WibeChat webhook receiver to my backend. Read https://developer.wibechat.com/realtime/index.md (Webhooks) first.

- Add POST /webhooks/wibechat. Read the raw request body before parsing JSON.
- Verify X-WibeChat-Signature: it looks like t=<unix time>,v1=<hex>; v1 is HMAC-SHA256 of "<t>.<raw body>" with my signing secret from the environment variable WIBECHAT_WEBHOOK_SECRET. Use a constant-time compare and refuse requests older than 5 minutes (return 400).
- Ignore duplicates using X-WibeChat-Delivery.
- Handle call.ended (save the call length) and invoice.paid (mark the invoice paid); answer 200 quickly and do slow work in the background.
- Add tests for a valid signature, a wrong signature and an old timestamp.
```

### Fix a WibeChat error

```text
My WibeChat request fails. Here is the request (without the key) and the full response:

<paste the request and the response here>

Read https://developer.wibechat.com/api-reference/index.md (Errors) and https://developer.wibechat.com/authentication/index.md, then tell me the cause and the fix. Remember: the chat key (wb_chat_) is only for chat and events, the call key (wb_call_) only for calls, and both are sent as Authorization: Bearer <key>.
```

> **Check what the AI wrote:** Before you ship, check that no `wb_chat_` or `wb_call_` key is in your app or in git, and that call tokens are made on your backend for the logged-in user.
