"""Central settings for CRYPTLOCK.

Secrets (Supabase URL / key) are read from a .env file so they never
end up inside the source code.
"""
import os

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "CRYPTLOCK"
APP_SUBTITLE = "AES-256 Secure File Locker"

# --- Supabase ---------------------------------------------------------------
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()

# --- Cryptography -----------------------------------------------------------
KEY_SIZE = 32                    # 32 bytes = 256 bits  -> AES-256
SALT_SIZE = 16                   # random salt for PBKDF2
NONCE_SIZE = 12                  # recommended nonce size for AES-GCM
TAG_SIZE = 16                    # GCM authentication tag
PBKDF2_ITERATIONS = 600_000      # OWASP 2023 recommendation for PBKDF2-SHA256
LOCKED_EXT = ".locked"
ALGORITHM_NAME = "AES-256-GCM"
MIN_PASSWORD_LENGTH = 8

# --- Local fallback database ------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_DB_PATH = os.path.join(BASE_DIR, "data", "local_history.db")
