<!-- https://developer.wibechat.com/calling/ -->
# Calling Integration

Add voice and video calls. WibeChat issues call tokens, runs the call server and manages rooms; the SDKs give you the call screen.

## Join a call

Your server creates a call token with the call key (`wb_call_`) for the logged-in user; the app receives only the token and the call server address and joins the call. The chat key cannot create call tokens.

**React**

Create the call token on your server with the call key, and give the page only the token. The page shows the call with `CallRoom`.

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

`CallButton` creates the token in the browser, so it needs the call key there. Use it only for a quick test on your own computer, never in an app other people use.

**Python**

`calls.py`:

```python
from wibechat import WibechatClient

client = WibechatClient()  # uses WIBECHAT_CALL_API_KEY (your wb_call_ call key)
# If your keys live in project settings (Django, for example), pass it instead:
# client = WibechatClient(api_key=settings.WIBECHAT_CALL_API_KEY)

# Generate a call token
token = client.get_token(
    room_name="standup-room",
    user_identity="alice@example.com",
    user_name="Alice",
    ttl_seconds=3600,
)

print(token.access_token)       # call token (JWT)
print(token.server_url)         # wss://call.wibechat.com
print(token.room_name)          # "standup-room"
print(token.expires_in_seconds) # 3600

# Rooms
client.create_room(name="standup-room", max_participants=10)
for room in client.list_rooms():
    print(room["name"], room["num_participants"])
```

### A call token endpoint for your app

