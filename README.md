# Fastest Python Maze Shortest-Path Solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/bento14/maze-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/bento14/maze-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Reads the one `.in` file in `/input` (or `$MAKEFUN_INPUT_DIR`), which holds
one or more grid mazes separated by a blank line, and writes one answer per
maze to `/output/<id>.out`: the number of moves in a shortest 4-direction
path from `S` to `E`, or `-1` when no path exists.

Method (see CANDIDATES.md for the sliced benchmarks behind each choice):

- Large mazes first get a bounded BFS out of `E` (700 cells): a small exit
  region is settled exactly, either reaching `S` or proving `-1`.
- Open / random-wall mazes use a bitset BFS — the frontier is one Python
  int, one bit per cell (the newline column stays as a wall bit so rows
  never wrap), expanded with four shifts per level against an `avail`
  mask of unvisited open cells.
- Dense mazes (≥43% walls), small mazes, and bitset searches whose
  frontier stays tiny or whose estimated level count is too high fall
  back to a level-by-level cell BFS over a padded `bytearray` with
  unrolled neighbours, stopping as soon as `E` is found.

Python 3.13, standard library only. Run: `python3 -P -s main.py`
