import argparse
import random
from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Set, Tuple

Position = Tuple[int, int]


def clamp(value: int, lower: int, upper: int) -> int:
    return max(lower, min(value, upper))


def neighbors(position: Position, size: int) -> List[Position]:
    row, col = position
    candidates = [
        (row - 1, col),
        (row + 1, col),
        (row, col - 1),
        (row, col + 1),
    ]
    return [(r, c) for r, c in candidates if 0 <= r < size and 0 <= c < size]


@dataclass
class Game:
    size: int
    hazards: Set[Position]
    treasure: Position
    player: Position = (0, 0)
    max_turns: int = 20
    turns_taken: int = 0
    history: List[str] = field(default_factory=list)
    state: str = "playing"

    @classmethod
    def create(cls, size: int = 5, hazard_count: int = 4, seed: Optional[int] = None) -> "Game":
        if size < 3:
            raise ValueError("Grid size must be at least 3")
        rng = random.Random(seed)
        positions = [(r, c) for r in range(size) for c in range(size) if (r, c) != (0, 0)]
        rng.shuffle(positions)

        treasure = positions.pop()
        hazards = set(positions[:hazard_count])
        max_turns = max(size * 2, 12)
        return cls(size=size, hazards=hazards, treasure=treasure, max_turns=max_turns)

    def render_map(self, reveal: bool = False) -> str:
        tiles: List[List[str]] = [["·" for _ in range(self.size)] for _ in range(self.size)]
        for r, c in self.hazards:
            if reveal:
                tiles[r][c] = "X"
        t_row, t_col = self.treasure
        if reveal or self.state == "won":
            tiles[t_row][t_col] = "T"
        p_row, p_col = self.player
        tiles[p_row][p_col] = "P"
        rows = [" ".join(row) for row in tiles]
        return "\n".join(rows)

    def describe(self) -> str:
        remaining = self.max_turns - self.turns_taken
        adjacent = neighbors(self.player, self.size)
        hazard_warning = any(pos in self.hazards for pos in adjacent)
        warnings = []
        if hazard_warning:
            warnings.append("You sense danger nearby.")
        if remaining <= 3:
            warnings.append("Time is running out!")
        base = [
            f"Turns left: {remaining}",
            f"Position: {self.player[0]}, {self.player[1]}",
        ]
        return "\n".join(base + warnings)

    def apply_move(self, direction: str) -> str:
        if self.state != "playing":
            return "The game is over."

        delta = {
            "n": (-1, 0),
            "s": (1, 0),
            "e": (0, 1),
            "w": (0, -1),
        }.get(direction.lower())

        if not delta:
            return "Invalid direction. Use n, s, e, or w."

        row, col = self.player
        d_row, d_col = delta
        new_row = clamp(row + d_row, 0, self.size - 1)
        new_col = clamp(col + d_col, 0, self.size - 1)
        self.player = (new_row, new_col)
        self.turns_taken += 1

        if self.player in self.hazards:
            self.state = "lost"
            message = "You stepped on a hazard! Game over."
        elif self.player == self.treasure:
            self.state = "won"
            message = "You found the treasure!"
        elif self.turns_taken >= self.max_turns:
            self.state = "lost"
            message = "You ran out of turns!"
        else:
            nearby = neighbors(self.player, self.size)
            hint = " There is something suspicious nearby." if any(pos in self.hazards for pos in nearby) else ""
            message = "You move cautiously." + hint

        self.history.append(f"{direction.upper()} -> {self.player}")
        return message


class GameRunner:
    def __init__(self, game: Game):
        self.game = game

    def loop(self) -> None:
        print("Find the treasure while avoiding hazards. Good luck!\n")
        while self.game.state == "playing":
            print(self.game.render_map())
            print(self.game.describe())
            direction = input("Move (n/s/e/w): ").strip().lower()
            result = self.game.apply_move(direction)
            print(result + "\n")
        print(self.game.render_map(reveal=True))
        print(f"History: {', '.join(self.game.history)}")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Explore the grid and find the treasure.")
    parser.add_argument("--size", type=int, default=5, help="Grid size (minimum 3).")
    parser.add_argument("--hazards", type=int, default=4, help="Number of hazard tiles.")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducible boards.")
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Optional[Iterable[str]] = None) -> None:
    args = parse_args(argv)
    game = Game.create(size=max(args.size, 3), hazard_count=max(args.hazards, 0), seed=args.seed)
    runner = GameRunner(game)
    runner.loop()


if __name__ == "__main__":
    main()
