<div align="center">

# Conway's Game of Life

**A colored implementation in Python, where every cell glows with the number of its neighbors.**

<img src="assets/soup.gif" alt="A random board evolving: live cells are circles colored from dark purple to yellow" width="800">

</div>

The Game of Life is a cellular automaton devised by John Horton Conway in 1970. It has no players: you choose the initial state and watch it evolve.

## Rules

At each generation, every cell looks at its eight neighbors:

| Cell | Live neighbors | Next generation |
|---|---|---|
| Alive | 0–1 | Dies (underpopulation) |
| Alive | 2–3 | Survives |
| Alive | 4–8 | Dies (overpopulation) |
| Dead | 3 | Becomes alive (reproduction) |

The board wraps around: a cell leaving one edge comes back from the opposite one.

## Quick start

Requires Python 3 with NumPy and Matplotlib. Saving GIFs uses Pillow, which Matplotlib installs.

```bash
pip install numpy matplotlib
python game.py
```

## Patterns

<table>
<tr>
<td align="center"><img src="assets/glider.gif" alt="A glider crossing the board diagonally" width="400"><br><b>Glider</b>: moves one cell diagonally every 4 generations<br><code>python game.py --pattern glider --width 32 --height 16</code></td>
<td align="center"><img src="assets/pulsar.gif" alt="A pulsar oscillating" width="400"><br><b>Pulsar</b>: repeats every 3 generations<br><code>python game.py --pattern pulsar --width 32 --height 18</code></td>
</tr>
<tr>
<td colspan="2" align="center"><img src="assets/gosper-gun.gif" alt="A Gosper glider gun emitting gliders" width="800"><br><b>Gosper glider gun</b>: fires a new glider every 30 generations<br><code>python game.py --pattern gosper-gun --width 72 --height 40</code></td>
</tr>
</table>

Because the board wraps around, the gun's gliders eventually come back and destroy it. A larger board delays this.

## Options

| Option | Default | Description |
|---|---|---|
| `--width`, `--height` | `200`, `100` | Board size in cells |
| `--pattern` | `random` | `random`, `glider`, `pulsar` or `gosper-gun` |
| `--density` | `0.2` | Probability of a cell starting alive (random boards) |
| `--seed` | none | Makes a random board reproducible |
| `--interval` | `100` | Milliseconds between generations |
| `--save FILE.gif` | none | Write a GIF instead of opening a window |
| `--frames` | `200` | Generations to write with `--save` |
| `--dpi` | `50` | GIF resolution with `--save` (`50` = 960×540) |

For example, this recreates the animation at the top:

```bash
python game.py --seed 7 --width 160 --height 90 --frames 120 --dpi 42 --save assets/soup.gif
```

## Colors

Live cells take their color from Matplotlib's `inferno` colormap: dark purple for isolated cells, through red and orange, to yellow for the most crowded ones. Dead cells are not drawn.

## Performance

Median times on a 200×100 board, compared with the first version of this project:

| | First version | Current |
|---|---|---|
| Compute one generation | 0.15 ms | 0.035 ms |
| Compute and draw one frame | 235 ms | 28 ms |
| Frame rate in the window (10 fps requested) | 3.1 fps | 9.9 fps |

Measured with Python 3.12, NumPy 1.26 and Matplotlib 3.6 on one Linux machine. The first two rows were measured without a window. What changed:

- Neighbors are counted once per generation, and the count is used for both the rules and the colors.
- Colors are computed for all live cells at once, instead of one cell at a time.
- A single scatter plot is updated in place, instead of being recreated for every frame.

## Tests

```bash
pip install pytest
python -m pytest
```
