# Ragebait

Watch an existing console feed for a server startup message. On the first match, the script puts `!cmd stop` on the Windows clipboard, sends Ctrl+V to your active window, and exits. Keep the intended input field focused and press Enter yourself when you're ready to submit it.

From the project folder, install the Windows keyboard dependency:

```powershell
python -m pip install pyautogui
```

Follow an existing UTF-8 console log and switch to the window where you want the text pasted:

```powershell
python .\stop_on_ready.py --log 'C:\path\to\console.log'
```

The watcher starts at the end of the log and reads new complete lines. If your console client streams output through standard output, you can pipe it into `python .\stop_on_ready.py` instead.

The default matches startup messages such as `Server is on`, `Server is running`, `Server has started successfully`, and Minecraft Java's `Done (2.30s)!` line. Use `--ready-pattern` with a case-insensitive Python regex for a different console format. To check what matches, add `--dry-run` to print the command in PowerShell instead of pasting it.
