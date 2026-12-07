import tkinter as tk
from tkinter import ttk
import sys
import math
import traceback

# ---- DPI awareness (Windows only; safe no-op elsewhere) ----
def enable_dpi_awareness():
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except Exception:
        pass
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

enable_dpi_awareness()


class PositionSizeCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Position Size Calculator")
        self.root.geometry("500x720")
        self.root.configure(bg="#0d1117")
        self.root.resizable(False, False)

        self.is_mac = sys.platform == "darwin"
        self.is_win = sys.platform == "win32"

        # ---- Cross-platform DPI / scaling ----
        scale = 1.0
        if self.is_win:
            try:
                scale = self.root.winfo_fpixels("1i") / 96.0
                if scale <= 0 or scale > 4:
                    scale = 1.0
            except Exception:
                scale = 1.0
            try:
                self.root.tk.call("tk", "scaling", scale)
            except Exception:
                pass
        # macOS: leave Tk to handle Retina natively.
        self.scale = scale

        # ---- Platform-aware fonts ----
        if self.is_mac:
            FONT = "Helvetica Neue"
        elif self.is_win:
            FONT = "Segoe UI"
        else:
            FONT = "DejaVu Sans"

        self.f_header = (FONT, 16, "bold")
        self.f_sub = (FONT, 10)
        self.f_field = (FONT, 10, "bold")
        self.f_body = (FONT, 10)
        self.f_result = (FONT, 11, "bold")
        self.f_btn = (FONT, 10, "bold")
        self.f_tree_head = (FONT, 9, "bold")
        self.f_table_title = (FONT, 10, "bold")

        # Dark Sharp Style
        style = ttk.Style()
        style.theme_use("clam")   # clam keeps custom dark colors on all OSes
        bg = "#0d1117"
        card = "#161b22"
        fg = "#e6edf3"
        muted = "#8b949e"
        accent = "#2f81f7"
        accent_hover = "#1f6feb"
        border = "#30363d"

        style.configure(".", background=bg, foreground=fg)
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg, foreground=fg, font=self.f_body)
        style.configure("Header.TLabel", font=self.f_header, background=bg, foreground=fg)
        style.configure("SubHeader.TLabel", font=self.f_sub, background=bg, foreground=muted)
        style.configure("Field.TLabel", font=self.f_field, background=bg, foreground=fg)
        style.configure("Result.TLabel", font=self.f_result, background=bg, foreground=accent)
        style.configure("TEntry", font=self.f_body, padding=8,
                        fieldbackground=card, foreground=fg,
                        background=card, bordercolor=border,
                        lightcolor=border, darkcolor=border,
                        insertcolor=fg)
        style.map("TEntry",
                  fieldbackground=[("focus", card)],
                  bordercolor=[("focus", accent)],
                  lightcolor=[("focus", accent)],
                  darkcolor=[("focus", accent)])
        style.configure("TButton", font=self.f_btn, padding=8,
                        background=accent, foreground="#ffffff",
                        borderwidth=0, focusthickness=0, relief="flat")
        style.map("TButton",
                  background=[("active", accent_hover), ("pressed", accent_hover)])
        style.configure("Treeview", font=self.f_body,
                        rowheight=max(26, int(30 * scale)),
                        background=card, fieldbackground=card,
                        foreground=fg, borderwidth=0, relief="flat")
        style.configure("Treeview.Heading", font=self.f_tree_head,
                        background=bg, foreground=muted, relief="flat",
                        borderwidth=0)
        style.map("Treeview.Heading", background=[("active", bg)])
        style.map("Treeview",
                  background=[("selected", "#1f6feb")],
                  foreground=[("selected", "#ffffff")])
        style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

        self.create_widgets()

    def create_widgets(self):
        header = ttk.Label(self.root, text="Position Size Calculator", style="Header.TLabel")
        header.pack(pady=(22, 2))
        sub = ttk.Label(self.root, text="Risk-based position sizing tool", style="SubHeader.TLabel")
        sub.pack(pady=(0, 18))

        input_frame = ttk.Frame(self.root, padding=18)
        input_frame.pack(fill="x", padx=22)
        input_frame.columnconfigure(1, weight=1)

        # Risk Amount
        ttk.Label(input_frame, text="Risk Amount ($)", style="Field.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 12), pady=8)
        self.risk_var = tk.StringVar()
        self.risk_entry = ttk.Entry(input_frame, textvariable=self.risk_var)
        self.risk_entry.grid(row=0, column=1, sticky="ew", pady=8)
        self.risk_var.trace_add("write", self.calculate)

        # Dollar SL
        ttk.Label(input_frame, text="Dollar SL ($/unit)", style="Field.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 12), pady=8)
        self.dollar_sl_var = tk.StringVar()
        self.dollar_sl_entry = ttk.Entry(input_frame, textvariable=self.dollar_sl_var)
        self.dollar_sl_entry.grid(row=1, column=1, sticky="ew", pady=8)
        self.dollar_sl_var.trace_add("write", self.on_dollar_sl_change)

        # % SL
        ttk.Label(input_frame, text="% SL", style="Field.TLabel").grid(
            row=2, column=0, sticky="w", padx=(0, 12), pady=8)
        self.pct_sl_var = tk.StringVar()
        self.pct_sl_entry = ttk.Entry(input_frame, textvariable=self.pct_sl_var)
        self.pct_sl_entry.grid(row=2, column=1, sticky="ew", pady=8)
        self.pct_sl_var.trace_add("write", self.on_pct_sl_change)

        hint = ttk.Label(input_frame, text="⚠  Use either Dollar SL or % SL (not both)",
                         style="SubHeader.TLabel")
        hint.grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

        # Divider
        tk.Frame(self.root, height=1, bg="#30363d").pack(fill="x", padx=22, pady=(14, 10))

        # Results
        result_frame = ttk.Frame(self.root, padding=10)
        result_frame.pack(fill="x", padx=22, pady=(0, 6))
        self.result_units = ttk.Label(result_frame, text="Shares: —", style="Result.TLabel")
        self.result_units.pack(anchor="w", pady=3)
        self.result_value = ttk.Label(result_frame, text="Position Size: —", style="Result.TLabel")
        self.result_value.pack(anchor="w", pady=3)

        tk.Frame(self.root, height=1, bg="#30363d").pack(fill="x", padx=22, pady=(10, 10))

        # Table title
        ttk.Label(self.root, text="Position Size by Risk Tier (1% – 5% of Risk Amount)",
                  font=self.f_table_title, background="#0d1117",
                  foreground="#e6edf3").pack(pady=(6, 10))

        columns = ("risk_pct", "position_value")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=5)
        self.tree.heading("risk_pct", text="Risk %")
        self.tree.heading("position_value", text="Position Size ($)")
        self.tree.column("risk_pct", width=140, anchor="center")
        self.tree.column("position_value", width=260, anchor="center")
        self.tree.pack(padx=22, fill="x")

        # Clear button
        ttk.Button(self.root, text="Clear All", command=self.clear_all).pack(
            pady=20, padx=22, fill="x")

        self.risk_entry.focus()

        # ---- Auto-fit height, but never off-screen ----
        self.root.update_idletasks()
        req_h = self.root.winfo_reqheight()
        screen_h = self.root.winfo_screenheight()
        screen_w = self.root.winfo_screenwidth()
        req_h = min(req_h, screen_h - 100)
        w = 500
        x = max(0, (screen_w - w) // 2)
        y = max(0, (screen_h - req_h) // 3)
        self.root.geometry(f"{w}x{req_h}+{x}+{y}")
        self.root.deiconify()
        self.root.lift()
        if self.is_win:
            # Brief topmost flash helps on Windows; on macOS it can be jarring.
            self.root.attributes("-topmost", True)
            self.root.after(300, lambda: self.root.attributes("-topmost", False))

    def safe_float(self, value):
        try:
            return float(value) if value.strip() else None
        except ValueError:
            return None

    def on_dollar_sl_change(self, *args):
        if self.dollar_sl_var.get().strip() and self.pct_sl_var.get():
            self.pct_sl_var.set("")
        self.calculate()

    def on_pct_sl_change(self, *args):
        if self.pct_sl_var.get().strip() and self.dollar_sl_var.get():
            self.dollar_sl_var.set("")
        self.calculate()

    def calculate(self, *args):
        risk = self.safe_float(self.risk_var.get())
        dollar_sl = self.safe_float(self.dollar_sl_var.get())
        pct_sl = self.safe_float(self.pct_sl_var.get())

        self.result_units.config(text="Shares: —")
        self.result_value.config(text="Position Size: —")
        for item in self.tree.get_children():
            self.tree.delete(item)

        if risk is None or risk <= 0:
            return

        if dollar_sl and dollar_sl > 0:
            units = risk / dollar_sl
            self.result_units.config(text=f"Shares: {units:,.2f}")

        if pct_sl and pct_sl > 0:
            position_value = risk / (pct_sl / 100)
            self.result_value.config(text=f"Position Size: {position_value:,.2f}")

        for pct in range(1, 6):
            position_size = risk / (pct / 100)
            self.tree.insert("", "end", values=(
                f"{pct}%",
                f"${math.floor(position_size):,}"
            ))

    def clear_all(self):
        # Clear Dollar SL and % SL only. Risk Amount stays until user deletes it.
        self.dollar_sl_var.set("")
        self.pct_sl_var.set("")
        self.result_units.config(text="Shares: —")
        self.result_value.config(text="Position Size: —")
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.calculate()  # repopulate table from preserved Risk Amount
        self.risk_entry.focus()


if __name__ == "__main__":
    try:
        print("Launching Position Size Calculator...")
        root = tk.Tk()
        app = PositionSizeCalculator(root)
        root.mainloop()
        print("Window closed.")
    except Exception:
        traceback.print_exc()
        input("Press Enter to exit...")