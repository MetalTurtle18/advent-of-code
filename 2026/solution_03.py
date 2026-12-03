from util import AOC, GRID


def part1(data):
    count = 0
    for i, row in enumerate(data):
        for top_start in range(len(row)):
            for top_end in range(top_start + 1, len(row)):
                if row[top_start] == '#' and row[top_end] == '#':
                    potential_bottom = i + top_end - top_start
                    if potential_bottom < len(data) and data[potential_bottom][top_start] == '#' and data[potential_bottom][top_end] == '#':
                            count += 1
    return count


def part2(data):
    return data[0]


if __name__ == "__main__":
    aoc = AOC(3, GRID)
    aoc.solve(part1, t1=2)
