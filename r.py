import discord
import asyncio
import random
import time
from discord.ext import commands
# =================== CONFIGURATION ===================
TOKEN = "YOUR_BOT_TOKEN_HERE"

# Put your channel IDs here (you can have as many as you want)
CHANNEL_IDS = [
    1272977741184110663,
    1291046013720592404,
    1500022632396095488,
    1272979005536075869,
    1272977855424233573,
    1307295966256435230,
    1302901426057383966,
    1284285687100604518,
    1320504161024086056,
    1284275823116816488,
    1284276339183980544,
    1508693357851836509,
    1291721831903924325,
    1284201259070525471,
]

# Pool of common emojis — the bot picks one at random for each reaction
REACTION_EMOJIS = [
    "👍", "❤️", "😂", "😮", "😢", 
    "🔥", "🎉", "👀", "🚀", "💯", 
    "✅", "🥳", "😎", "🤔", "💪",
    "👏", "🤝", "💡", "⭐", "🏆"
]

MAX_MSG_AGE_SECONDS = 1800       # Messages older than this are skipped (1 min)
COOLDOWN_SECONDS = 300         # 5 min cooldown after each reaction
CHECK_INTERVAL_SECONDS = 10    # How often to poll when idle (no new msgs)
# ======================================================

bot = commands.Bot(command_prefix=">", self_bot=True)


async def watch_loop():
    """Background loop: find newest qualifying message, react, cooldown, repeat."""
    await bot.wait_until_ready()
    print(f"📡 Started watching {len(CHANNEL_IDS)} channels...\n")

    while not bot.is_closed():
        # Using time.time() avoids the timezone-aware/naive error completely
        now = time.time()
        newest_msg = None

        # Scan every watched channel for fresh messages
        for channel_id in CHANNEL_IDS:
            channel = bot.get_channel(channel_id)
            if channel is None:
                continue

            try:
                async for msg in channel.history(limit=10):
                    # Calculate age using simple float timestamps
                    age = now - msg.created_at.timestamp()

                    # Rule 4: skip messages older than 1 min
                    if age > MAX_MSG_AGE_SECONDS:
                        continue

                    # Skip bot messages
                    if msg.author.bot:
                        continue

                    # Skip if bot already reacted (avoids double-reactions)
                    already_reacted = any(reaction.me for reaction in msg.reactions)
                    if already_reacted:
                        continue

                    # Rule 7: keep only the single newest message across all channels
                    if newest_msg is None or msg.created_at > newest_msg.created_at:
                        newest_msg = msg

            except discord.Forbidden:
                print(f"🚫 No read permission in channel ID {channel_id}")
            except Exception as e:
                print(f"❌ Error reading channel {channel_id}: {e}")

        # React if a qualifying message was found
        if newest_msg:
            # Pick a random emoji from the pool
            chosen_emoji = random.choice(REACTION_EMOJIS)
            
            try:
                await newest_msg.add_reaction(chosen_emoji)
                age_of_reacted_msg = now - newest_msg.created_at.timestamp()
                print(f"✅  Reacted with {chosen_emoji} to {newest_msg.author.display_name} "
                      f"in #{newest_msg.channel.name}  "
                      f"({age_of_reacted_msg:.0f}s old)")
            except Exception as e:
                print(f"❌  Failed to react: {e}")

            # Rule 5: 5-minute cooldown after every reaction
            print(f"⏳  Cooldown — waiting {COOLDOWN_SECONDS // 60} minutes...\n")
            await asyncio.sleep(COOLDOWN_SECONDS)
        else:
            # No fresh message found — wait briefly then check again
            await asyncio.sleep(CHECK_INTERVAL_SECONDS)


@bot.event
async def on_ready():
    print(f"🤖 Logged in as {bot.user}  (ID: {bot.user.id})")
    print(f"📡 Watching {len(CHANNEL_IDS)} channels")
    print(f"🎲 Emoji pool: {len(REACTION_EMOJIS)} emojis")
    print("=" * 50)
    bot.loop.create_task(watch_loop())


bot.run(TOKEN)
