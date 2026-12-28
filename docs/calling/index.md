<!-- https://developer.wibechat.com/calling/ -->
# Calling Integration

Add voice and video calls. WibeChat issues call tokens, runs the call server and manages rooms; the SDKs give you the call screen.

## Join a call

Your server creates a call token with the call key (`wb_call_`) for the logged-in user; the app receives only the token and the call server address and joins the call. The chat key cannot create call tokens.

<!--wb:only react-->

**React**

Create the call token on your server with the call key, and give the page only the token. The page shows the call with `CallRoom`: a complete call screen with the other people's video, and microphone, camera, screen share, speaker and leave buttons.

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

`CallRoom` options:

| Prop | Default | Description |
|---|---|---|
| `token` | required | The call token for this participant, from your server |
| `serverUrl` | the WibeChat call server | Call server address |
| `video` | `true` | Start with the camera on; `false` for a voice call |
| `audio` | `true` | Start with the microphone on |
| `showScreenShare` | `true` | Show the "Share screen" button |
| `showChat` | `false` | Show the in-call "Chat" button. That chat exists only inside the call: it is not WibeChat chat and nothing is saved |
| `onLeave` |  | Called when the user leaves or the call ends |
| `onError` |  | `(error: Error) => void`: the call could not connect, or the microphone, camera or screen share could not be used |
| `reportErrors` | `true` | Tell WibeChat when the call goes wrong, so it shows in the dashboard under Usage, Error Logs. Nothing is sent for a call that goes well |
| `style`, `className` |  | Give the room a height, for example `{ height: '100vh' }` |

The "Speaker" button turns the other people's sound off and on for this user only; the call stays connected. It is always shown.

Instead of your own button and `fetch`, you can use `CallButton`. Give it `tokenEndpoint`, the address of your own token route: it POSTs `{ room, identity, name, ttl }` as JSON and expects `{ token }`. Your route still takes the identity from the login, not from this request.

`components/Call.tsx`:

```tsx
<CallButton
  room={room}
  identity={user.email}
  tokenEndpoint="/api/calls/token"
  onTokenGenerated={(token, serverUrl) => setCall({ token, serverUrl })}
/>
```

Use `CallButton` and `useCallToken` **only with `tokenEndpoint`** in a user's app. Without it they make the token with the provider's own key, which would mean your call key is in the browser.

<!--/wb:only-->

<!--wb:only python-->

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

