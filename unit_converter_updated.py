import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

UNITS = {
    "Length": {
        "Meter (m)": 1.0, "Kilometer (km)": 1000.0, "Centimeter (cm)": 0.01,
        "Millimeter (mm)": 0.001, "Mile (mi)": 1609.344, "Yard (yd)": 0.9144,
        "Foot (ft)": 0.3048, "Inch (in)": 0.0254,
    },
    "Weight": {
        "Kilogram (kg)": 1.0, "Gram (g)": 0.001, "Milligram (mg)": 0.000001,
        "Metric Ton (t)": 1000.0, "Pound (lb)": 0.45359237, "Ounce (oz)": 0.028349523125,
    },
    "Temperature": {
        "Celsius (°C)": "C", "Fahrenheit (°F)": "F", "Kelvin (K)": "K",
    },
    "Volume": {
        "Liter (L)": 1.0, "Milliliter (mL)": 0.001, "Cubic Meter (m³)": 1000.0,
        "US Gallon (gal)": 3.785411784, "Cup (US)": 0.2365882365,
    },
    "Time": {
        "Second (s)": 1.0, "Minute (min)": 60.0, "Hour (h)": 3600.0,
        "Day (d)": 86400.0, "Week": 604800.0,
    },
}

BG, CARD = "#eef3f9", "#ffffff"
NAVY, BLUE, GREEN, MUTED, BORDER = "#173b6c", "#2563eb", "#15803d", "#64748b", "#dbe4ef"


def temperature_convert(value, source, target):
    if source == "C":
        celsius = value
    elif source == "F":
        celsius = (value - 32) * 5 / 9
    else:
        celsius = value - 273.15

    if target == "C":
        return celsius
    if target == "F":
        return celsius * 9 / 5 + 32
    return celsius + 273.15


def fmt(number):
    if abs(number) < 1e-12:
        number = 0.0
    return f"{number:,.8f}".rstrip("0").rstrip(".") if "." in f"{number:.8f}" else f"{number:,.0f}"


class UnitConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Unit Converter Tool")
        self.root.geometry("1000x820")
        self.root.minsize(760, 700)
        self.root.configure(bg=BG)

        self.category = tk.StringVar(value="Length")
        self.value = tk.StringVar()
        self.source = tk.StringVar()
        self.target = tk.StringVar()
        self.result = tk.StringVar(value="Your converted value will appear here")

        self.setup_style()
        self.build_ui()
        self.update_units()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=8, fieldbackground="white",
                        background="white", foreground="#172033",
                        font=("Segoe UI", 11))
        style.map("TCombobox", fieldbackground=[("readonly", "white")])
        style.configure("Treeview", background="white", fieldbackground="white",
                        foreground="#172033", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#e8eef7",
                        foreground=NAVY, font=("Segoe UI", 9, "bold"), padding=7)

    def build_ui(self):
        header = tk.Frame(self.root, bg=NAVY, height=112)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="UNIT CONVERTER", font=("Segoe UI", 24, "bold"),
                 bg=NAVY, fg="white").pack(pady=(20, 3))
        tk.Label(header, text="Convert measurements quickly and easily",
                 font=("Segoe UI", 10), bg=NAVY, fg="#dbeafe").pack()

        main = tk.Frame(self.root, bg=BG, padx=28, pady=20)
        main.pack(fill="both", expand=True)
        card = tk.Frame(main, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x")

        tk.Label(card, text="Conversion category", font=("Segoe UI", 10, "bold"),
                 bg=CARD, fg=NAVY).pack(anchor="w", padx=22, pady=(18, 6))
        self.category_box = ttk.Combobox(card, textvariable=self.category,
                                         values=list(UNITS), state="readonly")
        self.category_box.pack(fill="x", padx=22)
        self.category_box.bind("<<ComboboxSelected>>", lambda event: self.update_units())

        unit_frame = tk.Frame(card, bg=CARD)
        unit_frame.pack(fill="x", padx=22, pady=(16, 0))
        unit_frame.columnconfigure((0, 1), weight=1)
        tk.Label(unit_frame, text="From unit", font=("Segoe UI", 10, "bold"),
                 bg=CARD, fg=NAVY).grid(row=0, column=0, sticky="w", pady=(0, 6), padx=(0, 8))
        tk.Label(unit_frame, text="To unit", font=("Segoe UI", 10, "bold"),
                 bg=CARD, fg=NAVY).grid(row=0, column=1, sticky="w", pady=(0, 6), padx=(8, 0))
        self.from_box = ttk.Combobox(unit_frame, textvariable=self.source, state="readonly")
        self.from_box.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        self.to_box = ttk.Combobox(unit_frame, textvariable=self.target, state="readonly")
        self.to_box.grid(row=1, column=1, sticky="ew", padx=(8, 0))

        tk.Button(card, text="⇄  Swap units", command=self.swap_units,
                  font=("Segoe UI", 9, "bold"), bg="#eaf1ff", fg=BLUE,
                  activebackground="#dbeafe", relief="flat", cursor="hand2",
                  padx=12, pady=7).pack(anchor="e", padx=22, pady=(10, 0))

        tk.Label(card, text="Value to convert", font=("Segoe UI", 10, "bold"),
                 bg=CARD, fg=NAVY).pack(anchor="w", padx=22, pady=(12, 6))
        self.entry = tk.Entry(card, textvariable=self.value, font=("Segoe UI", 14),
                              relief="solid", bd=1, highlightthickness=1,
                              highlightbackground=BORDER, highlightcolor=BLUE)
        self.entry.pack(fill="x", padx=22, ipady=9)

        buttons = tk.Frame(card, bg=CARD)
        buttons.pack(fill="x", padx=22, pady=18)
        tk.Button(buttons, text="Convert", command=self.convert,
                  font=("Segoe UI", 11, "bold"), bg=BLUE, fg="white",
                  activebackground="#1d4ed8", activeforeground="white",
                  relief="flat", cursor="hand2", padx=25, pady=10).pack(side="left")
        tk.Button(buttons, text="Clear", command=self.clear,
                  font=("Segoe UI", 11, "bold"), bg="#e8eef7", fg=NAVY,
                  activebackground="#dbe4ef", relief="flat",
                  cursor="hand2", padx=25, pady=10).pack(side="left", padx=10)

        result_card = tk.Frame(main, bg="#eaf4ff", highlightbackground="#bfdbfe", highlightthickness=1)
        result_card.pack(fill="x", pady=16)
        tk.Label(result_card, text="CONVERSION RESULT", font=("Segoe UI", 9, "bold"),
                 bg="#eaf4ff", fg=BLUE).pack(anchor="w", padx=18, pady=(13, 4))
        tk.Label(result_card, textvariable=self.result, font=("Segoe UI", 16, "bold"),
                 bg="#eaf4ff", fg=GREEN, wraplength=650, justify="left").pack(
                     anchor="w", padx=18, pady=(0, 14))

        history_header = tk.Frame(main, bg=BG)
        history_header.pack(fill="x")
        tk.Label(history_header, text="Recent conversions", font=("Segoe UI", 12, "bold"),
                 bg=BG, fg=NAVY).pack(side="left")
        tk.Button(history_header, text="Clear history", command=self.clear_history,
                  font=("Segoe UI", 9), bg=BG, fg=MUTED, relief="flat",
                  cursor="hand2").pack(side="right")

        # History area expands to use the available window space.
        history_frame = tk.Frame(main, bg=BG)
        history_frame.pack(fill="both", expand=True, pady=(7, 0))

        self.history = ttk.Treeview(
            history_frame,
            columns=("category", "conversion"),
            show="headings",
            height=12
        )
        self.history.heading("category", text="CATEGORY")
        self.history.heading("conversion", text="CONVERSION")
        self.history.column("category", width=150, anchor="w", stretch=False)
        self.history.column("conversion", width=650, anchor="w", stretch=True)

        history_scrollbar = ttk.Scrollbar(
            history_frame, orient="vertical", command=self.history.yview
        )
        self.history.configure(yscrollcommand=history_scrollbar.set)

        self.history.pack(side="left", fill="both", expand=True)
        history_scrollbar.pack(side="right", fill="y")
        tk.Label(main, text="Unit Converter Tool  •  Python + Tkinter",
                 font=("Segoe UI", 8), bg=BG, fg=MUTED).pack(pady=(10, 0))
        self.entry.bind("<Return>", lambda event: self.convert())

    def update_units(self):
        names = list(UNITS[self.category.get()])
        self.from_box["values"] = names
        self.to_box["values"] = names
        self.source.set(names[0])
        self.target.set(names[1])
        self.result.set("Your converted value will appear here")

    def swap_units(self):
        old_source = self.source.get()
        self.source.set(self.target.get())
        self.target.set(old_source)
        if self.value.get().strip():
            self.convert()

    def convert(self):
        raw = self.value.get().strip()
        if not raw:
            messagebox.showwarning("Missing value", "Please enter a value to convert.")
            self.entry.focus_set()
            return
        try:
            number = float(raw)
        except ValueError:
            messagebox.showerror("Invalid value", "Please enter a valid number.")
            self.entry.focus_set()
            return

        category = self.category.get()
        source, target = self.source.get(), self.target.get()
        if category == "Temperature":
            source_code = UNITS[category][source]
            target_code = UNITS[category][target]
            minimums = {"C": -273.15, "F": -459.67, "K": 0}
            if number < minimums[source_code]:
                messagebox.showerror("Invalid temperature",
                                     "The entered value is below absolute zero.")
                return
            answer = temperature_convert(number, source_code, target_code)
        else:
            factors = UNITS[category]
            answer = number * factors[source] / factors[target]

        output = f"{fmt(number)} {source} = {fmt(answer)} {target}"
        self.result.set(output)
        self.history.insert("", 0, values=(category, output))

    def clear(self):
        self.value.set("")
        self.result.set("Your converted value will appear here")
        self.entry.focus_set()

    def clear_history(self):
        for item in self.history.get_children():
            self.history.delete(item)


if __name__ == "__main__":
    root = tk.Tk()
    app = UnitConverter(root)
    root.mainloop()
