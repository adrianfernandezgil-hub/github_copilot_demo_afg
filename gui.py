from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox

from main import calculate, format_number, parse_number


class CalculatorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Calculadora")
        self.root.resizable(False, False)

        self.display_value = tk.StringVar(value="0")
        self.left_value: float | None = None
        self.operator: str | None = None
        self.reset_display = False

        self._build_ui()

    def _build_ui(self) -> None:
        container = tk.Frame(self.root, padx=12, pady=12)
        container.grid(row=0, column=0)

        display = tk.Entry(
            container,
            textvariable=self.display_value,
            font=("Helvetica", 20),
            justify="right",
            state="readonly",
            readonlybackground="white",
            width=16,
        )
        display.grid(row=0, column=0, columnspan=4, sticky="nsew", pady=(0, 10))

        buttons = [
            ("C", self.clear),
            ("⌫", self.backspace),
            ("/", lambda: self.set_operator("/")),
            ("*", lambda: self.set_operator("*")),
            ("7", lambda: self.append_digit("7")),
            ("8", lambda: self.append_digit("8")),
            ("9", lambda: self.append_digit("9")),
            ("-", lambda: self.set_operator("-")),
            ("4", lambda: self.append_digit("4")),
            ("5", lambda: self.append_digit("5")),
            ("6", lambda: self.append_digit("6")),
            ("+", lambda: self.set_operator("+")),
            ("1", lambda: self.append_digit("1")),
            ("2", lambda: self.append_digit("2")),
            ("3", lambda: self.append_digit("3")),
            ("=", self.calculate_result),
            ("0", lambda: self.append_digit("0")),
            (".", lambda: self.append_decimal(".")),
        ]

        positions = [
            (1, 0), (1, 1), (1, 2), (1, 3),
            (2, 0), (2, 1), (2, 2), (2, 3),
            (3, 0), (3, 1), (3, 2), (3, 3),
            (4, 0), (4, 1), (4, 2), (4, 3),
            (5, 0), (5, 1),
        ]

        for (label, command), (row, column) in zip(buttons, positions):
            button = tk.Button(container, text=label, command=command, width=5, height=2, font=("Helvetica", 14))
            button.grid(row=row, column=column, padx=4, pady=4, sticky="nsew")

        for index in range(4):
            container.grid_columnconfigure(index, weight=1)

    def current_text(self) -> str:
        return self.display_value.get()

    def set_text(self, value: str) -> None:
        self.display_value.set(value)

    def clear(self) -> None:
        self.left_value = None
        self.operator = None
        self.reset_display = False
        self.set_text("0")

    def backspace(self) -> None:
        if self.reset_display:
            self.clear()
            return

        text = self.current_text()
        if len(text) <= 1:
            self.set_text("0")
        else:
            self.set_text(text[:-1])

    def append_digit(self, digit: str) -> None:
        if self.reset_display or self.current_text() == "0":
            self.set_text(digit)
            self.reset_display = False
            return

        self.set_text(self.current_text() + digit)

    def append_decimal(self, decimal_point: str) -> None:
        if self.reset_display:
            self.set_text("0.")
            self.reset_display = False
            return

        if decimal_point not in self.current_text():
            self.set_text(self.current_text() + decimal_point)

    def set_operator(self, operator: str) -> None:
        try:
            self.left_value = parse_number(self.current_text())
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self.operator = operator
        self.reset_display = True

    def calculate_result(self) -> None:
        if self.left_value is None or self.operator is None:
            return

        try:
            right_value = parse_number(self.current_text())
            result = calculate(self.left_value, self.operator, right_value)
        except (ValueError, ZeroDivisionError) as error:
            messagebox.showerror("Error", str(error))
            return

        self.set_text(format_number(result))
        self.left_value = None
        self.operator = None
        self.reset_display = True


def main() -> None:
    try:
        root = tk.Tk()
    except tk.TclError:
        print("Error: no hay entorno gráfico disponible para abrir la calculadora.")
        raise SystemExit(1)

    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()