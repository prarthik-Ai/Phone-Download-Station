# API reference (v0.1)

All endpoints use JSON where a request body is required.

## PC Flask service (`127.0.0.1:5000`)

### `GET /api/health`
Returns PC application status.

### `GET /api/phone/health`
Proxies the Android health response through the PC application.

### `GET /api/phone/downloads`
Returns the Android engine's current in-memory download list.

### `POST /api/phone/downloads`
Request body:

```json
{"url":"https://example.org/file.zip"}
```

The URL must be a valid HTTP or HTTPS URL. The PC forwards it to Android; Android downloads the file directly.

## Android engine (`PHONE_IP:8765`)

### `GET /api/health`
Returns application name, version, and online status.

### `GET /api/downloads`
Returns `success`, `count`, and `downloads`.

### `POST /api/downloads`
Request body:

```json
{"url":"https://example.org/file.zip"}
```

Returns an accepted response and a `download_id`.

### `GET /api/downloads/<download_id>`
Returns the matching record, or HTTP 404 if it is not present in the current process memory.

## Download record fields

Fields include `id`, `url`, `filename`, `status`, `downloaded_bytes`, `total_bytes`, `error`, and (after success) `saved_path`. The Android implementation does not currently persist these records across server restarts.
