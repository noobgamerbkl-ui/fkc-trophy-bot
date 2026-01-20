from telegram.ext import ApplicationBuilder, CommandHandler
from config import BOT_TOKEN
import handlers
import database
import logging
import keep_alive

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

if __name__ == '__main__':
    # Start Keep-Alive Server
    keep_alive.keep_alive()

    # Initialize Database
    print("Initializing Database...")
    database.init_db()

    # Build Application
    print("Starting Bot...")
    application = ApplicationBuilder().token(BOT_TOKEN).build()

    # Register Handlers
    application.add_handler(CommandHandler('start', handlers.start))
    application.add_handler(CommandHandler('achievements', handlers.achievements))
    application.add_handler(CommandHandler('add', handlers.add))
    application.add_handler(CommandHandler('remove', handlers.remove))

    # Run
    print("Bot is running...")
    application.run_polling()
