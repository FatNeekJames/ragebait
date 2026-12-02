# ragebait

Run one startup and shutdown test from Discord. Start your server as usual. When the console app posts `server is on` in the test channel, ragebait posts `!cmd stop` once in that channel.

## Set up once

1. In the [Discord Developer Portal](https://discord.com/developers/applications), create an app named `ragebait`. On its **Bot** page, enable **Message Content Intent** and copy the bot token. Keep the token private.
2. On the **Installation** page, configure **Guild Install** with the `bot` scope. Use the install link to add ragebait to your Discord server. Give it **View Channel** and **Send Messages** in the test channel.
3. In Discord, turn on **Developer Mode** under **User Settings → Advanced**. Right-click the test channel and select **Copy Channel ID**. Right-click the console app that posts `server is on` and select **Copy User ID**.
4. In Windows File Explorer, open the folder containing `app.py`. Click the address bar, type `powershell`, and press Enter. Install the Discord library in that window.

   ```powershell
   python -m pip install 'discord.py>=2.5,<3'
   ```

See [Discord's bot setup guide](https://docs.discord.com/developers/quick-start/getting-started) for screenshots of the Developer Portal.

## Run a test

1. In PowerShell, run this line and paste your bot token when prompted.

   ```powershell
   $env:DISCORD_BOT_TOKEN = [System.Net.NetworkCredential]::new('', (Read-Host 'Paste bot token' -AsSecureString)).Password
   ```

2. Run this command with your two Discord IDs in place of the example numbers.

   ```powershell
   python .\app.py --channel-id 123456789012345678 --source-id 234567890123456789
   ```

3. When PowerShell says `Listening`, start your server from Discord. The script matches the complete text `server is on` from the console app you selected. It sends one stop command and prints the time from the ready message to the stop command. To run another test, start the script again.

## Measure startup and shutdown

Add `--starting-message` and `--stopped-message` with the exact text your console app posts. Replace the example messages below if yours uses different wording.

```powershell
python .\app.py --channel-id 123456789012345678 --source-id 234567890123456789 --starting-message 'server is starting' --stopped-message 'server is off'
```

PowerShell shows the time from the starting message to the ready message and from the stop command to the stopped message. These are measured from Discord message timestamps.

The console app must accept its stop command from ragebait's bot account. If a run times out, check the channel to see whether the stop command appeared before starting another test.
