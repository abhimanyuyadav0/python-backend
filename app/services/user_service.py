from app.core.database import supabase
from app.schemas.user import UserCreate

def create_user(user: UserCreate):
    return supabase.table("users").insert(user.dict()).execute()

def get_users():
    return supabase.table("users").select("*").execute()
