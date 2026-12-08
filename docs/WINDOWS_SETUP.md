# Windows setup

1. Install Python and Git.
2. Open PowerShell in the repository directory.
3. Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Install packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

5. Set the phone IP in `app.py` (`PHONE_SERVER`).
6. Start with `python app.py` and open `http://127.0.0.1:5000`.

To run the optional desktop wrapper, use `python desktop.py`.
