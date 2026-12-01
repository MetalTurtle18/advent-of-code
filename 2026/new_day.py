import argparse
import shutil
import subprocess
from datetime import datetime

from util import BASE_DIR, YEAR, fetch_input, get_session_cookie


def resolve_day(day_arg: int | None) -> int:
    if day_arg is not None:
        day = day_arg
    else:
        today = datetime.now()
        default_day = today.day if today.month == 12 and 1 <= today.day <= 25 else None
        prompt = (
            f"What day puzzle? [{default_day}] " if default_day else "What day puzzle? "
        )
        raw = input(prompt).strip()
        if not raw and default_day is not None:
            day = default_day
        else:
            day = int(raw)

    if not 1 <= day <= 25:
        raise SystemExit(f"Day must be between 1 and 25, got {day}")
    return day


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=f"Scaffold or fetch AoC {YEAR} day files."
    )
    parser.add_argument("day", nargs="?", type=int, help="Day number (1-25)")
    parser.add_argument(
        "-f",
        "--fetch",
        action="store_true",
        help="Fetch input.txt for an existing day without modifying solution files",
    )
    args = parser.parse_args()

    day = resolve_day(args.day)
    source_dir = BASE_DIR / "template"
    new_dir = BASE_DIR / f"day_{day:02}"
    new_solution = BASE_DIR / f"solution_{day:02}.py"
    input_path = new_dir / "input.txt"

    if args.fetch:
        if not new_dir.exists():
            raise SystemExit(
                f"{new_dir.name}/ does not exist; run without --fetch first."
            )
        if not get_session_cookie():
            raise SystemExit("AOC_SESSION is not set (env var or .env).")
        if fetch_input(day, input_path):
            print(f"Downloaded input for day {day:02}")
        else:
            raise SystemExit(f"Failed to download input for day {day:02}.")
        raise SystemExit(0)

    if new_dir.exists() or new_solution.exists():
        raise SystemExit(f"Day {day:02} already exists; refusing to overwrite.")

    new_dir.mkdir()
    shutil.copyfile(source_dir / "input.txt", input_path)
    shutil.copyfile(source_dir / "test.txt", new_dir / "test.txt")

    content = (source_dir / "solution.py.template").read_text()
    new_solution.write_text(content.replace("$DAY$", str(day)))

    if fetch_input(day, input_path):
        print(f"Downloaded input for day {day:02}")

    subprocess.run(["git", "add", str(new_solution)], cwd=BASE_DIR, check=False)
    print(f"Created {new_solution.name} and {new_dir.name}/")
