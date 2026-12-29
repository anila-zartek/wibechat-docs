<!-- https://developer.wibechat.com/sdk-react/ -->
# React SDK

Add chat and audio/video calls to a React or Next.js app with `@wibechat/react`: ready-made screens, or hooks for your own design.

| At a glance |  |
|---|---|
| Package | [`@wibechat/react`](https://www.npmjs.com/package/@wibechat/react) 3.1.0, with [`@wibechat/core`](https://www.npmjs.com/package/@wibechat/core) 1.10.0 |
| Works with | React 18 and 19. The examples use Next.js (App Router); any React set-up with a server works the same way. |
| Language | TypeScript types included |
| Features | Chat, audio calls, video calls, screen share, call recording |
| You also need | A WibeChat account with its keys, and a server of your own (Next.js route handlers are enough) |

## What you get

| Part | What it does |
|---|---|
| `<ChatWindow>` | A complete chat screen: 1-to-1 conversations, channels, unread counts, read ticks, typing, reactions, files and voice messages |
| `<CallRoom>` | A complete call screen: microphone, camera, screen share, speaker and leave |
| `<CallButton>`, `<RecordButton>` | Start a call, and record one |
| Call errors in the dashboard | When a call cannot connect, the microphone or camera is refused, or the connection is lost, the package tells WibeChat. You see it in the dashboard under Usage, Audio or Video, Error Logs, with a plain explanation. Nothing is sent for a call that goes well; switch it off with `reportErrors={false}` |
| Smaller components | `<ConversationList>`, `<ChannelList>`, `<MessageList>`, `<MessageInput>` and others, to build your own layout |
| Hooks | `useMessages`, `useConversations`, `useContacts`, `useTyping`, `usePresence`, `useCallToken` and others, for a fully custom design |

Every component, hook and option is listed in the [SDK Reference](https://developer.wibechat.com/sdk-reference/).

## Integrate step by step

Pick what you are adding. The steps below change to match, and the numbers stay in order. Each step is marked **Backend** or **React app**, so you can see where the code goes: Backend steps run on your server and hold the keys, React app steps run in the browser and never do. The examples use Next.js; with another React set-up, put the server routes on your own backend (see the [JavaScript SDK](https://developer.wibechat.com/sdk-javascript/) or [Python SDK](https://developer.wibechat.com/sdk-python/) page).

> **Your keys stay on your server:** The `wb_chat_` and `wb_call_` keys are never placed in browser code or in a `NEXT_PUBLIC_` variable. Your server uses them; the app only receives a chat login for one user and a call token for one room.

### Get your keys Backend

In the [dashboard](https://dashboard.wibechat.com), open Profile, then API Credentials, and copy:

- the **chat key**, which starts with `wb_chat_`
- the **call key**, which starts with `wb_call_`

Save them on the server side, in `.env.local`. No `NEXT_PUBLIC_` prefix, so Next.js never sends them to the browser. The React components never take a `wb_chat_` or `wb_call_` key.

`.env.local`:

```bash
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
```

`.env.local`:

```bash
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

### Install the packages Backend + React app

`@wibechat/react` is for the browser. `@wibechat/core` is what your server uses. The same two packages cover chat and calls.

<!--wb:only react-->

```bash
npm install @wibechat/react @wibechat/core
```

<!--/wb:only-->

### Create your users in chat Backend

On your server, make one chat client with the chat key, and create each user once, when they sign up in your app.

<!--wb:only javascript node-->

`lib/wibechat.ts`:

```typescript
import { WibeChatClient } from '@wibechat/core';

// Server only. Created once, with your chat key.
export const chat = new WibeChatClient({ apiKey: process.env.WIBECHAT_CHAT_API_KEY! }).chat;

// Call this once when someone signs up in your app.
export async function createChatUser(user: { email: string; name: string }) {
  await chat.createUser({ email: user.email, full_name: user.name });
}
```

<!--/wb:only-->

### Add the chat login route Backend

The browser asks this route for the logged-in user's own chat login. It checks your own login first.

`app/api/chat/login/route.ts`:

```typescript
import { chat } from '@/lib/wibechat';
import { getCurrentUser } from '@/lib/auth'; // your own login check

export const dynamic = 'force-dynamic';

// The browser asks this route for the logged-in user's own chat login.
export async function GET(req: Request) {
  const user = await getCurrentUser(req);
  if (!user) return Response.json({ detail: 'Log in first.' }, { status: 401 });

  // The email comes from the login, never from the request.
  const login = await chat.getUserLogin(user.email);
  return Response.json({ email: login.email, api_key: login.api_key });
}
```

### Add the call token route Backend

The browser asks this route for a call token for one room. It checks your own login first, and the call key stays on the server.

<!--wb:only javascript node-->

`app/api/calls/token/route.ts`:

```typescript
import { WibeChatClient } from '@wibechat/core';
import { getCurrentUser } from '@/lib/auth'; // your own login check

// Created once, on the server, with your call key.
const wibechat = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY! });

export async function POST(req: Request) {
  const user = await getCurrentUser(req);
  if (!user) return Response.json({ detail: 'Log in first.' }, { status: 401 });

  const { room } = await req.json();
  if (!room) return Response.json({ detail: 'room is required.' }, { status: 400 });
  // Check here that this user may join this room.

  const token = await wibechat.calls.createToken({
    room,
    identity: String(user.id), // from the login, never from the request
    name: user.name,
  });
  return Response.json({ token, serverUrl: 'wss://call.wibechat.com' });
}
```

<!--/wb:only-->

### Sign the user in React app

Fetch the chat login from your route and give it to `WibeChatProvider`. It connects live updates and shows the user as online.

<!--wb:only react-->

`components/WibeChat.tsx`:

```tsx
'use client';

import { useEffect, useState } from 'react';
import { WibeChatProvider } from '@wibechat/react';
import '@wibechat/react/styles.css';

type ChatLogin = { email: string; api_key: string };

// Put this around the screens that use chat. It needs a logged-in user.
export default function WibeChat({ children }: { children: React.ReactNode }) {
  const [login, setLogin] = useState<ChatLogin | null>(null);

  useEffect(() => {
    fetch('/api/chat/login')
      .then((res) => (res.ok ? res.json() : null))
      .then(setLogin);
  }, []);

  if (!login) return null; // loading, or not logged in
  return <WibeChatProvider userLogin={login}>{children}</WibeChatProvider>;
}
```

<!--/wb:only-->

### Show the chat React app

A complete chat screen. For your own design, use the hooks listed under [Every hook and component](https://developer.wibechat.com/sdk-react/#sdk-react-functions).

<!--wb:only react-->

`app/chat/page.tsx`:

```tsx
'use client';

import { ChatWindow } from '@wibechat/react';
import WibeChat from '@/components/WibeChat';

export default function ChatPage() {
  return (
    <WibeChat>
      <ChatWindow height="100vh" />
    </WibeChat>
  );
}
```

<!--/wb:only-->

### Show the call React app

Ask your server for a token, then show `CallRoom`: a complete call screen with microphone, camera, screen share and leave buttons. Calls do not need `WibeChatProvider`; add `import '@wibechat/react/styles.css'` once in your app.

<!--wb:only react-->

`components/Call.tsx`:

```tsx
'use client';

import { useState } from 'react';
import { CallRoom } from '@wibechat/react';

export default function Call({ room }: { room: string }) {
  const [call, setCall] = useState<{ token: string; serverUrl: string } | null>(null);
  const [error, setError] = useState('');

  async function join() {
    setError('');
    // Ask YOUR server for a call token; the call key stays there.
    const res = await fetch('/api/calls/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ room }),
    });
    if (!res.ok) return setError('Could not start the call. Try again.');
    setCall(await res.json());
  }

  if (call) {
    return (
      <CallRoom
        token={call.token}
        serverUrl={call.serverUrl}
        style={{ height: '100vh' }}
        onLeave={() => setCall(null)}
        onError={(error) => setError(error.message)}
      />
    );
  }
  return (
    <div>
      <button onClick={join}>Join call</button>
      {error && <p>{error}</p>}
    </div>
  );
}
```

<!--/wb:only-->

### Ring the other person Backend + React app

WibeChat connects the call; it does not ring the other person. Your app does that:

- The caller's page asks your server to start a call. Your server picks a room name and tells the other person, for example with a web push notification or your own live connection, with the room name in it.
- The other person's page shows your incoming-call screen. On Accept it shows `<Call room={roomName} />` with the same room name; the caller joins the same room.
- With chat as well, you can send the room name as a chat message and show a Join button in the conversation.

### Test it

- Log in as two users in two browsers. Send a message from one: it appears in the other without refreshing.
- Join the same room from two browsers or devices. You hear and see each other, and mute and camera work. The browser asks for the microphone and camera; calls need `https` or `localhost`.
- Open the browser's network tab and search for `wb_`: no key may appear in any request or file sent to the browser.
- Open the dashboard: the chat users and messages are counted under Usage, and the call shows under Usage, Audio or Video, Sessions.

## Every hook and component

Grouped the same way as the [API Reference](https://developer.wibechat.com/api-reference/). All of them work inside `<WibeChatProvider>`. Anything not listed as a hook is on the client itself: `const client = useWibeChat()` gives you every function of the [JavaScript SDK](https://developer.wibechat.com/sdk-javascript/), for example `client.chat.updateProfile(...)`.

### Set-up

The provider and the client.

| Hook or component | What it gives you |
|---|---|
| `<WibeChatProvider userLogin={login}>` | Signs one user in and opens the live connection for everything inside it |
| `useWibeChat()` | The client, for any function without its own hook |
| `useConnectionState()`, `<ConnectionBanner />` | The live connection's state, and a ready notice when it drops |

### Users

People in your chat. REST: [Users endpoints](https://developer.wibechat.com/api-reference/#api-chat-users).

| Hook or component | What it gives you |
|---|---|
| `useUsers()` | `users`, `loading`, `error`, `refetch` |
| `<UserList />` | A ready list of users |
| `useBlockedUsers()` | `blocked`, `isBlocked(email)`, `block(email)`, `unblock(email)` |
| `useWibeChat().chat` | `getMe()`, `updateProfile({ fullName })`, `setAvatar(file)`, `removeAvatar()`, `deactivateAccount()`, `deleteAccount()` |

### Messages

One conversation or channel. REST: [Messages endpoints](https://developer.wibechat.com/api-reference/#api-chat-messages).

| Hook or component | What it gives you |
|---|---|
| `useMessages({ with })` or `useMessages({ channel })` | `messages`, `sendMessage(content)`, `sendFile(file)`, `editMessage`, `deleteMessage`, `addReaction`, `removeReaction`, `markRead`, `loadMore`, `hasMore`. New messages arrive by themselves |
| `useTyping({ with })` | `typingUsers`, `notifyTyping()`, `stopTyping()` |
| `useReadBy(messageId)` | `readBy`, `isRead` (read ticks) |
| `<ChatWindow />` | A complete chat screen: list, messages and input |
| `<MessageList />`, `<MessageBubble />`, `<MessageInput />`, `<TypingIndicator />` | The parts of the chat screen, to arrange yourself |

### Conversations and contacts

The chats screen. REST: [Conversations and contacts endpoints](https://developer.wibechat.com/api-reference/#api-chat-conversations).

| Hook or component | What it gives you |
|---|---|
| `useConversations()` | `conversations`, `totalUnread`, `refetch` |
| `useContacts({ search })` | `contacts`, `totalUnread`, `pin(email)`, `unpin(email)` |
| `<ConversationList />` | A ready chats list with unread counts |
| `useWibeChat().chat.clearConversation({ with })` | Hide a whole 1-to-1 chat for this user only |

### Reply threads

Replies under one message. REST: [Reply threads endpoints](https://developer.wibechat.com/api-reference/#api-chat-replies).

| Hook or component | What it gives you |
|---|---|
| `useReplies(messageId)` | `replies`, `replyCount`, `sendReply(content)`, `deleteReply`, `addReaction`, `removeReaction`, `loadOlder`, `hasOlder` |

### Channels

Group chats by topic. REST: [Channels endpoints](https://developer.wibechat.com/api-reference/#api-chat-channels).

| Hook or component | What it gives you |
|---|---|
| `useChannels()` | `channels`, `joinChannel(name)`, `leaveChannel(name)` |
| `<ChannelList />` | A ready list of channels |

### Files and presence

Pictures, voice notes, documents, and who is online. REST: [Files and presence endpoints](https://developer.wibechat.com/api-reference/#api-chat-files).

| Hook or component | What it gives you |
|---|---|
| `useMessages().sendFile(file)` | Upload a file and send it in one step |
| `useFileUrl(uri)` | `url`: a short-lived link that shows an uploaded picture or file |
| `usePresence()` | `presences`: who is online |

### Moderation

What the user sees when a rule or a ban stops a message. Setting the rules is done in the dashboard or from your server. REST: [Moderation endpoints](https://developer.wibechat.com/api-reference/#api-chat-moderation).

| Hook or component | What it gives you |
|---|---|
| `useModerationStatus()` | `canSend`, `restriction`, `warnings`: show a notice and switch the input off for a banned user |
| `MessageBlockedError`, `SendingRestrictedError` | Thrown by `sendMessage` when a rule blocked the message or the sender is banned. Import from `@wibechat/core` |

### Calls and recordings

Audio and video calls. REST: [Calls and recordings endpoints](https://developer.wibechat.com/api-reference/#api-calling).

| Hook or component | What it gives you |
|---|---|
| `useCallToken({ tokenEndpoint })` | `generateToken({ room })`, `token`: asks your server for a call token |
| `<CallRoom />` | The call screen: video, microphone, camera and hang-up |
| `<CallButton />` | A ready button that starts a call |
| `useCallParticipants(room)` | `participants`, `removeParticipant(identity)`, through your server |
| `useCallRecording({ room, recordingEndpoint })`, `<RecordButton />` | `isRecording`, `start()`, `stop()`, through your server |

## Next steps

- [Quick Start](https://developer.wibechat.com/quickstart/): the same steps with every file in full, including the call token route.
- [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app): build your own chat design with the hooks.
- [Calling Integration](https://developer.wibechat.com/calling/): rooms, audio and video, and [recording a call](https://developer.wibechat.com/calling/#record-a-call).
- [SDK Reference](https://developer.wibechat.com/sdk-reference/): every component, hook, option and type.
- [Integrate with AI](https://developer.wibechat.com/ai/): a ready prompt that builds this set-up in your project with an AI coding tool.
