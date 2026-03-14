import os
from Backend.config import HARDWARE_MODE, TEMP_DIR, COIN_DENOMINATIONS, LOW_COIN_THRESHOLD
from Backend.database import get_coin_inventory, update_coin, log_event

# =========================================================
# HARDWARE OPERATIONS (SCAN & PRINT)
# =========================================================

def scan_document():
    # FIXED: Unified to use TEMP_DIR from config.py
    output = os.path.join(TEMP_DIR, "scanned.png")

    # Ensure the directory exists before scanning
    if not os.path.exists(TEMP_DIR):
        os.makedirs(TEMP_DIR)

    if HARDWARE_MODE:
        # Standard Linux/Raspberry Pi scanning command
        os.system(f"scanimage --format=png --resolution 300 > {output}")
    else:
        print("[SIMULATION] Scanning document...")
        # Creates an empty dummy file for GUI testing
        open(output, "a").close()

    return output


def print_file(path):
    if HARDWARE_MODE:
        # CUPS command for Epson L121
        os.system(f"lp '{path}'")
    else:
        print(f"[SIMULATION] Printing {path}")


# =========================================================
# CASH HARDWARE LOGIC
# =========================================================

def build_change_plan(amount, inventory=None):
    if amount < 0:
        return None
    if amount == 0:
        return {}

    remaining = int(amount)
    working_inventory = dict(inventory or get_coin_inventory())
    plan = {}

    for denom in COIN_DENOMINATIONS:
        available = int(working_inventory.get(denom, 0))
        while remaining >= denom and available > 0:
            remaining -= denom
            available -= 1
            plan[denom] = plan.get(denom, 0) + 1
        working_inventory[denom] = available

    if remaining > 0:
        return None
    return plan


def apply_change_plan(change_plan):
    for denom, qty in (change_plan or {}).items():
        update_coin(denom, -qty)


def make_change(amount):
    plan = build_change_plan(amount)
    if plan is None:
        # Already aligned with log_event in database.py
        log_event("LOW_COINS", "Unable to dispense exact change.")
        return None
    apply_change_plan(plan)
    return plan


def low_coin_check():
    inventory = get_coin_inventory()
    warnings = []
    for denom, qty in inventory.items():
        if qty < LOW_COIN_THRESHOLD:
            log_event("LOW_COINS", f"Low on {denom} PHP coins.")
            warnings.append(denom)
    return warnings