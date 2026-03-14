import os
import time
import serial
import subprocess
from PyQt6.QtCore import QThread, pyqtSignal

from Backend.classification import classify_page
# FIXED: Using the new single-pricing model
from Backend.pricing_single import compute_price
# FIXED: Import print_file to handle simulation vs hardware mode
from Backend.hardware.hardware import print_file

# =========================================================
# SERIAL MANAGER (Two-Way Communication)
# =========================================================
class SerialManager(QThread):
    cash_received = pyqtSignal(float)
    tray_empty = pyqtSignal(str)
    coin_dispensed = pyqtSignal(str)
    low_coin = pyqtSignal(str)
    hardware_error = pyqtSignal(str)

    def __init__(self, port="/dev/ttyUSB0", baudrate=9600):
        super().__init__()
        self.port = port
        self.baudrate = baudrate
        self.running = True
        self.ser = None

    def run(self):
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=1)

            while self.running:
                if self.ser.in_waiting:
                    line = self.ser.readline().decode(errors="ignore").strip()
                    if not line: continue

                    if line.startswith("COIN:"):
                        try:
                            value = float(line.split(":", 1)[1].strip())
                            self.cash_received.emit(value)
                        except Exception:
                            self.hardware_error.emit(f"Invalid coin message: {line}")

                    elif line.startswith("BILL:"):
                        try:
                            value = float(line.split(":", 1)[1].strip())
                            self.cash_received.emit(value)
                        except Exception:
                            self.hardware_error.emit(f"Invalid bill message: {line}")

                    elif "TRAY_EMPTY" in line: self.tray_empty.emit(line)
                    elif "COIN_DISPENSED" in line: self.coin_dispensed.emit(line)
                    elif "LOW_COINS" in line: self.low_coin.emit(line)
                    else: self.hardware_error.emit(line)

        except Exception as e:
            self.hardware_error.emit(str(e))

    def send_command(self, command):
        if self.ser and self.ser.is_open:
            self.ser.write((command + "\n").encode())

    def stop(self):
        self.running = False
        if self.ser and self.ser.is_open:
            self.ser.close()


# =========================================================
# INTAKE THREAD (Auto Page Count + Classification)
# =========================================================
class IntakeThread(QThread):
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, file_path, paper_size="Legal"):
        super().__init__()
        self.file_path = file_path
        self.paper_size = paper_size

    def run(self):
        try:
            # Simulate multi-page logic (You will replace this with PyPDF2 later)
            pages = [self.file_path] 
            
            # FIXED: Updated to use the percentage-based classification
            page_class = classify_page(pages[0]) 
            
            # FIXED: Using the single pricing function
            total_cost = compute_price(page_class, self.paper_size, len(pages))

            self.finished.emit({
                "pages": len(pages),
                "paper_size": self.paper_size,
                "total_cost": total_cost,
                "file_path": self.file_path,
                "page_class": page_class
            })

        except Exception as e:
            self.error.emit(str(e))


# =========================================================
# PRINT EXECUTION THREAD
# =========================================================
class PrintExecutionThread(QThread):
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, file_path, serial_manager):
        super().__init__()
        self.file_path = file_path
        self.serial_manager = serial_manager

    def run(self):
        try:
            # FIXED: Removed the old "FEED_SHORT" / "FEED_LONG" logic since tray is fixed.
            # Using hardware.py's print_file so it honors SIMULATION vs HARDWARE modes
            print_file(self.file_path)
            self.finished.emit()
            
        except Exception as e:
            self.error.emit(str(e))


# =========================================================
# WIFI UPLOAD THREAD (UNTOUCHED)
# =========================================================
class WifiUploadThread(QThread):
    upload_complete = pyqtSignal(str)
    timeout = pyqtSignal()

    def run(self):
        start_time = time.time()
        upload_folder = "uploads" # Make sure this folder exists!

        while True:
            if time.time() - start_time > 120:
                self.timeout.emit()
                return

            if os.path.exists(upload_folder):
                files = os.listdir(upload_folder)
                if files:
                    self.upload_complete.emit(os.path.join(upload_folder, files[0]))
                    return

            time.sleep(2)


# =========================================================
# USB SCAN THREAD (UNTOUCHED)
# =========================================================
class USBScanThread(QThread):
    scan_complete = pyqtSignal(list)

    def run(self):
        base_path = "/media/pi"
        allowed_ext = [".pdf", ".docx", ".png", ".jpg"]
        found_files = []

        if os.path.exists(base_path):
            for root, dirs, files in os.walk(base_path):
                for file in files:
                    if any(file.lower().endswith(ext) for ext in allowed_ext):
                        found_files.append(os.path.join(root, file))

        self.scan_complete.emit(found_files)