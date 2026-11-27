"""Игровая логика змейки, не зависящая от GUI."""
import random
from collections import deque

DIRECTIONS = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}
OPPOSITE = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}


class SnakeGame:
    """Модель игры: змейка, еда, счёт, состояние."""

    def __init__(self, field_size: int = 20):
        if field_size < 5:
            raise ValueError("Размер поля должен быть >= 5")
        self.field_size = field_size
        self.reset()

    def reset(self) -> None:
        """Начать новую игру."""
        center = self.field_size // 2
        self.snake = deque([(center, center), (center - 1, center), (center - 2, center)])
        self.direction = "Right"
        self.pending_direction = "Right"
        self.score = 0
        self.game_over = False
        self.food = self._spawn_food()

    def _spawn_food(self) -> tuple[int, int]:
        """Случайная свободная клетка для еды."""
        free = [
            (x, y)
            for x in range(self.field_size)
            for y in range(self.field_size)
            if (x, y) not in self.snake
        ]
        return random.choice(free) if free else (-1, -1)

    def change_direction(self, new_dir: str) -> None:
        """Смена направления с защитой от разворота на 180°."""
        if new_dir in DIRECTIONS and new_dir != OPPOSITE.get(self.direction):
            self.pending_direction = new_dir

    def step(self) -> None:
        """Один шаг игры."""
        if self.game_over:
            return
        self.direction = self.pending_direction
        dx, dy = DIRECTIONS[self.direction]
        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)

        # столкновение со стенами
        if not (0 <= new_head[0] < self.field_size and 0 <= new_head[1] < self.field_size):
            self.game_over = True
            return
        # столкновение с телом
        if new_head in self.snake and new_head != self.snake[-1]:
            self.game_over = True
            return

        self.snake.appendleft(new_head)
        if new_head == self.food:
            self.score += 10
            self.food = self._spawn_food()
        else:
            self.snake.pop()
