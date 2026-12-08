# Phone Download Station (PDS)

**Version:** 0.1  
**Status:** Working prototype

Phone Download Station sends a direct HTTP/HTTPS file URL from a Windows PC dashboard to an Android phone. The Android phone downloads the file directly from the source and saves it to its shared `Download/PhoneStation` folder. The PC does not download and relay the file.

## Product vision

PDS is intended to become a polished PC-to-Android download-control system: the PC is the control centre, while the Android phone downloads files directly from their source and stores them locally. The longer-term direction includes persistent download management, secure local/remote connectivity, and simple Windows `.exe` plus Android `.apk` distribution. These are roadmap goals, not current v0.1 features.

See [Product Vision & Version Roadmap](docs/PRODUCT_VISION_AND_ROADMAP.md) for the planned evolution from v0.1 through v1.0.

## Architecture

- **Windows PC:** Flask dashboard/API (`app.py`), optional desktop window (`desktop.py`).
- **Android:** Flask download engine (`android/server.py`), run in Termux.
- **Transport:** HTTP over the same trusted Wi-Fi network.
- **Destination:** `Internal Storage/Download/PhoneStation`.

## Requirements

- Windows 10/11 PC with Python 3.10+ (tested project environment: Python 3.14).
- Android phone with Termux and Python.
- Both devices on the same trusted Wi-Fi network for LAN use.

## Setup

### 1. Android phone (Termux)

Install Termux, then run:

```bash
pkg update && pkg upgrade -y
pkg install python -y
termux-setup-storage
pip install flask
mkdir -p ~/phone-station
```

Copy `android/server.py` to `~/phone-station/server.py` on the phone. Start the engine:

```bash
cd ~/phone-station
python server.py
```

Keep Termux running. The engine listens on port `8765`. Find the phone's Wi-Fi IPv4 address in Android Wi-Fi settings.

### 2. Windows PC

Open PowerShell in the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Open `app.py` and set `PHONE_SERVER` to the phone's current LAN address:

```python
PHONE_SERVER = "http://PHONE_IP:8765"
```

For example, replace `PHONE_IP` with the phone's actual address. Do not copy an old example address if your router has assigned a different one.

Start the dashboard:

```powershell
python app.py
```

Open `http://127.0.0.1:5000` on the PC.

### 3. Optional desktop window

After installing requirements, run:

```powershell
python desktop.py
```

## Basic verification

With the Android engine running:

```powershell
Invoke-RestMethod "http://PHONE_IP:8765/api/health"
Invoke-RestMethod "http://127.0.0.1:5000/api/phone/health"
Invoke-RestMethod "http://127.0.0.1:5000/api/phone/downloads"
```

Submit a direct HTTP/HTTPS file URL in the dashboard. Confirm the file appears in Android `Internal Storage/Download/PhoneStation`.

## Project documentation

- [Business Requirements Document (BRD)](docs/BRD.md)
- [Product Requirements Document (PRD)](docs/PRD.md)
- [Product vision & version roadmap](docs/PRODUCT_VISION_AND_ROADMAP.md)
- [Real-world usage guide](docs/REAL_WORLD_USAGE_GUIDE.md)
- [Windows setup](docs/WINDOWS_SETUP.md)
- [API reference](docs/API.md)
- [Manual testing checklist](docs/TESTING.md)

## API summary

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | PC application health |
| GET | `/api/phone/health` | PC-to-phone connection check |
| GET | `/api/phone/downloads` | Read Android download records through PC |
| POST | `/api/phone/downloads` | Send a URL to Android |
| GET | `/api/downloads` | Legacy/local PC SQLite queue |
| GET | Android `:8765/api/health` | Android engine health |
| GET | Android `:8765/api/downloads` | List in-memory phone records |
| POST | Android `:8765/api/downloads` | Start a phone download |
| GET | Android `:8765/api/downloads/<id>` | Read one phone download |

## Important v0.1 limitations

- Android download records are held in memory. Restarting the Android Python server clears the record list; files already downloaded remain on storage.
- No authentication or encryption is implemented. Use only on a trusted private network. Do not expose port `8765` to the public internet or configure router port forwarding.
- Pause, resume, cancel, persistent queue, remote access, and transfer speed/ETA are not implemented.
- The phone's LAN IP can change. Update `PHONE_SERVER` in `app.py` if it changes.
- The project has a legacy PC-side SQLite queue, but the current dashboard submission flow sends requests directly to Android.

## Project layout

```text
Phone-Download-Station/
├── android/
│   └── server.py
├── database/
│   ├── __init__.py
│   └── db.py
├── docs/
│   ├── API.md
│   ├── TESTING.md
│   └── WINDOWS_SETUP.md
├── downloads/
├── routes/
│   └── download_routes.py
├── services/
│   └── download_service.py
├── static/
│   ├── css/style.css
│   └── js/app.js
├── templates/
│   └── index.html
├── app.py
├── desktop.py
├── requirements.txt
└── README.md
```

## License

No license has been selected yet. Until one is added, all rights remain with the copyright holder; do not assume this project is open source for reuse.
