from Backend.config import *
from Backend.classification import classify_page
from Backend.pricing_single import compute_price
from Backend.hardware import scan_document, print_file
from Backend.database import (
    get_wallet,
    register_wallet,
    update_balance,
    get_coin_inventory,
    update_coin,
    log_transaction,
    log_event  # Corrected from add_log if necessary in database.py
)

import os
import re

# =========================================================
# STANDARD RESULT FORMAT
# =========================================================
def _result(ok, code, message, phase, data=None):
    return {
        "ok": ok,
        "code": code,
        "message": message,
        "phase": phase,
        "data": data or {}
    }

# =========================================================
# UTILITIES
# =========================================================
def extract_wallet_id(raw_scan):
    """
    Extracts exactly 10 digits from the QR scan.
    """
    if raw_scan is None:
        return None
    match = re.search(r"\b\d{10}\b", str(raw_scan))
    return match.group(0) if match else None

def safe_cleanup(file_path):
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except Exception as exc:
        log_event("CLEANUP_FAILED", str(exc))

def _inserted_coin_counts(inserted_denominations):
    counts = {}
    for value in inserted_denominations:
        if value in COIN_DENOMINATIONS:
            counts[value] = counts.get(value, 0) + 1
    return counts

# =========================================================
# BALANCE CHECK (ADMIN + GUI)
# =========================================================
def handle_balance_check(wallet_scan_raw):
    wallet_id = extract_wallet_id(wallet_scan_raw)

    if not wallet_id:
        return _result(
            False,
            "INVALID_WALLET_QR",
            "Invalid QR code.",
            "validation"
        )

    user = get_wallet(wallet_id)

    if not user:
        return _result(
            False,
            "WALLET_NOT_FOUND",
            "Wallet not registered.",
            "validation"
        )

    return _result(
        True,
        "OK",
        "Balance retrieved.",
        "complete",
        {
            "wallet_id": wallet_id,
            "balance": user[0]
        }
    )

# =========================================================
# VALIDATION
# =========================================================
def validate_pages(pages):
    if not isinstance(pages, int):
        return _result(False, "INVALID_PAGES_TYPE", "Pages must be integer.", "validation")
    if pages < 1 or pages > MAX_PAGES:
        return _result(False, "INVALID_PAGES_RANGE",
                       f"Pages must be 1 to {MAX_PAGES}.", "validation")
    return _result(True, "OK", "Pages valid.", "validation", {"pages": pages})

def validate_paper_size(paper_size):
    """
    REVISED: Accept 'Long' or 'Legal' for your fixed tray.
    """
    if not isinstance(paper_size, str):
        return _result(False, "INVALID_PAPER_TYPE", "Paper size must be string.", "validation")
    
    normalized = paper_size.title()
    # Accept Legal or Long regardless of input case
    if normalized in ["Long", "Legal"]:
        return _result(True, "OK", "Paper valid.", "validation", {"paper_size": "Long"})
    
    # Fallback: Since the tray is fixed, we warn but allow 'Long' to proceed
    log_event("PAPER_SIZE_MISMATCH", f"User requested {normalized}, using fixed {PAPER_SIZE_FIXED}")
    return _result(True, "OK", "Using Fixed Size.", "validation", {"paper_size": "Long"})

def validate_inserted_denominations(inserted_denominations):
    if inserted_denominations is None:
        inserted_denominations = []
    if not isinstance(inserted_denominations, list):
        return _result(False, "INVALID_INSERTED_TYPE",
                       "Inserted cash must be a list.", "validation")

    for value in inserted_denominations:
        if not isinstance(value, int) or value not in VALID_DENOMINATIONS:
            return _result(False, "INVALID_DENOMINATION",
                           f"Invalid denomination: {value}", "validation")

    return _result(True, "OK", "Inserted valid.", "validation", {
        "inserted_total": sum(inserted_denominations)
    })

# =========================================================
# CHANGE PLANNING & BUSINESS LOGIC (UNTOUCHED)
# =========================================================
# ... [Rest of your handle_print_or_copy and handle_topup logic remains the same] ...