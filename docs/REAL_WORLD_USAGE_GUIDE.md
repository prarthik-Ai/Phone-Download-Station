# Real-World Usage Guide

**Phone Download Station v0.1**  
This guide explains how to operate the current prototype for everyday personal downloads. Follow the steps in order the first time; later sessions are shorter.

## 1. What you need

- A Windows 10/11 PC with Python installed.
- An Android phone with Termux installed.
- Both devices connected to the same trusted home Wi-Fi network.
- Enough free space on the phone for the file.
- A direct HTTP or HTTPS URL to a file that the phone is allowed to download.

PDS does not fetch a webpage and extract a file link. Copy the actual downloadable file URL. Sites requiring a browser login, special cookies, DRM or interactive confirmation may not work.

## 2. One-time Android setup

### 2.1 Install and prepare Termux

Install Termux from a trusted official distribution source. Open Termux and run:

```bash
pkg update && pkg upgrade -y
pkg install python -y
termux-setup-storage
```

When Android asks for storage permission, allow it. Then install Flask and create the working folder:

```bash
pip install flask
mkdir -p ~/phone-station
```

### 2.2 Copy the Android engine to the phone

Copy the project's `android/server.py` file into the phone's `phone-station` folder. For example, use USB file transfer or a trusted file manager. The final path in Termux should be:

```text
~/phone-station/server.py
```

### 2.3 Start the Android engine

In Termux, run:

```bash
cd ~/phone-station
python server.py
```

Leave this Termux session running while you use PDS. The server listens on port `8765`. On startup it creates the destination folder if needed:

```text
Internal Storage/Download/PhoneStation
```

Do not close or force-stop Termux during a download. Android battery/background restrictions may stop long-running work; if downloads stop unexpectedly, review the phone's battery optimization settings for Termux and keep the app active during transfers.

## 3. Find the phone's Wi-Fi IP address

On Android, open Wi-Fi settings, open the details for the connected network, and find the phone's IPv4 address. It may look like `192.168.1.25` or `192.168.31.233`; your actual address will vary.

The phone and PC must be on the same local network. Some guest Wi-Fi networks block communication between devices. If that is the case, use the main trusted home Wi-Fi network instead.

## 4. One-time Windows PC setup

Open PowerShell in the extracted project folder. Create a virtual environment and install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use this for the current PowerShell session, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open `app.py` in a text editor. Find the `PHONE_SERVER` setting and replace the example/current address with your phone's actual IP:

```python
PHONE_SERVER = "http://PHONE_IP:8765"
```

For example, if Android Wi-Fi settings show `192.168.31.233`, set:

```python
PHONE_SERVER = "http://192.168.31.233:8765"
```

Save the file. If your router later assigns a different IP to the phone, update this setting and restart the PC app.

## 5. Start PDS for a normal session

### Step A — Start the phone first

Open Termux and start the Android engine:

```bash
cd ~/phone-station
python server.py
```

Keep Termux open.

### Step B — Start the PC dashboard

Open PowerShell in the project folder, activate the environment and start the PC app:

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

### Step C — Open the dashboard

On the PC, open this address in your browser:

```text
http://127.0.0.1:5000
```

The optional desktop window can be started instead with `python desktop.py` after dependencies are installed. Do not start both launch methods on the same port at the same time; stop one before starting the other.

## 6. Download a file in everyday use

1. Find a direct downloadable file URL from a source you trust.
2. Copy the full URL.
3. Paste it into the dashboard's download URL field.
4. Submit the request.
5. Allow time for the Android engine to retrieve the file.
6. Check the download record. A successful record should show `completed`.
7. On the phone, open a file manager and navigate to **Internal Storage → Download → PhoneStation**.
8. Open the file to confirm it is usable.

The PC forwards the URL only. The Android phone makes the request to the source host and receives the file. Therefore, the phone's network connection, storage and access to the source determine the download outcome.

## 7. Verify operation with PowerShell

Replace `PHONE_IP` with the current phone address.

Check Android directly:

```powershell
Invoke-RestMethod "http://PHONE_IP:8765/api/health"
```

Check the phone through the PC proxy (with the PC app running):

```powershell
Invoke-RestMethod "http://127.0.0.1:5000/api/phone/health"
```

List current Android download records through the PC:

```powershell
Invoke-RestMethod "http://127.0.0.1:5000/api/phone/downloads" |
    ConvertTo-Json -Depth 5
```

A successful download record normally includes `status: completed`, `downloaded_bytes`, `total_bytes`, and `saved_path`.

## 8. What happens when something goes wrong?

| Symptom | Checks / action |
|---|---|
| Dashboard does not open | Confirm `python app.py` is running and use `http://127.0.0.1:5000`. |
| Phone health check fails | Confirm Termux server is running, both devices are on the same Wi-Fi, the phone IP in `app.py` is current, and port `8765` is reachable. |
| Download request is rejected | Check that the URL begins with `http://` or `https://` and is a direct file URL. |
| Download record becomes `failed` | Check the returned `error`, source availability, source permissions, phone internet connection and free storage. |
| File is not visible | Check `Internal Storage/Download/PhoneStation`; verify Termux storage permission. |
| Download stops when screen turns off | Keep Termux active and review Android battery/background restrictions. The prototype does not guarantee unrestricted background execution. |
| Old records disappear after restarting Termux server | This is expected in v0.1: records are stored in process memory. Existing downloaded files are not deleted by the restart. |
| A second file has `_1`, `_2`, etc. in its name | This avoids overwriting an existing file with the same name. |

## 9. Safe-use rules

- Use PDS only on a trusted private Wi-Fi network that you control or are authorized to use.
- Do not configure router port forwarding for port `8765` or `5000`.
- Do not expose either Flask service directly to the public internet.
- v0.1 has no authentication and no encryption for PC-to-phone API traffic. Other devices on the same network may be able to reach the Android engine depending on the network configuration.
- Only download content you have the right to access and store.
- Check available phone storage before starting large downloads.
- Do not rely on the in-memory list as a permanent download history.

## 10. Stopping PDS

1. Wait for active downloads to finish where possible.
2. In the Termux session running `server.py`, press `Ctrl+C` to stop the Android engine.
3. In the PowerShell session running `app.py` or `desktop.py`, press `Ctrl+C` or close the desktop window as appropriate.
4. Files already completed in `Download/PhoneStation` remain on the phone.

## 11. Quick daily checklist

- [ ] PC and phone are on the same trusted Wi-Fi.
- [ ] Termux storage permission is granted.
- [ ] Android engine is running.
- [ ] `PHONE_SERVER` contains the phone's current IP.
- [ ] PC dashboard is running.
- [ ] Submitted URL is a direct HTTP/HTTPS file URL.
- [ ] Completed file is verified in `Download/PhoneStation`.

## 12. Current v0.1 limitations

PDS v0.1 is a personal prototype. It has no authentication, persistent Android history, pause/resume/cancel, resumable transfers, remote access, automatic phone discovery, or guaranteed background execution. The Android download list is cleared when the Android Python server process restarts. These are limitations of the current implementation, not hidden settings that can be enabled in this guide.
