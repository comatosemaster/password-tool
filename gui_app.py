import io
import tkinter as tk
from tkinter import ttk, messagebox
from contextlib import redirect_stdout
import re

from strong_password_generator import gen_pass
from password_strength_checker import pass_strength_check, get_password_rating

DARK_BG = "#0f1117"
PANEL_BG = "#151823"
TEXT_BG = "#0b0d12"
TEXT_FG = "#00ff88"
ACCENT = "#6cf2c2"

RATING_COLORS = {
    "Very Strong": "#00ff88",
    "Strong": "#7CFFB2",
    "Average": "#ffd166",
    "Weak": "#ff9f43",
    "Very Weak": "#ff6b6b",
    "Unacceptable": "#ff0033",
}

ERROR_RED = "#ff5555"
INFO_GREEN = TEXT_FG      # already green
NEUTRAL = "#e6e6e6"

class PasswordToolGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.configure(bg=DARK_BG)

        style = ttk.Style(self)
        style.theme_use("clam")  # IMPORTANT: clam allows dark customization

        style.configure("TFrame", background=DARK_BG)
        style.configure("TLabelframe", background=DARK_BG, foreground="#e6e6e6")
        style.configure("TLabelframe.Label", background=DARK_BG, foreground="#e6e6e6")

        style.configure("TLabel", background=DARK_BG, foreground="#e6e6e6")
        style.configure("TButton", background=PANEL_BG, foreground="#e6e6e6", padding=6)

        style.map(
            "TButton",
            background=[("active", "#1f2433")],
        )

        self.title("Password Tool")
        self.geometry("900x600")
        self.minsize(850, 560)

        self.generated_passwords = []

        # ===== Layout =====
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        self._build_header()
        self._build_controls()
        self._build_output()

    def _build_header(self):
        frame = ttk.Frame(self, padding=(12, 12, 12, 0))
        frame.grid(row=0, column=0, sticky="ew")
        frame.columnconfigure(1, weight=1)

        title = ttk.Label(frame, text="Password Generator + Strength Checker", font=("Segoe UI", 16, "bold"))
        title.grid(row=0, column=0, sticky="w")

        subtitle = ttk.Label(
            frame,
            text="Generate 5 passwords, pick one, and check strength with step-by-step deductions.",
        )
        subtitle.grid(row=1, column=0, sticky="w", pady=(4, 0))

    def _build_controls(self):
        outer = ttk.Frame(self, padding=12)
        outer.grid(row=1, column=0, sticky="ew")
        outer.columnconfigure(0, weight=1)
        outer.columnconfigure(1, weight=1)

        # ===== Left: Generator =====
        gen_frame = ttk.LabelFrame(outer, text="Generator", padding=12)
        gen_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        gen_frame.columnconfigure(0, weight=1)

        self.btn_generate = ttk.Button(gen_frame, text="Generate 5 Very Strong Passwords", command=self.generate_passwords)
        self.btn_generate.grid(row=0, column=0, sticky="ew")

        self.listbox = tk.Listbox(
            gen_frame,
            height=6,
            bg=TEXT_BG,
            fg="#e6e6e6",
            selectbackground="#2a2f45",
            selectforeground="#ffffff",
            font=("Consolas", 11),
            relief="flat",
        )
        self.listbox.grid(row=1, column=0, sticky="nsew", pady=(10, 8))
        gen_frame.rowconfigure(1, weight=1)

        hint = ttk.Label(gen_frame, text="Tip: double click a password to put it into the checker.")
        hint.grid(row=2, column=0, sticky="w")

        self.listbox.bind("<Double-Button-1>", self.use_selected_password)

        # ===== Right: Checker =====
        check_frame = ttk.LabelFrame(outer, text="Checker", padding=12)
        check_frame.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        check_frame.columnconfigure(0, weight=1)
        check_frame.columnconfigure(1, weight=0)

        ttk.Label(check_frame, text="Password to check:").grid(row=0, column=0, sticky="w")

        self.password_var = tk.StringVar()
        self.entry = ttk.Entry(check_frame, textvariable=self.password_var)
        self.entry.grid(row=1, column=0, sticky="ew", pady=(6, 10), padx=(0, 8))
        self.entry.focus()

        btns = ttk.Frame(check_frame)
        btns.grid(row=1, column=1, sticky="e")

        ttk.Button(btns, text="Check", command=self.check_password).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(btns, text="Copy", command=self.copy_password).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(btns, text="Clear", command=self.clear_all).grid(row=0, column=2)

        # Result line
        self.result_var = tk.StringVar(value="Score: -   Rating: -")
        self.result_label = ttk.Label(
            check_frame,
            textvariable=self.result_var,
            font=("Segoe UI", 11, "bold"),
        )
        self.result_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=(2, 0))

        # Optional: quick batch test
        ttk.Button(check_frame, text="Batch check generated 5", command=self.batch_check_generated).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )

    def _build_output(self):
        frame = ttk.LabelFrame(self, text="Output (step-by-step deductions)", padding=12)
        frame.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 12))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        self.output = tk.Text(
            frame,
            wrap="word",
            bg=TEXT_BG,
            fg=TEXT_FG,
            insertbackground=TEXT_FG,
            font=("Consolas", 11),
            relief="flat",
            padx=10,
            pady=10,
        )
        self.output.grid(row=0, column=0, sticky="nsew")

        self.output.tag_configure("deduction", foreground=ERROR_RED)
        self.output.tag_configure("info", foreground=INFO_GREEN)
        self.output.tag_configure("neutral", foreground=NEUTRAL)

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.output.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.output.configure(yscrollcommand=scroll.set)

        self._log("Ready.\n")

    # ===== Actions =====

    def generate_passwords(self):
        self.generated_passwords = [gen_pass() for _ in range(5)]

        self.listbox.delete(0, tk.END)
        for p in self.generated_passwords:
            self.listbox.insert(tk.END, p)

        self._log("Generated 5 passwords.\n")

    def use_selected_password(self, _event=None):
        selection = self.listbox.curselection()
        if not selection:
            return
        pwd = self.listbox.get(selection[0])
        self.password_var.set(pwd)

    def check_password(self):
        pwd = self.password_var.get()
        if not pwd:
            messagebox.showinfo("No password", "Type a password or generate one first.")
            return

        # Capture prints from pass_strength_check into GUI log
        buf = io.StringIO()
        with redirect_stdout(buf):
            score = pass_strength_check(pwd)
        log_text = buf.getvalue()

        rating = get_password_rating(score)

        if rating in ("Weak", "Very Weak", "Unacceptable"):
            self.result_label.configure(foreground=ERROR_RED)
        else:
            self.result_label.configure(foreground=RATING_COLORS.get(rating, "#e6e6e6"))

        self.result_var.set(f"Score: {score}   Rating: {rating}")
        self.output.delete("1.0", tk.END)

        self._log(f"Password under check: === {pwd} ===\n\n")
        self._log("Checking the password...\n\n")
        for line in log_text.strip().splitlines():
            lowered = line.lower()

            if "deducting" in lowered:
                num_match = re.search(r"(\d+)\s*points", lowered)
                if num_match and int(num_match.group(1)) > 0:
                    self._log(line + "\n", "deduction")
                else:
                    self._log(line + "\n", "neutral")
            else:
                self._log(line + "\n", "neutral")
        self._log("\n")
        final_tag = "deduction" if rating in ("Weak", "Very Weak", "Unacceptable") else "info"
        self._log(f"Score:  {score}\n", final_tag)
        self._log(f"Rating: {rating}\n", final_tag)

    def batch_check_generated(self):
        if not self.generated_passwords:
            messagebox.showinfo("Nothing to batch check", "Generate passwords first.")
            return

        self.output.delete("1.0", tk.END)
        self._log("Batch check results:\n\n")

        for i, pwd in enumerate(self.generated_passwords, start=1):
            buf = io.StringIO()
            with redirect_stdout(buf):
                score = pass_strength_check(pwd)
            rating = get_password_rating(score)

            self._log(f"{i}. === {pwd} ===\n")
            self._log(buf.getvalue().strip() + "\n")
            self._log(f"Score:  {score}\n")
            self._log(f"Rating: {rating}\n")
            self._log("-" * 40 + "\n\n")

        self.result_var.set("Score: -   Rating: -")

    def copy_password(self):
        pwd = self.password_var.get()
        if not pwd:
            return
        self.clipboard_clear()
        self.clipboard_append(pwd)
        self._log("Copied current password to clipboard.\n")

    def clear_all(self):
        self.password_var.set("")
        self.result_var.set("Score: -   Rating: -")
        self.output.delete("1.0", tk.END)
        self._log("Cleared.\n")
        self.result_label.configure(foreground="#e6e6e6")

    def _log(self, text: str, tag="info"):
        self.output.insert(tk.END, text, tag)
        self.output.see(tk.END)


if __name__ == "__main__":
    app = PasswordToolGUI()
    app.mainloop()
