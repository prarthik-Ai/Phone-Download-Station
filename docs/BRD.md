# Business Requirements Document (BRD)

**Product:** Phone Download Station (PDS)  
**Document version:** 1.0  
**Product baseline:** v0.1 prototype  
**Status:** Describes the currently packaged prototype; not a commitment that planned features exist.

## 1. Executive summary

Phone Download Station (PDS) is a small personal utility that lets a user submit a direct HTTP/HTTPS file URL from a Windows PC dashboard and have an Android phone download that file directly from the source. The phone saves the file to its shared `Download/PhoneStation` folder. The PC forwards the URL and does not download or relay the file itself.

## 2. Product vision and long-term direction

PDS is intended to become a polished PC-to-Android download-control system. The PC acts as the control centre for submitting and managing tasks; the Android phone performs the actual download directly from the source and stores the file locally. The longer-term vision includes persistent history, practical download controls, local and secured remote connectivity, and straightforward Windows `.exe` and Android `.apk` distribution.

The current v0.1 prototype is only the first proof of this direction. Remote access, Tailscale, persistent history, pause/resume/cancel, speed/ETA, authentication, and native application packages are future goals, not current capabilities. The proposed version-by-version plan is in [Product Vision & Version Roadmap](PRODUCT_VISION_AND_ROADMAP.md).

## 3. Business problem

A user may be working at a Windows PC but prefer to have files stored on an Android phone. Manually copying URLs to the phone and starting each download there adds steps. PDS aims to make URL submission convenient from the PC while keeping the actual download and destination storage on the phone.

## 4. Business objectives

1. Allow the user to submit a direct file URL from the PC.
2. Have the Android device retrieve the file directly from the URL's host.
3. Save successful downloads to a predictable shared folder on Android.
4. Provide basic connection and download-record visibility through the PC dashboard/API.
5. Keep the v0.1 setup understandable and inexpensive by using Python, Flask and Termux.

## 5. Stakeholders and users

| Stakeholder | Interest / responsibility |
|---|---|
| Primary user / owner | Installs, operates and maintains both PC and phone components. |
| Windows PC | Hosts the dashboard and forwards URL requests to Android. |
| Android phone | Runs the download engine and stores downloaded files. |
| Source website / file host | Serves the requested file and controls access, availability and rate limits. |

The v0.1 prototype is designed for an individual user on a trusted private network. It is not currently a multi-user or enterprise service.

## 6. Scope

### 5.1 In scope for v0.1

- Windows-hosted Flask dashboard/API.
- Android Python/Flask engine operated through Termux.
- Communication over the same trusted Wi-Fi/LAN using HTTP.
- Submission of direct HTTP or HTTPS URLs.
- Android-side download to `Internal Storage/Download/PhoneStation`.
- Basic health checks and in-memory download records.
- Optional Windows desktop wrapper using pywebview and Waitress.

### 5.2 Out of scope for v0.1

- Public internet access, cloud hosting or router port forwarding.
- Authentication, authorization, TLS between the PC and phone, or multi-user access.
- Browser extension, share-sheet integration or automatic link capture.
- Pause, resume, cancel, scheduling or queue prioritization.
- Persistent Android download history across engine restarts.
- Guaranteed background operation when Android/Termux is stopped by the OS.
- Downloading from services that require interactive login, cookies, DRM handling or special API flows.
- Automatic discovery of the phone's IP address.

## 7. Business process

1. The user connects the PC and Android phone to the same trusted Wi-Fi network.
2. The user starts the Android engine in Termux.
3. The user configures the phone's current LAN IP in the PC application's `PHONE_SERVER` setting.
4. The user starts the PC dashboard.
5. The user submits a direct HTTP/HTTPS file URL.
6. The PC forwards the URL to the Android engine.
7. Android retrieves the file from the source and writes it to the PhoneStation folder.
8. The user checks the dashboard/API record and verifies the file in Android storage.

## 8. Business requirements

| ID | Requirement | Priority |
|---|---|---|
| BR-01 | A user must be able to submit a direct HTTP/HTTPS URL from the PC dashboard. | Must |
| BR-02 | The PC must forward the URL to the Android engine rather than downloading the file itself. | Must |
| BR-03 | Android must save completed files in the shared PhoneStation download folder. | Must |
| BR-04 | The system must expose a basic PC health endpoint and a PC-to-phone health check. | Must |
| BR-05 | The system must expose current Android download records through the PC API. | Should |
| BR-06 | Setup instructions must explain installation, IP configuration, operation and basic troubleshooting. | Must |
| BR-07 | The system must clearly communicate that v0.1 is intended for a trusted private LAN and has no authentication. | Must |

## 9. Assumptions and dependencies

- The user has permission to download the linked file.
- The URL is a direct HTTP/HTTPS resource accessible to the Android phone.
- Both devices can communicate over the same local network; guest Wi-Fi isolation may prevent this.
- Termux has the required storage permission and remains active while the download runs.
- Android has sufficient free storage and the source server permits the request.
- The phone's LAN IP is known and correctly configured in the PC application.

## 10. Constraints and risks

| Risk / constraint | Business impact | Mitigation for v0.1 |
|---|---|---|
| Phone IP changes | PC cannot reach the Android engine. | Recheck phone IP and update `PHONE_SERVER`. |
| Android kills Termux / process stops | Downloads may stop or become unavailable. | Keep Termux active; review Android battery restrictions for Termux. |
| No authentication or encryption | Another device on the same network may call the engine. | Use only a trusted private network; never port-forward the service. |
| In-memory records | History disappears when the Android engine restarts. | Treat the list as temporary operational status; downloaded files remain on storage. |
| Source URL restrictions | Some sites reject automated requests or require login. | Use direct file URLs from sources that permit direct downloads. |
| No resume support | Interrupted large downloads must be restarted. | Use v0.1 for transfers where restarting is acceptable. |

## 11. Business success criteria

The v0.1 prototype meets its core business objective when all of the following are demonstrated on the user's own network:

- PC and Android health checks succeed.
- A valid test URL submitted from the PC is accepted by Android.
- Android downloads the file directly from the source.
- The file appears in `Internal Storage/Download/PhoneStation` and can be opened.
- The current Android process reports the download as completed with a byte count.

## 12. Release and acceptance note

The packaged project is a prototype baseline. A successful API response alone is not sufficient for release acceptance: the user must verify the actual saved file on the phone. Security hardening and persistent download history are future work, not v0.1 capabilities.
