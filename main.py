
import tkinter as tk
from tkinter import ttk
import subprocess
import csv
import ctypes
from ctypes import wintypes

PROCESS_NAME = "metin2client.bin"

WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101

VK_KEYS = {
    "1": 0x31,
    "Z": 0x5A,
    "SPACJA": 0x20
}

user32 = ctypes.windll.user32
running = False
game_hwnd = None


def get_game_pids():
    try:
        result = subprocess.run(
            [
                "tasklist",
                "/FI", f"IMAGENAME eq {PROCESS_NAME}",
                "/FO", "CSV",
                "/NH"
            ],
            capture_output=True,
            text=True,
            creationflags=0x08000000
        )

        pids = set()

        for row in csv.reader(result.stdout.splitlines()):
            if len(row) >= 2 and row[0].lower() == PROCESS_NAME.lower():
                try:
                    pids.add(int(row[1].replace(",", "")))
                except ValueError:
                    pass

        return pids

    except Exception:
        return set()


def find_game_window():
    pids = get_game_pids()

    if not pids:
        return None

    found = []

    @ctypes.WINFUNCTYPE(
        wintypes.BOOL,
        wintypes.HWND,
        wintypes.LPARAM
    )
    def callback(hwnd, lparam):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(
            hwnd, ctypes.byref(pid)
        )

        if pid.value in pids and user32.IsWindow(hwnd):
            found.append(hwnd)

        return True

    user32.EnumWindows(callback, 0)

    return found[0] if found else None


def refresh_status():
    global game_hwnd

    game_hwnd = find_game_window()

    if game_hwnd:
        process_status.config(
            text="Okno Metin2 wykryte",
            foreground="green"
        )
    else:
        process_status.config(
            text="Nie znaleziono okna gry",
            foreground="red"
        )

    root.after(2000, refresh_status)


def send_key(key):
    global game_hwnd

    hwnd = find_game_window()

    if not hwnd:
        status.config(text="Nie znaleziono okna Metin2")
        return

    vk = VK_KEYS[key]

    # Zwykłe komunikaty klawiatury Windows.
    # Nie ingerują w pamięć ani kod procesu gry.
    down = user32.PostMessageW(
        hwnd, WM_KEYDOWN, vk, 1
    )

    up = user32.PostMessageW(
        hwnd, WM_KEYUP, vk, 0xC0000001
    )

    if down and up:
        status.config(
            text=f"Wysłano testowy klawisz: {key}. "
                 "Sprawdź reakcję gry."
        )
    else:
        status.config(
            text="Windows nie przyjął komunikatu."
        )


def close_app():
    root.destroy()


root = tk.Tk()
root.title("Metin2 Test Helper")
root.geometry("420x350")
root.resizable(False, False)

frame = ttk.Frame(root, padding=20)
frame.pack(fill="both", expand=True)

ttk.Label(
    frame,
    text="METIN2 TEST HELPER",
    font=("Segoe UI", 16, "bold")
).pack(pady=10)

process_status = ttk.Label(
    frame,
    text="Sprawdzanie klienta...",
    font=("Segoe UI", 11)
)
process_status.pack(pady=10)

ttk.Label(
    frame,
    text="TEST KLAWISZY W TLE",
    font=("Segoe UI", 10, "bold")
).pack(pady=8)

for key in ("1", "Z", "SPACJA"):
    ttk.Button(
        frame,
        text=f"Wyślij {key}",
        command=lambda k=key: send_key(k)
    ).pack(fill="x", pady=4)

status = ttk.Label(
    frame,
    text="Uruchom Metin2 i wykonaj test",
    wraplength=370
)
status.pack(pady=15)

ttk.Label(
    frame,
    text="Test wysyła pojedyncze komunikaty Windows.",
    font=("Segoe UI", 8)
).pack()

root.after(500, refresh_status)
root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()
