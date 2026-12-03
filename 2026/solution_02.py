from util import AOC, RAW


def part1(data):
    total = 0
    pos = 'r'
    wp = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
    for step in data:
        total += wp[step] - wp[pos] + (6 if wp[step] <= wp[pos] else 0)
        pos = step
    return total


def part2(data):
    return part1(''.join(sorted(data, key=lambda x: 'rvbgyo'.index(x))))


if __name__ == "__main__":
    aoc = AOC(2, transform=RAW)
    aoc.solve(part1, part2, t1=21, t2=33)
