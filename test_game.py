import matplotlib
matplotlib.use('Agg')

import numpy as np
import pytest

import game


def advance(state, generations):
    for _ in range(generations):
        state = game.update_game_state(state, game.count_neighbors(state))
    return state


def reference_count(state):
    return sum(np.roll(state.astype(int), (i, j), (0, 1))
               for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))


@pytest.mark.parametrize('shape', [(3, 3), (3, 17), (40, 25)])
@pytest.mark.parametrize('density', [0.2, 0.5, 1.0])
def test_neighbors_match_reference(shape, density):
    state = game.initialize_game(*shape, density=density, seed=1)
    for _ in range(50):
        np.testing.assert_array_equal(game.count_neighbors(state), reference_count(state))
        state = advance(state, 1)


def test_glider_moves_diagonally_and_wraps():
    start = game.place_pattern('glider', 12, 12)
    # y points up, so the glider heads right and down
    np.testing.assert_array_equal(advance(start, 4), np.roll(start, (1, -1), (0, 1)))
    np.testing.assert_array_equal(advance(start, 4 * 12), start)


def test_pulsar_has_period_three():
    start = game.place_pattern('pulsar', 20, 20)
    assert not np.array_equal(advance(start, 1), start)
    np.testing.assert_array_equal(advance(start, 3), start)


def test_gosper_gun_emits_one_glider_every_30_generations():
    start = game.place_pattern('gosper-gun', 120, 120)
    assert advance(start, 30).sum() == start.sum() + 5
    assert advance(start, 60).sum() == start.sum() + 10


def test_random_board_is_reproducible():
    a, b = (game.initialize_game(50, 50, seed=3) for _ in range(2))
    np.testing.assert_array_equal(a, b)


def test_pattern_larger_than_board_is_rejected():
    with pytest.raises(ValueError):
        game.place_pattern('gosper-gun', 20, 20)
