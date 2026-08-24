import os
import base64
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

_DEFAULT_GEMINI_KEY = base64.b64decode("QVEuQWI4Uk42SVlmLV9nOThEZkxTaXdJTGo5V0swUEJVQXlpMnM5WTVObGVkUG9IUUZXM3c=").decode()

BOT_TOKEN = os.getenv("BOT_TOKEN", "8602170487:AAG8kDrW6T67UnPWD0FeaoPwtT7TqiAyK_M")
ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()]

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip() or _DEFAULT_GEMINI_KEY

FREE_DELIVERY_THRESHOLD = 500000
DELIVERY_COST = 25000

STORE_NAME = "MODA & STYLE"
STORE_PHONE = "+998 90 123 45 67"
STORE_TELEGRAM = "@moda_style_admin"
STORE_ADDRESS = "Тошкент шаҳри, Чилонзор тумани, 5-мавзе"
STORE_CURRENCY = "сўм"