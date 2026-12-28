<!-- https://developer.wibechat.com/sdk-flutter/ -->
# Flutter SDK

Add chat and audio/video calls to a Flutter app with `wibechat_flutter`, for Android, iOS and web from one code base.

| At a glance |  |
|---|---|
| Package | [`wibechat_flutter`](https://pub.dev/packages/wibechat_flutter) 0.10.0 on pub.dev |
| Works with | Flutter 3.24 or later (Dart 3.5 or later). Android, iOS (12.1 or later) and web. |
| Features | Chat, audio calls, video calls |
| You also need | A WibeChat account with its keys, and a backend of your own in any language |

## What you get

| Part | What it does |
|---|---|
| `WibeChatChat` | Everything a chat screen needs, as the signed-in user: conversations and contacts, 1-to-1 and channel messages, read ticks, typing, reactions, replies, files and voice notes, and live updates |
| `WibeChatCall` | One audio or video call: join, mute, camera on and off, switch camera, speaker, leave, the call status, and a ready widget showing the other person's video |
| `backendTokenProvider` | Asks your backend for the call token, so the call key never reaches the app |
| Call errors in the dashboard | When a call cannot connect, the microphone or camera is refused, or the connection is lost, the package tells WibeChat. You see it in the dashboard under Usage, Audio or Video, Error Logs, with a plain explanation. Nothing is sent for a call that goes well; switch it off with `reportErrors: false` |
| Built in | The call is restored when the network changes. Chat requests are shared, reused for 2 seconds and tried again carefully, so a rebuilding screen cannot overload your users |

The package gives you the logic, not the screens: you build the chat and call screens in your own design. Every class and method is in the [SDK Reference](https://developer.wibechat.com/sdk-reference/) (Flutter tab).

## Set up in 5 steps

> **Your keys stay on your server:** The `wb_chat_` and `wb_call_` keys are never placed in the app. Anyone can extract a key from an app. Your server uses them; the app only receives a chat login for one user and a call token for one room.

### Add the package

<!--wb:only flutter-->

`pubspec.yaml`:

```yaml
dependencies:
  wibechat_flutter: ^0.10.0
```

<!--/wb:only-->

### Add the permissions

Calls need the camera and microphone. Android:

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

### Add two endpoints to your backend

Both check who the logged-in user is, and use your keys there:

- `GET /chat/login` returns the user's own chat login, `{"email": ..., "api_key": ...}`.
- `POST /calls/token` takes `{"room": ...}` and returns `{"token": ..., "server_url": "wss://call.wibechat.com"}`.

Ready code for both is in the [Quick Start](https://developer.wibechat.com/quickstart/) for Python (Django, FastAPI) and JavaScript, and in [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app). Any other language can use the [REST API](https://developer.wibechat.com/api-reference/). Create each chat user once, when they sign up in your app.

### Chat

After your own login, fetch the chat login from your backend and create one `WibeChatChat` for the whole app.

<!--wb:only flutter-->

```dart
import 'package:wibechat_flutter/wibechat_flutter.dart';

// login = the reply of GET /chat/login on your backend
final chat = WibeChatChat(email: login['email'], apiKey: login['api_key']);

final conversations = await chat.getConversations();
final messages = await chat.getMessages(withUser: 'bob@example.com', numBefore: 50);
await chat.markRead(withUser: 'bob@example.com');

final id = await chat.sendDirectMessage(to: 'bob@example.com', content: 'Hi Bob!');
final readBy = await chat.getReadBy(id);                    // read ticks
await chat.setTyping(to: 'bob@example.com');
await chat.setPresence();                                   // about once a minute

final link = await chat.uploadFile(bytes, 'voice-note.m4a');
await chat.sendDirectMessage(to: 'bob@example.com', content: '[voice-note.m4a]($link)');
final address = await chat.getFileUrl(link);                // to play it: valid about a minute

chat.events.listen((event) {
  if (event.type == 'message') showMessage(event.message!);
});
chat.connectionState.addListener(showConnection);
// On logout: chat.dispose();
```

<!--/wb:only-->

Load the conversation list once, when chat opens, and keep it up to date from `chat.events`. See [Load once, and wait before trying again](https://developer.wibechat.com/chat/#chat-loading-rules).

### Calls

Create one `WibeChatCall` per call. Audio and video calls use the same code: an audio call leaves the camera off.

<!--wb:only flutter-->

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

<!--/wb:only-->

Rebuild your call screen from `call.status`, and show `call.remoteVideo` for the other person's camera. The full call screen, the status table and how to test with a backend on your computer are in [Calling Integration](https://developer.wibechat.com/calling/) (Flutter tab).

## What your app does itself

- **Ringing.** WibeChat does not ring the other phone. Your backend sends a push notification, and the app shows the incoming call screen and joins the room.
- **Screens.** The chat and call screens are yours to design.
- **Real phones.** Test calls on real devices. The iOS simulator has no camera.

## Next steps

- [Calling Integration](https://developer.wibechat.com/calling/) (Flutter tab): the call screen, statuses, iPhone system call screen, and local testing.
- [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app): how the user's chat sign-in works, and the chats screen.
- [SDK Reference](https://developer.wibechat.com/sdk-reference/) (Flutter tab): every class and method.
- [Changelog](https://developer.wibechat.com/changelog/): what changed in each version of the package.
- [Integrate with AI](https://developer.wibechat.com/ai/): a ready prompt that builds this set-up in your project with an AI coding tool.
