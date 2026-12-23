<!-- https://developer.wibechat.com/migration/ -->
# Migration Guides

Move your app's chat and calls to WibeChat from Agora, Stream, Sendbird, CometChat or another provider: what each of their concepts becomes here, and the order to do the work in.

> **About the other products:** The tables below map concepts, not exact method names. Other providers change their products, so check their current documentation for the names in the version you use. Their product names belong to their owners.

## The steps of a migration

The order is the same whichever provider you come from. Your users keep working on the old provider until the last step.

### Create your WibeChat account

[Sign up](https://dashboard.wibechat.com/signup) and copy the chat key and the call key from the dashboard (Profile → API Credentials). Put them in your server's environment as `WIBECHAT_CHAT_API_KEY` and `WIBECHAT_CALL_API_KEY`. See [Authentication](https://developer.wibechat.com/authentication/).

### Move the server side

Your server already has a place where it creates tokens for your current provider. Add the WibeChat versions beside them: one endpoint that returns the logged-in user's [chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post), and one that returns a [call token](https://developer.wibechat.com/api-reference/#ep-calls-token-post). The [Quick Start](https://developer.wibechat.com/quickstart/) has both, for Python and JavaScript; any other language can use the [REST API](https://developer.wibechat.com/api-reference/).

### Create your users

Call [Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post) once for each existing user, from a script on your server, and from then on whenever someone signs up. An email that already exists answers 409 and changes nothing, so the script can be run again safely. Create the [channels](https://developer.wibechat.com/api-reference/#ep-chat-channels-post) you need and [add their members](https://developer.wibechat.com/api-reference/#ep-chat-channels-members-post).

### Move the app, one screen at a time

Replace the provider's package with WibeChat's: the [React SDK](https://developer.wibechat.com/sdk-react/), the [Flutter SDK](https://developer.wibechat.com/sdk-flutter/), the JavaScript client, or REST on other platforms. Do calls and chat separately. Calls are usually the quicker one: the app asks your server for a token and joins the room.

### Decide about old messages

WibeChat has no import tool for another provider's message history. You have three choices:

- **Start fresh.** New conversations begin in WibeChat. This is the simplest, and what most apps do for calls-first or short-lived chats.
- **Keep the old history readable.** Export it from your current provider into your own database and show it in the app as an archive above the new messages.
- **Replay it.** Your server can [send a message](https://developer.wibechat.com/api-reference/#ep-chat-messages-post) as any of your users, so a script can post the exported messages again in order. They get the time of the import, not their original time, so put the original date in the text if it matters.

### Run both, then switch

Release the new version to a small group first, behind a switch on your server. When it works, switch everyone, then cancel the old provider after the app versions that still use it are no longer in use.

## What works differently in WibeChat

Check these before you plan the work. They apply whichever provider you come from.

| Topic | How WibeChat works |
|---|---|
| Who a chat user is | Chat users are identified by **email**. If your current provider uses your own ids, keep a table of id to email on your server, or use an address you make up per user, such as `user-123@users.yourapp.com` |
| Keys | Both keys stay on your server. The app only receives a chat login for one user and a call token for one room |
| Ringing and incoming calls | WibeChat does not ring the other phone. Your server sends a push notification and the app shows the incoming call screen |
| Push notifications for messages | Sent by your own server, with your push service. Your server can follow new messages on the organization's [live event stream](https://developer.wibechat.com/api-reference/#ep-events-stream-get) |
| Packages | React, JavaScript, Flutter and Python. Other platforms use the [REST API](https://developer.wibechat.com/api-reference/) |
| Old messages | There is no import tool. See step 5 above for what is possible |

## From Agora

Agora is mostly used for voice and video. Your server builds a token from the App ID and App Certificate, and the app joins a channel with it. WibeChat works the same way, with the token created by WibeChat when your server asks.

| In Agora | In WibeChat |
|---|---|
| App ID and App Certificate | The call key (`wb_call_`). It stays on your server and is never placed in the app |
| RTC token built on your server | A [call token](https://developer.wibechat.com/api-reference/#ep-calls-token-post) your server asks WibeChat for, for one user and one room |
| Channel name | Room name |
| User ID (uid) | `identity`: your own user id, as text, plus a display `name` |
| Join a channel with the token | `<CallRoom>` in React, `WibeChatCall.join(room)` in Flutter |
| Mute audio, enable or disable video | Mute and camera controls of the call screen, or `setMicrophoneEnabled` / `setCameraEnabled` in Flutter |
| Cloud Recording | [Record a call](https://developer.wibechat.com/calling/#record-a-call): started and stopped from your server |
| Notifications about channel events | [Webhooks](https://developer.wibechat.com/realtime/#webhooks) for participants joining, leaving and the call ending |
| Agora Chat or Signaling for messages | WibeChat chat: see the Stream and Sendbird tables below for how chat concepts map |

## From Stream

Stream Chat has users, channel types and channels, and your server creates a token for each user. In WibeChat the two kinds of channel are separate things: conversations between people, and channels that people join.

| In Stream | In WibeChat |
|---|---|
| API key and API secret | The chat key (`wb_chat_`) and the call key (`wb_call_`), both on your server only |
| User token created on your server | A [chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post) for one user, handed to the app after your own login |
| Upsert users | `createUser` ([Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)), once when the user signs up |
| User id | The user's **email**. WibeChat identifies chat users by email |
| Connect the user in the app | `<WibeChatProvider userLogin>` in React, `WibeChatChat(email, apiKey)` in Flutter |
| A 1-to-1 messaging channel | A 1-to-1 conversation. There is nothing to create: send a direct message to the other person's email |
| A messaging channel with several members | A group conversation: a direct message to several emails |
| A team or livestream channel | A [channel](https://developer.wibechat.com/api-reference/#ep-chat-channels-post), public or private, that users join |
| Watching a channel for new events | Live updates for the signed-in user: see [Real-time Events](https://developer.wibechat.com/realtime/) |
| Read state, typing, reactions, threads | Read ticks, typing, reactions and replies: see [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app) |
| Stream Video calls | A call room and a [call token](https://developer.wibechat.com/api-reference/#ep-calls-token-post) |

## From Sendbird

Sendbird has group channels and open channels for chat, and direct calls and rooms for calls.

| In Sendbird | In WibeChat |
|---|---|
| Application ID and API token | The chat key (`wb_chat_`) and the call key (`wb_call_`), both on your server only |
| User ID | The user's **email**. WibeChat identifies chat users by email |
| Access token or session token for a user | A [chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post) for one user, handed to the app after your own login |
| Create a user with the Platform API | `createUser` ([Create a chat user](https://developer.wibechat.com/api-reference/#ep-chat-users-post)) |
| A distinct 1-to-1 group channel | A 1-to-1 conversation: send a direct message to the other person's email |
| A group channel with several members | A group conversation: a direct message to several emails |
| An open channel | A public [channel](https://developer.wibechat.com/api-reference/#ep-chat-channels-post) |
| Channel event handlers | Live updates for the signed-in user: see [Real-time Events](https://developer.wibechat.com/realtime/) |
| Unread counts, read receipts, typing | Unread counts, read ticks and typing: see [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app) |
| A direct call (dial and ring) | A call room and a [call token](https://developer.wibechat.com/api-reference/#ep-calls-token-post). Ringing the other phone is done by your app, with a push notification |
| A group call room | A call room with more people in it: the same token and call screen |

## From CometChat

CometChat has users, groups and conversations, and call sessions.

| In CometChat | In WibeChat |
|---|---|
| App ID, region and REST API key | The chat key (`wb_chat_`) and the call key (`wb_call_`), both on your server only |
| Auth key used inside the app | Nothing: no key is placed in the app |
| UID | The user's **email**. WibeChat identifies chat users by email |
| Auth token for a user, created on your server | A [chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post) for one user, handed to the app after your own login |
| A 1-to-1 conversation | A 1-to-1 conversation: send a direct message to the other person's email |
| A public group | A public [channel](https://developer.wibechat.com/api-reference/#ep-chat-channels-post) |
| A private group | A private channel, or a group conversation between chosen people |
| Message, typing and receipt listeners | Live updates for the signed-in user: see [Real-time Events](https://developer.wibechat.com/realtime/) |
| A call session | A call room and a [call token](https://developer.wibechat.com/api-reference/#ep-calls-token-post) |

## From another provider

Most chat and call services are built from the same parts. Find each of these in what you use today:

| Find this in your current provider | Move it to |
|---|---|
| The secret your server uses | The chat key and the call key, in your server's environment |
| How a user gets a token for the app | A [chat login](https://developer.wibechat.com/api-reference/#ep-chat-users-token-post) for chat, a [call token](https://developer.wibechat.com/api-reference/#ep-calls-token-post) for a call |
| How users are created | `createUser`, with the user's email |
| 1-to-1 and group chats | Direct messages to one or several emails |
| Rooms that many people join | [Channels](https://developer.wibechat.com/api-reference/#ep-chat-channels-post) |
| Listeners for new messages | [Real-time Events](https://developer.wibechat.com/realtime/) |
| The call or video room | A call room |
| Server notifications | [Webhooks](https://developer.wibechat.com/realtime/#webhooks) |

## Before you switch everyone

- Every existing user has a chat user in WibeChat, and new sign-ups create one.
- No WibeChat key is in the app or in browser code.
- A call works between two real phones, on Wi-Fi and on mobile data.
- Incoming calls ring through your own push notification.
- Unread counts, read ticks and typing work between two accounts.
- Files and voice notes open on both sides.
- Your server receives the [webhooks](https://developer.wibechat.com/realtime/#webhooks) it needs, for example to record how long a call lasted.
- The old provider is still running for app versions that have not updated.

To try a call and a chat screen before you start, open the [Demo Apps](https://developer.wibechat.com/demos/). For help planning a migration, write to us from the Support page of the [dashboard](https://dashboard.wibechat.com).
