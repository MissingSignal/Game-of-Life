"""
CONWAY'S GAME OF LIFE
    The Game of Life, also known simply as Life, is a cellular automaton devised by the British mathematician John Horton Conway in 1970.
    The game is a zero-player game, meaning that its evolution is determined by its initial state, requiring no further input.
    One interacts with the Game of Life by creating an initial configuration and observing how it evolves.
Rules:
        1. Any live cell with fewer than two live neighbors dies, as if by underpopulation.
        2. Any live cell with two or three live neighbors lives on to the next generation.
        3. Any live cell with more than three live neighbors dies, as if by overpopulation.
        4. Any dead cell with exactly three live neighbors becomes a live cell, as if by reproduction.
"""

import argparse

import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np

plt.style.use('dark_background')
plt.rcParams['toolbar'] = 'None'

# 'O' = alive, '.' = dead
PATTERNS = {
    'glider': """
.O.
..O
OOO""",
    'pulsar': """
..OOO...OOO..
.............
O....O.O....O
O....O.O....O
O....O.O....O
..OOO...OOO..
.............
..OOO...OOO..
O....O.O....O
O....O.O....O
O....O.O....O
.............
..OOO...OOO..""",
    'gosper-gun': """
........................O...........
......................O.O...........
............OO......OO............OO
...........O...O....OO............OO
OO........O.....O...OO..............
OO........O...O.OO....O.O...........
..........O.....O.......O...........
...........O...O....................
............OO......................""",
}

# Marker area (points^2) and outline width (points) that suit cells spaced REFERENCE_CELL_PX apart
MARKER_AREA = 70
MARKER_OUTLINE = 1
REFERENCE_CELL_PX = 1488 / 218.9  # default 200x100 board in the default window


def initialize_game(width, height, density=0.2, seed=None):
    """
    Create a random initial state
    :param width: The width of the game board
    :param height: The height of the game board
    :param density: The probability of each cell being alive
    :param seed: Seed for reproducible boards (None = different every time)
    :return: Boolean array of shape (width, height) (True = alive, False = dead)
    """
    return np.random.default_rng(seed).random((width, height)) < density


def place_pattern(name, width, height):
    """
    Create an empty board with a pattern from PATTERNS at its center
    :return: Boolean array of shape (width, height)
    """
    rows = PATTERNS[name].split()
    # The board is indexed [x, y] with y pointing up, the text is [row, column] with rows going down
    pattern = np.array([[char == 'O' for char in row] for row in rows])[::-1].T
    pattern_width, pattern_height = pattern.shape
    if pattern_width > width or pattern_height > height:
        raise ValueError(f"'{name}' needs a board of at least {pattern_width}x{pattern_height}, got {width}x{height}")

    game_state = np.zeros((width, height), dtype=bool)
    x = (width - pattern_width) // 2
    y = (height - pattern_height) // 2
    game_state[x:x + pattern_width, y:y + pattern_height] = pattern
    return game_state


def count_neighbors(game_state):
    """
    Count the live neighbors of each cell. The edges wrap around, so the grid is topologically a torus.
    """
    padded = np.pad(game_state.astype(np.uint8), 1, mode='wrap')
    # Sum 3 cells along one axis, then 3 of those sums along the other: 4 additions instead of 8
    triples = padded[:-2] + padded[1:-1] + padded[2:]
    return triples[:, :-2] + triples[:, 1:-1] + triples[:, 2:] - game_state


def update_game_state(game_state, neighbors_count):
    """
    Apply the rules of Conway's Game of Life
    :return: The next state of the game (True = alive, False = dead)
    """
    return (neighbors_count == 3) | (game_state & (neighbors_count == 2))


def generate_frames(game_state):
    """
    Yield each generation together with its neighbor count, which gives both the colors and the next state
    """
    while True:
        neighbors_count = count_neighbors(game_state)
        yield game_state, neighbors_count
        game_state = update_game_state(game_state, neighbors_count)


def create_animation(game_state, interval=100, frames=None, full_frame=False):
    """
    Animate the game, coloring each live cell by its number of live neighbors
    :param interval: The delay between frames in milliseconds
    :param frames: The number of generations to write when the animation is saved
    :param full_frame: Extend the board to the edges of the figure
    :return: The animation (keep a reference to it, or matplotlib stops it)
    """
    width, height = game_state.shape
    fig, ax = plt.subplots(figsize=(19.20, 10.80))
    if full_frame:
        fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_axis_off()
    ax.set_aspect('equal')
    # At least one cell of margin, so that small boards do not clip the markers on the border
    margin_x, margin_y = max(1, 0.05 * (width - 1)), max(1, 0.05 * (height - 1))
    ax.set_xlim(-margin_x, width - 1 + margin_x)
    ax.set_ylim(-margin_y, height - 1 + margin_y)

    ax.apply_aspect()
    scale = ax.get_window_extent().width / np.ptp(ax.get_xlim()) / REFERENCE_CELL_PX
    # One scatter updated in place: recreating it for every frame is much slower
    scatter = ax.scatter([], [], c=[], cmap='inferno', vmin=0, vmax=8,
                         s=MARKER_AREA * scale**2, linewidths=MARKER_OUTLINE * scale)

    def update(frame):
        alive, neighbors_count = frame
        scatter.set_offsets(np.argwhere(alive))
        scatter.set_array(neighbors_count[alive])
        return scatter,

    return animation.FuncAnimation(fig, update, frames=lambda: generate_frames(game_state),
                                   interval=interval, save_count=frames, cache_frame_data=False)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Conway's Game of Life, colored by number of neighbors",
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('--width', type=int, default=200, help='board width in cells')
    parser.add_argument('--height', type=int, default=100, help='board height in cells')
    parser.add_argument('--pattern', choices=['random', *PATTERNS], default='random', help='initial state')
    parser.add_argument('--density', type=float, default=0.2, help='live cell probability for random boards')
    parser.add_argument('--seed', type=int, help='seed for random boards')
    parser.add_argument('--interval', type=int, default=100, help='milliseconds between generations')
    parser.add_argument('--save', metavar='FILE.gif', help='write a GIF instead of opening a window')
    parser.add_argument('--frames', type=int, default=200, help='generations to write with --save')
    parser.add_argument('--dpi', type=int, default=50, help='GIF resolution with --save (50 = 960x540)')
    args = parser.parse_args(argv)

    if min(args.width, args.height) < 3:
        parser.error('--width and --height must be at least 3')
    if not 0 <= args.density <= 1:
        parser.error('--density must be between 0 and 1')
    if min(args.interval, args.frames, args.dpi) < 1:
        parser.error('--interval, --frames and --dpi must be positive')
    if args.save and not args.save.lower().endswith('.gif'):
        parser.error('--save needs a .gif file name')
    return args


def main():
    args = parse_args()
    if args.pattern == 'random':
        game_state = initialize_game(args.width, args.height, args.density, args.seed)
    else:
        try:
            game_state = place_pattern(args.pattern, args.width, args.height)
        except ValueError as error:
            raise SystemExit(f'error: {error}')

    anim = create_animation(game_state, args.interval, args.frames, full_frame=bool(args.save))
    if args.save:
        anim.save(args.save, writer=animation.PillowWriter(fps=1000 / args.interval), dpi=args.dpi)
    else:
        plt.show()


if __name__ == '__main__':
    main()
