import itertools

import pytest

from game import Game, clamp, neighbors


def test_clamp_bounds():
    assert clamp(-1, 0, 5) == 0
    assert clamp(10, 0, 5) == 5
    assert clamp(3, 0, 5) == 3


def test_neighbors_respects_bounds():
    assert neighbors((0, 0), 3) == [(1, 0), (0, 1)]
    assert sorted(neighbors((1, 1), 3)) == [(0, 1), (1, 0), (1, 2), (2, 1)]


def test_game_setup_is_reproducible():
    game_one = Game.create(size=4, hazard_count=2, seed=42)
    game_two = Game.create(size=4, hazard_count=2, seed=42)
    assert game_one.treasure == game_two.treasure
    assert game_one.hazards == game_two.hazards


def test_game_winning_path():
    game = Game.create(size=3, hazard_count=0, seed=1)
    t_row, t_col = game.treasure

    def move_axis(current, target, negative, positive):
        while current < target:
            yield positive
            current += 1
        while current > target:
            yield negative

    path = itertools.chain(
        move_axis(game.player[0], t_row, "n", "s"),
        move_axis(game.player[1], t_col, "w", "e"),
    )
    for direction in path:
        message = game.apply_move(direction)
        if game.state != "playing":
            break
    assert game.state == "won"
    assert "treasure" in message.lower()


def test_game_loss_on_hazard():
    game = Game.create(size=3, hazard_count=1, seed=0)
    # Move directly toward treasure/hazard grid to trigger hazard by brute force
    for move in ["s", "e", "e", "s"]:
        message = game.apply_move(move)
        if game.state != "playing":
            break
    assert game.state == "lost"
    assert "hazard" in message.lower()


def test_game_renders_map_with_reveal():
    game = Game.create(size=3, hazard_count=1, seed=0)
    snapshot = game.render_map(reveal=True)
    assert "P" in snapshot
    assert "T" in snapshot
    assert "X" in snapshot
