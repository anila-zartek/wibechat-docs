<!-- https://developer.wibechat.com/faq/ -->
# Developer FAQ

Short answers to the questions developers ask most: API keys, SDKs, login, webhooks and errors.

## API keys

### Where do I find my API keys?

In the [dashboard](https://dashboard.wibechat.com), under **Profile → API Credentials**. They are also shown once at the end of sign-up, with a **Download keys** button.

### What is the difference between the chat key and the call key?

The chat key starts with `wb_chat_` and works on the chat and events endpoints. The call key starts with `wb_call_` and works on the calls endpoints, for audio and video. You get a key only for the services your organization has. A key used on the other service answers `403`. See [Authentication](https://developer.wibechat.com/authentication/).

### Can I put a key in my mobile app or website code?

No. Both keys are secrets and stay on your server. The app gets only what it needs for one person: that user's own chat login, and a call token for one room. Anything in an app or in browser code can be read by its users.

### What should I name the keys in my server's environment?

This documentation and the packages use `WIBECHAT_CHAT_API_KEY` and `WIBECHAT_CALL_API_KEY`. **Download keys** gives you a file with these two lines.

### What happens when I regenerate a key?

The old key stops working at once and answers `401` "Invalid or inactive API key." Put the new key on your server straight away. Regenerate a key when it may have leaked. You do this under **Profile → API Credentials**.

### Can I switch a key off without changing it?

Yes. Under **Profile → API Credentials**, **Disable** blocks a key and **Enable** turns the same key back on. While it is disabled, requests answer `401`.

### I lost my key. Can I get it back?

Yes. Your current keys are always shown in the dashboard under **Profile → API Credentials**.

### Is there a separate test key?

No, there is no test mode: every key is a real key. To keep testing apart from your live app, create a second project with **New project** in the project menu at the top of the [dashboard](https://dashboard.wibechat.com). Each project has its own keys, users and usage.

### I have older keys that start with wb_audio_ or wb_video_. Do they still work?

Yes, they keep working on the calls endpoints. New work should use the `wb_call_` key.

## SDKs

### Which packages are there?

- **React and Next.js:** `@wibechat/react`. See the [React SDK](https://developer.wibechat.com/sdk-react/) page.
- **JavaScript and TypeScript,** in the browser or on a Node.js server: `@wibechat/core`.
- **Flutter:** `wibechat_flutter`. See the [Flutter SDK](https://developer.wibechat.com/sdk-flutter/) page.
- **Python servers:** `wibechat`.

Every method is listed in the [SDK Reference](https://developer.wibechat.com/sdk-reference/).

### Is there a package for React Native, Swift or Kotlin?

Not yet. On these platforms, call the [REST API](https://developer.wibechat.com/api-reference/): the app signs in with the user's own chat login, and your server creates call tokens in the same way.

### My server is written in PHP, Java, Go, Ruby or C#. Can I use WibeChat?

Yes. Everything the packages do is a plain HTTPS request with your key in the `Authorization: Bearer` header. Use the [REST API](https://developer.wibechat.com/api-reference/) from any language.

### Do I need a server of my own?

Yes, a small one. Your keys must stay on a server, so you need at least two routes: one that returns the logged-in user's chat login, and one that returns a call token. The [Quick Start](https://developer.wibechat.com/quickstart/) has both. In Next.js, route handlers are enough.

### Which version should I use?

The latest. The current version numbers are on the [React SDK](https://developer.wibechat.com/sdk-react/) and [Flutter SDK](https://developer.wibechat.com/sdk-flutter/) pages, and every release is listed in the [Changelog](https://developer.wibechat.com/changelog/).

### The Python package is not async. How do I use it in FastAPI?

The Python package is synchronous. Inside an `async def` endpoint, run each call through `run_in_threadpool`, for example `await run_in_threadpool(chat.get_streams)`.

### Can an AI coding tool do the integration for me?

Yes. [Integrate with AI](https://developer.wibechat.com/ai/) builds a prompt for your stack that you paste into your AI tool.

### Can I try it before writing code?

Yes. The [Demo Apps](https://developer.wibechat.com/demos/) are simulated chat and calls you can click through, and the [Interactive Playground](https://developer.wibechat.com/playground/) sends real requests with your own keys.

## Login

### How do my app's users log in to chat?

They do not log in to WibeChat themselves. Your app keeps its own login. Then:

1. When someone signs up in your app, your server calls [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post) once.
2. When they open the app, your server calls [Get a user's chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post) and passes the result to the app.
3. The app signs in to chat with it.

See [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app).

### Do my users need a WibeChat account or password?

No. Only you, the developer, have a WibeChat dashboard account. Your users are chat users of your organization, created by your server. If you leave out `password` when you create a user, WibeChat makes one and the login needs only the email.

### How does a user join a call?

Your server asks for a [call token](https://developer.wibechat.com/api-reference/#ep-calls-token-post) for that user and room, and the app joins with it. No chat login is needed for a call.

### How long does a call token last?

One hour by default. Set `ttl`, in seconds, from 60 to 86400 (24 hours). The token is only needed to join: use a short one, and create a new one each time a user joins.

### A user deleted their account in my app. What do I do?

Call [Deactivate a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-delete) from your server, and stop giving them call tokens.

### I forgot my dashboard password.

Click **Forgot Password?** on the [login page](https://dashboard.wibechat.com) and follow the email. If you signed up with Google, sign in with Google instead.

### The dashboard says my session has expired.

Dashboard sessions end after a while, for safety. Sign in again; nothing is lost. This does not affect your API keys or your app.

### How do I give someone else access to one project?

In the project menu at the top of the [dashboard](https://dashboard.wibechat.com), use **Add owner login** on that project and give the person an email and a password. They see only that project.

## Webhooks

### Which events can I receive?

Five today: `call.participant_joined`, `call.participant_left`, `call.ended`, `invoice.created` and `invoice.paid`. See the [Webhooks Guide](https://developer.wibechat.com/webhooks-guide/) for sample data.

### Is there a webhook for new chat messages?

Not yet. To follow new messages from your server, use the organization's [live event stream](https://developer.wibechat.com/api-reference/#ep-events-stream-get). In an app, use [Real-time Events](https://developer.wibechat.com/realtime/).

### My signature check fails. Why?

Almost always because the body was changed before signing. Sign the **raw body**, the exact bytes received, not a body that was parsed and written out again. Also check that the secret belongs to this endpoint (each endpoint has its own, starting with `whsec_`), and that your server's clock is right: requests older than 5 minutes should be refused.

### Can I test webhooks on my own computer?

The address must be a public `https://` one, so `localhost` is refused. Use a tunnel that gives your computer a public `https://` address, add that address as an endpoint, and click **Send test event**.

### What happens when my server is down?

The event is sent again after 1 minute, 5 minutes and 30 minutes: 4 attempts in total. After that it is marked failed and not sent again. **Recent deliveries** in the dashboard shows what was sent.

### I received the same event twice.

That is a retry: your server did not answer with a `2xx` status within 8 seconds the first time. The `X-WibeChat-Delivery` header is the same on every retry, so store the ids you have handled and skip a repeat.

### How many endpoints can I have?

Up to 5 for each organization, each with its own events and its own signing secret.

## Errors

### I get 401 "Authentication credentials were not provided."

No key reached the API. Send the header `Authorization: Bearer wb_chat_…` or `wb_call_…`, with the word `Bearer` and one space before the key.

### I get 401 "Invalid or inactive API key."

The key is wrong, was regenerated, or is disabled. Copy the current key from **Profile → API Credentials** and check that it is enabled. Check for a missing character or a space at the end.

### I get 402 and calls and chat have stopped.

An invoice is unpaid past its due date, so the keys are paused. Pay it on the Billing page of the [dashboard](https://dashboard.wibechat.com); the keys are turned back on after the payment.

### I get 403 "You do not have permission to perform this action."

The key is for the other service: a chat key on a calls endpoint, or a call key on a chat endpoint. It can also mean the service is not switched on for your organization.

### I get 409 when I create a chat user.

That email already has a chat user, and nothing was changed. Treat it as success and carry on.

### I get 429 "Request was throttled."

The key, or the signed-in user, made more than 1,000 requests in the last hour. Wait and retry. This usually means the app asks for the same list again and again: use [Real-time Events](https://developer.wibechat.com/realtime/) instead. See [Rate limits](https://developer.wibechat.com/api-reference/#rate-limits).

### I get 503 "Your chat workspace is still being set up."

You signed up a moment ago. Chat is ready within about a minute; retry then. `GET /api/gateway/org/` shows `"chat_ready": true` when it is.

### My file upload fails with 413.

The file is larger than 100 MB. Send a smaller file.

### Is WibeChat down?

Check [System Status](https://developer.wibechat.com/status/): it shows whether chat, calls and the API are working right now, and every problem in the last 90 days.

### Where can I see why a call failed?

In the [dashboard](https://dashboard.wibechat.com): Usage, then Audio or Video, then Error Logs. It lists each time a person was disconnected for a reason other than hanging up, and each problem the app itself reported: the call could not connect, the microphone or camera was not allowed, the connection was lost. Every row has a plain explanation and what to do. The app-side problems need `@wibechat/react` 2.5.0, `@wibechat/core` 1.8.0 or `wibechat_flutter` 0.8.0 or later. With your own call screen in JavaScript, call `reportCallError(token, { code, message })` from `@wibechat/core`.

### My error is not in this list.

The [Errors](https://developer.wibechat.com/api-reference/#errors) table lists every message the API returns, with what to do. If you are still stuck, write to us from the Support page of the [dashboard](https://dashboard.wibechat.com), with the request you sent and the full answer you got. Leave your key out of the message.
