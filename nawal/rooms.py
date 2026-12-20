# ---------- ROOMS (preset layouts) ----------
# # wall, S start, E exit, a b c keys, A B C doors (a opens A ...)


rooms = {
    "open room": [
        "S.......",
        "........",
        "........",
        ".......E",
    ],
    "obstacles": [
        "S..#....",
        ".#.#.##.",
        ".#...#..",
        ".####.#.",
        "......#E",
    ],
    "weighted terrain": [
        "S~~~~~~~~E",
        ".gggggggg.",
        ".wwwwwwww.",
        "..........",
    ],
    "keys and doors": [
        "S.a.#...",
        "...##.#.",
        ".....A..",
        "#######.",
        "......#.",
        "......#E",
    ],
    "maze": [
        "S..#.......",
        "##.#.#####.",
        "....##.....",
        ".#####.####",
        "....a#.....",
        "####.#####.",
        "....ggg..#.",
        "########.#.",
        ".........AE",
    ],
    "unsolvable": [
        "S...#...",
        "....#.#.",
        "....#.#E",
        "....###.",
    ],
}


def blank_room(rows, cols):
    grid = [["."] * cols for i in range(rows)]
    grid[0][0] = "S"
    grid[rows - 1][cols - 1] = "E"
    return ["".join(row) for row in grid]
