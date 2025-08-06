from dotenv import load_dotenv
import os

load_dotenv()

APP_NAME = os.getenv("PROJECT_NAME")
APP_VERSION = os.getenv("PROJECT_VERSION")
PORT = int(os.getenv("PORT", 5001))
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
