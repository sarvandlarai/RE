import discord
import asyncio
import random
from discord.ext import commands
# =================== CONFIGURATION ===================
TOKEN = "YOUR_BOT_TOKEN_HERE"

# Put your channel IDs here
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

# Pool of common emojis
REACTION_EMOJIS = [
    "👍", "❤️", "😂", "😮", "😢", 
    "🔥", "🎉", "👀", "🚀", "💯", 
    "✅", "🥳", "😎", "🤔", "💪",
    "👏", "🤝", "💡", "⭐", "🏆"
]

MAX_MSG_AGE_SECONDS = 7200       # 1 min
COOLDOWN_SECONDS = 300         # 5 min
CHECK_INTERVAL_SECONDS = 10    # 10 sec
# ======================================================

# ======================================================

bot = commands.Bot(command_prefix=">", self_bot=True)


async def watch_loop():
    await bot.wait_until_ready()
    print(f"\n🤖 Bot is ready! Logged in as {bot.user}")
    print(f"📡 Watching {len(CHANNEL_IDS)} channels...\n")

    while not bot.is_closed():
        # Use discord's UTC time instead of device time to fix Termux sync issues
        now = discord.utils.utcnow()
        newest_msg = None
        
        print("=" * 50)
        print(f"[{now.strftime('%H:%M:%S')}] 🔍 SCANNING CHANNELS...")

        for channel_id in CHANNEL_IDS:
            channel = bot.get_channel(channel_id)
            
            if channel is None:
                print(f"⚠️  Channel {channel_id} -> Not found (Check ID or Bot permissions)")
                continue

            try:
                async for msg in channel.history(limit=10):
                    # Calculate age safely
                    age = (now - msg.created_at).total_seconds()

                    # 1. Skip old messages (NOW SHOWS EXACTLY HOW OLD IT THINKS IT IS)
                    if age > MAX_MSG_AGE_SECONDS:
                        print(f"   ⏩ Channel #{channel.name} | Msg by {msg.author.display_name} -> Skipped (Too old: {age:.0f}s)")
                        continue

                    # 2. Skip bot messages
                    if msg.author.bot:
                        print(f"   🤖 Channel #{channel.name} | Msg by Bot -> Skipped (Bot message)")
                        continue

                    # 3. Skip already reacted
                    already_reacted = any(reaction.me for reaction in msg.reactions)
                    if already_reacted:
                        print(f"   ✅ Channel #{channel.name} | Msg by {msg.author.display_name} -> Skipped (Already reacted)")
                        continue

                    # If it passes all checks, it's valid!
                    print(f"   🟢 Channel #{channel.name} | Msg by {msg.author.display_name} -> VALID! (Age: {age:.0f}s)")

                    if newest_msg is None or msg.created_at > newest_msg.created_at:
                        newest_msg = msg

            except discord.Forbidden:
                print(f"🚫 Channel #{channel.name} -> Missing 'Read Message History' permission!")
            except Exception as e:
                print(f"❌ Channel #{channel.name} -> Error: {e}")

        if newest_msg:
            chosen_emoji = random.choice(REACTION_EMOJIS)
            age_of_reacted_msg = (now - newest_msg.created_at).total_seconds()
            
            print(f"\n🎯 TARGET FOUND: Reacting to {newest_msg.author.display_name} in #{newest_msg.channel.name} with {chosen_emoji}")
            
            try:
                await newest_msg.add_reaction(chosen_emoji)
                print(f"✅ SUCCESS! Reaction added. Entering 5-minute cooldown...\n")
            except discord.Forbidden:
                print(f"🚫 FAILED: Bot lacks 'Add Reactions' permission in #{newest_msg.channel.name}!\n")
            except Exception as e:
                print(f"❌ FAILED: Could not add reaction: {e}\n")

            await asyncio.sleep(COOLDOWN_SECONDS)
        else:
            print(f"💤 No new valid messages found. Waiting {CHECK_INTERVAL_SECONDS} seconds...\n")
            await asyncio.sleep(CHECK_INTERVAL_SECONDS)


@bot.event
async def on_ready():
    bot.loop.create_task(watch_loop())

bot.run(TOKEN)
