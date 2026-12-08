# Android engine

Run `server.py` in Termux on the Android phone.

```bash
pkg update && pkg upgrade -y
pkg install python -y
termux-setup-storage
pip install flask
python server.py
```

The engine writes downloads to `~/storage/shared/Download/PhoneStation` and listens on port `8765`.

The current v0.1 implementation keeps download records in process memory. Restarting the script clears records but does not remove completed files.
