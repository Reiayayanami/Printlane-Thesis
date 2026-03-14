import os

# =========================================================
# SYSTEM MODE FLAGS
# =========================================================
HARDWARE_MODE = False   # True on Raspberry Pi
KIOSK_MODE = False      # True = no Exit option

# =========================================================
# PRINTING LIMITS & SETTINGS
# =========================================================
MAX_PAGES = 50
PAPER_SIZE_FIXED = "Legal"

# =========================================================
# PRICING MODEL (PHP) - Color Percentage Logic
# =========================================================
PRICE_BW = 2.00        # 0% color
PRICE_MIXED = 3.00     # 1% - 24% color
PRICE_COLOR = 4.00     # 25% - 100% color

# =========================================================
# CASH HANDLING
# =========================================================
COIN_DENOMINATIONS = [20, 10, 5, 1]

# SOFTWARE LIMIT: Cap at 100 to preserve change inventory
VALID_DENOMINATIONS = [1, 5, 10, 20, 50, 100] 

LOW_COIN_THRESHOLD = 3 

# =========================================================
# DIRECTORY STRUCTURE (UNIFIED)
# =========================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Use TEMP_DIR consistently across all files
TEMP_DIR = os.path.join(BASE_DIR, "temp")
LOCAL_BACKUP_DIR = os.path.join(BASE_DIR, "backup")

PI_USB_MOUNT = "/media/pi"
BACKUP_FOLDER = "/media/usb"

# =========================================================
# FILE INTAKE RULES
# =========================================================
ALLOWED_EXTENSIONS = [".pdf", ".doc", ".docx", ".jpg", ".jpeg", ".png"]