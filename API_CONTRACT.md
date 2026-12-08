# Arann Tech API contract

Base URL examples use `https://chat.aranntech.com`. All protected endpoints require `X-API-KEY: <SERVICE_API_KEY>`.

## GET /health

Unauthenticated. Returns `200`:

```json
{"status":"ok","kb_chunks":12}
```

## POST /chat

Headers: `Content-Type: application/json`, `X-API-KEY`. Body:

```json
{"message":"What do you offer?","session_id":null,"timezone":"Asia/Calcutta"}
```

Returns `200`:

```json
{"session_id":"abc123","reply":"...","booking_created":false,"booking":null}
```

Possible statuses: `200` success, `401` missing/invalid API key, `422` invalid request body, `429` rate limit exceeded.

## POST /knowledge/reload

Headers: `X-API-KEY`. Returns `200`:

```json
{"status":"reloaded","kb_chunks":12}
```
