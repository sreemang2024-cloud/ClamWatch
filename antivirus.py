import os
import subprocess
import threading
from tkinter import *
from tkinter import filedialog, messagebox

class ClamAVScanner:
    def __init__(self, root):
        self.root = root
        self.root.title("ClamAV File Scanner")
        self.root.geometry("700x400")

        self.file_path = StringVar()

        Label(root, text="ClamAV Antivirus Scanner", font=("Arial", 18, "bold")).pack(pady=10)

        frame = Frame(root)
        frame.pack(pady=20)
        Entry(frame, textvariable=self.file_path, width=50, font=("Arial", 12)).pack(side=LEFT, padx=5)
        Button(frame, text="Browse", command=self.browse_file, font=("Arial", 12)).pack(side=LEFT, padx=5)

        Button(root, text="Scan File", command=self.start_scan, font=("Arial", 14), bg="#2e7d32", fg="white").pack(pady=10)

        Label(root, text="Scan Status:", font=("Arial", 14, "bold")).pack(pady=5)
        self.status_label = Label(root, text="Idle", font=("Arial", 14), bg="lightgray", width=50)
        self.status_label.pack(pady=5)

        Label(root, text="Scan Log:", font=("Arial", 14, "bold")).pack(pady=5)
        self.log_text = Text(root, height=10, width=80, state=DISABLED, font=("Consolas", 11))
        self.log_text.pack(pady=5)

    def browse_file(self):
        path = filedialog.askopenfilename()
        if path:
            self.file_path.set(path)

    def start_scan(self):
        path = self.file_path.get()
        if not os.path.isfile(path):
            messagebox.showerror("Error", "Please select a valid file to scan.")
            return

        self.status_label.config(text="Scanning...", bg="#ffb74d")
        self.log_text.config(state=NORMAL)
        self.log_text.delete(1.0, END)
        self.log_text.insert(END, f"Starting scan on: {path}\n")
        self.log_text.config(state=DISABLED)

        threading.Thread(target=self.scan_file, args=(path,), daemon=True).start()

    def scan_file(self, path):
        try:
            process = subprocess.Popen(
                ["clamscan", path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate()

            self.log_text.config(state=NORMAL)
            self.log_text.insert(END, stdout + "\n")
            if stderr:
                self.log_text.insert(END, "Errors:\n" + stderr + "\n")
            self.log_text.config(state=DISABLED)

            if "OK" in stdout and "Infected files: 0" in stdout:
                self.status_label.config(text="✅ File is Clean", bg="#81c784")
            else:
                self.status_label.config(text="❌ Infected!", bg="#e57373")

        except FileNotFoundError:
            self.status_label.config(text="❗ clamscan not found. Install ClamAV first.", bg="#f44336")
            self.log_text.config(state=NORMAL)
            self.log_text.insert(END, "\nClamAV not installed or not in PATH.\n")
            self.log_text.config(state=DISABLED")
        except Exception as e:
            self.status_label.config(text="❗ Scan Failed", bg="#f44336")
            self.log_text.config(state=NORMAL)
            self.log_text.insert(END, f"\nError: {e}\n")
            self.log_text.config(state=DISABLED)

if __name__ == "__main__":
    root = Tk()
    app = ClamAVScanner(root)
    root.mainloop()
