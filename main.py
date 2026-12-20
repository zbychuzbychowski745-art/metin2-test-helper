
import tkinter as tk
from tkinter import ttk
import threading
import time
import keyboard
import pyautogui
import pygetwindow

running = threading.Event()
worker = None
space_held = False

def game_is_active():
    try:
        title = pygetwindow.getActiveWindowTitle() or ""
        target = window_entry.get().strip().lower()
        return bool(target) and target in title.lower()
    except Exception:
        return False

def release_space():
    global space_held
    if space_held:
        try:
            pyautogui.keyUp("space")
        except Exception:
            pass
        space_held = False

def stop():
    running.clear()
    status_label.config(text="Zatrzymano")
    release_space()

def start():
    global worker
    if running.is_set():
        return
    if not window_entry.get().strip():
        status_label.config(text="Wpisz fragment nazwy okna gry")
        return
    running.set()
    status_label.config(text="Oczekiwanie na okno gry...")
    worker = threading.Thread(target=automation, daemon=True)
    worker.start()

def automation():
    global space_held
    try:
        cape_interval = max(0.1, float(cape_entry.get()))
        pickup_interval = max(0.05, float(pickup_entry.get()))
    except ValueError:
        root.after(0, lambda: status_label.config(text="Nieprawidłowy interwał"))
        running.clear()
        return

    next_cape = time.monotonic()
    next_pickup = time.monotonic()

    while running.is_set():
        if game_is_active():
            if not space_held:
                pyautogui.keyDown("space")
                space_held = True

            now = time.monotonic()
            if now >= next_cape:
                pyautogui.press("1")
                next_cape = now + cape_interval

            if now >= next_pickup:
                pyautogui.press("z")
                next_pickup = now + pickup_interval
        else:
            release_space()

        time.sleep(0.02)

    release_space()

def hotkey_start():
    root.after(0, start)

def hotkey_stop():
    root.after(0, stop)

def close_app():
    running.clear()
    release_space()
    keyboard.unhook_all()
    root.destroy()

root = tk.Tk()
root.title("Metin2 Test Helper")
root.geometry("360x330")
root.resizable(False, False)

frame = ttk.Frame(root, padding=16)
frame.pack(fill="both", expand=True)

ttk.Label(frame, text="METIN2 TEST HELPER",
          font=("Segoe UI", 15, "bold")).pack(pady=8)

ttk.Label(frame, text="Fragment tytułu okna gry:").pack(anchor="w")
window_entry = ttk.Entry(frame)
window_entry.insert(0, "metin2")
window_entry.pack(fill="x", pady=4)

ttk.Label(frame, text="Peleryna – odstęp w sekundach:").pack(anchor="w")
cape_entry = ttk.Entry(frame)
cape_entry.insert(0, "2.0")
cape_entry.pack(fill="x", pady=4)

ttk.Label(frame, text="Zbieranie – odstęp w sekundach:").pack(anchor="w")
pickup_entry = ttk.Entry(frame)
pickup_entry.insert(0, "0.3")
pickup_entry.pack(fill="x", pady=4)

buttons = ttk.Frame(frame)
buttons.pack(pady=14)

ttk.Button(buttons, text="START", command=start).pack(side="left", padx=5)
ttk.Button(buttons, text="STOP", command=stop).pack(side="left", padx=5)

status_label = ttk.Label(frame, text="Gotowy", foreground="blue")
status_label.pack(pady=5)

ttk.Label(frame, text="F6 – START     F7 – STOP",
          font=("Segoe UI", 9)).pack(pady=5)

keyboard.add_hotkey("F6", hotkey_start)
keyboard.add_hotkey("F7", hotkey_stop)

root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()
