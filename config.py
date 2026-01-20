import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
# Parse comma-separated string to set of integers
owner_ids_str = os.getenv("OWNER_IDS", "")
OWNER_IDS = {int(x) for x in owner_ids_str.split(",") if x.strip().isdigit()}

