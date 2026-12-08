# Product Requirements Document (PRD)

**Product:** Phone Download Station (PDS)  
**Version:** 0.1  
**Document version:** 1.0  
**Status:** Current prototype specification

## 1. Product overview

PDS provides a Windows dashboard for sending direct file URLs to an Android phone. The Windows Flask application forwards the URL to the Android Flask engine. The Android engine downloads the resource directly and stores it in the phone's shared `Download/PhoneStation` directory.

**Core product principle:** the file travels from the source host to the Android phone. The PC is a control point, not a file-transfer relay.

## 1.1 Product vision

The long-term product vision is a polished PC-to-Android download-control system. The PC is the control centre; Android performs the actual source-to-phone transfer. The planned evolution includes persistent download management, progress and supported controls, secure local/remote connectivity, and distributable Windows and Android applications. See [Product Vision & Version Roadmap](PRODUCT_VISION_AND_ROADMAP.md) for the proposed v0.1–v1.0 plan.

## 2. Target user and primary use case

**Target user:** an individual who uses a Windows PC and an Android phone on the same trusted Wi-Fi network and wants to initiate phone downloads from the PC.

**Primary use case:** while working on the PC, the user copies a direct file URL into the PDS dashboard, submits it, and later opens the downloaded file from the phone's Download/PhoneStation folder.

## 3. Product goals and non-goals

### Goals

- Minimize the steps needed to start a phone download from a PC.
- Keep the file download on the Android device.
- Provide a predictable destination folder.
- Provide basic connection checks and current-process download status records.
- Keep setup and operation suitable for a technically curious individual user.

### Non-goals for v0.1

- A general-purpose download manager replacement.
- Remote access over the public internet.
- Secure multi-user service or account system.
- Persistent queue/history, pause/resume/cancel, speed or ETA reporting.
- Native Android application or Windows installer package.
- Support for authenticated streaming sites, DRM-protected content or arbitrary webpages that are not direct file URLs.

## 4. User journey

1. Install and start the Android engine in Termux.
2. Grant Termux shared-storage access.
3. Find the phone's current Wi-Fi IPv4 address.
4. Configure `PHONE_SERVER` in the PC `app.py` file.
5. Install PC dependencies and start the Flask application.
6. Open the dashboard at `http://127.0.0.1:5000`.
7. Paste a direct HTTP/HTTPS file URL and submit it.
8. Confirm the record reaches `completed` and verify the file in the phone's shared folder.

## 5. Functional requirements

| ID | Requirement | Expected behavior |
|---|---|---|
| FR-01 | PC dashboard | The PC Flask app serves the dashboard at `/`. |
| FR-02 | PC health | `GET /api/health` returns the PC service status. |
| FR-03 | Phone health proxy | `GET /api/phone/health` requests Android `/api/health` and returns its result. |
| FR-04 | Submit URL | `POST /api/phone/downloads` accepts JSON containing a URL and forwards it to Android `/api/downloads`. |
| FR-05 | URL validation | The PC and Android layers reject missing/non-HTTP(S) URL values. |
| FR-06 | Android download | Android creates a download record and performs the HTTP(S) request in a background thread. |
| FR-07 | File destination | Android writes to `~/storage/shared/Download/PhoneStation`. |
| FR-08 | Temporary file handling | Android downloads to a `.part` file and moves it to the final name after success. |
| FR-09 | Filename collision | If a destination filename already exists, Android adds a numeric suffix rather than overwriting it. |
| FR-10 | Android list | `GET /api/downloads` returns records held by the current Android server process. |
| FR-11 | PC list proxy | `GET /api/phone/downloads` forwards the Android list response through the PC service. |
| FR-12 | Single record | `GET /api/downloads/<download_id>` on Android returns a record when it exists in current process memory. |
| FR-13 | Download outcomes | A record reports `queued`, `downloading`, `completed`, or `failed` as applicable. Failure details are returned in the `error` field. |

## 6. Interface and API requirements

### PC service (default local URL `http://127.0.0.1:5000`)

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Dashboard page |
| GET | `/api/health` | PC service health |
| GET | `/api/phone/health` | Android health through PC proxy |
| POST | `/api/phone/downloads` | Submit a download URL to Android |
| GET | `/api/phone/downloads` | Retrieve current Android records |

The project also contains legacy/local PC SQLite download routes. The current dashboard submission path sends requests to Android; the local PC queue is not the authoritative phone download list.

### Android service (default port `8765`)

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Android engine health |
| POST | `/api/downloads` | Start a download |
| GET | `/api/downloads` | List current-process records |
| GET | `/api/downloads/<download_id>` | Get one current-process record |

### Download record

The implementation returns fields including:

- `id`: generated download identifier.
- `url`: submitted source URL.
- `filename`: selected output filename.
- `status`: current state.
- `downloaded_bytes`: bytes written so far.
- `total_bytes`: source-reported content length, or zero if unavailable.
- `error`: failure message or null.
- `saved_path`: final path after successful completion.

## 7. Non-functional requirements

- **Platform:** Windows 10/11 for the PC component; Android with Termux for the phone component.
- **Runtime:** Python and Flask on both devices.
- **Network:** same trusted LAN/Wi-Fi; PC-to-phone communication uses HTTP.
- **Storage:** phone shared storage with sufficient free space.
- **Reliability:** temporary `.part` file is renamed to the final file after a successful response; interrupted transfers are not resumable.
- **Security:** no authentication or transport encryption is implemented in v0.1. The services must not be exposed to untrusted networks or the public internet.
- **Maintainability:** source is separated into PC app, routes, services, database, frontend and Android engine folders.

## 8. Error and edge-case expectations

- Missing or malformed JSON / URL: request is rejected with an error response.
- Non-HTTP(S) URL: request is rejected.
- Android unreachable: PC proxy returns a gateway-style error.
- Source unavailable, denied or timed out: Android marks the record failed and provides an error string.
- Unknown download ID: Android returns not found.
- Duplicate filename: a suffix is added to avoid overwriting an existing file.
- Unknown content length: `total_bytes` may be zero; do not infer a percentage from it.
- Android engine restart: in-memory records are cleared, but files already saved remain in shared storage.

## 9. Acceptance criteria

A v0.1 build is accepted for personal use only after these tests pass:

1. Android `/api/health` returns online.
2. PC `/api/phone/health` succeeds while Android is running.
3. PC `/api/phone/downloads` returns a valid JSON list.
4. A small direct test-file URL submitted through the dashboard is accepted.
5. The Android phone creates the file in `Download/PhoneStation`.
6. The saved file opens and its record reaches `completed` with a sensible byte count.
7. Stopping and restarting the Android engine is observed to clear its in-memory records; this limitation is understood by the user.

## 10. Known limitations

- Records are in RAM, not a persistent Android database.
- No pause, resume, cancel, retry queue, speed, ETA or concurrency controls are provided as product features.
- Termux must remain running; Android battery and background restrictions can affect operation.
- The phone IP may change and must be updated in PC configuration.
- No authentication, TLS or access control exists.
- The desktop wrapper is optional; the browser dashboard is the primary operating interface.

## 11. Future roadmap (not included in v0.1)

The planned version sequence is: **v0.2** reliable download management and persistent history; **v0.3** hybrid local/remote connectivity with private networking and security; **v0.4** Windows `.exe` and Android `.apk` packaging and onboarding; **v1.0** stable integrated personal release. The detailed scope, caveats, and exit conditions are documented in [Product Vision & Version Roadmap](PRODUCT_VISION_AND_ROADMAP.md). These are planning targets only. None of the future features should be represented as available until implemented and tested.
