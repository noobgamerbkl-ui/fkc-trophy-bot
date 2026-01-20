from telegram import Update, User
from telegram.ext import ContextTypes
from config import OWNER_IDS
import database

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to FKC Trophy Bot!"
    )

def extract_target_user(update: Update) -> tuple[User | None, str]:
    """Extracts the target user and the remaining text from the message."""
    message = update.message
    
    # Validation: Ensure message exists
    if not message:
        return None, ""
        
    # Validation: Check for reply
    if message.reply_to_message:
        # Target is the user replied to
        target_user = message.reply_to_message.from_user
        # Text is the full message content after the command (e.g. "/add achievement name")
        # We need to strip the command.
        text_parts = message.text.split(maxsplit=1)
        remaining_text = text_parts[1] if len(text_parts) > 1 else ""
        return target_user, remaining_text

    # Validation: Check for mentions in the message entities
    if message.entities:
        for entity in message.entities:
            if entity.type == 'text_mention':
                # User is directly in the entity object
                target_user = entity.user
                # Remove the mention from text to get achievement name
                # This is tricky as mention might be anywhere. 
                # Simplification: Assume format "/add @User Achievement" or "/add Achievement @User"
                # We'll just replace the mention text.
                # Actually, simpler approach for text_mention:
                # The entity offset/length tells us where it is.
                # However, for regular @username mentions, entity.user is None.
                
                # Let's try to just parse arguments.
                pass
    
    # Robust Argument Parsing for @Mentions and Text
    args = message.text.split()
    if len(args) < 2:
        return None, ""
    
    # Check if any arg looks like a mention or we can resolve it via API (hard without user_id)
    # python-telegram-bot's effective_message.parse_entities could be useful but complex here.
    # Manual extraction:
    
    # 1. Look for @username in args
    target_username = None
    cleaned_args = []
    
    # Note: resolving @username to User object generally requires the bot to have seen the user or use ID.
    # But if the user mentions them, the update object might contain entity info.
    
    targets = message.parse_entities(["mention", "text_mention"])
    # targets is a dict {entity: text} or similar? No, {key: value} mapping where key is MessageEntity.
    
    target_user = None
    
    # Sort entities by offset to find the first user mention
    sorted_entities = sorted(targets.keys(), key=lambda e: e.offset)
    
    for entity in sorted_entities:
        if entity.type == 'text_mention':
            target_user = entity.user
            # Remove this entity from text to get "remaining text"
            # It's easier to just reconstruct text excluding this range?
            # Or just return the user and let the caller handle text parsing if they assume a format.
            break
        elif entity.type == 'mention':
            # It's a @username. We can't easily get the User object unless we call get_chat or similar,
            # which might fail if bot hasn't met them. 
            # BUT for now, we assume we need a User object for ID.
            # If we strictly valid input as "/add @username Achievement", we can try `context.bot.get_chat(username)`
            # but that often doesn't work for private users unless the bot interacts with them.
            # However, usually in groups, the update includes the user info.
            
            # Use text from the entity
            mention_text = targets[entity] # e.g. "@username"
            # We will return None for user here if we can't resolve it, ensuring we ask for a proper tag/reply
            # OR we rely on `message.entities` providing the user? No, only text_mention does.
            pass

    # Basic Fallback: If we found no user, return None
    # For this task, we can just say "Please reply to the user" which is 100% reliable.
    # Parsing @mentions correctly without an ID is painful in TG API.
    
    return target_user, ""

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in OWNER_IDS:
        await update.message.reply_text("❌ You are not authorized.")
        return

    # Logic: Prefer Reply. If not reply, check for mention entities in the message.
    target_user = None
    achievement_name = ""
    
    message = update.message
    
    if message.reply_to_message:
        target_user = message.reply_to_message.from_user
        # Text is everything after the command
        if context.args:
            achievement_name = " ".join(context.args)
    else:
        # Check for Mentions
        entities = message.parse_entities(types=["text_mention", "mention"])
        # If text_mention (formatting link), we have the user.
        for entity, text in entities.items():
            if entity.type == 'text_mention':
                target_user = entity.user
                # Remove the mention from the original text to get achievement
                # This is a bit rough, just replacing the text substring
                raw_text = message.text
                # A robust way is complex, let's assume standard format: /add @User Name
                # We can just look at context.args.
                # If we found a user, we remove their name from args?
                # Let's clean args: remove any arg that starts with @ or matches the text_mention
                achievement_name = " ".join([arg for arg in context.args if not arg.startswith("@") and arg != text])
                break
            elif entity.type == 'mention':
                # @username case.
                # We can try to resolve it, but it's risky.
                await update.message.reply_text("⚠️ Please **Reply** to the user you want to award, or use a text mention (clickable name). Raw @username parsing is unreliable.")
                return

    if not target_user:
        await update.message.reply_text("⚠️ Please **Reply** to a user to add an achievement.")
        return
        
    if not achievement_name.strip():
        await update.message.reply_text("⚠️ Please provide an achievement name. (e.g. `/add Best Helper`)")
        return

    database.add_achievement(target_user.id, target_user.full_name, achievement_name)
    await update.message.reply_text(f"✅ Awarded **{achievement_name}** to {target_user.mention_html()}", parse_mode='HTML')

async def remove(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in OWNER_IDS:
        await update.message.reply_text("❌ You are not authorized.")
        return

    target_user = None
    achievement_name = ""
    message = update.message

    if message.reply_to_message:
        target_user = message.reply_to_message.from_user
        if context.args:
            achievement_name = " ".join(context.args)
    else:
        # Simplification: Only support Reply for remove to be safe/easy, or identical logic to add.
        # Let's stick to Reply for reliability first.
        await update.message.reply_text("⚠️ Please **Reply** to the user to remove an achievement.")
        return

    if not target_user:
        await update.message.reply_text("⚠️ Please **Reply** to a user.")
        return
        
    if not achievement_name.strip():
        await update.message.reply_text("⚠️ Please provide the achievement name to remove.")
        return

    success = database.remove_achievement(target_user.id, achievement_name)
    if success:
        await update.message.reply_text(f"✅ Removed **{achievement_name}** from {target_user.mention_html()}", parse_mode='HTML')
    else:
        await update.message.reply_text(f"⚠️ Achievement **{achievement_name}** not found for {target_user.full_name}.", parse_mode='HTML')

async def achievements(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Check if checking for someone else (Reply or Mention)
    target_user = update.effective_user
    
    if update.message.reply_to_message:
        target_user = update.message.reply_to_message.from_user
    # (Optional: Add mention support here too if needed, but reply is easiest)

    items = database.get_user_achievements(target_user.id)
    
    if not items:
        await update.message.reply_text(f"{target_user.mention_html()} has no achievements yet.", parse_mode='HTML')
        return

    text = f"🏆 <b>{target_user.full_name} Achievements</b>\n\n"
    for i, item in enumerate(items, 1):
        # item: (achievement, date_added)
        text += f"<b>{i}. {item[0]}</b>\n"
    
    text += f"\nTotal: {len(items)} achievements"
    
    await update.message.reply_text(text, parse_mode='HTML')
