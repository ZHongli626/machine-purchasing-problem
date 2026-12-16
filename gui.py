import tkinter as tk
from queue import Empty, Queue
from threading import Thread
from tkinter import ttk

from solver import DEFAULT_BUDGET, DEFAULT_PRICES, DEFAULT_TOTAL_MACHINES, find_solutions


PRICE_SLOTS = 10
PAGE_SIZE = 100


class PurchasingApp(ttk.Frame):
    def __init__(self, root: tk.Tk) -> None:
        super().__init__(root, padding=24)
        root.title("Machine Purchasing Solver")
        root.geometry("900x660")
        root.minsize(700, 590)
        self.pack(fill="both", expand=True)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        style = ttk.Style(root)
        style.configure("Title.TLabel", font=("Segoe UI", 21, "bold"))
        style.configure("Results.Treeview", rowheight=27)

        self.allow_zero = tk.BooleanVar(master=self)
        self.status = tk.StringVar(master=self, value="Enter your purchase details and select Calculate.")
        self.page_label = tk.StringVar(master=self)
        self.results: list[tuple[int, ...]] = []
        self.page = 0
        self.pending: Queue[list[tuple[int, ...]] | Exception] = Queue()

        ttk.Label(self, text="Machine Purchasing Solver", style="Title.TLabel").grid(row=0, sticky="w")
        ttk.Label(self, text="Find combinations that match the machine count and spend the exact budget.").grid(
            row=1, sticky="w", pady=(2, 16)
        )

        inputs = ttk.LabelFrame(self, text="Purchase details", padding=12)
        inputs.grid(row=2, sticky="ew", pady=(0, 16))
        for column in range(5):
            inputs.columnconfigure(column, weight=1, uniform="prices")

        self.total_entry = self.add_entry(inputs, "Number of machines", DEFAULT_TOTAL_MACHINES, 0, 0, span=2)
        self.budget_entry = self.add_entry(inputs, "Budget", DEFAULT_BUDGET, 0, 2, span=3)
        ttk.Label(inputs, text="Price per machine. Enter 0 or leave unused slots blank.").grid(
            row=2, columnspan=5, sticky="w", pady=(10, 4)
        )
        self.price_entries = []
        for index in range(PRICE_SLOTS):
            row, column = divmod(index, 5)
            value = DEFAULT_PRICES[index] if index < len(DEFAULT_PRICES) else 0
            self.price_entries.append(self.add_entry(inputs, f"Price {index + 1}", value, 3 + 2 * row, column))

        self.zero_check = ttk.Checkbutton(
            inputs, text="Allow zero purchases for priced types", variable=self.allow_zero
        )
        self.zero_check.grid(row=7, columnspan=3, sticky="w", pady=(10, 0))
        self.calculate_button = ttk.Button(inputs, text="Calculate", command=self.calculate)
        self.calculate_button.grid(row=7, column=3, columnspan=2, sticky="e", pady=(10, 0))
        self.input_controls = [self.total_entry, self.budget_entry, *self.price_entries, self.zero_check, self.calculate_button]

        results = ttk.LabelFrame(self, text="Purchase combinations", padding=12)
        results.grid(row=3, sticky="nsew")
        results.columnconfigure(0, weight=1)
        results.rowconfigure(1, weight=1)
        ttk.Label(results, textvariable=self.status, wraplength=600).grid(row=0, columnspan=2, sticky="w", pady=(0, 8))

        columns = tuple(f"x{index}" for index in range(1, PRICE_SLOTS + 1))
        self.table = ttk.Treeview(results, columns=columns, show="headings", height=5, style="Results.Treeview")
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=65, minwidth=48, anchor="center")
        scrollbar = ttk.Scrollbar(results, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")

        pagination = ttk.Frame(results)
        pagination.grid(row=2, columnspan=2, sticky="e", pady=(8, 0))
        self.previous_button = ttk.Button(pagination, text="Previous", command=lambda: self.show_page(self.page - 1))
        self.previous_button.pack(side="left")
        ttk.Label(pagination, textvariable=self.page_label, width=17, anchor="center").pack(side="left")
        self.next_button = ttk.Button(pagination, text="Next", command=lambda: self.show_page(self.page + 1))
        self.next_button.pack(side="left")
        self.show_page(0)
        root.bind("<Return>", lambda _event: self.calculate())
        self.total_entry.focus_set()

    @staticmethod
    def add_entry(parent, label: str, value: int, row: int, column: int, span: int = 1) -> ttk.Entry:
        ttk.Label(parent, text=label).grid(row=row, column=column, columnspan=span, sticky="w", padx=(0, 8))
        entry = ttk.Entry(parent, width=8)
        entry.insert(0, str(value))
        entry.grid(row=row + 1, column=column, columnspan=span, sticky="ew", padx=(0, 8), pady=(2, 5))
        return entry

    @staticmethod
    def read_number(entry: ttk.Entry, label: str, *, optional: bool = False) -> int:
        value = entry.get().strip()
        if optional and not value:
            return 0
        try:
            number = int(value)
            if number >= 0:
                return number
        except ValueError:
            pass
        entry.focus_set()
        raise ValueError(f"{label} must be a nonnegative whole number.")

    def calculate(self) -> None:
        if self.calculate_button.instate(["disabled"]):
            return

        self.results = []
        self.show_page(0)
        try:
            total_machines = self.read_number(self.total_entry, "Number of machines")
            budget = self.read_number(self.budget_entry, "Budget")
            prices = tuple(
                self.read_number(entry, f"Price {index}", optional=True)
                for index, entry in enumerate(self.price_entries, start=1)
            )
        except ValueError as error:
            self.status.set(str(error))
            return

        allow_zero = self.allow_zero.get()
        for widget in self.input_controls:
            widget.state(["disabled"])
        self.status.set("Calculating purchase combinations…")

        def solve() -> None:
            try:
                result = find_solutions(allow_zero, total_machines=total_machines, budget=budget, prices=prices)
            except Exception as error:
                self.pending.put(error)
            else:
                self.pending.put(result)

        Thread(target=solve, daemon=True).start()
        self.after(40, self.finish_calculation)

    def finish_calculation(self) -> None:
        try:
            result = self.pending.get_nowait()
        except Empty:
            self.after(40, self.finish_calculation)
            return

        for widget in self.input_controls:
            widget.state(["!disabled"])
        if isinstance(result, Exception):
            self.status.set(f"Calculation failed. {result}")
            return

        self.results = result
        count = len(result)
        if count == 0:
            self.status.set("No combinations match the requested machine count and budget.")
        elif count == 1:
            self.status.set("1 matching combination.")
        else:
            self.status.set(f"{count:,} matching combinations.")
        self.show_page(0)

    def show_page(self, page: int) -> None:
        self.page = page
        self.table.delete(*self.table.get_children())
        start = page * PAGE_SIZE
        for quantities in self.results[start : start + PAGE_SIZE]:
            self.table.insert("", "end", values=quantities)
        self.table.yview_moveto(0)

        page_count = (len(self.results) + PAGE_SIZE - 1) // PAGE_SIZE
        self.page_label.set(f"Page {page + 1:,} of {page_count:,}" if page_count > 1 else "")
        self.previous_button.state(["!disabled"] if page > 0 else ["disabled"])
        self.next_button.state(["!disabled"] if page + 1 < page_count else ["disabled"])


def main() -> None:
    root = tk.Tk()
    PurchasingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
