from collections import defaultdict

from util import AOC, INTS


def partn(data, max):
    freqs = defaultdict(int)
    for n in data:
        freqs[n] += 1
    max3 = [kv[0] for kv in sorted(freqs.items(), key=lambda kv: kv[1], reverse=max)[0:3]]
    return max3[0] * max3[1] * max3[2]


def part1(data):
    return partn(data, True)


def part2(data):
    return partn(data, False)


if __name__ == "__main__":
    aoc = AOC(1, transform=INTS)
    aoc.solve(part1, part2, t1=186276, t2=193050, copy=True)
