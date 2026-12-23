<!-- https://developer.wibechat.com/changelog/ -->
# Changelog

What changed in each SDK release, newest first. Changes that need an edit in your code are marked **Action needed**.

## REST API

| Change | Date | What changed |
|---|---|---|
| Call errors from the app | 24 Dec 2026 | New: `POST /calls/errors/`. The WibeChat packages use it to report a call that went wrong inside the app (could not connect, microphone refused, connection lost). No key: the request carries the call token. The reports show in the dashboard under Usage, Audio or Video, Error Logs. A call token that is refused is listed there too. |
| Contacts, replies, reports | 19 Dec 2026 | New chat endpoints: [contacts and pins](https://developer.wibechat.com/chat/#chat-contacts) for the chats screen, [delete for me, delete several and clear chat](https://developer.wibechat.com/chat/#chat-delete-clear) (`DELETE /chat/messages/{id}/` takes `for_me=true`), [reply threads](https://developer.wibechat.com/chat/#chat-replies) with reactions, and [reports](https://developer.wibechat.com/chat/#chat-reports) (reviewed with the organization key only). Existing endpoints work as before. |

## Python: wibechat

| Version | Date | What changed |
|---|---|---|
| `0.17.0` | 19 Dec 2026 | Contacts: `get_contacts()`, `pin_contact()`, `unpin_contact()`. `delete_message(for_me=True)`, `delete_messages()` and `clear_conversation()`. Replies: `get_replies()`, `add_reply()`, `delete_reply()`, `add_reply_reaction()`, `remove_reply_reaction()`. Reports: `report_user()`; on your server `get_reports()`, `get_report()`, `update_report()`. See [Chats screen](https://developer.wibechat.com/chat/#chat-contacts). |
| `0.16.1` | 15 Dec 2026 | The default API address is now `https://gateway.wibechat.com`. The earlier address keeps working. |
| `0.16.0` | 15 Dec 2026 | Call recording: `start_recording()`, `stop_recording()`, `get_recording()` (gives a download link), `list_recordings()` and `delete_recording()`. See [Record a call](https://developer.wibechat.com/calling/#record-a-call). |
| `0.15.0` | 14 Dec 2026 | Channel members: `add_channel_members()`, `remove_channel_members()`, `get_channel_members()` and `create_channel(members=[...])`. Only a member receives a channel's messages live, so add your users to the channels they should follow. New `WibechatConnectionError`, raised when WibeChat cannot be reached or does not answer in time: it is a `WibechatAPIError` (`status_code` 503), so one `except WibechatAPIError` now covers every failure; it is also a `requests.ConnectionError` and `requests.Timeout`, so older handlers keep working. Emoji in message `content` arrive as real characters (this comes from the service, for every version). |
| `0.14.0` | 10 Dec 2026 | Calls: `list_participants()` and `remove_participant()`. Chat: `get_file_url()` to show an uploaded photo or play a voice note. Fix: `upload_file(path, user=)` uploads as that user. |
| `0.13.0` | 10 Dec 2026 | Everything for a full chat app, as one of your users (`user=`): 1-to-1 conversations (`get_conversations()`, `get_messages(user=, with_users=)`, `send_direct_message(user=)`), `edit_message()`, `delete_message()`, `add_reaction()` / `remove_reaction()`, `mark_read()`, `get_read_by()`, `set_typing()`, `set_presence()` and `upload_file(user=)`. See [Build a chat app](https://developer.wibechat.com/chat/#chat-app). |
| `0.12.0` | 7 Dec 2026 | Added `create_user()`, `get_user_login()`, `as_user()` and `deactivate_user()` on chat: create your app's users in chat and use chat as each of them with only your `wb_chat_` key. See [Chat users](https://developer.wibechat.com/api-reference/#ep-chat-users-post). Existing chat accounts are never changed. |
| `0.11.0` | 23 Nov 2026 | Call keys start with `wb_call_`. Keys issued with an earlier prefix keep working. |
| `0.10.0` | 23 Nov 2026 | The call key is read from `WIBECHAT_CALL_API_KEY`, matching `WIBECHAT_CHAT_API_KEY` for chat. `WIBECHAT_API_KEY` is still read if the new variable is not set. |
| `0.9.0` | 23 Nov 2026 | **Action needed:** `AccessToken` and `RoomGrants` are removed; get call tokens from `WibechatClient.get_token()`. The call server constant is `DEFAULT_CALL_SERVER_URL`, overridden with `WIBECHAT_CALL_SERVER_URL`. The SDK now depends only on `requests`. |
| `0.8.0` | 23 Nov 2026 | **Action needed:** the `wibechat.integrations` module is removed. The SDK is framework-neutral: the same calls work in any Python project. |
| `0.6.0` | 23 Nov 2026 | `WibechatClient` accepts the single call key, which covers audio and video calls. Existing `wb_video_` and `wb_audio_` keys keep working. |
| `0.5.0` | 12 Nov 2026 | Dashboard keys work with no other credentials. Added `get_presence()`, `upload_file()`, `create_channel()`, `get_org()`, `stream_events()` with automatic reconnect, `list_rooms()`, `create_room()`, `TokenResponse.server_url` and `WibechatAPIError`. |

## React: @wibechat/react

| Version | Date | What changed |
|---|---|---|
| `2.5.0` | 24 Dec 2026 | Needs `@wibechat/core` 1.8.0. `<CallRoom>` tells WibeChat when a call goes wrong in the browser: it cannot connect, the microphone, camera or screen share is refused or cannot start, or the connection is lost for good. You see it in the dashboard under Usage, Audio or Video, Error Logs, with a plain explanation. Nothing is sent for a call that goes well. `onError` is unchanged. Turn it off with `reportErrors={false}`. No change is needed in your code. |
| `2.4.0` | 19 Dec 2026 | Needs `@wibechat/core` 1.7.0. `useContacts()`: the chats screen in one request, with `pin` and `unpin`. `useReplies(messageId)`: reply threads with `sendReply`, `deleteReply`, `loadOlder` and reactions. `useMessages().deleteMessage(id, { forMe: true })` hides a message only for this user. See [Chats screen](https://developer.wibechat.com/chat/#chat-contacts). |
| `2.3.1` | 15 Dec 2026 | The default API address is now `https://gateway.wibechat.com`. The earlier address keeps working. |
| `2.3.0` | 15 Dec 2026 | `<RecordButton>` and `useCallRecording`: a Record button for the call screen, working through your own backend. See [A Record button in your app](https://developer.wibechat.com/calling/#record-button). |
| `2.2.0` | 14 Dec 2026 | Needs `@wibechat/core` 1.5.0. `useMessages`: a message sent during a load or `refetch()` no longer disappears; `loadMore()` can no longer add a message twice; `sendFile()` shows the file at once (`localFile`) and `retry()` works for files; `edited` / `edit_timestamp`; emoji as characters. `useReadBy`: default interval 10 s (was 5 s) and it slows down by itself; option `interval` (`pollMs` still works); `isRead` is false at once when the message changes. `useTyping`: a typer is forgotten after 10 s (was 15 s). `useChannels`: `isMember`, `joinChannel`, `leaveChannel`; `<ChannelList>` has a "Join" button (`showJoin`). `<ChatWindow>`: own messages on the right, voice messages, stays at the newest message, no duplicate messages. New props `<MessageList ownOnRight>` and `<MessageInput voiceMessages>`. `<CallRoom>`: speaker button, `showScreenShare`, `onError`, and `showChat`. **Action needed** only if you used the in-call Chat button: it is now hidden unless you set `showChat`. Types: `Message.type` is `'stream' \| 'private'` and `display_recipient` is a string or a list of people, as the server has always sent them. |
| `2.1.1` | 11 Dec 2026 | Fix: a photo, file or voice note you send now shows properly as soon as it is delivered, instead of as its link text until the conversation is reloaded. |
| `2.1.0` | 10 Dec 2026 | `WibeChatProvider userLogin`: chat in the browser as one user, without a key. `ChatWindow` shows 1-to-1 conversations with ticks, typing, reactions, edit and delete, files and voice notes. New hooks: `useConversations`, `useTyping`, `useReadBy`, `useFileUrl`, `useConnectionState`; `useMessages` takes `with`. |
| `2.0.0` | 23 Nov 2026 | Added `<CallRoom>`, a complete call screen; its styles ship in `@wibechat/react/styles.css`. **Action needed:** the server URL prop of `CallButton` is now `serverUrl`, and it defaults to the WibeChat call server. |

## JavaScript: @wibechat/core

| Version | Date | What changed |
|---|---|---|
| `1.8.0` | 24 Dec 2026 | `reportCallError(token, { code, message, callType })` reports a call problem from your own call screen to the dashboard Error Logs. No key: the call token says which call it is. It never throws. `isPermissionError(error)` tells a refused permission from other errors. |
| `1.7.0` | 19 Dec 2026 | Contacts: `chat.getContacts()`, `chat.pinContact()`, `chat.unpinContact()`. `chat.deleteMessage(id, { forMe: true })`, `chat.deleteMessages()` and `chat.clearConversation()`. Replies: `chat.getReplies()`, `chat.addReply()`, `chat.deleteReply()`, `chat.addReplyReaction()`, `chat.removeReplyReaction()`. Reports: `chat.reportUser()`; on your server `chat.getReports()`, `chat.getReport()`, `chat.updateReport()`. See [Chats screen](https://developer.wibechat.com/chat/#chat-contacts). |
| `1.6.1` | 15 Dec 2026 | The default API address is now `https://gateway.wibechat.com`. The earlier address keeps working. |
| `1.6.0` | 15 Dec 2026 | Call recording: `calls.startRecording()`, `calls.stopRecording()`, `calls.getRecording()` (gives a download link), `calls.listRecordings()` and `calls.deleteRecording()`. See [Record a call](https://developer.wibechat.com/calling/#record-a-call). |
| `1.5.0` | 14 Dec 2026 | Channel membership: `chat.joinChannel(name)`, `chat.leaveChannel(name)`, `chat.getChannelMembers(name)`, `chat.addChannelMembers(name, emails)`, `chat.removeChannelMembers(name, emails)`; `Channel.is_member`. `renderEmoji(html)` and `emojiChar(name, code?)`. Types now say what the server sends: `Message.type` is `'stream' \| 'private'` (was `'stream' \| 'direct'`), `Message.display_recipient` is `string \| MessageRecipient[]`; event `connected`; `update_message` has `edited?` and `edit_timestamp?`. No runtime value changed. **Action needed** only in TypeScript code that compares `message.type` with `'direct'`: compare with `'private'`. |
| `1.4.0` | 10 Dec 2026 | Sign in as one chat user inside an app: `createUserClient(login)` or `new WibeChatClient({ userLogin })`; `user` is then not needed. Added `chat.getFileUrl()`, `chat.getMe()`, `calls.listParticipants()` and `calls.removeParticipant()`. |
| `1.3.0` | 10 Dec 2026 | Everything for a full chat app, as one of your users (`user`): `chat.getConversations()`, `getMessages({ user, with })`, `sendMessage({ user })`, `editMessage()`, `deleteMessage()`, `addReaction()` / `removeReaction()`, `markRead()`, `getReadBy()`, `setTyping()`, `setPresence()`, `uploadFile(file, name, { user })`; `createUserEvents(login)` for a user's own live updates and the new `read` event. Live updates now reconnect at once when the app comes back on screen or online. See [Build a chat app](https://developer.wibechat.com/chat/#chat-app). |
| `1.2.0` | 7 Dec 2026 | Added `chat.createUser()`, `chat.getUserLogin()` and `chat.deactivateUser()`: create your app's users in chat and get each user's login with only your `wb_chat_` key. See [Chat users](https://developer.wibechat.com/api-reference/#ep-chat-users-post). |
| `1.1.1` | 23 Nov 2026 | Code comments use the `wb_call_` call key prefix. No behaviour change. |
| `1.1.0` | 23 Nov 2026 | Exports `DEFAULT_CALL_SERVER_URL`. |

## Flutter: wibechat_flutter

| Version | Date | What changed |
|---|---|---|
| `0.8.0` | 24 Dec 2026 | Calling: `WibeChatCall` tells WibeChat when a call goes wrong inside the app: it cannot connect, the microphone or camera is refused or cannot start, or the connection is lost for good. You see it in the dashboard under Usage, Audio or Video, Error Logs, with a plain explanation. Nothing is sent for a call that goes well, and a report never delays a call. Turn it off with `reportErrors: false`. Chat is unchanged. No change is needed in your code. |
| `0.7.2` | 22 Dec 2026 | Calling on iPhone: the mute fix of 0.7.1 now also works on the first call after the app opens (before, only from the second call on). Android and chat are unchanged. No change is needed in your code. |
| `0.7.1` | 22 Dec 2026 | Calling: two microphone fixes for the end of a call. The microphone is always released when a call ends, also on a poor network (on Android an open microphone silenced recordings in other apps). On iPhone, a call that ended while muted no longer leaves later calls silent. No change is needed in your code. |
| `0.7.0` | 21 Dec 2026 | Chat: the package protects the server from an app that asks too often. Loads at the same moment share one request; the conversation, contact, user and channel lists are reused for 2 seconds (`refresh: true` always asks); a failed read is tried again up to 2 times with a growing wait, sending never; after "too many requests" every request waits as the server asked. `WibeChatChatException` has `isTemporary` and `retryAfter`. No change needed in your code |
| `0.6.0` | 20 Dec 2026 | Calling on iPhone, for calls answered on the system call screen (CallKit): `setSpeakerphoneEnabled(enabled, force: true)` for a Speaker button, `join(room, speakerphone: …)` to start on the right output, and the microphone now starts together with the connection. No action needed: existing code keeps working. |
| `0.5.0` | 19 Dec 2026 | Chat: `getContacts()` for the chats screen, `pinContact()` / `unpinContact()`, `reportUser()`, `deleteMessage(id, forMe: true)`, `deleteMessages()`, `clearConversation()`, and reply threads (`getReplies()`, `addReply()`, `deleteReply()`, `addReplyReaction()`, `removeReplyReaction()`). See [Chats screen](https://developer.wibechat.com/chat/#chat-contacts). |
| `0.4.1` | 15 Dec 2026 | The default API address is now `https://gateway.wibechat.com`. The earlier address keeps working. |
| `0.4.0` | 15 Dec 2026 | `WibeChatCallRecorder`: record a call from the app, through your own backend. See [A Record button in your app](https://developer.wibechat.com/calling/#record-button). |
| `0.3.0` | 10 Dec 2026 | Chat: `WibeChatChat` with conversations, messages, ticks, typing, reactions, files and live updates, signed in as one user. |
| `0.2.1` | 23 Nov 2026 | Documentation only: call keys start with `wb_call_`. |
| `0.2.0` | 23 Nov 2026 | Video is given as ready widgets, `call.remoteVideo` and `call.localVideo`. Added `call.switchCamera()` and `call.setSpeakerphoneEnabled()`. **Action needed:** `remoteVideoTrack`, `localVideoTrack`, `room` and `VideoTrackRenderer` are removed; use the widgets and methods above. |
| `0.1.0` | 23 Nov 2026 | First release: voice and video calling with `WibeChatCall` (join, mute, camera, leave), automatic reconnect on network changes, and `backendTokenProvider` to get the call token from your own backend. |
