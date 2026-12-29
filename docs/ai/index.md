<!-- https://developer.wibechat.com/ai/ -->
# Integrate with AI

Use Claude, ChatGPT, Cursor, GitHub Copilot or any AI coding tool to add WibeChat to your project. Give it the docs or connect our MCP server, add our rules file, and start from a ready prompt.

## Build your chat and calling app with one prompt

Give this prompt to an AI coding tool (ChatGPT, Claude, Cursor, GitHub Copilot). It builds a whole chat and calling app with WibeChat. In a browser, https://developer.wibechat.com/ai/ lets you pick the stack and copy the finished prompt.

Below is the complete prompt for **Django with Django REST Framework** with a **React / Next.js web app**. For another stack, change the two lines under "My stack" and replace the lines under "Backend details" and "App details" with the ones listed after the prompt. Everything else stays the same.

````text
Build a chat and calling app for me with WibeChat.

My stack
- Backend: Django with Django REST Framework
- App: React / Next.js web app

Read these first, and do not guess method names or endpoints:
- https://developer.wibechat.com/llms-full.txt (the full WibeChat docs)
- https://developer.wibechat.com/ai/AGENTS.md (rules for using WibeChat correctly)
Use only the SDKs, methods and endpoints shown there. If something is not in the docs, tell me instead of inventing it.
Minimum versions: @wibechat/react 2.7.0, @wibechat/core 1.10.0, wibechat (Python) 0.19.0, wibechat_flutter 0.13.0.

Keys
- I have two keys from https://dashboard.wibechat.com (Profile > API Credentials): a chat key (starts with wb_chat_) and a call key (starts with wb_call_).
- Read them on the backend only, from the environment variables WIBECHAT_CHAT_API_KEY and WIBECHAT_CALL_API_KEY. Add both names, without values, to .env.example.
- Never hard-code a key, never commit one, and never put one in the app.

What to build
1. Sign-up and login for my users. Use what my project already has; if it has none, add simple email and password login.
2. When someone signs up, create them once as a WibeChat chat user.
3. Chat login: the app asks my backend for the logged-in user's own chat login (GET /chat/login) and signs in to WibeChat with it. Every chat action below is then done as that user, straight from the app. My chat key stays on the backend.
4. Chat screens:
   - A chats screen (inbox) built from the contacts list: GET chat/contacts/ returns, in ONE request, everyone the user has a 1-to-1 chat with, pinned people first, then the newest conversation first, each with the last message (text as typed and time) and the unread count. Do not build it by loading every user (chat/users/) and do not look users up by email one by one. Show group conversations from the conversations list and channels from the channel list. A search box filters contacts (search=...).
   - Pin and unpin a person (pinned people stay at the top) and Clear chat (hides that 1-to-1 chat only for me) on each contact. A way to start a conversation by picking a user: load the user list only for that picker, once.
   - Group chat: a group of a few people is a direct conversation with several emails (to / with = all the other emails). Everyone in it gets the messages live, with unread counts. Use this for "New group".
   - Channels (named rooms): only a member of a channel gets its messages live. Show the channels with whether the user is a member, and a Join button for public channels (or add users from my backend). Do not expect live messages from a channel the user has not joined.
   - A conversation screen: messages oldest to newest, loading older ones on scroll up, my messages on the right, opened at the newest message.
   - Send text and emoji. Attach photos, videos and files. Record and send voice messages (record audio in the app, upload it, send the link).
   - Sent and read ticks on my messages, "typing..." from the other person, online / offline status of each user.
   - Edit and delete my own messages (show "edited" on an edited message). Delete has two choices: "Delete for everyone" and "Delete for me" (for_me=true, hidden only for me). Select several messages and delete them at once (up to 100). Emoji reactions.
   - Replies: a "Reply" action opens a thread under a message (list, add and delete replies, with their own emoji reactions). Replies are not pushed live: load the thread when it is opened.
   - Message rules: my organization may switch on moderation rules in the WibeChat dashboard. Sending or editing a message can then be refused. When the answer is 422 with code message_blocked, mark the message as not sent and show the error text from the answer ("This message can't be sent."), with no retry. When it is 403 with code sending_restricted, show that text with the end time (restricted_until, null = no end) and switch off the message box. When a chat opens, read GET chat/moderation/status/ with the user's sign-in: if can_send is false, switch off the message box and show the reason. A message that comes back with *** in it was delivered that way: show it as it is.
   - Profile and safety (when wanted), all with the user sign-in: profile picture with POST chat/me/avatar/ (multipart field file; DELETE removes it); block a person with POST chat/blocked/<email>/, unblock with DELETE, list with GET chat/blocked/ and leave blocked people out of the chats screen and message list (blocking only silences them, their messages are still delivered); delete-my-account with DELETE chat/me/?permanent=true after a confirm dialog (DELETE chat/me/ only deactivates), then sign the user out.
