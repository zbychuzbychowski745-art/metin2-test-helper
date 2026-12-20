
import tkinter as tk
from tkinter import ttk
import subprocess
import threading
import time

PROCESS_NAME = "metin2client.bin"
running = False

def check_process():
    try:
        result = subprocess.run(
            ["tasklist", "/FI", f"IMAGENAME eq {PROCESS_NAME}", "/FO", "CSV", "/NH"],
            capture_output=True,
            text=True,
            creationflags=0x08000000
        )
        return PROCESS_NAME.lower() in result.stdout.lower()
    except Exception:
        return False

def refresh_status():
    if check_process():
        process_status.config(
            text="Klient Metin2 wykryty",
            foreground="green"
        )
    else:
        process_status.config(
            text="Klient Metin2 nie działa",
            foreground="red"
        )
    root.after(2000, refresh_status)

def start_test():
    global running
    if not check_process():
        status.config(text="Nie znaleziono klienta gry")
        return

    running = True
    status.config(text="Klient wykryty – gotowy do testów")

def stop_test():
    global running
    running = False
    status.config(text="Test zatrzymany")

def close_app():
    stop_test()
    root.destroy()

root = tk.Tk()
root.title("Metin2 Test Helper")
root.geometry("390x270")
root.resizable(False, False)

frame = ttk.Frame(root, padding=20)
frame.pack(fill="both", expand=True)

ttk.Label(
    frame,
    text="METIN2 TEST HELPER",
    font=("Segoe UI", 16, "bold")
).pack(pady=12)

process_status = ttk.Label(
    frame,
    text="Sprawdzanie klienta...",
    font=("Segoe UI", 11)
)
process_status.pack(pady=12)

ttk.Button(
    frame,
    text="START",
    command=start_test
).pack(fill="x", pady=5)

ttk.Button(
    frame,
    text="STOP",
    command=stop_test
).pack(fill="x", pady=5)

status = ttk.Label(frame, text="Gotowy")
status.pack(pady=12)

root.after(500, refresh_status)
root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()
