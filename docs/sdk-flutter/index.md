<!-- https://developer.wibechat.com/sdk-flutter/ -->
# Flutter SDK

Add chat and audio/video calls to a Flutter app with `wibechat_flutter`, for Android, iOS and web from one code base.

| At a glance |  |
|---|---|
| Package | [`wibechat_flutter`](https://pub.dev/packages/wibechat_flutter) 0.14.0 on pub.dev |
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

## Integrate step by step

Pick what you are adding. The steps below change to match, and the numbers stay in order. Each step is marked **Backend** or **Flutter app**, so you can see who does it.

> **Your keys stay on your server:** The `wb_chat_` and `wb_call_` keys are never placed in the app. Anyone can extract a key from an app. Your server uses them; the app only receives a chat login for one user and a call token for one room.

### Backend: add the keys and routes Backend

**This step is done on your backend, not in the Flutter app.** The Flutter package never takes a `wb_chat_` or `wb_call_` key. If someone else builds the backend, send them this step.

From the [dashboard](https://dashboard.wibechat.com) (Profile, then API Credentials), the backend developer copies the chat key (`wb_chat_`) and the call key (`wb_call_`) into the backend's environment:

`.env on your backend`:

```bash
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
```

`.env on your backend`:

```bash
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

Then the backend adds:

- **At sign-up:** create the user in chat once, with their email and name.
- `GET /chat/login` returns that user's own chat login, `{"email": ..., "api_key": ...}`.
- `POST /calls/token` takes `{"room": ...}` and returns `{"token": ..., "server_url": "wss://call.wibechat.com"}`.

Ready code is in the [Quick Start](https://developer.wibechat.com/quickstart/) for Python (Django, FastAPI) and JavaScript, and on the [Python SDK](https://developer.wibechat.com/sdk-python/) and [JavaScript SDK](https://developer.wibechat.com/sdk-javascript/) pages. Any other language can use the [REST API](https://developer.wibechat.com/api-reference/).

What the Flutter app receives from these routes: the user's own chat login and a call token for one room. That is all the app needs.

### Add the package Flutter app

<!--wb:only flutter-->

`pubspec.yaml`:

```yaml
dependencies:
  wibechat_flutter: ^0.14.0
```

<!--/wb:only-->

Then run `flutter pub get`. One package covers chat and calls.

### Check the internet permission Flutter app

Chat only needs internet access. Android release builds need this line in `android/app/src/main/AndroidManifest.xml`, inside `<manifest>`. iOS needs nothing.

`AndroidManifest.xml`:

```xml
<uses-permission android:name="android.permission.INTERNET" />
```

### Add the call permissions Flutter app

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

### Add chat to the app Flutter app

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

### Add calls to the app Flutter app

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

### Ring the other person Backend + Flutter app

WibeChat connects the call; it does not ring the other phone. Your app and backend do that:

- The caller's app asks your backend to start a call. Your backend picks a room name and sends a push notification (for example with Firebase Cloud Messaging) to the other person, with the room name in it.
- The other person's app shows your incoming-call screen. On Accept it calls `call.join(roomName)` with the same room name; the caller joins the same room.
- If you have chat as well, you can also send the room name as a chat message, so the call shows in the conversation.

### Test it

- Sign in as two users on two devices. Send a message from one: it appears on the other without refreshing, and the read tick changes when it is opened.
- Join the same room from two real phones. You hear each other, and mute, camera and speaker work. The iOS simulator has no camera.
- Turn the network off and on during a call: the call comes back by itself.
- Open the dashboard: the chat users and messages are counted under Usage, and the call shows under Usage, Audio or Video, Sessions.

## Every function

Grouped the same way as the [API Reference](https://developer.wibechat.com/api-reference/). Chat functions are on `WibeChatChat`, which is signed in as one user, so each one acts for that user. Creating, deactivating and deleting users, and the moderation rules, are done from your backend.

### Users and the signed-in user

On `chat = WibeChatChat(email:, apiKey:)`, made from the chat login your backend returns. REST: [Users and the signed-in user endpoints](https://developer.wibechat.com/api-reference/#api-chat-me).

| Function | What it does |
|---|---|
| `getUsers()`, `getUser(email)` | People in your chat, and one profile |
| `updateProfile(fullName:)` | The user changes their own name |
| `setAvatar(bytes, filename)`, `removeAvatar()` | Set or remove the profile picture; returns its address |
| `blockUser(email)`, `unblockUser(email)`, `getBlockedUsers()` | The blocked list |
| `deactivateAccount()`, `deleteAccount()` | Close their own account; delete is for good |

### Messages

Send and read messages. REST: [Messages endpoints](https://developer.wibechat.com/api-reference/#api-chat-messages).

| Function | What it does |
|---|---|
| `sendDirectMessage(to:, content:)` | Send a 1-to-1 message; returns the message id |
| `sendChannelMessage(channel:, content:)` | Send a message to a channel |
| `getMessages(withUser:, numBefore: 50)` | Read a conversation; `channel:` for a channel. `anchor:` pages back |
| `editMessage(messageId, content:)` | Change a message's text |
| `deleteMessage(messageId, forMe: false)`, `deleteMessages(ids)` | Delete for everyone, or with `forMe: true` hide it for this user only |
| `addReaction(messageId, emoji)`, `removeReaction(messageId, emoji)` | Emoji reactions |
| `markRead(withUser:)`, `getReadBy(messageId)` | Read ticks. `markRead` takes one of `messageIds:`, `withUser:`, `channel:` |
| `setTyping(to:, typing: true)` | Show or stop the typing sign |

### Conversations and contacts

The chats screen. REST: [Conversations and contacts endpoints](https://developer.wibechat.com/api-reference/#api-chat-conversations).

| Function | What it does |
|---|---|
| `getConversations()` | 1-to-1 and group conversations, newest first |
| `getContacts()` | The people the user chats with, pinned first, with unread counts |
| `pinContact(email)`, `unpinContact(email)` | Pin a person to the top |
| `clearConversation(withUser)` | Hide a whole 1-to-1 chat for this user only |

### Reply threads

Replies under one message. REST: [Reply threads endpoints](https://developer.wibechat.com/api-reference/#api-chat-replies).

| Function | What it does |
|---|---|
| `getReplies(messageId)`, `addReply(messageId, content)`, `deleteReply(replyId)` | Read, add and delete replies |
| `addReplyReaction(replyId, emoji)`, `removeReplyReaction(replyId, emoji)` | Emoji reactions on a reply |

### Channels, files and presence

REST: [Channels](https://developer.wibechat.com/api-reference/#api-chat-channels), [Files](https://developer.wibechat.com/api-reference/#api-chat-files) and [Presence](https://developer.wibechat.com/api-reference/#api-chat-presence) endpoints.

| Function | What it does |
|---|---|
| `getChannels()` | List the channels |
| `uploadFile(bytes, filename)` | Upload a file; returns its link. Send it in a message as `[name](link)` |
| `getFileUrl(link)` | A short-lived address that shows an uploaded picture or file |
| `setPresence()` | Mark the user online. Call about every minute while the app is open |
| `registerPushDevice(token)`, `removePushDevice(token)` | Register the phone for notifications while the app is closed (Android), and remove it at logout. See [Notifications while the app is closed](https://developer.wibechat.com/chat/#chat-push) |

### Moderation

What the user sees when a rule or a ban stops a message. REST: [Moderation endpoints](https://developer.wibechat.com/api-reference/#api-chat-moderation).

| Function | What it does |
|---|---|
| `moderationStatus()` | Whether the user can send now, and their warnings |
| `MessageBlockedException`, `SendingRestrictedException` | Thrown when sending: a rule blocked the message, or the sender is banned |

### Live events

New messages, typing, presence, reactions and read ticks as they happen. See [Real-time Events](https://developer.wibechat.com/realtime/).

| Function | What it does |
|---|---|
| `events` | A stream of `ChatEvent` with `type` and `payload`. Listen with `chat.events.listen(...)` |
| `connectionState` | The live connection's state, to show a notice when it drops |
| `dispose()` | Close the connection when the user signs out |

### Calls

On `WibeChatCall`. It asks your backend for the call token. REST: [Calls endpoints](https://developer.wibechat.com/api-reference/#api-calling).

| Function | What it does |
|---|---|
| `join(roomName, video: false)` | Join a call room |
| `leave()` | Hang up |
| `setMicrophoneEnabled(bool)`, `setCameraEnabled(bool)`, `switchCamera()`, `setSpeakerphoneEnabled(bool)` | Controls during the call |
| `status`, `endReason`, `remoteParticipantCount`, `connectedAt` | The call's state; listen for changes to redraw your screen |
| `remoteVideo`, `localVideo` | Ready widgets that show the other person and yourself |

### Call recordings

On `WibeChatCallRecorder`, through your backend. REST: [Call recordings endpoints](https://developer.wibechat.com/api-reference/#api-call-recordings).

| Function | What it does |
|---|---|
| `start(room, audioOnly: false)`, `stop()` | Start and stop recording a call |
| `isRecording`, `recording`, `busy`, `error` | The recording's state |

## What your app does itself

- **Ringing.** WibeChat does not ring the other phone; see the "Ring the other person" step above.
- **Screens.** The chat and call screens are yours to design.
- **Real phones.** Test calls on real devices. The iOS simulator has no camera.

## Next steps

- [Calling Integration](https://developer.wibechat.com/calling/) (Flutter tab): the call screen, statuses, iPhone system call screen, and local testing.
- [Chat Inside Your App](https://developer.wibechat.com/chat/#chat-in-app): how the user's chat sign-in works, and the chats screen.
- [SDK Reference](https://developer.wibechat.com/sdk-reference/) (Flutter tab): every class and method.
- [Changelog](https://developer.wibechat.com/changelog/): what changed in each version of the package.
- [Integrate with AI](https://developer.wibechat.com/ai/): a ready prompt that builds this set-up in your project with an AI coding tool.
