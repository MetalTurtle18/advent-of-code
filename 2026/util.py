import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator, Sequence
from copy import deepcopy
from pathlib import Path
from typing import Any

YEAR = 2026
BASE_DIR = Path(__file__).resolve().parent
USER_AGENT = "https://github.com/MetalTurtle18/advent-of-code (personal-aoc-script)"

DIRS4: tuple[tuple[int, int], ...] = ((-1, 0), (0, 1), (1, 0), (0, -1))
DIRS8: tuple[tuple[int, int], ...] = (
    (-1, -1),
    (-1, 0),
    (-1, 1),
    (0, -1),
    (0, 1),
    (1, -1),
    (1, 0),
    (1, 1),
)

_UNSET = object()


def RAW(s: str) -> str:
    return s


def LINES(s: str) -> list[str]:
    return s.split("\n") if s else []


def INTS(s: str) -> list[int]:
    return [int(x) for x in s.split("\n")] if s else []


def ALL_INTS(s: str) -> list[int]:
    return [int(x) for x in re.findall(r"-?\d+", s)]


def LINE_INTS(s: str) -> list[list[int]]:
    return [ALL_INTS(line) for line in s.split("\n")] if s else []


def CSV(s: str) -> list[str]:
    return s.split(",") if s else []


def SECTIONS(s: str) -> list[str]:
    return s.split("\n\n") if s else []


def SECTION_LINES(s: str) -> list[list[str]]:
    return [sec.split("\n") for sec in s.split("\n\n")] if s else []


def GRID(s: str) -> list[list[str]]:
    return [list(line) for line in s.split("\n")] if s else []


def in_bounds(r: int, c: int, grid: Sequence[Sequence[Any]]) -> bool:
    return 0 <= r < len(grid) and 0 <= c < len(grid[r])


def neighbors4(
    r: int, c: int, grid: Sequence[Sequence[Any]]
) -> Iterator[tuple[int, int]]:
    for dr, dc in DIRS4:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc, grid):
            yield nr, nc


def neighbors8(
    r: int, c: int, grid: Sequence[Sequence[Any]]
) -> Iterator[tuple[int, int]]:
    for dr, dc in DIRS8:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc, grid):
            yield nr, nc


def get_session_cookie() -> str | None:
    if token := os.environ.get("AOC_SESSION"):
        return token.strip()
    for env_path in (BASE_DIR / ".env", BASE_DIR.parent / ".env"):
        if env_path.is_file():
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if line.startswith("AOC_SESSION="):
                    return line.split("=", 1)[1].strip().strip("\"'")
    return None


def fetch_input(day: int, dest: Path, year: int = YEAR, *, quiet: bool = False) -> bool:
    session = get_session_cookie()
    if not session:
        return False
    url = f"https://adventofcode.com/{year}/day/{day}/input"
    req = urllib.request.Request(
        url,
        headers={
            "Cookie": f"session={session}",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            dest.write_bytes(resp.read())
        return True
    except (urllib.error.URLError, TimeoutError) as e:
        if not quiet:
            print(f"Warning: could not fetch input ({e}); created empty input.txt")
        return False


class AOC:
    def __init__(self, day: int, transform: Callable[[str], Any] | None = None):
        if transform is None:
            transform = LINES
        day_dir = BASE_DIR / f"day_{day:02}"
        input_path = day_dir / "input.txt"
        test_path = day_dir / "test.txt"

        if input_path.read_text() == "":
            fetch_input(day, input_path, quiet=True)

        raw_input = input_path.read_text().rstrip("\n")
        raw_test = test_path.read_text().rstrip("\n")

        self.has_input = bool(raw_input)
        self.has_test = bool(raw_test)
        self.puzzle_input = transform(raw_input)
        self.test_input = transform(raw_test)

    def _eval(
        self,
        data: Any,
        p1: Callable[[Any], Any] | None = None,
        p2: Callable[[Any], Any] | None = None,
    ) -> tuple[Any, Any] | None:
        if p1 is None and p2 is None:
            return None
        return (
            p1(deepcopy(data)) if p1 is not None else None,
            p2(deepcopy(data)) if p2 is not None else None,
        )

    def test(
        self,
        p1: Callable[[Any], Any] | None = None,
        p2: Callable[[Any], Any] | None = None,
    ) -> tuple[Any, Any] | None:
        return self._eval(self.test_input, p1, p2)

    def run(
        self,
        p1: Callable[[Any], Any] | None = None,
        p2: Callable[[Any], Any] | None = None,
    ) -> tuple[Any, Any] | None:
        return self._eval(self.puzzle_input, p1, p2)

    def solve(
        self,
        p1: Callable[[Any], Any] | None = None,
        p2: Callable[[Any], Any] | None = None,
        *,
        t1: Any = _UNSET,
        t2: Any = _UNSET,
        copy: bool = False,
    ) -> None:
        last_real: Any = None
        for label, fn, expected in (("Part 1", p1, t1), ("Part 2", p2, t2)):
            if fn is None:
                continue

            if not self.has_test:
                print(f"{label} test: (skipped - empty test.txt)")
            else:
                start = time.perf_counter()
                test_ans = fn(deepcopy(self.test_input))
                test_ms = (time.perf_counter() - start) * 1000
                if expected is not _UNSET:
                    if test_ans != expected:
                        print(
                            f"{label} test: FAIL (expected {expected!r}, got {test_ans!r}) ({test_ms:.2f} ms)"
                        )
                        continue
                    print(f"{label} test: PASS {test_ans!r} ({test_ms:.2f} ms)")
                else:
                    print(f"{label} test: {test_ans!r} ({test_ms:.2f} ms)")

            if not self.has_input:
                print(f"{label} real: (skipped - empty input.txt)")
                continue

            start = time.perf_counter()
            real_ans = fn(deepcopy(self.puzzle_input))
            real_ms = (time.perf_counter() - start) * 1000
            print(f"{label} real: {real_ans!r} ({real_ms:.2f} ms)")
            if real_ans is not None:
                last_real = real_ans

        if copy and last_real is not None:
            res = subprocess.run(
                ["pbcopy"],
                input=str(last_real),
                text=True,
                check=False,
            )
            if res.returncode == 0:
                print(f"Copied to clipboard: {last_real!r}")
