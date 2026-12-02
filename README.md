# Stop on ready

Run a local server under this Python script to test its startup and graceful shutdown. The script displays the server's console output, waits for a line ending in `server is on`, then sends `stop` once to the server's console and waits for it to exit.

The script uses Python's standard library. From your server's working directory, run the script and put your usual server launch command after `--`. For a server started by `start_server.py`, run:

```powershell
python 'C:\Users\james\Downloads\ragebait\stop_on_ready.py' -- python -u .\start_server.py
```

For a Minecraft Java server, point Java at your server JAR and match the `Done (...s)!` ready line:

```powershell
python 'C:\Users\james\Downloads\ragebait\stop_on_ready.py' --ready-pattern '\bDone \([^)]*\)!' -- java -jar .\server.jar nogui
```

Replace the script path and server command if your files live elsewhere. The launch command must keep the server in the foreground, write its ready message to the console, and accept `stop` on standard input. Each run watches the server it launches. A clean shutdown after `stop` returns exit code `0`. If the server exits before the script can send `stop`, the wrapper reports the failure and returns a nonzero exit code.
