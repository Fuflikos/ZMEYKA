"""Игра «Змейка» с графическим интерфейсом на Tkinter."""
import tkinter as tk
from tkinter import messagebox, ttk

from game import SnakeGame
from settings import DEFAULT_SETTINGS, load_records, save_records


class SnakeApp(tk.Tk):
    """Главное окно приложения."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Змейка")
        self.geometry("600x680")
        self.minsize(400, 450)

        self.settings = dict(DEFAULT_SETTINGS)
        self.best_score = load_records()
        self.game = SnakeGame(self.settings["field_size"])
        self.after_id = None
        self.paused = False

        self._build_menu()
        self._build_widgets()
        self._bind_events()
        self.draw()

    # построение интерфейса 
    def _build_menu(self) -> None:
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Новая игра", command=self.new_game)
        file_menu.add_command(label="Настройки", command=self.open_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.destroy)
        menubar.add_cascade(label="Файл", menu=file_menu)

        game_menu = tk.Menu(menubar, tearoff=0)
        game_menu.add_command(label="Пауза / Продолжить", command=self.toggle_pause)
        game_menu.add_command(label="Заново", command=self.new_game)
        menubar.add_cascade(label="Игра", menu=game_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Управление", command=self.show_help)
        help_menu.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.config(menu=menubar)

    def _build_widgets(self) -> None:
        top = tk.Frame(self)
        top.pack(fill="x", padx=8, pady=6)
        self.score_label = tk.Label(top, text="Счёт: 0", font=("Arial", 12, "bold"))
        self.score_label.pack(side="left")
        self.best_label = tk.Label(top, text=f"Рекорд: {self.best_score}", font=("Arial", 12))
        self.best_label.pack(side="right")

        cell = self.settings["cell_size"]
        size = self.settings["field_size"] * cell
        self.canvas = tk.Canvas(self, width=size, height=size, bg="#1e1e1e",
                                highlightthickness=0)
        self.canvas.pack(pady=8)

        bottom = tk.Frame(self)
        bottom.pack(pady=4)
        tk.Button(bottom, text="Пауза", width=12, command=self.toggle_pause).pack(side="left", padx=4)
        tk.Button(bottom, text="Заново", width=12, command=self.new_game).pack(side="left", padx=4)

    def _bind_events(self) -> None:
        for key, direction in (("<Up>", "Up"), ("<Down>", "Down"),
                               ("<Left>", "Left"), ("<Right>", "Right"),
                               ("<w>", "Up"), ("<s>", "Down"),
                               ("<a>", "Left"), ("<d>", "Right")):
            self.bind(key, lambda e, d=direction: self.game.change_direction(d))
        self.bind("<space>", lambda e: self.toggle_pause())

    # отрисовка
    def draw(self) -> None:
        self.canvas.delete("all")
        cell = self.settings["cell_size"]
        # сетка
        for i in range(self.game.field_size + 1):
            self.canvas.create_line(i * cell, 0, i * cell, self.game.field_size * cell,
                                    fill="#2a2a2a")
            self.canvas.create_line(0, i * cell, self.game.field_size * cell, i * cell,
                                    fill="#2a2a2a")
        # еда
        fx, fy = self.game.food
        self.canvas.create_oval(fx * cell + 3, fy * cell + 3,
                                (fx + 1) * cell - 3, (fy + 1) * cell - 3,
                                fill="#ff4d4d", outline="")
        # змейка
        for idx, (x, y) in enumerate(self.game.snake):
            color = "#4caf50" if idx else "#8bc34a"
            self.canvas.create_rectangle(x * cell + 1, y * cell + 1,
                                         (x + 1) * cell - 1, (y + 1) * cell - 1,
                                         fill=color, outline="")
        self.score_label.config(text=f"Счёт: {self.game.score}")
        self.best_label.config(text=f"Рекорд: {self.best_score}")

    # игровой цикл 
    def tick(self) -> None:
        if self.paused or self.game.game_over:
            return
        self.game.step()
        self.draw()
        if self.game.game_over:
            self._finish_game()
            return
        self.after_id = self.after(self.settings["speed"], self.tick)

    def new_game(self) -> None:
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.game = SnakeGame(self.settings["field_size"])
        self.paused = False
        self.draw()
        self.tick()

    def toggle_pause(self) -> None:
        if self.game.game_over:
            return

        self.paused = not self.paused

        if self.paused:
            if self.after_id is not None:
                self.after_cancel(self.after_id)
                self.after_id = None
        else:
            self.tick()

    def _finish_game(self) -> None:
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
            
        if self.game.score > self.best_score:
            self.best_score = self.game.score
            save_records(self.best_score)
            
        messagebox.showinfo("Игра окончена",
                            f"Ваш счёт: {self.game.score}\nРекорд: {self.best_score}")
        self.draw()

    # диалоги
    def open_settings(self) -> None:
        SettingsDialog(self, self.settings, self._apply_settings)

    def _apply_settings(self, new_settings: dict) -> None:
        try:
            self.settings.update(new_settings)
            self.canvas.config(
                width=self.settings["field_size"] * self.settings["cell_size"],
                height=self.settings["field_size"] * self.settings["cell_size"],
            )
            self.new_game()
        except (ValueError, TypeError) as exc:
            messagebox.showerror("Ошибка настроек", str(exc))

    def show_help(self) -> None:
        messagebox.showinfo(
            "Управление",
            "Стрелки или WASD — движение\nПробел — пауза\nМеню «Игра» — новая игра",
        )

    def show_about(self) -> None:
        messagebox.showinfo("О программе", "Змейка v1.0\nЛабораторная работа № 3")


class SettingsDialog(tk.Toplevel):
    """Модальное окно настроек."""

    def __init__(self, parent: tk.Tk, settings: dict, on_save) -> None:
        super().__init__(parent)
        self.title("Настройки")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()  # модальность
        self.on_save = on_save

        self.speed_var = tk.IntVar(value=settings["speed"])
        self.size_var = tk.IntVar(value=settings["field_size"])

        ttk.Label(self, text="Задержка кадра, мс (40–300):").pack(anchor="w", padx=12, pady=(12, 0))
        ttk.Spinbox(self, from_=40, to=300, increment=10,
                    textvariable=self.speed_var, width=10).pack(anchor="w", padx=12)

        ttk.Label(self, text="Размер поля, клеток (10–30):").pack(anchor="w", padx=12, pady=(12, 0))
        ttk.Spinbox(self, from_=10, to=30, textvariable=self.size_var, width=10).pack(anchor="w", padx=12)

        btns = tk.Frame(self)
        btns.pack(pady=12)
        ttk.Button(btns, text="Сохранить", command=self._save).pack(side="left", padx=6)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side="left", padx=6)

    def _save(self) -> None:
        try:
            speed = int(self.speed_var.get())
            size = int(self.size_var.get())
            if not 40 <= speed <= 300:
                raise ValueError("Задержка должна быть от 40 до 300 мс")
            if not 10 <= size <= 30:
                raise ValueError("Размер поля должен быть от 10 до 30 клеток")
            self.on_save({"speed": speed, "field_size": size})
            self.destroy()
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Некорректный ввод", str(exc), parent=self)


if __name__ == "__main__":
    try:
        app = SnakeApp()
        app.mainloop()
    except Exception as exc:  # последняя линия защиты от падения
        messagebox.showerror("Критическая ошибка", f"Программа завершена:\n{exc}")
