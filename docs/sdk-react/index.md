<!-- https://developer.wibechat.com/sdk-react/ -->
# React SDK

Add chat and audio/video calls to a React or Next.js app with `@wibechat/react`: ready-made screens, or hooks for your own design.

| At a glance |  |
|---|---|
| Package | [`@wibechat/react`](https://www.npmjs.com/package/@wibechat/react) 2.7.0, with [`@wibechat/core`](https://www.npmjs.com/package/@wibechat/core) 1.10.0 |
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

## Set up in 5 steps

> **Your keys stay on your server:** The `wb_chat_` and `wb_call_` keys are never placed in browser code or in a `NEXT_PUBLIC_` variable. Your server uses them; the app only receives a chat login for one user and a call token for one room.

### Install the packages

`@wibechat/react` is for the browser. `@wibechat/core` is what your server uses.

<!--wb:only react-->

```bash
npm install @wibechat/react @wibechat/core
```

<!--/wb:only-->

### Put your keys on the server

Copy the chat and call keys from the dashboard (Profile → API Credentials) into `.env.local`.

`.env.local`:

```bash
# Server only: no NEXT_PUBLIC_ prefix, so Next.js never sends these to the browser.
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

### Add two server routes

One gives the logged-in user their own chat login, the other creates a call token. Both check your own login first. The full code of both routes is in the [Quick Start](https://developer.wibechat.com/quickstart/); this is the chat one:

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

Create each chat user once, when they sign up in your app, with `chat.createUser({ email, full_name })`.

### Sign the user in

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

### Show chat and calls

A complete chat screen:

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

And a call: ask your server for a token, then show `CallRoom`.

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

## Next steps

- [Quick Start](https://developer.wibechat.com/quickstart/): the same steps with every file in full, including the call token route.
- [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app): build your own chat design with the hooks.
- [Calling Integration](https://developer.wibechat.com/calling/): rooms, audio and video, and [recording a call](https://developer.wibechat.com/calling/#record-a-call).
- [SDK Reference](https://developer.wibechat.com/sdk-reference/): every component, hook, option and type.
- [Integrate with AI](https://developer.wibechat.com/ai/): a ready prompt that builds this set-up in your project with an AI coding tool.
