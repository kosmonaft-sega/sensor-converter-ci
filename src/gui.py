"""Графический интерфейс конвертера температурных датчиков (tkinter).

Используется только стандартная библиотека Python.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import scrolledtext

try:
    from src.core import process
except ImportError:  # запуск без пакета (python src/gui.py)
    from core import process


def run_gui() -> None:
    """Запускает графическое окно приложения."""
    root = tk.Tk()
    root.title("Конвертер температурных датчиков")
    root.geometry("620x520")

    # Входная область
    label_in = tk.Label(
        root,
        text="Введите строки (sensor_id,value,unit), по одной на строку:",
        anchor="w",
    )
    label_in.pack(fill="x", padx=12, pady=(12, 0))

    input_text = scrolledtext.ScrolledText(root, width=70, height=12)
    input_text.pack(fill="both", expand=False, padx=12, pady=6)
    input_text.insert(
        "1.0",
        "S001,23.5,C\nS002,100,F\nBAD,10,C\nS003,abc,C\nS004,50,K\n",
    )

    def on_convert() -> None:
        content = input_text.get("1.0", tk.END)
        lines: list[str] = content.splitlines()
        report, summary = process(lines)

        output_text.configure(state="normal")
        output_text.delete("1.0", tk.END)
        for entry in report:
            output_text.insert(tk.END, entry + "\n")
        output_text.insert(tk.END, "\n")
        output_text.insert(
            tk.END,
            f"Total: {summary['Total']}, "
            f"OK: {summary['OK']}, "
            f"Errors: {summary['Errors']}",
        )
        output_text.configure(state="disabled")

    button = tk.Button(root, text="Конвертировать", command=on_convert, width=20)
    button.pack(pady=6)

    # Выходная область
    label_out = tk.Label(root, text="Отчёт:", anchor="w")
    label_out.pack(fill="x", padx=12, pady=(10, 0))

    output_text = scrolledtext.ScrolledText(root, width=70, height=14)
    output_text.pack(fill="both", expand=True, padx=12, pady=6)
    output_text.configure(state="disabled")

    root.mainloop()


if __name__ == "__main__":
    run_gui()
