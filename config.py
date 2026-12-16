
import os

# Telegram source
TELEGRAM_API_ID = int(os.getenv("TELEGRAM_API_ID", "0"))
TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH", "")
TELEGRAM_SESSION = os.getenv("TELEGRAM_SESSION", "")

# Only accept signals from this Telegram group
ALLOWED_CHAT_ID = -1002450079596

# Aster DEX
ASTER_BASE_URL = "https://fapi.asterdex.com"
ASTER_SYMBOL_TYPE = "PERPETUAL"

# Trading configuration
MARGIN_PERCENT = 0.10       # 10% of current account balance
LEVERAGE = 10               # Fixed 10x
MAX_OPEN_TRADES = 3
MAX_TOTAL_MARGIN_PERCENT = 0.30

# Safety
DRY_RUN = True              # Never place real orders yet
REQUIRE_STOP_LOSS = True
REQUIRE_TAKE_PROFIT = True
REJECT_DUPLICATE_SIGNALS = True