Your web or mobile app asks your backend for a call token; the backend checks who is logged in and asks WibeChat. The endpoint returns `{"token": "...", "server_url": "..."}`, which is what `<CallRoom>` in React and `WibeChatCall` in Flutter need. Take the identity from the logged-in user, never from the request, and check here that this user may join this room. The clients come from `wibechat_clients.py` in the [Quick Start](https://developer.wibechat.com/quickstart/).

**Framework: Django**

`calls/views.py`:

```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from wibechat import WibechatAPIError

from wibechat_clients import calls

class CallTokenView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        room = str(request.data.get("room", "")).strip()
        if not room:
            return Response({"detail": "room is required."}, status=400)
        try:
            token = calls.get_token(
                room_name=room,
                user_identity=str(request.user.pk),  # from the login, never from the request
                user_name=request.user.get_username(),
            )
        except WibechatAPIError:
            return Response({"detail": "Calls are unavailable right now."}, status=503)
        return Response({"token": token.access_token, "server_url": token.server_url})
```

`rooms`:

```
from wibechat_clients import calls

# Rooms are also created when the first person joins.
room = calls.create_room(name="standup-room", max_participants=10)
rooms = calls.list_rooms()
```

**Framework: FastAPI**

`calls.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from wibechat import WibechatAPIError

from auth import current_user  # your own login dependency
from wibechat_clients import calls

router = APIRouter()

class CallTokenRequest(BaseModel):
    room: str

@router.post("/calls/token")
async def call_token(body: CallTokenRequest, user=Depends(current_user)):
    try:
        # The SDK is synchronous, so run it off the event loop.
        token = await run_in_threadpool(
            calls.get_token,
            room_name=body.room,
            user_identity=str(user.id),  # from the login, never from the request
            user_name=user.name,
        )
    except WibechatAPIError:
        raise HTTPException(503, "Calls are unavailable right now.")
    return {"token": token.access_token, "server_url": token.server_url}
```

The SDK is synchronous. Calling it through `run_in_threadpool` keeps it from blocking other requests.

`rooms`:

```
from fastapi.concurrency import run_in_threadpool

from wibechat_clients import calls

# Rooms are also created when the first person joins.
room = await run_in_threadpool(calls.create_room, name="standup-room", max_participants=10)
rooms = await run_in_threadpool(calls.list_rooms)
```

**JavaScript**

```javascript
const callClient = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY });

const token = await callClient.calls.createToken({
  room: 'standup-room',
  identity: 'alice@example.com',
  name: 'Alice',
  ttl: 3600,
});
console.log(token); // call token (a JWT string)
```

**Flutter**

Use the WibeChat Flutter package, [`wibechat_flutter`](https://pub.dev/packages/wibechat_flutter). Your backend creates the call token (see the **Python** or **REST API** tab); the package connects the app, handles the microphone, camera and speaker, shows the video, reports the call status, and recovers from network changes.

> **Keep the call key on your backend:** Do not put the `wb_call_` call key inside a mobile app. Anyone who extracts it from the app can create call tokens for any room in your organization. The app asks your backend for a token; only the backend talks to WibeChat with the key.

### Add a token endpoint to your backend

Your backend needs one endpoint the app can call, for example `POST /calls/token`. It checks who the logged-in user is and whether they may join the room, asks WibeChat for a token with the `wb_call_` call key, and returns `{"token": "...", "server_url": "wss://call.wibechat.com"}`. Take the user's identity from their login, never from the request body, so one user cannot join as another. Each user needs a unique identity: if the same identity joins a room twice, the first connection is dropped.

### Add the package

`pubspec.yaml`:

```yaml
dependencies:
  wibechat_flutter: ^0.2.0
```

### Add the permissions

Android:

`AndroidManifest.xml`:

```xml
<!-- android/app/src/main/AndroidManifest.xml, inside <manifest> -->
<uses-feature android:name="android.hardware.camera" />
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.CAMERA" />
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
<uses-permission android:name="android.permission.CHANGE_NETWORK_STATE" />
<uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />
<uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30" />
<uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
```

iOS (minimum deployment target 12.1):

`Info.plist`:

```xml
<!-- ios/Runner/Info.plist -->
<key>NSCameraUsageDescription</key>
<string>$(PRODUCT_NAME) uses your camera for video calls</string>
<key>NSMicrophoneUsageDescription</key>
<string>$(PRODUCT_NAME) uses your microphone for calls</string>
<!-- keeps the call audio running when the app is in the background -->
<key>UIBackgroundModes</key>
<array>
  <string>audio</string>
</array>
```

### Join, mute and leave

Create one `WibeChatCall` per call. Audio and video calls use the same code: an audio call leaves the camera off.

`lib/call.dart`:

```dart
import 'package:wibechat_flutter/wibechat_flutter.dart';

final call = WibeChatCall(
  // Asks YOUR backend for a call token. It sends {"room": "<room name>"}
  // and expects {"token": "...", "server_url": "wss://call.wibechat.com"}.
  tokenProvider: backendTokenProvider(
    Uri.parse('https://your-backend.example.com/calls/token'),
    headers: () async => {'Authorization': 'Bearer $loginToken'},
  ),
);

await call.join('standup-room', video: true);  // video: false for audio

await call.setMicrophoneEnabled(false);  // mute
await call.setCameraEnabled(false);      // camera off
await call.switchCamera();               // front / back
await call.setSpeakerphoneEnabled(true); // loudspeaker

await call.leave();
```

### Show the call on screen

`WibeChatCall` notifies its listeners whenever the call changes. Rebuild from `call.status`. `call.remoteVideo` is a ready widget showing the other person's camera, or `null` while their camera is off.

`lib/call_screen.dart`:

```dart
// In your call screen's State class
@override
void initState() {
  super.initState();
  call.addListener(_onCallChanged);   // rebuild when the call changes
}

void _onCallChanged() {
  if (!mounted) return;
  if (call.status == WibeChatCallStatus.ended) {
    Navigator.of(context).pop();      // call.endReason says why
    return;
  }
  setState(() {});
}

String get statusText => switch (call.status) {
      WibeChatCallStatus.connecting => 'Connecting...',
      WibeChatCallStatus.waiting => 'Ringing...',
      WibeChatCallStatus.connected => 'Connected',
      WibeChatCallStatus.reconnecting => 'Reconnecting...',  // keep the screen open
      _ => '',
    };

@override
Widget build(BuildContext context) {
  return call.remoteVideo ?? Center(child: Text(statusText));
}

@override
void dispose() {
  call.removeListener(_onCallChanged);
  call.dispose();                     // leaves the call
  super.dispose();
}
```

| Status | Meaning |
|---|---|
| `connecting` | Getting a token and connecting |
| `waiting` | In the room; nobody else is there yet, or the other person has left |
| `connected` | In the room with the other person |
| `reconnecting` | The network changed and the call is being restored. Not the end of the call |
| `ended` | The call is over. `call.endReason` is `left`, `failed`, `connectionLost` or `endedByServer` |

### Test it with a backend on your computer

While developing, your backend usually runs on your computer over plain `http`. A few things are needed for the app to reach it:

- **On a phone, use your computer's network address.** `localhost` on a phone is the phone itself. Use an address such as `http://192.168.1.20:8000`, with the phone on the same Wi-Fi, and start the backend so it listens on all addresses (for example `runserver 0.0.0.0:8000`).
- **Android blocks plain `http` by default.** For testing only, add `android:usesCleartextTraffic="true"` to the `<application>` tag in `AndroidManifest.xml`.
- **iOS blocks plain `http` by default.** For testing only, add `NSAppTransportSecurity` with `NSAllowsLocalNetworking` set to `true` in `Info.plist`.
- **In a browser, the backend must allow the app's address.** If you run the app as Flutter web, enable CORS on your backend for the address the app is served from.
- **Two users in a browser need the built app.** `flutter run -d chrome` only works in the one window it opens. To test a call between two windows, run `flutter build web` and serve the `build/web` folder.

Remove the two `http` settings once your backend is on `https`.

### What your app handles itself

- **Ringing and incoming calls.** WibeChat does not ring the other phone. Your backend sends a push notification (for example with Firebase Cloud Messaging), and the app shows the incoming call screen and joins when the user accepts.
- **Call start, duration and end.** WibeChat does not tell your backend when a user joins or leaves. If you need call length or billing, the app reports start, a regular heartbeat and end to your backend, and the backend treats a missing heartbeat as the end. Keep sending heartbeats while the status is `reconnecting`.
- **The other person leaving.** The status goes back to `waiting`. In a one-to-one call, call `leave()` then.
- **Refused permissions.** The first time the microphone or camera is turned on, the system asks the user. If they refuse, `join` or `setCameraEnabled` can throw: catch it, show a message and offer a way to open the app settings.
- **Real devices.** Test on real phones. The iOS simulator has no camera.

Network changes are handled for you. When the phone moves between Wi-Fi and mobile data the status goes to `reconnecting` and back, and if the connection is lost for good the package gets a fresh token from your backend and joins once more before ending the call.

**REST API**

```bash
# Generate a call token
curl -X POST \
  -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"room":"standup-room","identity":"alice@example.com","name":"Alice","ttl":3600}' \
  https://api.chat.zartek.in/api/gateway/calls/token/
```

## useCallToken Hook

`useCallToken` creates the token in the browser, so, like `CallButton`, it needs a `WibeChatProvider` holding your call key there. Use it only for a quick test on your own computer; in a real app, create the token on your server as shown in [Join a call](https://developer.wibechat.com/calling/).

`hooks/useCall.ts`:

```typescript
import { useCallToken, CallRoom } from '@wibechat/react';

function CustomCallUI() {
  const { token, loading, error, generateToken } = useCallToken();

  const joinCall = async () => {
    const t = await generateToken({
      room: 'standup-room',
      identity: 'alice@example.com',
      name: 'Alice',
      ttl: 3600,
    });
    // t is the call token string: pass it to CallRoom
  };

  if (token) {
    return (
      <CallRoom token={token} style={{ height: '100vh' }} />
    );
  }

  return <button onClick={joinCall} disabled={loading}>Join Call</button>;
}
```

## Room Management

Create and list call rooms with the core client, in your server code with your call key.

`components/RoomManager.tsx`:

```tsx
import { useChat } from '@wibechat/react';

function RoomManager() {
  const client = useChat();  // the provider's client: must hold a call key

  const createRoom = async () => {
    const room = await client.calls.createRoom({
      name: 'standup-room',
      max_participants: 10,
      empty_timeout: 300,  // auto-close after 5 min empty
    });
    console.log(`Created: ${room.name} (${room.sid})`);
  };

  const listRooms = async () => {
    const rooms = await client.calls.listRooms();
    rooms.forEach(r =>
      console.log(`${r.name}: ${r.num_participants} participants`)
    );
  };
}
```