From `wibechat` 0.15.0, `except WibechatAPIError` also covers network failures: when WibeChat cannot be reached or does not answer in time, the SDK raises `WibechatConnectionError`, which is a `WibechatAPIError` with `status_code` 503. Older versions raised a plain `requests.ConnectionError` or `requests.Timeout` there. In tests, raise `WibechatAPIError(status_code, message)` from your mock. See [SDK Reference](https://developer.wibechat.com/sdk-reference/) (Python, Errors).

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
        except WibechatAPIError:  # an error answer, or WibeChat could not be reached (wibechat 0.15.0+)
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
    except WibechatAPIError:  # an error answer, or WibeChat could not be reached (wibechat 0.15.0+)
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

<!--/wb:only-->

<!--wb:only javascript node-->

**JavaScript**

<!--wb:only javascript node-->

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

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only flutter-->

**Flutter**

Use the WibeChat Flutter package, [`wibechat_flutter`](https://pub.dev/packages/wibechat_flutter). Your backend creates the call token (see the **Python** or **REST API** tab); the package connects the app, handles the microphone, camera and speaker, shows the video, reports the call status, and recovers from network changes.

> **Keep the call key on your backend:** Do not put the `wb_call_` call key inside a mobile app. Anyone who extracts it from the app can create call tokens for any room in your organization. The app asks your backend for a token; only the backend talks to WibeChat with the key.

### Add a token endpoint to your backend

Your backend needs one endpoint the app can call, for example `POST /calls/token`. It checks who the logged-in user is and whether they may join the room, asks WibeChat for a token with the `wb_call_` call key, and returns `{"token": "...", "server_url": "wss://call.wibechat.com"}`. Take the user's identity from their login, never from the request body, so one user cannot join as another. Each user needs a unique identity: if the same identity joins a room twice, the first connection is dropped.

### Add the package

`pubspec.yaml`:

```yaml
dependencies:
  wibechat_flutter: ^0.10.0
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

// video: false for audio. speakerphone picks the output from the first sound.
await call.join('standup-room', video: true, speakerphone: true);

await call.setMicrophoneEnabled(false);  // mute
await call.setCameraEnabled(false);      // camera off
await call.switchCamera();               // front / back
await call.setSpeakerphoneEnabled(true, force: true); // Speaker button: loudspeaker now

await call.leave();
```

**iPhone, calls answered on the system call screen (CallKit):** call `join` once the call's audio session is active. The microphone starts together with the connection, and the speaker choice is applied before it, so the call starts on the right output. For a Speaker button, pass `force: true`: the sound moves at once, even over a headset. Leave `force` off at the start of a call. Needs `wibechat_flutter` 0.6.0 or later.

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
- **Call start, duration and end.** Your backend learns when people join and leave from the `call.participant_joined`, `call.participant_left` and `call.ended` webhooks (see [Know when someone left the call](https://developer.wibechat.com/calling/#calling-know-when-someone-left-the-call)). `call.ended` includes the call length.
- **The other person leaving.** The status goes back to `waiting`. In a one-to-one call, call `leave()` then.
- **Refused permissions.** The first time the microphone or camera is turned on, the system asks the user. If they refuse, `join` or `setCameraEnabled` can throw: catch it, show a message and offer a way to open the app settings.
- **Real devices.** Test on real phones. The iOS simulator has no camera.

**Call errors in the dashboard.** When a call goes wrong inside the app (it cannot connect, the microphone or camera is refused or cannot start, or the connection is lost for good), the package tells WibeChat. You see it in the dashboard under Usage, Audio or Video, Error Logs, with a plain explanation of what happened and what to do. Sent with it: the error text, audio or video, the package version and the platform. No key is in the app, nothing is sent for a call that goes well, and a report never delays a call. To send nothing, use `WibeChatCall(tokenProvider: ..., reportErrors: false)`.

Network changes are handled for you. When the phone moves between Wi-Fi and mobile data the status goes to `reconnecting` and back, and if the connection is lost for good the package gets a fresh token from your backend and joins once more before ending the call.

<!--/wb:only-->

<!--wb:only rest-->

**REST API**

```bash
# Generate a call token
curl -X POST \
  -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"room":"standup-room","identity":"alice@example.com","name":"Alice","ttl":3600}' \
  https://gateway.wibechat.com/api/gateway/calls/token/
```

<!--/wb:only-->

## Leave a call

Leaving happens in the app. When a user leaves, the call ends for that user only: the others stay in the room. The room closes by itself after the last person has left, and WibeChat then sends `call.ended`.

### In the app

<!--wb:only react-->

`CallRoom` has its own Leave button. `onLeave` runs when the user leaves, and also when the connection is lost for good or the call server ends the connection, so close the call screen there. To leave from your own button, remove `CallRoom` from the page.

`components/Call.tsx`:

```tsx
<CallRoom
  token={call.token}
  serverUrl={call.serverUrl}
  onLeave={() => setCall(null)} // the user left: close the call screen
/>

// Your own Leave button: remove CallRoom from the page and the user leaves.
<button onClick={() => setCall(null)}>Leave</button>
```

<!--/wb:only-->

<!--wb:only flutter-->

Call `leave()`. The status becomes `ended` and `endReason` is `left`.

`call_screen.dart`:

```dart
await call.leave();       // this user leaves; the others stay in the call
// call.status is now ended and call.endReason is left.

// Leaving the screen? dispose() leaves the call too.
@override
void dispose() {
  call.dispose();
  super.dispose();
}
```

<!--/wb:only-->

### On your backend: a leave endpoint

The app normally leaves by itself, as above. Add a leave endpoint to your backend for the cases the app cannot handle: the user logs out, closes the app in the middle of a call, or is in the call on another device. It takes the logged-in user out of the room with the call key. Like the call token endpoint, it takes the identity from the login, never from the request.

<!--wb:only python-->

**Framework: Django**

`calls/views.py`:

```python
from urllib.parse import quote

import requests
from django.conf import settings
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

GATEWAY = "https://gateway.wibechat.com/api/gateway"

class LeaveCallView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        room = str(request.data.get("room", "")).strip()
        if not room:
            return Response({"detail": "room is required."}, status=400)
        identity = str(request.user.pk)  # the same identity you put in the call token
        url = f"{GATEWAY}/calls/rooms/{quote(room, safe='')}/participants/{quote(identity, safe='')}/"
        try:
            r = requests.delete(
                url,
                headers={"Authorization": f"Bearer {settings.WIBECHAT_CALL_API_KEY}"},
                timeout=10,
            )
        except requests.RequestException:
            return Response({"detail": "Could not leave the call right now."}, status=503)
        if r.status_code not in (204, 404):  # 404: the user was not in the call any more
            return Response({"detail": "Could not leave the call right now."}, status=503)
        return Response(status=204)
```

`calls/urls.py`:

```python
from django.urls import path

from .views import CallTokenView, LeaveCallView

urlpatterns = [
    path("calls/token", CallTokenView.as_view()),
    path("calls/leave", LeaveCallView.as_view()),
]
```

**Framework: FastAPI**

`calls.py`:

```python
from urllib.parse import quote

import httpx
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel

from auth import current_user  # your own login dependency
from config import settings

router = APIRouter()
GATEWAY = "https://gateway.wibechat.com/api/gateway"

class LeaveCallRequest(BaseModel):
    room: str

@router.post("/calls/leave", status_code=204)
async def leave_call(body: LeaveCallRequest, user=Depends(current_user)):
    identity = str(user.id)  # the same identity you put in the call token
    url = f"{GATEWAY}/calls/rooms/{quote(body.room, safe='')}/participants/{quote(identity, safe='')}/"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.delete(
                url, headers={"Authorization": f"Bearer {settings.wibechat_call_api_key}"}
            )
    except httpx.HTTPError:
        raise HTTPException(503, "Could not leave the call right now.")
    if r.status_code not in (204, 404):  # 404: the user was not in the call any more
        raise HTTPException(503, "Could not leave the call right now.")
    return Response(status_code=204)
```

This uses `httpx` (`pip install httpx`) so the request does not block other requests.

<!--/wb:only-->

<!--wb:only node-->

<!--wb:only node-->

`Node.js (Express): server.js`:

```javascript
// client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY })
// requireLogin is your own login check
app.post('/calls/leave', requireLogin, async (req, res) => {
  const room = String(req.body.room ?? '').trim();
  if (!room) return res.status(400).json({ detail: 'room is required.' });
  try {
    await client.calls.removeParticipant(room, String(req.user.id));  // the same identity you put in the call token
  } catch (err) {
    if (err.status !== 404) {  // 404: the user was not in the call any more
      return res.status(503).json({ detail: 'Could not leave the call right now.' });
    }
  }
  res.sendStatus(204);
});
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only rest-->

In any other backend, your leave route makes one HTTP request with the call key. Treat `204` and `404` (the user was not in the call any more) as success.

*Any backend: the request*:

```bash
curl -X DELETE -H "Authorization: Bearer $WIBECHAT_CALL_API_KEY" \
  https://gateway.wibechat.com/api/gateway/calls/rooms/<room>/participants/<identity>/
```

<!--/wb:only-->

The app calls `POST /calls/leave` with `{"room": "standup-room"}`. The answer is `204` also when the user had already left, so it is safe to call more than once, for example on every logout.

## Know when someone left the call

### In the app

The call screen updates by itself: when someone leaves, their video tile disappears.

<!--wb:only react-->

`CallRoom` removes the tile by itself and this user stays in the room until they press Leave. To end a one-to-one call for this user too, act on the `call.participant_left` webhook below, or take them out from your backend: see [Remove someone from a call](https://developer.wibechat.com/calling/#remove-someone).

<!--/wb:only-->

<!--wb:only flutter-->

When the last other person leaves, the status goes from `connected` back to `waiting`, and `remoteParticipantCount` tells you how many others are still there. In a one-to-one call, end the call for this user too:

`call_screen.dart`:

```dart
WibeChatCallStatus? previous;

call.addListener(() {
  final now = call.status;
  if (previous == WibeChatCallStatus.connected && now == WibeChatCallStatus.waiting) {
    // The last other person left.
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('The other person left the call')),
    );
    call.leave(); // in a one-to-one call, end it for this user too
  }
  if (now == WibeChatCallStatus.ended) {
    // call.endReason: left, failed, connectionLost or endedByServer
    Navigator.of(context).pop();
  }
  previous = now;
  setState(() {});
});
```

<!--/wb:only-->

### On your server: the `call.participant_left` webhook

When anyone leaves a call, WibeChat sends `call.participant_left` to your webhook endpoint (add it in the dashboard under **Webhooks** and tick this event). `participant` is the identity you put in that user’s call token, so you know exactly who left. `call.participant_joined` has the same fields, and `call.ended` adds `duration_seconds`.

`call.participant_left`:

```json
{
  "id": "evt_8a2d4f1c9b3e4a7d8c6b5a4f",
  "type": "call.participant_left",
  "created": 1764840312,
  "organization": { "id": 22, "name": "Acme Talk" },
  "data": {
    "room": "acmetalk_room1",
    "room_id": "RM_xxxxxxxx",
    "call_type": "video",
    "participant": "42",
    "timestamp": 1764840312
  }
}
```

`room` is the room name on the call server: your organization’s prefix (`acmetalk_` here) followed by the room name you used.

<!--wb:only python-->

**Framework: Django**

`calls/webhooks.py`:

```python
import json
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def wibechat_webhook(request):
    # First verify X-WibeChat-Signature (see Real-time Events → Webhooks).
    event = json.loads(request.body)
    if event["type"] == "call.participant_left":
        data = event["data"]
        # participant = the identity you put in that user's call token
        mark_left(user_id=data["participant"], room=data["room"], at=data["timestamp"])
    return HttpResponse(status=200)
```

**Framework: FastAPI**

`webhooks.py`:

```python
from fastapi import APIRouter, Request, Response

router = APIRouter()

@router.post("/webhooks/wibechat")
async def wibechat_webhook(request: Request):
    raw = await request.body()
    # First verify X-WibeChat-Signature on the raw body (see Real-time Events → Webhooks).
    event = await request.json()
    if event["type"] == "call.participant_left":
        data = event["data"]
        # participant = the identity you put in that user's call token
        await mark_left(user_id=data["participant"], room=data["room"], at=data["timestamp"])
    return Response(status_code=200)
```

<!--/wb:only-->

<!--wb:only node-->

<!--wb:only node-->

*Node.js (Express)*:

```
app.post('/webhooks/wibechat', express.raw({ type: 'application/json' }), (req, res) => {
  // First verify X-WibeChat-Signature (see Real-time Events → Webhooks).
  const event = JSON.parse(req.body.toString());
  if (event.type === 'call.participant_left') {
    const { participant, room, timestamp } = event.data;
    markLeft({ userId: participant, room, at: timestamp }); // your own code
  }
  res.sendStatus(200);
});
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only rest-->

In any other backend: read the JSON body, check that `type` is `call.participant_left`, and use `data.participant`, `data.room` and `data.timestamp`. Answer `200` quickly.

<!--/wb:only-->

Always verify the signature first and ignore repeats with `X-WibeChat-Delivery`: see [Real-time Events → Webhooks](https://developer.wibechat.com/realtime/).

## Record a call

Your **backend** can record a running call and download it afterwards as an MP4 file. It uses the call key, so it is never done from an app: your app asks your backend, and your backend asks WibeChat.

> **Switch it on first:** Recording is off by default. Open the [dashboard](https://dashboard.wibechat.com), go to **Profile** and switch on **Call recording**. While it is off, starting a recording answers `403`.

1. **Start** once the call is running: `POST /api/gateway/calls/recordings/` with the room name. Keep the `id` from the answer.
2. **Stop** when you want: `POST /api/gateway/calls/recordings/<id>/stop/`. A recording also ends by itself when everyone leaves the call.
3. **Download**: `GET /api/gateway/calls/recordings/<id>/`. When `status` is `completed`, `download_url` is a link to the file. The file is usually ready a few seconds after the recording stops.

**Using an AI tool?** Copy the ready [recording prompt](https://developer.wibechat.com/ai/#prompt-recording): it asks the AI to add the backend route, the Record button and a way to open the finished file.

**The three steps on their own.** This short example only shows start, stop and download, so you can try them from a script. It is not the code for your app: for that, add the backend route under [A Record button in your app](https://developer.wibechat.com/calling/#record-button) below.

<!--wb:only rest-->

```bash
# 1. Start recording the room (type: "video" by default, or "audio")
curl -X POST -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"room": "standup-room"}' \
  https://gateway.wibechat.com/api/gateway/calls/recordings/

# 2. Stop it
curl -X POST -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/calls/recordings/6354c21c-f34e-4275-9d07-5ba6351b4101/stop/

# 3. Get the download link (when status is "completed")
curl -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/calls/recordings/6354c21c-f34e-4275-9d07-5ba6351b4101/
```

<!--/wb:only-->

<!--wb:only python-->

<!--wb:only python-->

```python
from wibechat import WibechatClient

client = WibechatClient()  # reads WIBECHAT_CALL_API_KEY

recording = client.start_recording("standup-room")   # recording_type="audio" for sound only
client.stop_recording(recording["id"])

done = client.get_recording(recording["id"])
if done["status"] == "completed":
    print(done["download_url"])                    # MP4 link, valid for 15 minutes
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only node-->

<!--wb:only node-->

`Node.js`:

```javascript
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY });

const recording = await client.calls.startRecording('standup-room');   // or ('standup-room', 'audio')
await client.calls.stopRecording(recording.id);

const done = await client.calls.getRecording(recording.id);
if (done.status === 'completed') console.log(done.download_url);  // MP4 link, valid for 15 minutes
```

<!--/wb:only-->

<!--/wb:only-->

| Status | Meaning |
|---|---|
| `starting` / `active` | The call is being recorded. |
| `stopped` | Recording has ended and the file is being saved. Ask again in a few seconds. |
| `completed` | The file is ready: `download_url` and `file_size_bytes` are filled in. |
| `failed` | Nothing was saved. `error` says why. |

Things to know:

- **The link is temporary.** `download_url` works for 15 minutes. Do not store it: store the recording `id` and ask for a fresh link each time. To keep a file for good, download it to your own storage.
- **A call must be running.** Starting a recording in a room with no call answers `404`. Start it after the first person has joined.
- **One recording per room at a time.** A second start for the same room answers `409`.
- **Tell people they are recorded.** Many countries require consent before a call is recorded. Show a clear notice in your app.
- **Switching recording off** in the dashboard stops new recordings only. Older recordings can still be listed, downloaded and deleted.

### A Record button in your app

The app cannot record by itself, because the call key stays on your backend. So it takes two small parts: one route on your backend, and a Record button in your app that calls it. Choose your backend and your app below.

**1. Your backend route.** This is the code to add to your server; you need only the one for your framework. It gets `{"action": "start", "room": "...", "type": "video"}` or `{"action": "stop", "id": "..."}` and answers `{"recording": {...}}`. Only logged-in users you allow should reach it.

<!--wb:only python-->

`Django: calls/views.py`:

```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from wibechat import WibechatAPIError

from wibechat_clients import calls

class CallRecordingView(APIView):  # path("calls/recording", CallRecordingView.as_view())
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data
        # Check here that request.user may record this room.
        try:
            if data.get("action") == "stop":
                recording = calls.stop_recording(data["id"])
            else:
                recording = calls.start_recording(data["room"], recording_type=data.get("type", "video"))
        except WibechatAPIError as exc:  # 403 switched off, 404 no call in the room, 409 already recording
            return Response({"error": exc.message}, status=exc.status_code)
        return Response({"recording": recording})
```

<!--/wb:only-->

<!--wb:only python-->

`FastAPI: calls.py`:

```python
from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from wibechat import WibechatAPIError

from auth import current_user  # your own login dependency
from wibechat_clients import calls

router = APIRouter()

class CallRecordingRequest(BaseModel):
    action: str = "start"
    room: str | None = None
    type: str = "video"
    id: str | None = None

@router.post("/calls/recording")
async def call_recording(body: CallRecordingRequest, user=Depends(current_user)):
    # Check here that this user may record this room.
    try:
        if body.action == "stop":
            recording = await run_in_threadpool(calls.stop_recording, body.id)
        else:
            recording = await run_in_threadpool(calls.start_recording, body.room, recording_type=body.type)
    except WibechatAPIError as exc:  # 403 switched off, 404 no call in the room, 409 already recording
        return JSONResponse({"error": exc.message}, status_code=exc.status_code)
    return {"recording": recording}
```

The SDK is synchronous. Calling it through `run_in_threadpool` keeps it from blocking other requests.

<!--/wb:only-->

<!--wb:only python-->

`Flask: calls.py`:

```python
from flask import Blueprint, jsonify, request
from wibechat import WibechatAPIError

from auth import login_required  # your own login check
from wibechat_clients import calls  # calls = WibechatClient()

bp = Blueprint("calls", __name__)

@bp.post("/calls/recording")
@login_required
def call_recording():
    data = request.get_json(force=True)
    # Check here that the logged-in user may record this room.
    try:
        if data.get("action") == "stop":
            recording = calls.stop_recording(data["id"])
        else:
            recording = calls.start_recording(data["room"], recording_type=data.get("type", "video"))
    except WibechatAPIError as exc:  # 403 switched off, 404 no call in the room, 409 already recording
        return jsonify({"error": exc.message}), exc.status_code
    return jsonify({"recording": recording})
```

<!--/wb:only-->

<!--wb:only node-->

<!--wb:only node-->

`Node.js (Express): server.js`:

```javascript
import express from 'express';
import { WibeChatClient } from '@wibechat/core';

const client = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY });
const app = express();
app.use(express.json());

// requireLogin is your own login check
app.post('/calls/recording', requireLogin, async (req, res) => {
  const { action, room, type, id } = req.body;
  // Check here that req.user may record this room.
  try {
    const recording = action === 'stop'
      ? await client.calls.stopRecording(id)
      : await client.calls.startRecording(room, type);
    res.json({ recording });
  } catch (err) {  // 403 switched off, 404 no call in the room, 409 already recording
    res.status(err.status ?? 502).json({ error: err.message });
  }
});
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only rest-->

In Laravel, Spring Boot, Go, Rails, ASP.NET Core or any other backend there is no WibeChat package to install: your route makes one HTTP request with the call key. See [Start a recording](https://developer.wibechat.com/api-reference/#ep-calls-recordings-post) and [Stop a recording](https://developer.wibechat.com/api-reference/#ep-calls-recordings-stop-post) in the API reference.

*Any backend: the two requests*:

```
# Your route receives {"action": "start", "room": "...", "type": "video"} or {"action": "stop", "id": "..."}.
# With the call key, it sends one of these two requests and returns the answer's "recording":

# start
curl -X POST -H "Authorization: Bearer $WIBECHAT_CALL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"room": "standup-room", "type": "video"}' \
  https://gateway.wibechat.com/api/gateway/calls/recordings/

# stop
curl -X POST -H "Authorization: Bearer $WIBECHAT_CALL_API_KEY" \
  https://gateway.wibechat.com/api/gateway/calls/recordings/<id>/stop/
```

<!--/wb:only-->

**2. The button in your app.** Put it on the call screen. It starts and stops the recording, tells the user the call is being recorded, and shows the reason if your backend refuses.

<!--wb:only react-->

<!--wb:only react-->

`React / Next.js`:

```javascript
import { CallRoom, RecordButton } from '@wibechat/react';   // 2.3.0 or later
import '@wibechat/react/styles.css';

<RecordButton
  room={room}
  recordingEndpoint="/calls/recording"
  onStop={(recording) => console.log('saved as', recording.id)}
/>
<CallRoom token={token} serverUrl={serverUrl} onLeave={onLeave} />

// Your own design instead of the ready button:
// const { isRecording, loading, error, start, stop } = useCallRecording({ room, recordingEndpoint: '/calls/recording' });
```

<!--/wb:only-->

`<RecordButton>` shows "Record", then "Stop recording" with the line "This call is being recorded". All its props are in the [SDK Reference](https://developer.wibechat.com/sdk-reference/).

<!--/wb:only-->

<!--wb:only javascript-->

<!--wb:only javascript-->

*Vue / Angular / JavaScript*:

```
// Works in Vue, Angular, Svelte or plain JavaScript: call your backend route with fetch.
let recording = null;

async function send(body) {
  const res = await fetch('/calls/recording', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error ?? 'Recording failed.');
  return data.recording;
}

async function startRecording(room) {
  recording = await send({ action: 'start', room, type: 'video' });   // show "This call is being recorded"
}

async function stopRecording() {
  recording = await send({ action: 'stop', id: recording.id });
}
```

<!--/wb:only-->

There is no ready-made button for these frameworks yet, so draw your own and call these two functions.

<!--/wb:only-->

<!--wb:only flutter-->

<!--wb:only flutter-->

`Flutter`:

```
import 'package:wibechat_flutter/wibechat_flutter.dart';   // 0.4.0 or later

final recorder = WibeChatCallRecorder(
  Uri.parse('https://your-backend.example.com/calls/recording'),
  headers: () async => {'Authorization': 'Bearer $loginToken'},
);
recorder.addListener(() => setState(() {}));   // rebuild your Record button

// In your call screen:
ElevatedButton(
  onPressed: recorder.busy
      ? null
      : () => recorder.isRecording ? recorder.stop() : recorder.start('standup-room'),
  child: Text(recorder.isRecording ? 'Stop recording' : 'Record'),
),
if (recorder.isRecording) const Text('This call is being recorded'),
if (recorder.error != null) Text(recorder.error!),
```

<!--/wb:only-->

`WibeChatCallRecorder` is a `ChangeNotifier`. When your backend refuses, `start` throws a `WibeChatRecordingException` and `recorder.error` holds the reason.

<!--/wb:only-->

The notice shows only to the person who pressed the button: tell the other people in the call yourself.

## Remove someone from a call

Your **backend** can remove a person from a running call, for example when a host removes a guest or a moderator ends a session. It uses the call key, so it is never done from an app.

1. Optionally list who is in the room: `GET /api/gateway/calls/rooms/<room>/participants/`.
2. Remove the person by the `identity` you put in their call token: `DELETE /api/gateway/calls/rooms/<room>/participants/<identity>/`. The answer is `204`, or `404` if they are not in the room.

<!--wb:only rest-->

```bash
# Who is in the room now
curl -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/calls/rooms/standup-room/participants/

# Remove one person (the identity from their call token)
curl -X DELETE -H "Authorization: Bearer wb_call_xxxxxxxxxxxx" \
  https://gateway.wibechat.com/api/gateway/calls/rooms/standup-room/participants/user-42/
```

<!--/wb:only-->

<!--wb:only python-->

<!--wb:only python-->

```python
import os, requests
from urllib.parse import quote

API = "https://gateway.wibechat.com/api/gateway"
HEADERS = {"Authorization": f"Bearer {os.environ['WIBECHAT_CALL_API_KEY']}"}

def remove_from_call(room: str, identity: str) -> bool:
    """True if removed, False if they were not in the room."""
    url = f"{API}/calls/rooms/{quote(room)}/participants/{quote(identity)}/"
    r = requests.delete(url, headers=HEADERS, timeout=10)
    if r.status_code == 404:
        return False
    r.raise_for_status()
    return True
```

<!--/wb:only-->

<!--/wb:only-->

<!--wb:only node-->

<!--wb:only node-->

`Node.js`:

```javascript
async function removeFromCall(room, identity) {
  const url = `https://gateway.wibechat.com/api/gateway/calls/rooms/${encodeURIComponent(room)}/participants/${encodeURIComponent(identity)}/`;
  const res = await fetch(url, {
    method: 'DELETE',
    headers: { Authorization: `Bearer ${process.env.WIBECHAT_CALL_API_KEY}` },
  });
  if (res.status === 404) return false; // not in the room
  if (!res.ok) throw new Error(`Remove failed: ${res.status}`);
  return true;
}
```

<!--/wb:only-->

<!--/wb:only-->

What happens next: the removed person’s app is disconnected at once. In Flutter the status becomes `ended` with `endReason` `endedByServer`; in React, `onLeave` runs. The others see them leave, and your server gets `call.participant_left`.

> **Also stop giving them call tokens:** Removing ends their current connection only. A call token that has not expired yet lets them join again. Before removing someone, mark them in your own database as not allowed in that room, so your call token endpoint refuses them. Short token lifetimes (`ttl`) help too.

## useCallToken Hook

`useCallToken` gets a call token from your own backend. Give it `tokenEndpoint`: the hook POSTs `{ room, identity, name, ttl }` as JSON there and expects `{ token }`. Other options: `headers` (extra headers, for example your app's own sign-in) and `credentials` (default `'same-origin'`). In a user's app always give `tokenEndpoint`; without it the token is made with the provider's key, which must not be in a browser.

<!--wb:only react-->

`hooks/useCall.ts`:

```typescript
import { useCallToken, CallRoom } from '@wibechat/react';

function CustomCallUI() {
  // Your own route, as in "Join a call". The call key stays on your server.
  const { token, loading, error, generateToken } = useCallToken({ tokenEndpoint: '/api/calls/token' });

  const joinCall = async () => {
    const t = await generateToken({
      room: 'standup-room',
      identity: 'alice@example.com',  // your route uses the logged-in user instead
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

  return (
    <div>
      <button onClick={joinCall} disabled={loading}>Join Call</button>
      {error && <p>{error.message}</p>}
    </div>
  );
}
```

<!--/wb:only-->

## Room Management

Create and list call rooms with the core client, in your server code with your call key.

<!--wb:only javascript node-->

*lib/rooms.ts (server)*:

```
import { WibeChatClient } from '@wibechat/core';

// Server only, with your call key.
const calls = new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY! }).calls;

export async function createRoom() {
  const room = await calls.createRoom({
    name: 'standup-room',
    max_participants: 10,
    empty_timeout: 300,  // auto-close after 5 min empty
  });
  console.log(`Created: ${room.name} (${room.sid})`);
}

export async function listRooms() {
  const rooms = await calls.listRooms();
  rooms.forEach(r =>
    console.log(`${r.name}: ${r.num_participants} participants`)
  );
}
```

<!--/wb:only-->
