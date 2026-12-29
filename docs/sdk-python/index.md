<!-- https://developer.wibechat.com/sdk-python/ -->
# Python SDK

Add chat and audio/video calls to a Python backend (Django, FastAPI, Flask or any other) with `wibechat`. Everything on this page is for your server.

| At a glance |  |
|---|---|
| Package | [`wibechat`](https://pypi.org/project/wibechat/) 0.22.0 on PyPI |
| Works with | Python 3.10 or later, any framework. Its only dependency is `requests`. |
| Features | Chat, audio and video calls, call recording, moderation, admin reading |
| You also need | A WibeChat account with its keys, from the dashboard's Profile page |

## What you get

| Class | Key | What it does |
|---|---|---|
| `WibechatChat` | `wb_chat_` | Everything in chat: your app's users, messages, conversations, channels, files, presence, moderation and live events |
| `WibechatClient` | `wb_call_` | Calls: a call token for a user, rooms, the people in a room, and recordings |
| `WibechatAdmin` | `wb_admin_` | Read-only: your users' conversations, for an admin screen. Only for projects where WibeChat has switched it on |

Your app (web or mobile) never gets these keys. It asks your backend, and your backend uses the package.

## Set up in 3 steps

### 1. Install the package

<!--wb:only python-->

`Terminal`:

```
pip install "wibechat>=0.21.0"
```

<!--/wb:only-->

### 2. Put your keys on the server

Copy them from the dashboard: Profile, then API Credentials. Keep them in your server's environment, never in the app and never in git.

`.env`:

```bash
WIBECHAT_CHAT_API_KEY=wb_chat_xxxxxxxxxxxx
WIBECHAT_CALL_API_KEY=wb_call_xxxxxxxxxxxx
```

The package reads these names from the environment. If your project loads `.env` into its own settings (Django with `python-decouple`, for example), pass the key yourself with `api_key=`.

### 3. Make your first calls

<!--wb:only python-->

```python
from wibechat import WibechatChat, WibechatClient

chat = WibechatChat(api_key=settings.WIBECHAT_CHAT_API_KEY)
calls = WibechatClient(api_key=settings.WIBECHAT_CALL_API_KEY)

# When someone signs up in your app, create them in chat
chat.create_user(email="asha@example.com", full_name="Asha Nair")

# When they open the app, give the app their chat login
login = chat.get_user_login("asha@example.com")      # {"email", "api_key", "server_url"}

# When they start or accept a call, give the app a call token
token = calls.get_token(room_name="room-42", user_identity="asha@example.com", user_name="Asha")
# send token.access_token and token.server_url to the app
```

<!--/wb:only-->

The [Quick Start](https://developer.wibechat.com/quickstart/) has the complete Django and FastAPI routes for these two calls.

## Every function

Grouped the same way as the [API Reference](https://developer.wibechat.com/api-reference/). Where a function takes `user=`, it is the email of the chat user the action is done for.

### Users

Your app's users in the chat. On `chat = WibechatChat(...)`. REST: [Users endpoints](https://developer.wibechat.com/api-reference/#api-chat-users).

| Function | What it does |
|---|---|
| `create_user(email=, full_name=)` | Create a chat user. Call it when someone signs up |
| `get_user_login(email)` | The chat login your app needs for this user: `email`, `api_key`, `server_url` |
| `get_users(search=None, emails=None)` | List users; with no arguments, everyone |
| `get_user(email)` | One user's profile |
| `update_user(email, full_name=)` | Change a user's name |
| `deactivate_user(email)`, `reactivate_user(email)` | Switch a user off (messages stay) and back on |
| `delete_user(email)` | Delete a user for good, with their messages. Cannot be undone |
| `set_avatar(file, user=)`, `remove_avatar(user=)` | Set or remove a profile picture; returns the picture's address |
| `block_user(email, user=)`, `unblock_user(email, user=)`, `get_blocked_users(user=)` | A user's blocked list |

<!--wb:only python-->

```python
chat.create_user(email="asha@example.com", full_name="Asha Nair")
login = chat.get_user_login("asha@example.com")
chat.update_user("asha@example.com", full_name="Asha Menon")
people = chat.get_users(search="ash")
chat.deactivate_user("asha@example.com")       # reactivate_user() brings them back
```

<!--/wb:only-->

### Messages

Send and read messages on behalf of a user. REST: [Messages endpoints](https://developer.wibechat.com/api-reference/#api-chat-messages).

| Function | What it does |
|---|---|
| `send_direct_message(to=, content=, user=)` | Send a 1-to-1 or group message as `user`. `to` is an email or a list of emails |
| `send_message(to=, content=, topic=None)` | Send a message to a channel |
| `get_messages(user=, with_users=, num_before=50)` | Read a conversation; `stream=` for a channel. `anchor=` pages back |
| `edit_message(message_id, content=, user=)` | Change a message's text |
| `delete_message(message_id, user=, for_me=False)` | Delete for everyone, or with `for_me=True` hide it for this user only |
| `delete_messages(message_ids, user=)` | Delete 1 to 100 messages for everyone |
| `add_reaction(message_id, emoji, user=)`, `remove_reaction(...)` | Emoji reactions, for example `"heart"` |
| `mark_read(user=, message_ids= \| with_users= \| channel=)` | Mark messages read (read ticks) |
| `get_read_by(message_id, user=)` | Who has read a message |
| `set_typing(user=, to= \| channel=, op="start")` | Show or stop the typing sign |

<!--wb:only python-->

```python
me = "asha@example.com"
chat.send_direct_message(to=["ravi@example.com"], content="Hi Ravi", user=me)
messages = chat.get_messages(user=me, with_users=["ravi@example.com"], num_before=50)
chat.mark_read(user=me, with_users=["ravi@example.com"])
chat.add_reaction(messages[-1].id, "heart", user=me)
```

<!--/wb:only-->

### Conversations and contacts

What the chats screen needs. REST: [Conversations and contacts endpoints](https://developer.wibechat.com/api-reference/#api-chat-conversations).

| Function | What it does |
|---|---|
| `get_conversations(user)` | A user's 1-to-1 and group conversations, newest first |
| `get_contacts(user=, search=None)` | The people a user chats with, pinned first, with unread count and last message |
| `pin_contact(email, user=)`, `unpin_contact(email, user=)` | Pin a person to the top |
| `clear_conversation(user=, with_user=)` | Hide a whole 1-to-1 chat for this user only; returns how many messages |

<!--wb:only python-->

```python
contacts = chat.get_contacts(user="asha@example.com")
chat.pin_contact("ravi@example.com", user="asha@example.com")
```

<!--/wb:only-->

### Reply threads

Replies under one message. REST: [Reply threads endpoints](https://developer.wibechat.com/api-reference/#api-chat-replies).

| Function | What it does |
|---|---|
| `get_replies(message_id, user=, limit=50)` | Replies, oldest first; `before_id=` / `after_id=` to page |
| `add_reply(message_id, content, user=)` | Reply to a message |
| `delete_reply(reply_id, user=)` | Delete a reply |
| `add_reply_reaction(reply_id, emoji, user=)`, `remove_reply_reaction(...)` | Emoji reactions on a reply |

### Channels

Group chats by topic. REST: [Channels endpoints](https://developer.wibechat.com/api-reference/#api-chat-channels).

| Function | What it does |
|---|---|
| `get_streams()` | List the channels |
| `create_channel(name=, description="", is_private=False, members=None)` | Create a channel |
| `add_channel_members(channel, emails)`, `remove_channel_members(channel, emails)` | Change who is in a channel |
| `get_channel_members(channel)` | Who is in a channel |

### Files and presence

Pictures, voice notes, documents, and who is online. REST: [Files and presence endpoints](https://developer.wibechat.com/api-reference/#api-chat-files).

| Function | What it does |
|---|---|
| `upload_file(file, filename=None, user=None)` | Upload a file; returns `{"uri": ...}`. Send it in a message as `[name](uri)` |
| `get_file_url(uri, user=)` | A short-lived link that opens an uploaded file |
| `set_presence(user=, status="active")` | Mark a user online. Call about every minute while they use the app |
| `get_presence()` | Presence for every user, by email |

<!--wb:only python-->

```python
with open("photo.jpg", "rb") as f:
    uri = chat.upload_file(f, "photo.jpg", user="asha@example.com")["uri"]
chat.send_direct_message(to=["ravi@example.com"], content=f"[photo.jpg]({uri})", user="asha@example.com")
```

<!--/wb:only-->

### Moderation

Message rules, caught messages, warnings and bans. The same is in the dashboard under Moderation. REST: [Moderation endpoints](https://developer.wibechat.com/api-reference/#api-chat-moderation).

| Function | What it does |
|---|---|
| `get_moderation_policy()`, `update_moderation_policy(enabled=, rules=)` | Read and change the rules |
| `list_moderation_events(status=None, ...)`, `update_moderation_event(event_id, status)` | Messages the rules caught, and marking them reviewed |
| `warn_user(email, reason)` | Give a warning; the user sees the reason |
| `ban_user(email, reason="", minutes=None)` | Stop a user sending; without `minutes` the ban has no end |
| `lift_restriction(restriction_id)`, `list_restrictions(active=None, ...)` | End a ban; list warnings and bans |
| `moderation_status(user)` | Whether a user can send now, and their warnings |

<!--wb:only python-->

```python
from wibechat import MessageBlockedError, SendingRestrictedError

try:
    chat.send_direct_message(to=["ravi@example.com"], content=text, user="asha@example.com")
except MessageBlockedError as e:
    ...   # a rule blocked it: answer your app with 422 and e.message
except SendingRestrictedError as e:
    ...   # the sender is banned: answer with 403, e.restricted_until
```

<!--/wb:only-->

### Admin reading

Read your users' conversations for an admin screen. On `admin = WibechatAdmin(...)`, with the admin key. See [Admin: read users' conversations](https://developer.wibechat.com/chat/#chat-admin-read). REST: [Admin reading endpoints](https://developer.wibechat.com/api-reference/#api-chat-admin).

| Function | What it does |
|---|---|
| `get_users(search=None)` | Your chat users, sorted by name |
| `get_conversations(user)` | One user's conversations, newest first |
| `get_messages(user, with_user= \| group_id=, before=None, limit=None)` | One conversation, a page at a time |
| `get_file(path, user)` | A picture or file from a message: `(bytes, content_type)` |

<!--wb:only python-->

```python
from wibechat import WibechatAdmin

admin = WibechatAdmin(api_key=settings.WIBECHAT_ADMIN_API_KEY)
chats = admin.get_conversations("asha@example.com")
page = admin.get_messages("asha@example.com", with_user="ravi@example.com", limit=50)
```

<!--/wb:only-->

### Calls

On `calls = WibechatClient(...)`, with the call key. REST: [Calls endpoints](https://developer.wibechat.com/api-reference/#api-calling).

| Function | What it does |
|---|---|
| `get_token(room_name=, user_identity=, user_name=None, ttl_seconds=3600)` | A call token for one user in one room: `.access_token`, `.server_url` |
| `list_rooms()`, `create_room(name=)` | Active rooms. A room is also created when the first person joins |
| `list_participants(room)` | Who is in a room now |
| `remove_participant(room, identity)` | End the call for one person (hang up for the other side) |

### Call recordings

Recording must be switched on for your project in the dashboard. REST: [Call recordings endpoints](https://developer.wibechat.com/api-reference/#api-call-recordings).

| Function | What it does |
|---|---|
| `start_recording(room, recording_type="video")` | Start recording a room with a call in progress |
| `stop_recording(recording_id)` | Stop it; the file is ready when `status` is `completed` |
| `get_recording(recording_id)` | One recording; `download_url` is valid for 15 minutes |
| `list_recordings(room=None, status=None, page=1)`, `delete_recording(recording_id)` | List and delete recordings |

### Live events

Receive new messages, typing and presence as they happen. It reconnects on its own.

<!--wb:only python-->

```python
for event in chat.stream_events(event_types=["message"]):
    print(event["payload"]["message"]["content"])
```

<!--/wb:only-->

## Errors

| Error | When |
|---|---|
| `WibechatAPIError` | Any error answer. Has `status_code` and `message` (a text you can show) |
| `MessageBlockedError` | A moderation rule blocked the message (422) |
| `SendingRestrictedError` | The sender is banned (403). Has `restricted_until` |
| `WibechatConnectionError` | WibeChat could not be reached or did not answer in time. Also a `WibechatAPIError` with `status_code` 503 |

<!--wb:only python-->

```python
from wibechat import WibechatAPIError

try:
    chat.create_user(email="asha@example.com", full_name="Asha Nair")
except WibechatAPIError as e:
    print(e.status_code, e.message)
```

<!--/wb:only-->

## Next steps

- [Quick Start](https://developer.wibechat.com/quickstart/): the full Django and FastAPI routes.
- [Chat Integration](https://developer.wibechat.com/chat/) and [Calling Integration](https://developer.wibechat.com/calling/): how each feature works, with examples.
- [SDK Reference](https://developer.wibechat.com/sdk-reference/) (Python tab): what each function returns.
- [Changelog](https://developer.wibechat.com/changelog/): what changed in each version.
- [Integrate with AI](https://developer.wibechat.com/ai/): a ready prompt that builds this set-up in your project.
