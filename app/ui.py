import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
from pathlib import Path
import threading
import re

from link_extractor import LinkExtractor
from downloader import download_with_aria2c

# =======================
# CONFIG
# =======================

BASE_DOWNLOAD_DIR = "C:/Downloads"

BG = "#1e1e1e"
FG = "#d4d4d4"
ENTRY_BG = "#252526"
ACCENT = "#007acc"
SUBTLE = "#9da0a6"

# =======================
# LOGIC
# =======================

def start_download():
    name = name_entry.get().strip()
    pages = [p.strip() for p in text_box.get("1.0", tk.END).splitlines() if p.strip()]

    if not name or not pages:
        messagebox.showerror(
            "Error",
            "Please provide both a name and at least one page URL."
        )
        return

    download_dir = Path(BASE_DOWNLOAD_DIR) / name
    download_dir.mkdir(parents=True, exist_ok=True)

    links_file = "direct_links.txt"

    progress_box.delete("1.0", tk.END)
    progress_var.set(0)
    status_label.config(text="Extracting links...")

    def worker():
        total = len(pages)
        success = 0
        failed = []

        try:
            extractor = LinkExtractor()

            with open(links_file, "w", encoding="utf-8") as out:
                for idx, page in enumerate(pages, start=1):
                    status_label.config(
                        text=f"Extracting links ({idx}/{total})"
                    )
                    root.update_idletasks()

                    link = extractor.extract(page)
                    if link:
                        out.write(link + "\n")
                        success += 1
                    else:
                        failed.append(page)

            extractor.close()

            if success == 0:
                messagebox.showerror("Error", "No direct links could be extracted.")
                status_label.config(text="Extraction failed.")
                return

            status_label.config(text="Starting download...")

            proc = download_with_aria2c(
                download_dir=str(download_dir),
                link_file=links_file
            )

            percent_re = re.compile(r"\((\d+)%\)")
            speed_re = re.compile(r"DL:([0-9.]+[A-Za-z]+)")
            eta_re = re.compile(r"ETA:([0-9a-zA-Z:]+)")

            for line in proc.stdout:
                progress_box.insert(tk.END, line)
                progress_box.see(tk.END)

                m = percent_re.search(line)
                if m:
                    progress_var.set(int(m.group(1)))

                speed = speed_re.search(line)
                eta = eta_re.search(line)

                if speed or eta:
                    status_label.config(
                        text=f"Downloading… "
                             f"{speed.group(1) if speed else ''} "
                             f"{'ETA ' + eta.group(1) if eta else ''}"
                    )

            status_label.config(text="Download completed.")
            progress_var.set(100)

        except Exception as e:
            messagebox.showerror("Error", str(e))
            status_label.config(text="Error occurred.")

    threading.Thread(target=worker, daemon=True).start()

# =======================
# UI
# =======================

root = tk.Tk()
root.title("Downloader GUI")
root.geometry("640x560")
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("default")
style.configure(
    "TProgressbar",
    thickness=6,
    troughcolor="#2d2d2d",
    background=ACCENT
)

# ---- Header ----
tk.Label(
    root,
    text="Downloader",
    bg=BG,
    fg=FG,
    font=("Segoe UI", 14, "bold")
).pack(pady=(12, 4))

tk.Label(
    root,
    text="Bulk direct-download utility",
    bg=BG,
    fg=SUBTLE,
    font=("Segoe UI", 9)
).pack()

# ---- Name ----
tk.Label(
    root,
    text="Download Name",
    bg=BG,
    fg=FG,
    font=("Segoe UI", 10, "bold")
).pack(pady=(18, 0))

name_entry = tk.Entry(
    root,
    width=50,
    bg=ENTRY_BG,
    fg=FG,
    insertbackground="white",
    relief="flat"
)
name_entry.pack(pady=6)

# ---- URLs ----
tk.Label(
    root,
    text="Page URLs (one per line)",
    bg=BG,
    fg=FG,
    font=("Segoe UI", 10, "bold")
).pack(pady=(14, 0))

text_box = scrolledtext.ScrolledText(
    root,
    width=72,
    height=9,
    bg=ENTRY_BG,
    fg=FG,
    insertbackground="white",
    relief="flat"
)
text_box.pack(pady=6)

# ---- Button ----
tk.Button(
    root,
    text="Start Download",
    bg=ACCENT,
    fg="white",
    activebackground=ACCENT,
    relief="flat",
    padx=16,
    pady=7,
    font=("Segoe UI", 10),
    command=start_download
).pack(pady=16)

# ---- Progress ----
progress_var = tk.IntVar(value=0)

ttk.Progressbar(
    root,
    variable=progress_var,
    maximum=100
).pack(fill="x", padx=24)

status_label = tk.Label(
    root,
    text="Idle",
    bg=BG,
    fg=SUBTLE,
    font=("Segoe UI", 9)
)
status_label.pack(pady=(6, 4))

# ---- Log ----
progress_box = scrolledtext.ScrolledText(
    root,
    width=72,
    height=8,
    bg="#111111",
    fg=FG,
    insertbackground="white",
    relief="flat"
)
progress_box.pack(pady=(6, 10))

root.mainloop()
