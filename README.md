# ragebait

The script types `!cmd stop` into the text box you have selected and presses Enter once. It reads the command from `command.txt`.

## Set up once

1. Make sure Python is installed on Windows.
2. In File Explorer, open the folder containing `app.py` and `command.txt`. If you downloaded a ZIP, extract it first.
3. Click the address bar at the top of File Explorer, type `powershell`, and press Enter. This opens PowerShell in the project folder.
4. Paste this command into PowerShell and press Enter. Wait for the install to finish.

   ```powershell
   python -m pip install pyautogui
   ```

## Run it

1. In PowerShell, paste this command and press Enter.

   ```powershell
   Start-Sleep -Seconds 5; python .\app.py
   ```

2. You have five seconds to switch to the app you want to use and click inside its text box. Leave that box selected. When the wait ends, the script types the command there and presses Enter.

For a practice run, switch to a blank Notepad window in step 2. You should see `!cmd stop` appear and the cursor move to the next line.
