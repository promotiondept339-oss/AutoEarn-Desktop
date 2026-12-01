"""Windows desktop launcher for the shared AutoEarn AI API."""
import threading
import tkinter as tk
from tkinter import messagebox
import webbrowser
import uvicorn

import autoearn_ai

class Launcher:
    def __init__(self, root):
        self.root = root
        self.root.title("AutoEarn AI")
        self.root.geometry("520x300")
        self.root.configure(bg="#f4f7fb")
        self.server = None
        self.thread = None
        tk.Label(root, text="AutoEarn AI", font=("Segoe UI", 24, "bold"),
                 bg="#10233f", fg="white", pady=18).pack(fill="x")
        tk.Label(root, text="One shared freelance workspace for Windows and Android",
                 font=("Segoe UI", 10), bg="#f4f7fb", fg="#53647b").pack(pady=12)
        self.status = tk.StringVar(value="Server stopped")
        tk.Label(root, textvariable=self.status, bg="#f4f7fb",
                 font=("Segoe UI", 11, "bold")).pack(pady=8)
        row = tk.Frame(root, bg="#f4f7fb")
        row.pack(pady=12)
        tk.Button(row, text="Start AutoEarn AI", command=self.start,
                  bg="#2563eb", fg="white", padx=12, pady=8).pack(side="left", padx=5)
        tk.Button(row, text="Open Dashboard", command=self.open,
                  padx=12, pady=8).pack(side="left", padx=5)
        tk.Button(row, text="Stop Server", command=self.stop,
                  padx=12, pady=8).pack(side="left", padx=5)
        tk.Label(root, text="AI drafting requires OPENAI_API_KEY on this computer. "
                 "Keep this server private; do not expose it to the internet without HTTPS and authentication.",
                 wraplength=460, justify="left", bg="#f4f7fb", fg="#8a4b08").pack(padx=24, pady=8)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def start(self):
        if self.thread and self.thread.is_alive():
            self.status.set("Server running at http://127.0.0.1:8000")
            return
        config = uvicorn.Config(autoearn_ai.app, host="127.0.0.1", port=8000, log_level="warning")
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.thread.start()
        self.status.set("Starting server at http://127.0.0.1:8000")
        self.root.after(1800, lambda: self.status.set("Server running at http://127.0.0.1:8000"))

    def open(self):
        if not self.thread or not self.thread.is_alive():
            messagebox.showinfo("AutoEarn AI", "Start the server first.")
            return
        webbrowser.open("http://127.0.0.1:8000")

    def stop(self):
        if self.server:
            self.server.should_exit = True
            self.status.set("Stopping server…")

    def close(self):
        self.stop()
        self.root.destroy()

if __name__ == "__main__":
    window = tk.Tk()
    Launcher(window)
    window.mainloop()
