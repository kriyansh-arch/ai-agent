"""Discord bot client: send DMs and run bot in background."""
import asyncio
import logging
from config import DISCORD_BOT_TOKEN

logger = logging.getLogger(__name__)
_discord_ready = False
_user = None

try:
    import discord
    from discord.ext import commands
    DISCORD_AVAILABLE = True
except ImportError:
    DISCORD_AVAILABLE = False
    discord = None
    commands = None


def send_message_sync(user_id: str, text: str) -> str:
    """
    Send a DM to a Discord user by ID. Runs in event loop.
    user_id: Discord user ID (string of digits).
    Returns success/error message.
    """
    if not DISCORD_AVAILABLE:
        return "Error: discord.py not installed. Run: pip install discord.py"
    if not DISCORD_BOT_TOKEN:
        return "Error: DISCORD_BOT_TOKEN is not set in .env"

    async def _send():
        intents = discord.Intents.default()
        intents.message_content = True
        client = discord.Client(intents=intents)

        async def on_ready():
            try:
                user = await client.fetch_user(int(user_id))
                if user:
                    await user.send(text)
                    return "OK"
                return "Error: User not found or DMs disabled."
            except discord.Forbidden:
                return "Error: Cannot DM this user (they may have DMs off)."
            except Exception as e:
                return f"Error: {e}"
            finally:
                await client.close()

        client.event(on_ready)
        result = [None]

        async def run():
            result[0] = await client.start(DISCORD_BOT_TOKEN)

        # start() blocks until close(); we need to capture result from on_ready
        # So we use a different approach: create channel and send in on_ready, then close
        class CapturingClient(discord.Client):
            async def on_ready(self):
                try:
                    user = await self.fetch_user(int(user_id))
                    if user:
                        await user.send(text)
                        self._result = "OK"
                    else:
                        self._result = "Error: User not found."
                except discord.Forbidden:
                    self._result = "Error: Cannot DM this user (DMs may be disabled)."
                except Exception as e:
                    self._result = f"Error: {str(e)}"
                await self.close()

        c = CapturingClient(intents=discord.Intents.default())
        await c.start(DISCORD_BOT_TOKEN)
        return getattr(c, "_result", "Unknown error")

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're already in async context (e.g. FastAPI), run in new loop
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, _send())
                return future.result(timeout=30)
        return loop.run_until_complete(_send())
    except Exception as e:
        return f"Error: {str(e)}"


async def send_message_async(user_id: str, text: str) -> str:
    """Async version for use from async routes."""
    return send_message_sync(user_id, text)
