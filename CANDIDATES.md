# Candidates — sliced benchmarks (eval-frameworks: slice, don't aggregate)

Local Python 3.12, in-process best-of-reps, ms per maze. Slices generated
to mirror the hidden-test kinds in RULES.txt (open, random walls, pillars,
serpentine corridor, perfect maze, wall line / no path, dense), plus the
6 public practice mazes. Reference in RULES: plain deque BFS 1.75 s CPU
over the 10 hidden tests; bidirectional padded BFS 1.62 s; bitset BFS
0.97 s on the other tests but past the 1.9 s cap on long corridors.

| slice | uni cell | bi cell | uni bit | hybrid (final) |
|---|---|---|---|---|
| open 500x600 | 76.9 | 84.5 | 51.0 | 51.8 |
| random 12% 500x600 | 69.9 | 77.0 | 51.5 | 52.6 |
| pillars 500x600 | 59.9 | 66.1 | 50.8 | 51.9 |
| serpentine 3-wide | 68.8 | 77.9 | ~3700 (bi) | 77.0 (abort→cell) |
| perfect 401x401 | 8.6 | 15.7 | 447 (bi) | 10.2 (dense→cell) |
| wall line, no path | 38.7 | 84.9 | 33.5 | 34.2 |
| enclosed E, random 25% | 61.4 | 0.3 | 52.7 | 0.0 (E precheck) |
| practice maze 4 (85k, 15% walls) | 19.4 | 20.4 | 8.5 | 9.6 |
| practice maze 5 (164k, 49% walls) | 23.5 | 16.6 | 31.7 | 25.3 (dense→cell) |
| practice maze 3 (perfect-like) | 2.1 | 2.6 | 10.1 | 2.2 |

Decisions:
- Bitset BFS with an `avail` mask (expand & avail, avail ^= frontier)
  beats the visited-mask form 78→51 ms on open grids; bidirectional
  bitset gains nothing on reachable mazes (same total expansions, extra
  crossing AND per level), so unidirectional bitset + bounded E-region
  precheck covers the enclosed-exit case instead.
- Abort bitset → cell when the frontier is still <12 cells at level
  64–256 (corridor) or the level estimate at level 192–320 exceeds
  3000 (twisty); both checks were calibrated after two bugs were caught
  by the slices (operator precedence made the check run every level;
  a shrinking frontier near the goal / on no-path mazes must not abort).
- Dense (≥43% walls) and small (<6000 bytes) mazes go straight to the
  unrolled-neighbour cell BFS; bidirectional cell BFS was slower on
  most slices (per-cell side branch) and only won practice maze 5.
- Correctness: 3/3 public examples byte-identical (stdin and env-dir
  modes); 3060 randomized mazes (1xN..160x160, wall shares 0–60%)
  match a brute-force BFS exactly.
