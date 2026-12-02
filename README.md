# Ragebait

Run `app.py` to type the contents of `command.txt` into the active input field and press Enter once. The file contains `!cmd stop`.

From the project folder, install the Windows keyboard dependency:

```powershell
python -m pip install pyautogui
```

Run this from the project folder in PowerShell, then switch to the intended input field within five seconds:

```powershell
Start-Sleep -Seconds 5; python .\app.py
```