5. Calls: "Voice call" and "Video call" buttons in a 1-to-1 conversation. The app asks my backend for a call token at POST /calls/token (logged-in users only). The backend takes the identity from the logged-in user, never from the request body, checks that the user may join the room, creates the token with the call key and returns {"token": "...", "server_url": "..."}.
6. Ringing: WibeChat connects the call; telling the other person "you have a call" is my app's job. Keep each call on my backend (caller, callee, room, voice or video, status: ringing, accepted, declined, cancelled, missed, ended) with endpoints to start, accept, decline, cancel and end it, and deliver changes to both apps at once (server-sent events or a WebSocket from my backend).
7. A call screen with mute, camera on/off, speaker, leave and the other person's video; an incoming-call screen with Accept and Decline.
8. Clear error messages when a request fails (errors are listed at https://developer.wibechat.com/api-reference/#errors).

Rules that make it feel right (each one is a bug testers report when it is missing)
- Show a sent message on the screen at once, marked as sending, then confirm it when the request returns. Never wait for the server before showing it. If it fails, mark it failed with a retry. The same for a file: show it at once as uploading, with a retry if it fails.
- When the same message also arrives through live updates, do not show it twice (match by message id).
- Wrap long messages onto several lines inside the bubble (word-break / soft wrap); a long word or link must not stretch the screen.
- Message fields: a 1-to-1 or group message has type "private" and display_recipient is a list of people; a channel message has type "stream" and display_recipient is the channel name. You send with type "direct". content is HTML and emoji in it are real characters: show it as HTML.
- Ticks: one tick when the send returns an id, two (or coloured) when the other person has read it. Mark a conversation read when the user opens it and when a message arrives while it is open. Read status is not pushed to the sender: while a conversation is open, ask who has read my newest message (read-by), and slow down by yourself: every 10 seconds for the first minute, then every 30 seconds, then every 60 seconds, and stop asking once it is read. Only for the newest own message of the open conversation. Read checks have their own allowance of 1,000 an hour per user, separate from other requests.
- Typing: send "typing" when the user types (at most every few seconds) and "stopped" after 5 seconds without typing or when the message is sent. Hide the other person's "typing..." when they stop, when their message arrives, or if no update arrives for 10 seconds.
- Online status: tell WibeChat the user is online when the app opens and about once a minute while it is open. Show a dot from presence; treat no update for a few minutes as offline.
- Files and voice notes: uploaded files are private links. Ask WibeChat for a viewable link just before showing an image or playing audio (it lasts about a minute), and show audio with a player.
- Edits: the live update_message event has edited: true and edit_timestamp; show "edited" from it without reloading.
- Live updates connection: show "Reconnecting..." only while it is really down. Reconnect by itself when the app comes back to the screen or the network returns, and reload the open conversation after reconnecting. Never disable the Send or Call buttons because of the banner.
- Ringtone: play a ringing sound for the caller (ringback) and the callee (ringtone) while the call is ringing, and stop it on accept, decline, cancel or timeout. Ring for 30 seconds, then mark the call missed.
- Call notices ("Call cancelled", "Call ended", "Call declined", "Missed call"): show each as a short notice for 3 seconds, then remove it. Show each person the notice from their own side ("You cancelled the call" for the caller, "Missed call from Alice" for the other). Do not send call status as chat messages.
- Load things once, not on every screen: fetch the chat login once per app session and keep it, create one WibeChat client for the whole app, load the contacts list when the chats screen opens and after reconnecting (in between, update it from live updates), and load the user list only for the new-chat picker. Never reload the session, the login or the full user list on each navigation or render.
- Do not poll WibeChat for new messages; use live updates. The limit is 1,000 requests an hour per user, counted over the last 60 minutes, so a user who passes it can be short of requests for up to an hour.

Backend details
- Install the Python SDK: pip install "wibechat>=0.19.0". Use WibechatChat (chat key) for chat and WibechatClient (call key) for calls. Create each client once and reuse it.
- Chat users: chat.create_user(email=..., full_name=...) once at sign-up.
- Chat login: GET /chat/login (logged-in users only) returns chat.get_user_login(<the logged-in user's email>) as {"email": ..., "api_key": ...}. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with chat.add_channel_members(channel, [emails]) or chat.create_channel(name=..., members=[...]); chat.get_channel_members(channel) lists them.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Errors: catch WibechatAPIError (it has status_code and message). From 0.15.0 it also covers network failures (WibechatConnectionError, status_code 503), so one except is enough. In tests, raise WibechatAPIError(status_code, message) from the mock.
- Calls: besides the token endpoint, the backend can end a call for someone with client.remove_participant(room, identity) and see who is in a room with client.list_participants(room).
- Recording (optional, needs wibechat 0.16.0 or later): client.start_recording(room) returns a recording with an id; client.stop_recording(id); client.get_recording(id) gives status and, once status is "completed", download_url; client.list_recordings(room=...) and client.delete_recording(id). Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: client.get_token(room_name=..., user_identity=..., user_name=...) and return {"token": token.access_token, "server_url": token.server_url}.

App details
- Install @wibechat/react (2.6.0 or later) and @wibechat/core (1.9.0 or later) and import "@wibechat/react/styles.css".
- Chat: after login, fetch the chat login from my backend (GET /chat/login) and wrap the chat screens in <WibeChatProvider userLogin={login}>. It connects live updates and keeps the user online. Do not give the provider an apiKey.
- Ready-made screen: <ChatWindow height="100vh" />. It already has 1-to-1 conversations with unread counts, "New chat", channels with a "Join" button, my messages on the right, ticks, typing, reactions, edit and delete, photos, files, recorded voice messages and a "Reconnecting..." bar. Use it unless I ask for my own design.
- My own design: the hooks useConversations, useMessages({ with }) or useMessages({ channel }), useChannels (isMember, joinChannel, leaveChannel), useTyping, useReadBy, usePresence, useFileUrl, useConnectionState and useWibeChat (currentUser, currentUserId). useMessages gives sendMessage, sendFile, retry, editMessage, deleteMessage, addReaction, removeReaction, markRead, loadMore and refetch; sent messages and files show at once (pending, failed, localId, localFile). Share one useMessages() result between <MessageList controller={chat} ownOnRight> and <MessageInput onSend={chat.sendMessage} onSendFile={chat.sendFile} voiceMessages>. Every hook, option and prop is in https://developer.wibechat.com/sdk-reference/index.md.
- Chats screen, pins, replies: useContacts({ search }) gives contacts (pinned first, with unread_count and last_message) and pin(email) / unpin(email), and stays up to date from live updates; use it instead of useUsers for the chats screen. useReplies(messageId) gives replies, replyCount, loadOlder, sendReply, deleteReply, addReaction and removeReaction. useMessages().deleteMessage(id, { forMe: true }) deletes for me. For the rest use the client of useWibeChat(): client.chat.deleteMessages(ids), client.chat.clearConversation({ with }).
- The hooks already follow the rules above: useReadBy checks at 10 seconds and slows down by itself, useTyping hides a typer after 10 seconds, and emoji arrive as characters. Do not write your own pollers next to them.
- Calls: fetch a token from my backend and show <CallRoom token={...} serverUrl={...} onLeave={...} onError={...} />. It has microphone, camera, screen share, speaker and leave buttons (showScreenShare and showChat switch two of them). CallButton and useCallToken may be used only with tokenEndpoint pointing at my backend (they POST { room, identity, name, ttl } and expect { token }); never use them without it, and never put a key in a NEXT_PUBLIC_ or VITE_ variable.
- Recording (only when I ask for it, needs @wibechat/react 2.3.0 or later): put <RecordButton room={...} recordingEndpoint="/calls/recording" /> on the call screen (my backend's recording route). For my own design use useCallRecording({ room, recordingEndpoint }), which gives { isRecording, loading, error, start, stop }. Never record from the browser with a key.

When you are done
- List every file you created or changed.
- Give me the commands to install and run everything, and how to test with two users (two browser windows or two phones): a 1-to-1 chat with ticks and typing, a photo and a voice message, a channel both have joined, the chats screen (unread count, pin, clear chat), delete for me, a reply thread, and a call that rings, is accepted and is ended.
- Add tests for the backend endpoints: a logged-out user gets 401, a logged-in user gets a result. Mock WibeChat in the tests.
- Check that no wb_chat_ or wb_call_ key is in the app code or in git.
````

### Backend details, for each backend

#### Backend: Django with Django REST Framework

```text
- Install the Python SDK: pip install "wibechat>=0.19.0". Use WibechatChat (chat key) for chat and WibechatClient (call key) for calls. Create each client once and reuse it.
- Chat users: chat.create_user(email=..., full_name=...) once at sign-up.
- Chat login: GET /chat/login (logged-in users only) returns chat.get_user_login(<the logged-in user's email>) as {"email": ..., "api_key": ...}. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with chat.add_channel_members(channel, [emails]) or chat.create_channel(name=..., members=[...]); chat.get_channel_members(channel) lists them.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Errors: catch WibechatAPIError (it has status_code and message). From 0.15.0 it also covers network failures (WibechatConnectionError, status_code 503), so one except is enough. In tests, raise WibechatAPIError(status_code, message) from the mock.
- Calls: besides the token endpoint, the backend can end a call for someone with client.remove_participant(room, identity) and see who is in a room with client.list_participants(room).
- Recording (optional, needs wibechat 0.16.0 or later): client.start_recording(room) returns a recording with an id; client.stop_recording(id); client.get_recording(id) gives status and, once status is "completed", download_url; client.list_recordings(room=...) and client.delete_recording(id). Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: client.get_token(room_name=..., user_identity=..., user_name=...) and return {"token": token.access_token, "server_url": token.server_url}.
```

#### Backend: FastAPI

```text
- Install the Python SDK: pip install "wibechat>=0.19.0". Use WibechatChat (chat key) for chat and WibechatClient (call key) for calls. Create each client once and reuse it.
- The SDK is synchronous: call it through run_in_threadpool in async routes.
- Chat users: chat.create_user(email=..., full_name=...) once at sign-up.
- Chat login: GET /chat/login (logged-in users only) returns chat.get_user_login(<the logged-in user's email>) as {"email": ..., "api_key": ...}. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with chat.add_channel_members(channel, [emails]) or chat.create_channel(name=..., members=[...]); chat.get_channel_members(channel) lists them.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Errors: catch WibechatAPIError (it has status_code and message). From 0.15.0 it also covers network failures (WibechatConnectionError, status_code 503), so one except is enough. In tests, raise WibechatAPIError(status_code, message) from the mock.
- Calls: besides the token endpoint, the backend can end a call for someone with client.remove_participant(room, identity) and see who is in a room with client.list_participants(room).
- Recording (optional, needs wibechat 0.16.0 or later): client.start_recording(room) returns a recording with an id; client.stop_recording(id); client.get_recording(id) gives status and, once status is "completed", download_url; client.list_recordings(room=...) and client.delete_recording(id). Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: client.get_token(room_name=..., user_identity=..., user_name=...) and return {"token": token.access_token, "server_url": token.server_url}.
```

#### Backend: Flask

```text
- Install the Python SDK: pip install "wibechat>=0.19.0". Use WibechatChat (chat key) for chat and WibechatClient (call key) for calls. Create each client once (for example in the app factory) and reuse it.
- Chat users: chat.create_user(email=..., full_name=...) once at sign-up.
- Chat login: GET /chat/login (logged-in users only) returns chat.get_user_login(<the logged-in user's email>) as {"email": ..., "api_key": ...}. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with chat.add_channel_members(channel, [emails]) or chat.create_channel(name=..., members=[...]); chat.get_channel_members(channel) lists them.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Errors: catch WibechatAPIError (it has status_code and message). From 0.15.0 it also covers network failures (WibechatConnectionError, status_code 503), so one except is enough. In tests, raise WibechatAPIError(status_code, message) from the mock.
- Calls: besides the token endpoint, the backend can end a call for someone with client.remove_participant(room, identity) and see who is in a room with client.list_participants(room).
- Recording (optional, needs wibechat 0.16.0 or later): client.start_recording(room) returns a recording with an id; client.stop_recording(id); client.get_recording(id) gives status and, once status is "completed", download_url; client.list_recordings(room=...) and client.delete_recording(id). Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: client.get_token(room_name=..., user_identity=..., user_name=...) and return {"token": token.access_token, "server_url": token.server_url}.
```

#### Backend: Node.js (Express, or Next.js route handlers if my app is Next.js)

```text
- Install the JavaScript SDK: npm install @wibechat/core (1.9.0 or later). Use one new WibeChatClient({ apiKey }) per key: the chat key for chat, the call key for calls.
- Chat users: client.chat.createUser({ email, full_name }) once at sign-up.
- Chat login: GET /chat/login (logged-in users only) returns client.chat.getUserLogin(<the logged-in user's email>) as { email, api_key }. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with client.chat.addChannelMembers(name, emails) after client.chat.createChannel({ name }); client.chat.getChannelMembers(name) lists them.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: besides the token endpoint, the backend can end a call for someone with client.calls.removeParticipant(room, identity) and see who is in a room with client.calls.listParticipants(room).
- Recording (optional, needs @wibechat/core 1.6.0 or later): client.calls.startRecording(room) returns a recording with an id; client.calls.stopRecording(id); client.calls.getRecording(id) gives status and, once status is "completed", download_url; client.calls.listRecordings({ room }) and client.calls.deleteRecording(id). Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: client.calls.createToken({ room, identity, name }) and return { token, server_url: "wss://call.wibechat.com" }.
```

#### Backend: NestJS

```text
- Install the JavaScript SDK: npm install @wibechat/core (1.9.0 or later). Wrap it in one injectable WibeChatService that holds a WibeChatClient for the chat key and one for the call key, read through ConfigService.
- Chat users: client.chat.createUser({ email, full_name }) once at sign-up.
- Chat login: GET /chat/login behind my existing guard returns client.chat.getUserLogin(<the logged-in user's email>) as { email, api_key }. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with client.chat.addChannelMembers(name, emails) after client.chat.createChannel({ name }); client.chat.getChannelMembers(name) lists them.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: besides the token endpoint, the backend can end a call for someone with client.calls.removeParticipant(room, identity) and see who is in a room with client.calls.listParticipants(room).
- Recording (optional, needs @wibechat/core 1.6.0 or later): client.calls.startRecording(room) returns a recording with an id; client.calls.stopRecording(id); client.calls.getRecording(id) gives status and, once status is "completed", download_url; client.calls.listRecordings({ room }) and client.calls.deleteRecording(id). Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: client.calls.createToken({ room, identity, name }) and return { token, server_url: "wss://call.wibechat.com" }.
```

#### Backend: Laravel (PHP)

```text
- There is no WibeChat SDK for PHP yet, so call the WibeChat REST API from the backend: base URL https://gateway.wibechat.com/api/gateway/, header Authorization: Bearer <key>. Every endpoint and field is in https://developer.wibechat.com/openapi.json.
- Put all WibeChat calls in one small service class that uses Laravel's Http client (Http::withToken(...)->timeout(10)). Read the keys through config/services.php (env() only inside config files).
- Chat users: POST chat/users/ with {"email": ..., "full_name": ...} and the chat key, once at sign-up.
- Chat login: GET /chat/login (logged-in users only) calls POST chat/users/token/ with {"email": <the logged-in user's email>} and the chat key, and returns {"email": ..., "api_key": ...} to the app. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with POST chat/channels/members/ {"channel": ..., "emails": [...]} and the chat key (DELETE removes them), or send "members" when creating the channel with POST chat/channels/.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: DELETE calls/rooms/<room>/participants/<identity>/ ends a call for someone; GET calls/rooms/<room>/participants/ lists who is in a room.
- Recording (optional): POST calls/recordings/ with {"room": ...} starts one and returns recording.id; POST calls/recordings/<id>/stop/ stops it; GET calls/recordings/<id>/ gives status and, once status is "completed", download_url; GET calls/recordings/?room=... lists; DELETE calls/recordings/<id>/ deletes. Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: POST calls/token/ with {"room": ..., "identity": ..., "name": ...} and the call key; the reply has "token". Return {"token": ..., "server_url": "wss://call.wibechat.com"}.
```

#### Backend: Spring Boot (Java)

```text
- There is no WibeChat SDK for Java yet, so call the WibeChat REST API from the backend: base URL https://gateway.wibechat.com/api/gateway/, header Authorization: Bearer <key>. Every endpoint and field is in https://developer.wibechat.com/openapi.json.
- Put all WibeChat calls in one small service class that uses Spring's RestClient (or WebClient) with timeouts. Bind the keys from application.properties, for example wibechat.chat-api-key=${WIBECHAT_CHAT_API_KEY}.
- Chat users: POST chat/users/ with {"email": ..., "full_name": ...} and the chat key, once at sign-up.
- Chat login: GET /chat/login (logged-in users only) calls POST chat/users/token/ with {"email": <the logged-in user's email>} and the chat key, and returns {"email": ..., "api_key": ...} to the app. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with POST chat/channels/members/ {"channel": ..., "emails": [...]} and the chat key (DELETE removes them), or send "members" when creating the channel with POST chat/channels/.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: DELETE calls/rooms/<room>/participants/<identity>/ ends a call for someone; GET calls/rooms/<room>/participants/ lists who is in a room.
- Recording (optional): POST calls/recordings/ with {"room": ...} starts one and returns recording.id; POST calls/recordings/<id>/stop/ stops it; GET calls/recordings/<id>/ gives status and, once status is "completed", download_url; GET calls/recordings/?room=... lists; DELETE calls/recordings/<id>/ deletes. Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: POST calls/token/ with {"room": ..., "identity": ..., "name": ...} and the call key; the reply has "token". Return {"token": ..., "server_url": "wss://call.wibechat.com"}.
```

#### Backend: Go

```text
- There is no WibeChat SDK for Go yet, so call the WibeChat REST API from the backend: base URL https://gateway.wibechat.com/api/gateway/, header Authorization: Bearer <key>. Every endpoint and field is in https://developer.wibechat.com/openapi.json.
- Put all WibeChat calls in one small service class that uses net/http with an http.Client that has a Timeout. Read the keys with os.Getenv at start-up and stop with a clear error if one is missing.
- Chat users: POST chat/users/ with {"email": ..., "full_name": ...} and the chat key, once at sign-up.
- Chat login: GET /chat/login (logged-in users only) calls POST chat/users/token/ with {"email": <the logged-in user's email>} and the chat key, and returns {"email": ..., "api_key": ...} to the app. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with POST chat/channels/members/ {"channel": ..., "emails": [...]} and the chat key (DELETE removes them), or send "members" when creating the channel with POST chat/channels/.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: DELETE calls/rooms/<room>/participants/<identity>/ ends a call for someone; GET calls/rooms/<room>/participants/ lists who is in a room.
- Recording (optional): POST calls/recordings/ with {"room": ...} starts one and returns recording.id; POST calls/recordings/<id>/stop/ stops it; GET calls/recordings/<id>/ gives status and, once status is "completed", download_url; GET calls/recordings/?room=... lists; DELETE calls/recordings/<id>/ deletes. Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: POST calls/token/ with {"room": ..., "identity": ..., "name": ...} and the call key; the reply has "token". Return {"token": ..., "server_url": "wss://call.wibechat.com"}.
```

#### Backend: Ruby on Rails

```text
- There is no WibeChat SDK for Ruby yet, so call the WibeChat REST API from the backend: base URL https://gateway.wibechat.com/api/gateway/, header Authorization: Bearer <key>. Every endpoint and field is in https://developer.wibechat.com/openapi.json.
- Put all WibeChat calls in one small service class that uses Faraday (or Net::HTTP) with timeouts. Read the keys with ENV.fetch, or from Rails credentials.
- Chat users: POST chat/users/ with {"email": ..., "full_name": ...} and the chat key, once at sign-up.
- Chat login: GET /chat/login (logged-in users only) calls POST chat/users/token/ with {"email": <the logged-in user's email>} and the chat key, and returns {"email": ..., "api_key": ...} to the app. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with POST chat/channels/members/ {"channel": ..., "emails": [...]} and the chat key (DELETE removes them), or send "members" when creating the channel with POST chat/channels/.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: DELETE calls/rooms/<room>/participants/<identity>/ ends a call for someone; GET calls/rooms/<room>/participants/ lists who is in a room.
- Recording (optional): POST calls/recordings/ with {"room": ...} starts one and returns recording.id; POST calls/recordings/<id>/stop/ stops it; GET calls/recordings/<id>/ gives status and, once status is "completed", download_url; GET calls/recordings/?room=... lists; DELETE calls/recordings/<id>/ deletes. Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: POST calls/token/ with {"room": ..., "identity": ..., "name": ...} and the call key; the reply has "token". Return {"token": ..., "server_url": "wss://call.wibechat.com"}.
```

#### Backend: ASP.NET Core (C#)

```text
- There is no WibeChat SDK for C# yet, so call the WibeChat REST API from the backend: base URL https://gateway.wibechat.com/api/gateway/, header Authorization: Bearer <key>. Every endpoint and field is in https://developer.wibechat.com/openapi.json.
- Put all WibeChat calls in one small service class that uses a typed HttpClient registered with IHttpClientFactory. Read the keys from configuration (environment variables), never from appsettings.json in git.
- Chat users: POST chat/users/ with {"email": ..., "full_name": ...} and the chat key, once at sign-up.
- Chat login: GET /chat/login (logged-in users only) calls POST chat/users/token/ with {"email": <the logged-in user's email>} and the chat key, and returns {"email": ..., "api_key": ...} to the app. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with POST chat/channels/members/ {"channel": ..., "emails": [...]} and the chat key (DELETE removes them), or send "members" when creating the channel with POST chat/channels/.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: DELETE calls/rooms/<room>/participants/<identity>/ ends a call for someone; GET calls/rooms/<room>/participants/ lists who is in a room.
- Recording (optional): POST calls/recordings/ with {"room": ...} starts one and returns recording.id; POST calls/recordings/<id>/stop/ stops it; GET calls/recordings/<id>/ gives status and, once status is "completed", download_url; GET calls/recordings/?room=... lists; DELETE calls/recordings/<id>/ deletes. Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: POST calls/token/ with {"room": ..., "identity": ..., "name": ...} and the call key; the reply has "token". Return {"token": ..., "server_url": "wss://call.wibechat.com"}.
```

#### Backend: Rust (Axum or Actix Web)

```text
- There is no WibeChat SDK for Rust yet, so call the WibeChat REST API from the backend: base URL https://gateway.wibechat.com/api/gateway/, header Authorization: Bearer <key>. Every endpoint and field is in https://developer.wibechat.com/openapi.json.
- Put all WibeChat calls in one small client struct that uses reqwest with a timeout and serde for the JSON, kept in the app state and reused. Read the keys with std::env::var at start-up and stop with a clear error if one is missing.
- Chat users: POST chat/users/ with {"email": ..., "full_name": ...} and the chat key, once at sign-up.
- Chat login: GET /chat/login (logged-in users only) calls POST chat/users/token/ with {"email": <the logged-in user's email>} and the chat key, and returns {"email": ..., "api_key": ...} to the app. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with POST chat/channels/members/ {"channel": ..., "emails": [...]} and the chat key (DELETE removes them), or send "members" when creating the channel with POST chat/channels/.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: DELETE calls/rooms/<room>/participants/<identity>/ ends a call for someone; GET calls/rooms/<room>/participants/ lists who is in a room.
- Recording (optional): POST calls/recordings/ with {"room": ...} starts one and returns recording.id; POST calls/recordings/<id>/stop/ stops it; GET calls/recordings/<id>/ gives status and, once status is "completed", download_url; GET calls/recordings/?room=... lists; DELETE calls/recordings/<id>/ deletes. Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: POST calls/token/ with {"room": ..., "identity": ..., "name": ...} and the call key; the reply has "token". Return {"token": ..., "server_url": "wss://call.wibechat.com"}.
```

#### Backend: Kotlin (Ktor or Spring Boot)

```text
- There is no WibeChat SDK for Kotlin yet, so call the WibeChat REST API from the backend: base URL https://gateway.wibechat.com/api/gateway/, header Authorization: Bearer <key>. Every endpoint and field is in https://developer.wibechat.com/openapi.json.
- Put all WibeChat calls in one small service class that uses the Ktor HttpClient (or Spring's RestClient) with timeouts and kotlinx.serialization for the JSON. Read the keys from the environment (System.getenv or application.conf), never from a file in git.
- Chat users: POST chat/users/ with {"email": ..., "full_name": ...} and the chat key, once at sign-up.
- Chat login: GET /chat/login (logged-in users only) calls POST chat/users/token/ with {"email": <the logged-in user's email>} and the chat key, and returns {"email": ..., "api_key": ...} to the app. The app signs in to WibeChat with it. Never take the email from the request. If my users already had chat accounts before this, do not create them again: when the login by email alone answers 404, ask again with the user's existing chat password, once; that links them.
- Channels: only a member gets a channel's messages live. Add users with POST chat/channels/members/ {"channel": ..., "emails": [...]} and the chat key (DELETE removes them), or send "members" when creating the channel with POST chat/channels/.
- Message rules (optional, admin only, chat key): GET / PATCH chat/moderation/ reads and changes the rules (blocked words, phone numbers, emails, links, handles; each with action flag | mask | block), GET chat/moderation/events/ lists caught messages, POST chat/moderation/restrictions/ with {"user": "<email>", "kind": "warn" | "ban", "reason", "duration_minutes"} warns or bans a user (a ban without duration_minutes has no end) and DELETE chat/moderation/restrictions/<id>/ lifts it. The same is in the dashboard under Moderation, so build this only if I ask for my own admin screen. When my backend sends a message as a user, pass the 422 (code message_blocked) or 403 (code sending_restricted) answer on to the app unchanged.
- Admin reading (optional, only if I ask for an admin screen that shows users' chats, and only when my project has an admin key wb_admin_...): with that key, on the backend only, GET chat/admin/users/?search=, GET chat/admin/conversations/?user=<email>, GET chat/admin/messages/?user=<email>&with_user=<email> (or &group_id=; page back with before=<next_before>), GET chat/admin/files/?user=<email>&path=<path from the message> (answers the file). Python: WibechatAdmin(api_key=...); JavaScript: client.admin on a WibeChatClient made with the admin key. Read only. Never put the admin key in the app; my backend checks the person is an administrator first.
- Users (chat key, backend only): GET chat/users/?search=<text> or ?emails=a,b finds people and GET chat/users/<email>/ is one profile. DELETE chat/users/<email>/ deactivates a user (messages stay; POST chat/users/<email>/reactivate/ brings them back). PATCH chat/users/<email>/ with full_name changes a user's name (in the app, with the user's sign-in: PATCH chat/me/). DELETE chat/users/<email>/?permanent=true deletes the user and their messages for good: only for a delete-my-data request, allow 150 seconds. Never let the app choose whose account is removed: take the email from the logged-in user or check the caller is an admin.
- Calls: DELETE calls/rooms/<room>/participants/<identity>/ ends a call for someone; GET calls/rooms/<room>/participants/ lists who is in a room.
- Recording (optional): POST calls/recordings/ with {"room": ...} starts one and returns recording.id; POST calls/recordings/<id>/stop/ stops it; GET calls/recordings/<id>/ gives status and, once status is "completed", download_url; GET calls/recordings/?room=... lists; DELETE calls/recordings/<id>/ deletes. Only when I ask for call recording. It is off until I switch on Call recording in the WibeChat dashboard (Profile), and a start answers 403 until then. Start only while a call is running in the room (404 otherwise; 409 if the room is already being recorded). download_url is an MP4 link that works for 15 minutes: store the recording id, never the link, and ask again for a fresh link. Only my backend records, with the call key. For the app, add POST /calls/recording for logged-in users allowed to record: {"action": "start", "room": ..., "type": ...} starts, {"action": "stop", "id": ...} stops, and it answers {"recording": <the recording>}. Show people a clear notice that the call is being recorded.
- Call tokens: POST calls/token/ with {"room": ..., "identity": ..., "name": ...} and the call key; the reply has "token". Return {"token": ..., "server_url": "wss://call.wibechat.com"}.
```

### App details, for each app

#### App: React / Next.js web app

```text
- Install @wibechat/react (2.6.0 or later) and @wibechat/core (1.9.0 or later) and import "@wibechat/react/styles.css".
- Chat: after login, fetch the chat login from my backend (GET /chat/login) and wrap the chat screens in <WibeChatProvider userLogin={login}>. It connects live updates and keeps the user online. Do not give the provider an apiKey.
- Ready-made screen: <ChatWindow height="100vh" />. It already has 1-to-1 conversations with unread counts, "New chat", channels with a "Join" button, my messages on the right, ticks, typing, reactions, edit and delete, photos, files, recorded voice messages and a "Reconnecting..." bar. Use it unless I ask for my own design.
- My own design: the hooks useConversations, useMessages({ with }) or useMessages({ channel }), useChannels (isMember, joinChannel, leaveChannel), useTyping, useReadBy, usePresence, useFileUrl, useConnectionState and useWibeChat (currentUser, currentUserId). useMessages gives sendMessage, sendFile, retry, editMessage, deleteMessage, addReaction, removeReaction, markRead, loadMore and refetch; sent messages and files show at once (pending, failed, localId, localFile). Share one useMessages() result between <MessageList controller={chat} ownOnRight> and <MessageInput onSend={chat.sendMessage} onSendFile={chat.sendFile} voiceMessages>. Every hook, option and prop is in https://developer.wibechat.com/sdk-reference/index.md.
- Chats screen, pins, replies: useContacts({ search }) gives contacts (pinned first, with unread_count and last_message) and pin(email) / unpin(email), and stays up to date from live updates; use it instead of useUsers for the chats screen. useReplies(messageId) gives replies, replyCount, loadOlder, sendReply, deleteReply, addReaction and removeReaction. useMessages().deleteMessage(id, { forMe: true }) deletes for me. For the rest use the client of useWibeChat(): client.chat.deleteMessages(ids), client.chat.clearConversation({ with }).
- The hooks already follow the rules above: useReadBy checks at 10 seconds and slows down by itself, useTyping hides a typer after 10 seconds, and emoji arrive as characters. Do not write your own pollers next to them.
- Calls: fetch a token from my backend and show <CallRoom token={...} serverUrl={...} onLeave={...} onError={...} />. It has microphone, camera, screen share, speaker and leave buttons (showScreenShare and showChat switch two of them). CallButton and useCallToken may be used only with tokenEndpoint pointing at my backend (they POST { room, identity, name, ttl } and expect { token }); never use them without it, and never put a key in a NEXT_PUBLIC_ or VITE_ variable.
- Recording (only when I ask for it, needs @wibechat/react 2.3.0 or later): put <RecordButton room={...} recordingEndpoint="/calls/recording" /> on the call screen (my backend's recording route). For my own design use useCallRecording({ room, recordingEndpoint }), which gives { isRecording, loading, error, start, stop }. Never record from the browser with a key.
```

#### App: Web app built with Vue, Angular, Svelte or plain JavaScript

```text
- Chat: install @wibechat/core (1.9.0 or later). After login, fetch the chat login from my backend (GET /chat/login) and make one client for the whole app: const client = createUserClient(login). Use client.chat.* for every chat action (no user argument needed) and client.events for live updates (client.connectRealTime()). Build the screens in my framework.
- Chats screen: client.chat.getContacts({ search }) (one request, pinned first), client.chat.pinContact(email) / unpinContact(email). Delete: client.chat.deleteMessage(id) for everyone, deleteMessage(id, { forMe: true }) for me, deleteMessages(ids), clearConversation({ with }). Replies: getReplies(id, { before_id }), addReply(id, content), deleteReply(replyId), addReplyReaction / removeReplyReaction.
- Channels: client.chat.getChannels() gives is_member for each channel; client.chat.joinChannel(name) and leaveChannel(name) for public channels.
- Calls: there is no WibeChat component for my framework yet. Install react, react-dom and @wibechat/react (2.6.0 or later), import "@wibechat/react/styles.css", and on the call page mount <CallRoom token={...} serverUrl={...} onLeave={...} onError={...} /> into one element with createRoot from react-dom/client. Unmount it when the call ends.
- Recording (only when I ask for it): add a Record button that POSTs {"action": "start", "room": ...} and later {"action": "stop", "id": ...} to my backend's POST /calls/recording, and show "This call is being recorded" while it runs.
- Never put a key in the front-end code or its build variables.
```

#### App: Flutter app for Android and iOS

```text
- Add wibechat_flutter ^0.13.0 to pubspec.yaml (not an older ^0.x.0 line: that installs only that 0.x series).
- Chat: after login, fetch the chat login from my backend (GET /chat/login) and create one WibeChatChat(email: ..., apiKey: ...) for the whole app. Use its methods for every chat action and listen to chat.events for live updates and chat.connectionState for the connection banner. Call chat.dispose() on logout. Build the screens with Flutter widgets.
- Chats screen: chat.getContacts(search: ...) (one request, pinned first), chat.pinContact(email) / unpinContact(email). Delete: chat.deleteMessage(id) for everyone, deleteMessage(id, forMe: true) for me, deleteMessages(ids), clearConversation(email). Replies: getReplies(id, beforeId: ...), addReply(id, content), deleteReply(replyId), addReplyReaction / removeReplyReaction.
- Channels: the Flutter package has no join method yet, so add users to channels from my backend (see Backend details).
- Calls: use WibeChatCall with backendTokenProvider pointing at my POST /calls/token, sending my login token in the headers. Add the Android and iOS camera and microphone permissions from the docs.
- Call audio: join with call.join(room, video: isVideo, speakerphone: isVideo), so video calls start on the loudspeaker and voice calls on the earpiece. The Speaker button calls call.setSpeakerphoneEnabled(on, force: true); use force only for a tap on that button. On iPhone, when calls are answered on the system call screen (CallKit), call join only after the call's audio session is active.
- Recording (only when I ask for it): WibeChatCallRecorder(Uri.parse(<my POST /calls/recording>), headers: ...) with recorder.start(room), recorder.stop(), recorder.isRecording and recorder.error; it is a ChangeNotifier. Show "This call is being recorded" while it runs.
```

#### App: Native iOS app in Swift (SwiftUI)

```text
- Chat: there is no WibeChat package for Swift yet, so the app calls the WibeChat REST API as the user. After login, fetch the chat login from my backend (GET /chat/login), keep it in the Keychain, and send every chat request to https://gateway.wibechat.com/api/gateway/ with the header Authorization: Bearer wbu_<base64url("email:api_key"), no padding>. The endpoints that work with this sign-in are listed in https://developer.wibechat.com/ai/AGENTS.md; no "user" field is needed.
- Chats screen: GET chat/contacts/?search=... (one request, pinned first); POST and DELETE chat/contacts/<email>/pin/ to pin and unpin. Messages: GET and POST chat/messages/, PATCH and DELETE chat/messages/<id>/, POST chat/messages/read/, reactions at chat/messages/<id>/reactions/, typing at chat/typing/, files at chat/files/. Take the exact fields from https://developer.wibechat.com/api-reference/.
- Live updates: open GET events/stream/?email=<email>&user_key=<api_key> (server-sent events, each {"type", "payload"}) with URLSession (a bytes stream read line by line), and reconnect when it drops. Do not poll for new messages next to it.
- Channels: GET chat/channels/ lists them; POST chat/channels/members/ with only {"channel": ...} joins a public channel as this user, DELETE leaves it.
- Put all WibeChat requests in one small client class, so the sign-in header and the base URL are written once.
- Calls: there is no WibeChat call package for Swift yet, and the call screen comes only with the React and Flutter packages. Do not build the call screens (steps 5 to 7) in this app. Build the backend's POST /calls/token so it is ready, leave the call buttons out, and tell me that calls in this app are waiting for the package.
- Never put the chat key or the call key in the app or its build settings. Only the user's own chat login is kept in the app.
```

#### App: Native Android app in Kotlin (Jetpack Compose)

```text
- Chat: there is no WibeChat package for Kotlin on Android yet, so the app calls the WibeChat REST API as the user. After login, fetch the chat login from my backend (GET /chat/login), keep it in EncryptedSharedPreferences, and send every chat request to https://gateway.wibechat.com/api/gateway/ with the header Authorization: Bearer wbu_<base64url("email:api_key"), no padding>. The endpoints that work with this sign-in are listed in https://developer.wibechat.com/ai/AGENTS.md; no "user" field is needed.
- Chats screen: GET chat/contacts/?search=... (one request, pinned first); POST and DELETE chat/contacts/<email>/pin/ to pin and unpin. Messages: GET and POST chat/messages/, PATCH and DELETE chat/messages/<id>/, POST chat/messages/read/, reactions at chat/messages/<id>/reactions/, typing at chat/typing/, files at chat/files/. Take the exact fields from https://developer.wibechat.com/api-reference/.
- Live updates: open GET events/stream/?email=<email>&user_key=<api_key> (server-sent events, each {"type", "payload"}) with OkHttp (okhttp-sse), and reconnect when it drops. Do not poll for new messages next to it.
- Channels: GET chat/channels/ lists them; POST chat/channels/members/ with only {"channel": ...} joins a public channel as this user, DELETE leaves it.
- Put all WibeChat requests in one small client class, so the sign-in header and the base URL are written once.
- Calls: there is no WibeChat call package for Kotlin on Android yet, and the call screen comes only with the React and Flutter packages. Do not build the call screens (steps 5 to 7) in this app. Build the backend's POST /calls/token so it is ready, leave the call buttons out, and tell me that calls in this app are waiting for the package.
- Never put the chat key or the call key in the app or its build settings. Only the user's own chat login is kept in the app.
```

## Give your AI the docs

Paste one of these links into your AI tool, or tell it to read them before it writes code.

| Link | What it is |
|---|---|
| [`developer.wibechat.com/llms-full.txt`](https://developer.wibechat.com/llms-full.txt) | All of the documentation in one plain-text file. The best single link to give an AI. |
| [`developer.wibechat.com/llms.txt`](https://developer.wibechat.com/llms.txt) | A short index of the pages, for tools that read one page at a time. |
| [`developer.wibechat.com/openapi.json`](https://developer.wibechat.com/openapi.json) | The REST API as an OpenAPI 3.1 file: every endpoint, field, reply and error. Ideal for generating code in languages without an SDK. |
| `developer.wibechat.com/<page>/index.md` | Any page as Markdown, for example [`/calling/index.md`](https://developer.wibechat.com/calling/index.md). |

Every page also has **Copy for AI**, **Open in ChatGPT** and **Open in Claude** buttons under its title. Next to **Copy for AI** is your stack: open it and pick your app, your backend, or both (for example Flutter only, or Flutter + Python). The copy then holds only those parts, so the AI is not given code for platforms you do not use. With nothing picked it copies the whole page.

## Connect the docs to your AI tool (MCP)

The WibeChat docs are also an MCP server. Connect it once and your AI tool can search and read the docs itself whenever you ask a WibeChat question, so its answers come from the current docs. It is free, needs no key, and only reads the documentation.

Server address: `https://developer.wibechat.com/mcp` (HTTP).

### Claude Code

```bash
claude mcp add --transport http wibechat-docs https://developer.wibechat.com/mcp
```

### Cursor

`.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "wibechat-docs": {
      "url": "https://developer.wibechat.com/mcp"
    }
  }
}
```

### VS Code (GitHub Copilot)

`.vscode/mcp.json`:

```json
{
  "servers": {
    "wibechat-docs": {
      "type": "http",
      "url": "https://developer.wibechat.com/mcp"
    }
  }
}
```

### Windsurf

`~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "wibechat-docs": {
      "serverUrl": "https://developer.wibechat.com/mcp"
    }
  }
}
```

### Gemini CLI

`~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "wibechat-docs": {
      "httpUrl": "https://developer.wibechat.com/mcp"
    }
  }
}
```

### Claude (desktop app and claude.ai)

Open **Settings → Connectors → Add custom connector**, name it `WibeChat Docs` and paste the server address.

| Tool the AI can use | What it does |
|---|---|
| `search_wibechat_docs` | Finds the parts of the docs that answer a question, with links. Can prefer one platform (React, Python, Flutter, REST API, Django, FastAPI). |
| `get_wibechat_page` | Reads a whole page, such as `calling` or `api-reference`. |
| `list_wibechat_pages` | Lists all pages. |
| `get_wibechat_integration_rules` | Returns the rules in `AGENTS.md`: which key to use, keeping keys on the server, the real SDK methods. |

Then just ask, for example: *“Using the WibeChat docs, add a call token endpoint to my FastAPI app.”*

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
- Install `wibechat>=0.19.0`. Read the call key from the environment variable WIBECHAT_CALL_API_KEY (add it to .env and .env.example; never hard-code it).
- Create one WibechatClient(api_key=...) and reuse it.
- Add POST /calls/token for logged-in users only. Take the identity from request.user (never from the request body), check that the user may join the room, call get_token(room_name=..., user_identity=..., user_name=...) and return {"token": token.access_token, "server_url": token.server_url}. Return 503 on WibechatAPIError (from 0.15.0 it also covers network failures).
- Add a test for the endpoint (logged-out user gets 401, logged-in user gets a token; mock the SDK, and make the mock fail with WibechatAPIError(503, "down") to test the 503).

Flutter:
- Add wibechat_flutter ^0.13.0 and the Android and iOS camera/microphone permissions from the docs.
- Use WibeChatCall with backendTokenProvider pointing at my /calls/token endpoint and my login token in the headers.
- Build a call screen: join, mute, camera on/off, switch camera, speaker, leave, and show call.status and call.remoteVideo. Join with speakerphone: true for video calls and false for voice calls; the Speaker button calls setSpeakerphoneEnabled(on, force: true).
- The call key must never be in the Flutter app.

Show me every file you change and how to test a call between two devices.
```

### Calls: React or Next.js web app

<!--wb:only react-->

```text
Add WibeChat video calls to my React (Next.js) app. Read https://developer.wibechat.com/calling/index.md first.

- Keep the call key (WIBECHAT_CALL_API_KEY, starts with wb_call_) on the server. Do not use a NEXT_PUBLIC_ variable for it.
- Add a server route POST /api/calls/token that checks the logged-in user, creates a call token with @wibechat/core (new WibeChatClient({ apiKey: process.env.WIBECHAT_CALL_API_KEY }).calls.createToken({ room, identity, name })) using the user's own id as identity, and returns { token, serverUrl: "wss://call.wibechat.com" }.
- In the page, install @wibechat/react, import '@wibechat/react/styles.css', fetch a token from my route and show <CallRoom token={...} serverUrl={...} onLeave={...} onError={...} />. If you use CallButton or useCallToken, give them tokenEndpoint="/api/calls/token"; never use them without it.
- Add a "Join call" button and a simple error message if the token request fails.

List the files you change and how to test it with two browser windows.
```

<!--/wb:only-->

### Calls: record a call

<!--wb:only react-->

```text
Add call recording to my app with WibeChat. Calls already work in it. My backend is <FastAPI / Django / Flask / Node.js / other> and my app is <React or Next.js / Flutter / Vue, Angular or plain JavaScript>.
First read https://developer.wibechat.com/calling/index.md (the part "Record a call") and https://developer.wibechat.com/ai/AGENTS.md. Use only the methods and endpoints shown there.

Before you start, remind me: recording is off by default. I must switch on "Call recording" in https://dashboard.wibechat.com (Profile), or every start is refused with 403.

Backend:
- Recording is started with the call key, so it happens on the backend only. Read the key from WIBECHAT_CALL_API_KEY; never put it in the app.
- Python: install "wibechat>=0.19.0" and reuse one WibechatClient. Use client.start_recording(room, recording_type="video" or "audio"), client.stop_recording(id), client.get_recording(id), client.list_recordings(room=...) and client.delete_recording(id). In FastAPI, call them through run_in_threadpool.
- Node.js: @wibechat/core 1.8.0 or later, with client.calls.startRecording(room, type), client.calls.stopRecording(id) and client.calls.getRecording(id).
- Any other language: POST calls/recordings/ with {"room": ...}, POST calls/recordings/<id>/stop/, GET calls/recordings/<id>/, with Authorization: Bearer <call key>, under https://gateway.wibechat.com/api/gateway/.
- Add POST /calls/recording for logged-in users only. It takes {"action": "start", "room": "...", "type": "video"} or {"action": "stop", "id": "..."} and answers {"recording": {...}}. Check that this user may record this room (for example, only the host).
- Pass WibeChat's refusals to the app with the same status and a clear message: 403 recording is switched off, 404 no call is running in that room, 409 the room is already being recorded.
- Save each recording's id with the call in my database. Do not save download_url: it works for 15 minutes only.
- Add GET /calls/recordings/<id> for the people allowed to see it. It asks WibeChat for the recording and returns its status and, when the status is "completed", a fresh download_url. While the status is "stopped" the file is still being saved: tell the app to ask again in a few seconds.
- Add tests: a logged-out user gets 401, start and stop work with the SDK mocked, and 403, 404 and 409 are passed on.

App:
- React or Next.js: put <RecordButton room={...} recordingEndpoint="/calls/recording" /> from @wibechat/react (2.3.0 or later) on the call screen. For my own design use useCallRecording({ room, recordingEndpoint }).
- Flutter: WibeChatCallRecorder(Uri.parse(<my POST /calls/recording>), headers: <my login token>) with recorder.start(room), recorder.stop(), recorder.isRecording and recorder.error. It is a ChangeNotifier.
- Other web apps: a Record button that sends the start and stop requests to my backend route with fetch.
- While a call is being recorded, show "This call is being recorded" to everyone in it. Show the refusal message when the backend refuses.
- Add a screen or a list where an allowed user can open a finished recording. It asks my backend for a fresh link each time.

Things to keep right:
- A call must be running before a recording starts, and one room has one recording at a time.
- A recording also ends by itself when everyone leaves the call.

Show me every file you change and how to test it: start a call between two devices, record for a few seconds, stop, and open the file.
```

<!--/wb:only-->

### Chat: send and show messages from my backend

```text
Add WibeChat chat to my Python backend (tell me if you need Django or FastAPI details). Read https://developer.wibechat.com/chat/index.md and https://developer.wibechat.com/realtime/index.md first.

- Install wibechat>=0.19.0 and read the chat key from WIBECHAT_CHAT_API_KEY (never hard-code it).
- Create one WibechatChat(api_key=...) and reuse it. In FastAPI, call it through run_in_threadpool.
- Add endpoints for logged-in users: list channels, list messages in a channel, and send a message.
- Only a member of a channel gets its messages live: add each user to the channels they should follow with chat.add_channel_members(channel, [email]), or pass members=[...] to create_channel.
- Use real-time events for new messages instead of polling (the API allows 1,000 requests an hour per key, and past it a 429 can last up to an hour).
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
