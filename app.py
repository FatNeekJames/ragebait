import argparse
import asyncio
import os
import sys
from pathlib import Path

import discord


READY_TEXT = "server is on"
STOP_COMMAND = "!cmd stop"


async def measure(client, statuses, args, command):
    await client.wait_until_ready()
    channel = client.get_channel(args.channel_id)
    if not isinstance(channel, discord.TextChannel):
        raise RuntimeError("The bot cannot find that Discord text channel. Check the ID and its access.")
    permissions = channel.permissions_for(channel.guild.me)
    if not (permissions.view_channel and permissions.send_messages):
        raise RuntimeError("Give ragebait View Channel and Send Messages in the test channel.")

    print("Listening. Start your server in Discord now.", flush=True)
    started_at = None
    while True:
        status, message = await statuses.get()
        if status == args.starting_message:
            started_at = message.created_at
        if status == READY_TEXT:
            ready = message
            break

    if started_at is not None and started_at <= ready.created_at:
        seconds = (ready.created_at - started_at).total_seconds()
        print(f"Starting status to ready: {seconds:.3f} s", flush=True)
    else:
        print("Ready message received. Startup timing needs a matching starting status.", flush=True)

    sent = await channel.send(command, nonce=ready.id)
    seconds = (sent.created_at - ready.created_at).total_seconds()
    print(f"Ready status to stop command: {seconds:.3f} s", flush=True)
    if args.stopped_message is None:
        print("Set --stopped-message to measure shutdown confirmation.", flush=True)
        return

    while True:
        status, message = await statuses.get()
        if status == args.stopped_message and message.created_at >= sent.created_at:
            seconds = (message.created_at - sent.created_at).total_seconds()
            print(f"Stop command to stopped status: {seconds:.3f} s", flush=True)
            return


async def run_benchmark(args, token, command):
    intents = discord.Intents.none()
    intents.guilds = True
    intents.guild_messages = True
    intents.message_content = True
    client = discord.Client(intents=intents, max_messages=None)
    statuses = asyncio.Queue()
    expected = {READY_TEXT, args.starting_message, args.stopped_message}

    @client.event
    async def on_message(message):
        if (
            not client.is_ready()
            or message.channel.id != args.channel_id
            or not message.author.bot
            or message.author.id != args.source_id
        ):
            return
        status = message.content.strip().casefold()
        if status in expected:
            statuses.put_nowait((status, message))

    async with client:
        connection = asyncio.create_task(client.start(token, reconnect=False))
        benchmark = asyncio.create_task(measure(client, statuses, args, command))
        try:
            done, _ = await asyncio.wait(
                (connection, benchmark), timeout=args.timeout, return_when=asyncio.FIRST_COMPLETED
            )
            if benchmark in done:
                benchmark.result()
                return
            if connection in done:
                connection.result()
                raise RuntimeError("Discord disconnected before the benchmark finished.")
            raise TimeoutError("Benchmark timed out. Check Discord for the stop command before rerunning.")
        finally:
            connection.cancel()
            benchmark.cancel()
            await asyncio.gather(connection, benchmark, return_exceptions=True)


def main():
    parser = argparse.ArgumentParser(description="Run one Discord server startup and shutdown benchmark.")
    parser.add_argument("--channel-id", type=int, required=True, help="Discord test channel ID.")
    parser.add_argument("--source-id", type=int, required=True, help="User ID of the app posting status messages.")
    parser.add_argument("--starting-message", help="Exact status text that marks the start of startup.")
    parser.add_argument("--stopped-message", help="Exact status text that confirms shutdown.")
    parser.add_argument("--timeout", type=int, default=180, help="Maximum run time in seconds (default: 180).")
    args = parser.parse_args()
    if min(args.channel_id, args.source_id, args.timeout) <= 0:
        parser.error("channel ID, source ID, and timeout must be positive")
    if args.starting_message is not None:
        args.starting_message = args.starting_message.strip().casefold()
    if args.stopped_message is not None:
        args.stopped_message = args.stopped_message.strip().casefold()
    labels = [value for value in (READY_TEXT, args.starting_message, args.stopped_message) if value is not None]
    if "" in labels or len(labels) != len(set(labels)):
        parser.error("each status message must be nonempty and different")

    token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    if not token:
        parser.error("set DISCORD_BOT_TOKEN to the token of your Discord bot")
    try:
        command = Path(__file__).with_name("command.txt").read_text(encoding="utf-8").strip()
        if command != STOP_COMMAND:
            raise RuntimeError("command.txt must contain !cmd stop.")
        asyncio.run(run_benchmark(args, token, command))
    except (discord.DiscordException, OSError, RuntimeError) as error:
        print(f"ragebait: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
