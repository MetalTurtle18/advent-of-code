# Advent of Code 2026 Tooling

Lightweight, zero-dependency Python utilities and scaffolding for Advent of Code 2026.

## Directory Layout

```text
2026/
├── new_day.py                  # Scaffolds day_XX/ and solution_XX.py (and fetches input)
├── util.py                     # Input transforms, grid helpers, and AOC runner
├── template/
│   ├── input.txt
│   ├── test.txt
│   └── solution.py.template
├── day_01/
│   ├── input.txt               # Git-ignored puzzle input
│   └── test.txt                # Git-ignored sample input
└── solution_01.py
```

---

## Daily Workflow

### 1. Create a new day
Run from either the repository root or inside `2026/`:

```bash
python3 2026/new_day.py 2        # Scaffold day 02 directly
python3 2026/new_day.py          # Interactive prompt (defaults to today's Dec day)
```

This will:
- Create `2026/day_02/input.txt`, `2026/day_02/test.txt`, and `2026/solution_02.py`.
- Refuse to overwrite if `day_02/` or `solution_02.py` already exists.
- Automatically download `input.txt` if `AOC_SESSION` is configured (see [Session Cookie Setup](#session-cookie-setup)).
- Stage `solution_02.py` with `git add`.

If you scaffolded a day before midnight unlock, fetch the input later without touching your solution file:

```bash
python3 2026/new_day.py --fetch 2
```

### 2. Solve and run
Paste the puzzle's sample into `day_XX/test.txt`, then run your solution from any working directory:

```bash
python3 2026/solution_02.py
```

---

## `AOC` Runner (`util.py`)

```python
from util import AOC, LINES

aoc = AOC(2)                 # Defaults to transform=LINES
aoc = AOC(2, transform=INTS) # Or pass any transform function
```

### Features
- **CWD-independent paths**: Always loads `2026/day_XX/input.txt` and `test.txt` relative to `util.py`, regardless of where you invoke `python3`.
- **Automatic trailing-newline strip**: Strips trailing `\n` on load (without stripping leading indentation/spaces).
- **Lazy input fetch**: If `input.txt` is empty (0 bytes) and `AOC_SESSION` is configured, `AOC(...)` downloads and caches it once.
- **Mutation isolation (`deepcopy`)**: Each call to `part1` / `part2` receives its own deep copy of the parsed data, so mutating lists or grids in `part1` never corrupts `part2`.

### `aoc.solve(...)`

```python
aoc.solve(part1, part2)
```

Options:
- **Test assertions (`t1`, `t2`)**: Verify the sample output before running on the real input. If the test fails, `solve` prints `FAIL (expected ..., got ...)` and skips running that part on `input.txt`.
  ```python
  aoc.solve(part1, part2, t1=42, t2=108)
  ```
- **Clipboard copy (`copy=True`)**: Copies the last non-`None` real answer to the macOS clipboard via `pbcopy`.
  ```python
  aoc.solve(part1, part2, t1=42, copy=True)
  ```
- **Empty-file safe**: Skips `test.txt` or `input.txt` gracefully if empty instead of crashing.
- **Timing**: Prints execution time in milliseconds for every test and real run.

### Legacy tuple methods
If you just want `(part1_result, part2_result)` tuples without formatted printing:

```python
print(aoc.test(part1, part2))
print(aoc.run(part1, part2))
```

---

## Input Transforms (`util.py`)

Pass any of these as `AOC(day, transform=...)` (all return `[]` on an empty file except `RAW`, which returns `""`):

| Transform | Output Type | Description |
| :--- | :--- | :--- |
| `LINES` *(default)* | `list[str]` | Splits input on `\n`. |
| `INTS` | `list[int]` | Parses one integer per line. |
| `ALL_INTS` | `list[int]` | Extracts all signed integers across the entire input via regex (`-?\d+`). |
| `LINE_INTS` | `list[list[int]]` | Extracts all signed integers on each line (great for `12,34`, `10-20`, `p=0,4 v=-3,2`). |
| `CSV` | `list[str]` | Splits input on `,`. |
| `SECTIONS` | `list[str]` | Splits input on blank lines (`\n\n`). |
| `SECTION_LINES` | `list[list[str]]` | Splits on `\n\n`, then splits each section on `\n`. |
| `GRID` | `list[list[str]]` | Mutable 2D character grid (no string-slicing needed to update cells). |
| `RAW` | `str` | Raw input string (trailing `\n` stripped). |

---

## Grid & Neighbor Helpers (`util.py`)

Designed to work with both `LINES` (`list[str]`) and `GRID` (`list[list[str]]`), handling non-square or ragged grids safely:

- `DIRS4`: `((-1, 0), (0, 1), (1, 0), (0, -1))` (up, right, down, left)
- `DIRS8`: All 8 orthogonal + diagonal `(dr, dc)` offsets
- `in_bounds(r, c, grid) -> bool`
- `neighbors4(r, c, grid) -> Iterator[tuple[int, int]]`
- `neighbors8(r, c, grid) -> Iterator[tuple[int, int]]`

Example:

```python
from util import AOC, GRID, neighbors8

def part1(grid):
    count = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@":
                adj = sum(1 for nr, nc in neighbors8(r, c, grid) if grid[nr][nc] == "@")
                if adj < 4:
                    count += 1
    return count

if __name__ == "__main__":
    aoc = AOC(4, transform=GRID)
    aoc.solve(part1)
```

---

## Session Cookie Setup

To let `new_day.py` (and `AOC`) automatically download your personal `input.txt`:

1. Log in to [adventofcode.com](https://adventofcode.com).
2. Open browser DevTools (`Cmd+Opt+I`) -> **Application** (Chrome/Arc) or **Storage** (Firefox/Safari) -> **Cookies** -> `https://adventofcode.com`.
3. Copy the value of the `session` cookie.
4. Save it in one of these places:
   - A `.env` file in the repo root or `2026/.env` (already ignored by `.gitignore`):
     ```env
     AOC_SESSION=your_session_cookie_here
     ```
   - Or in `~/.zshrc`:
     ```zsh
     export AOC_SESSION="your_session_cookie_here"
     ```

**Notes:**
- Session cookies typically last ~30 days.
- Inputs are cached in `day_XX/input.txt` once downloaded so repeated script runs never hit Advent of Code servers.
