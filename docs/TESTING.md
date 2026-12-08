# Manual smoke tests

Run these tests on a trusted Wi-Fi network with both devices connected.

1. Start the Android engine in Termux.
2. From the PC, request `http://PHONE_IP:8765/api/health`; expect `status: online`.
3. Start the PC Flask app.
4. Request `http://127.0.0.1:5000/api/phone/health`; expect `success: true`.
5. Request `http://127.0.0.1:5000/api/phone/downloads`; expect a JSON list.
6. Submit a small direct HTTP/HTTPS file URL in the dashboard.
7. Confirm the file appears in `Internal Storage/Download/PhoneStation`.
8. Confirm the record reports `completed` and the expected byte count.

Known behaviour: Android download records are in memory and are cleared when the Android server process restarts.
