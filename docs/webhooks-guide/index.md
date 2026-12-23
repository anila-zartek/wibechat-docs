<!-- https://developer.wibechat.com/webhooks-guide/ -->
# Webhooks Guide

Get a request on your own server when a call starts or ends, or when an invoice is created or paid: the events, how to set up an endpoint, sample data for each event, and working examples.

## How webhooks work

You give WibeChat a public `https://` address on your server (an **endpoint**) and choose the events you want. When one of them happens, WibeChat sends a `POST` request with a JSON body to that address. Your server checks the signature, answers `200`, and does its work.

Use webhooks for things your server must know even when no app is open: saving how long a call lasted, marking a user as "in a call", or recording that an invoice was paid. For live updates inside an app, such as new messages and typing, use [Real-time Events](https://developer.wibechat.com/realtime/) instead.

## Events

| Event | Sent when | `data` fields |
|---|---|---|
| `call.participant_joined` | Someone joined a call | `room`, `room_id`, `call_type`, `participant`, `timestamp` |
| `call.participant_left` | Someone left a call | the same |
| `call.ended` | A call ended: its room closed | `room`, `room_id`, `call_type`, `duration_seconds`, `timestamp` |
| `invoice.created` | A monthly invoice was created for your organization | `invoice_id`, `status`, `currency`, `total`, `period_start`, `period_end`, `due_date` |
| `invoice.paid` | An invoice was paid | the same |

> **Chat events:** There are no webhooks for chat messages yet. To follow new messages from your server, use the organization's [live event stream](https://developer.wibechat.com/api-reference/#ep-events-stream-get).

## Set up an endpoint

### Add a route on your server

It must accept `POST` on a public `https://` address. Addresses on a local or private network are refused, and redirects are not followed. Copy one of the [examples](https://developer.wibechat.com/webhooks-guide/#wh-examples) below to start.

### Add the endpoint in the dashboard

Open the [Webhooks page of the dashboard](https://dashboard.wibechat.com/dashboard/webhooks), enter the address under **Add an endpoint** and tick the events you want. An organization can have up to 5 endpoints, each with its own events.

### Copy the signing secret

Each endpoint has its own signing secret, starting with `whsec_`. Show or copy it from the endpoint's card and put it in your server's environment, for example as `WIBECHAT_WEBHOOK_SECRET`. Never put it in app or browser code.

### Send a test event

Click **Send test event**. WibeChat sends a `test` event at once and shows whether your server answered. The result also appears under **Recent deliveries**.

### Make a real call

Join and leave a call room from your app. Your server receives `call.participant_joined`, `call.participant_left` and then `call.ended`.

## What a request looks like

`Request`:

```
POST /webhooks/wibechat HTTP/1.1
Content-Type: application/json
User-Agent: WibeChat-Webhooks/1.0
X-WibeChat-Event: call.ended
X-WibeChat-Delivery: evt_1b3d5f7a9c2e4a6b8d0f1e3c
X-WibeChat-Signature: t=1766480400,v1=5f8e2c…
```

| Header | What it holds |
|---|---|
| `X-WibeChat-Event` | The event name, the same as `type` in the body |
| `X-WibeChat-Delivery` | The event's id, the same as `id` in the body. It is the same on every retry, so you can use it to ignore duplicates |
| `X-WibeChat-Signature` | `t=<time>,v1=<signature>`, to prove the request came from WibeChat |

The body always has the same five fields:

| Field | Type | Description |
|---|---|---|
| `id` | string | The event's id, starting with `evt_` |
| `type` | string | The event name |
| `created` | number | When the event was created, in Unix seconds |
| `organization` | object | Your organization: `id` and `name` |
| `data` | object | The event's own fields, listed below |

## Sample data

One example of each event. Times are Unix seconds; invoice dates are `YYYY-MM-DD`.

### `call.participant_joined`

```json
{
  "id": "evt_5c1f0a9b2e7d4c3a8b6f1e2d",
  "type": "call.participant_joined",
  "created": 1766480400,
  "organization": {
    "id": 22,
    "name": "Acme Talk"
  },
  "data": {
    "room": "acmetalk_room1",
    "room_id": "RM_xxxxxxxx",
    "call_type": "video",
    "timestamp": 1766480088,
    "participant": "user-123"
  }
}
```

### `call.participant_left`

```json
{
  "id": "evt_8a2d4f6b1c3e5a7d9b0f2e4c",
  "type": "call.participant_left",
  "created": 1766480400,
  "organization": {
    "id": 22,
    "name": "Acme Talk"
  },
  "data": {
    "room": "acmetalk_room1",
    "room_id": "RM_xxxxxxxx",
    "call_type": "video",
    "timestamp": 1766480398,
    "participant": "user-123"
  }
}
```

### `call.ended`

```json
{
  "id": "evt_1b3d5f7a9c2e4a6b8d0f1e3c",
  "type": "call.ended",
  "created": 1766480400,
  "organization": {
    "id": 22,
    "name": "Acme Talk"
  },
  "data": {
    "room": "acmetalk_room1",
    "room_id": "RM_xxxxxxxx",
    "call_type": "video",
    "timestamp": 1766480400,
    "duration_seconds": 312
  }
}
```

| Call field | Description |
|---|---|
| `room` | The room name you used when you created the call token |
| `room_id` | An id for this one session of the room. A room name used again later gets a new `room_id` |
| `call_type` | `"audio"` or `"video"` |
| `participant` | The `identity` you gave this person in the call token. Not present on `call.ended` |
| `duration_seconds` | How long the call lasted, in whole seconds. Only on `call.ended` |
| `timestamp` | When it happened, in Unix seconds |

### `invoice.created`

```json
{
  "id": "evt_2c4e6a8b0d1f3a5c7e9b1d3f",
  "type": "invoice.created",
  "created": 1766480400,
  "organization": {
    "id": 22,
    "name": "Acme Talk"
  },
  "data": {
    "invoice_id": "INV-2026-12-001",
    "status": "PENDING",
    "currency": "USD",
    "total": "99.00",
    "period_start": "2026-12-01",
    "period_end": "2026-12-31",
    "due_date": "2027-01-15"
  }
}
```

### `invoice.paid`

```json
{
  "id": "evt_3d5f7b9c1e2a4b6d8f0a2c4e",
  "type": "invoice.paid",
  "created": 1766480400,
  "organization": {
    "id": 22,
    "name": "Acme Talk"
  },
  "data": {
    "invoice_id": "INV-2026-12-001",
    "status": "PAID",
    "currency": "USD",
    "total": "99.00",
    "period_start": "2026-12-01",
    "period_end": "2026-12-31",
    "due_date": "2027-01-15"
  }
}
```

| Invoice field | Description |
|---|---|
| `invoice_id` | The invoice number, as shown on the Billing page |
| `status` | `"PENDING"`, `"PAID"` or `"OVERDUE"` |
| `currency` | `"USD"` or `"INR"` |
| `total` | The amount to pay, as text, for example `"99.00"` |
| `period_start`, `period_end` | The month the invoice covers |
| `due_date` | The date the invoice must be paid by |

### `test`

Sent only by the **Send test event** button. It is signed like every other event.

```json
{
  "id": "evt_test_9f8e7d6c5b4a3210",
  "type": "test",
  "created": 1766480400,
  "organization": {
    "id": 22,
    "name": "Acme Talk"
  },
  "data": {
    "message": "This is a test event from WibeChat."
  }
}
```

## Verify the signature

Anyone who learns your address could send it a request, so check every one. `X-WibeChat-Signature` looks like `t=1766480400,v1=5f8e…`:

- `t` is the time the request was sent, in Unix seconds.
- `v1` is an HMAC-SHA256, in hex, of `<t>.<raw body>`, made with the endpoint's signing secret.

Make the same signature yourself and compare. Refuse requests older than 5 minutes. Use the **raw body**, the exact bytes you received: a body that was parsed and written out again gives a different signature.

## Examples

Each example is a complete endpoint: it checks the signature, ignores a repeated event, and handles two events.

### Python (FastAPI)

<!--wb:only python-->

```python
import hashlib, hmac, json, os, time

from fastapi import FastAPI, Header, HTTPException, Request

app = FastAPI()
SECRET = os.environ["WIBECHAT_WEBHOOK_SECRET"]  # the endpoint's signing secret, starts with whsec_
seen = set()  # use your database or cache in a real app

def is_from_wibechat(raw_body: bytes, signature_header: str, secret: str) -> bool:
    try:
        parts = dict(item.split("=", 1) for item in signature_header.split(","))
        timestamp = int(parts["t"])
        received = parts["v1"]
    except (KeyError, ValueError):
        return False
    if abs(time.time() - timestamp) > 300:
        return False
    expected = hmac.new(secret.encode(), f"{timestamp}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, received)

@app.post("/webhooks/wibechat")
async def wibechat_webhook(
    request: Request,
    x_wibechat_signature: str = Header(""),
    x_wibechat_delivery: str = Header(""),
):
    raw_body = await request.body()  # the exact bytes, before any JSON parsing
    if not is_from_wibechat(raw_body, x_wibechat_signature, SECRET):
        raise HTTPException(status_code=400, detail="Bad signature")

    if x_wibechat_delivery in seen:  # a retry of an event you already handled
        return {"ok": True}
    seen.add(x_wibechat_delivery)

    event = json.loads(raw_body)
    data = event["data"]
    if event["type"] == "call.ended":
        print("Call", data["room"], "lasted", data["duration_seconds"], "seconds")
    elif event["type"] == "invoice.paid":
        print("Invoice", data["invoice_id"], "was paid")
    return {"ok": True}
```

<!--/wb:only-->

### Node.js (Express)

<!--wb:only javascript node-->

```javascript
const crypto = require("crypto");
const express = require("express");

const app = express();
const SECRET = process.env.WIBECHAT_WEBHOOK_SECRET; // the endpoint's signing secret, starts with whsec_
const seen = new Set(); // use your database or cache in a real app

function isFromWibeChat(rawBody, signatureHeader, secret) {
  const parts = Object.fromEntries((signatureHeader || "").split(",").map((item) => item.split("=")));
  const timestamp = Number(parts.t);
  if (!timestamp || !parts.v1) return false;
  if (Math.abs(Date.now() / 1000 - timestamp) > 300) return false;
  const expected = crypto.createHmac("sha256", secret).update(`${timestamp}.`).update(rawBody).digest("hex");
  const a = Buffer.from(expected);
  const b = Buffer.from(parts.v1);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

// express.raw keeps the exact bytes; do not use express.json() on this route
app.post("/webhooks/wibechat", express.raw({ type: "application/json" }), (req, res) => {
  if (!isFromWibeChat(req.body, req.get("X-WibeChat-Signature"), SECRET)) {
    return res.status(400).send("Bad signature");
  }
  const deliveryId = req.get("X-WibeChat-Delivery");
  if (seen.has(deliveryId)) return res.json({ ok: true }); // a retry of an event you already handled
  seen.add(deliveryId);

  const event = JSON.parse(req.body);
  if (event.type === "call.ended") {
    console.log("Call", event.data.room, "lasted", event.data.duration_seconds, "seconds");
  } else if (event.type === "invoice.paid") {
    console.log("Invoice", event.data.invoice_id, "was paid");
  }
  res.json({ ok: true });
});

app.listen(3000);
```

<!--/wb:only-->

In any other language, do the same four things: read the raw body, check the signature, check the delivery id, answer `200`.

## Answers, retries and duplicates

| Rule | Detail |
|---|---|
| A successful answer | Any `2xx` status, within 8 seconds |
| Anything else | Another status, no answer, or a timeout is tried again after 1 minute, then 5 minutes, then 30 minutes: 4 attempts in total. After that the event is marked failed and is not sent again |
| Duplicates | A retry carries the same `X-WibeChat-Delivery`. Store the ids you have handled and skip a repeat |
| Order | Events can arrive out of order, for example when one is retried. Use `timestamp` in `data`, not the order of arrival |
| Slow work | Answer first, then do slow work in the background, so the request does not time out |
| Paused endpoints | A paused endpoint receives nothing, and events that happen while it is paused are not sent later |

## Manage and check an endpoint

Each endpoint's card on the [Webhooks page of the dashboard](https://dashboard.wibechat.com/dashboard/webhooks) has:

- **Recent deliveries:** the latest events sent, each with its status (delivered, pending or failed), your server's answer, and the number of attempts when there was more than one.
- **Pause** and **Resume:** stop and start sending without deleting the endpoint.
- **Events:** change which events the endpoint receives, then click **Save events**.
- **Regenerate** (under Signing secret)**:** replaces the signing secret at once. Requests signed with the old one stop passing your check, so update your server's environment straight away.

## If something does not work

| What you see | Likely reason |
|---|---|
| "Use an https:// address." | The address starts with `http://`. Only `https://` is accepted |
| "This address is not public." or "This address cannot be found." | The address points to a local or private network, or its name does not exist. To test on your own computer, use a tunnel that gives you a public `https://` address |
| Delivery failed, "HTTP 400" | Usually the signature check. Check that you sign the raw body, and that the secret is the one of this endpoint |
| Delivery failed, "HTTP 301" or "HTTP 302" | Your address redirects, for example to a version with a slash at the end. Enter the final address |
| Delivery failed, "Could not connect" | Your server did not answer within 8 seconds, or could not be reached |
| The test works but no call events arrive | The endpoint does not have the call events ticked, or it is paused |
