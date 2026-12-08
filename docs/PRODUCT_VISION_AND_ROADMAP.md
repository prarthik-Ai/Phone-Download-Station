# Product Vision & Version Roadmap

**Product:** Phone Download Station (PDS)  
**Roadmap status:** Proposed direction; future releases are not implemented or guaranteed until completed and tested.

## 1. Product vision

Phone Download Station aims to be a polished, lightweight download-control system that lets a user manage downloads to an Android phone from a Windows PC. The PC is the control centre: the user submits and manages download tasks from a convenient desktop interface, while the Android phone connects to the original file host, downloads the file itself, and stores it locally. The PC should not act as a file-transfer relay.

The intended experience is:

- **PC as the control centre:** add links, inspect the queue, monitor progress, and manage downloads from a desktop dashboard or Windows application.
- **Android as the download device:** the phone performs the actual network transfer and saves files to shared phone storage.
- **One coherent history:** users can inspect download status and history from the PC, including when the PC and phone are not on the same Wi-Fi network, once remote connectivity and persistent records are implemented.
- **Local-first, remote-capable connectivity:** use the local network when both devices are together, with a private remote connection (planned around Tailscale) when they are on different networks.
- **Simple distribution:** the intended end-user package is a Windows application (`.exe`) and an Android application (`.apk`), rather than requiring users to manually operate Python scripts and Termux.
- **Accessible and polished interface:** retain the restrained glass-style dashboard direction, responsive layout, dark/light themes, useful status information, and clear download controls.

## 2. Product principles

1. **Phone downloads the file:** the Android device fetches the file from the source URL.
2. **PC sends instructions, not file data:** the PC forwards the URL and manages the workflow; it does not download and re-upload the file to the phone.
3. **Real functionality over mockups:** a displayed download must correspond to an actual task and actual file transfer.
4. **Incremental releases:** build and test one milestone at a time; do not advertise roadmap features as available before implementation.
5. **Private by default:** remote access must use an appropriately secured private connection, not an unauthenticated public port.
6. **Clear state and recovery:** users should be able to understand whether a task is queued, downloading, completed, failed, or cancelled, and what action is available next.

## 3. Version roadmap

The version groupings below are a proposed planning baseline based on the product direction. Only the v0.1 capabilities described in the current PRD should be treated as implemented. Later versions are targets, not promises or current functionality.

### v0.1 — Working LAN prototype (current baseline)

**Goal:** prove the core PC-to-Android download path.

- Windows Flask dashboard and API.
- Android Python/Flask download engine running through Termux.
- Submit direct HTTP/HTTPS file URLs from the PC.
- PC forwards the URL to Android; Android downloads directly from the source.
- Save files to `Internal Storage/Download/PhoneStation`.
- Basic health checks and current-process download records.
- Initial dashboard structure and dark/light theme foundation.

**Known v0.1 limitations:** same trusted Wi-Fi/LAN required; phone IP configured manually; Android history is in memory and clears when the engine restarts; no authentication or TLS; no reliable pause/resume/cancel controls; no persistent queue; no remote access; Termux must remain active. The current dashboard/API prototype may not yet implement every originally envisioned dashboard panel as a fully working feature.

**Exit condition:** complete a real test download from the PC dashboard and verify the file on Android storage.

### v0.2 — Reliable download management

**Goal:** make downloads observable and manageable for regular personal use on the local network.

Planned scope:
- Persistent download records and history across Android engine restarts.
- Accurate progress reporting using downloaded and total bytes when the source provides a content length.
- Download speed and estimated time remaining where reliable measurements are available.
- A real active-download list and completed/failed history in the dashboard.
- Queue visibility and basic queue management.
- Cancel downloads; investigate and implement pause/resume with a download engine and source-server support that can safely support it.
- Better error reporting, retry behavior, and handling of duplicate filenames.

**Exit condition:** records survive an engine restart, dashboard status matches the phone's actual task state, and supported controls are verified against real downloads.

### v0.3 — Hybrid local and remote connectivity

**Goal:** allow the PC to control the phone when the devices are not connected to the same Wi-Fi network.

Planned scope:
- Local-network connection for same-Wi-Fi operation.
- Private remote connectivity using Tailscale or an equivalent private networking approach.
- Clear connection state showing whether the phone is reachable locally or remotely.
- Reduce manual IP configuration where practical, including local phone discovery or configurable connection settings.
- Authentication/authorization between the PC client and Android engine, plus secure configuration and safer defaults.
- Documentation for remote setup, recovery, and network troubleshooting.

**Security condition:** do not expose the unauthenticated v0.1 HTTP server directly to the public internet. Remote functionality must not be considered complete until access control and secure network configuration are tested.

**Exit condition:** submit and monitor a real download over a private remote connection, with access limited to the intended devices.

### v0.4 — Native-feeling desktop and phone applications

**Goal:** make installation and daily operation easier for non-developer use.

Planned scope:
- Package the Windows client as a distributable `.exe`.
- Package the Android component as an installable `.apk`.
- Provide setup/onboarding for pairing the PC and phone and configuring connectivity.
- Improve background/service lifecycle handling and clear start/stop/recovery behavior.
- Polish responsive UI, notifications, settings, and error messages.
- Provide versioned release artifacts and upgrade instructions.

**Exit condition:** a clean installation on a supported Windows PC and Android phone works without manually editing Python source files.

### v1.0 — Stable personal release

**Goal:** deliver the complete, documented product vision as a dependable personal utility.

Planned release criteria:
- Reliable direct-to-phone downloads.
- Persistent queue and download history.
- Verified progress and supported download controls.
- Local and secured remote connectivity.
- Windows `.exe` and Android `.apk` distribution.
- Clear installation, update, backup/recovery, privacy, and troubleshooting documentation.
- Tested behavior across common network changes, phone restarts, application restarts, and failed downloads.

## 4. Feature status legend

| Status | Meaning |
|---|---|
| Implemented in v0.1 | Present in the current prototype; still subject to end-to-end release testing. |
| Planned | Intended for a later version; not available yet. |
| Investigate | Feasibility or technical approach must be validated before committing to delivery. |

## 5. Explicitly not part of the current release

The following must not be presented as v0.1 functionality: persistent history, pause/resume/cancel, guaranteed background downloading, download speed/ETA, remote access, Tailscale integration, automatic device discovery, authentication, a native Android APK, or a packaged Windows installer. These belong to future planning unless separately implemented and tested.

## 6. Roadmap governance

This roadmap is a living plan. Version scope may change after technical testing and user feedback. A feature moves from **Planned** to **Implemented** only when its code is present, its acceptance tests pass, and the documentation is updated.
