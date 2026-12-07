"""Generate and check a 377-element magma satisfying E677 and failing E255.

This is an AI-powered solution and has not yet been human-verified.
The verification below is computational.

Run with Python 3. Pass an optional filename to write the multiplication table.
Row y and column x contain y * x. The table labels are 0 through 376.
"""
import hashlib
import sys
from pathlib import Path

CYCLES = (
    (0, 27, 135, 33, 16, 22, 28, 56, 17, 88, 228, 11, 38),
    (39, 50, 230, 6, 49, 58, 78, 206, 211, 242, 252, 44),
    (5, 130, 263, 89),
)
PENTAGONS = (
    (0, 268, 77, 198, 213), (0, 240, 352, 64, 174),
    (0, 86, 275, 355, 12), (0, 181, 286, 357, 106),
    (0, 201, 297, 360, 167), (0, 65, 308, 368, 266),
    (0, 273, 319, 358, 259), (0, 87, 330, 376, 224),
    (0, 257, 341, 359, 157), (0, 179, 276, 250, 202),
    (0, 120, 280, 262, 145), (0, 61, 289, 42, 1),
    (0, 83, 293, 207, 272), (0, 156, 298, 182, 208),
    (0, 9, 300, 109, 216), (0, 19, 318, 116, 247),
    (0, 108, 314, 98, 146), (0, 48, 326, 197, 105),
    (0, 161, 325, 173, 35), (0, 92, 339, 122, 95),
    (0, 13, 336, 190, 172), (0, 4, 346, 175, 244),
    (0, 192, 350, 131, 183),
)


def main_label(s, v, w):
    return s % 11 + 11 * (v % 5) + 55 * (w % 5)


def shift(base, label):
    """Translate by base in Z/11 x Z/5 x Z/5, acting on all three sets."""
    s, v, w = base % 11, base // 11 % 5, base // 55
    if label < 275:
        return main_label(s + label % 11, v + label // 11 % 5, w + label // 55)
    if label < 352:
        layer, residue = divmod(label - 275, 11)
        return 275 + 11 * layer + (s + residue) % 11
    b, a = divmod(label - 352, 5)
    return 352 + (v + a) % 5 + 5 * ((w + b) % 5)


def build():
    table = [[-1] * 377 for _ in range(377)]

    def put(y, x, value):
        assert 0 <= value < 377 and table[y][x] == -1
        table[y][x] = value

    for base in range(275):
        for cycle in CYCLES:
            for d, e in zip(cycle, cycle[1:] + cycle[:1]):
                put(base, shift(base, d), shift(base, e))
        for k in range(1, 5):
            # The direction 99 is (0, 4, 1).
            d = main_label(0, 4*k, k)
            neg_d = main_label(0, -4*k, -k)
            put(base, shift(base, d), shift(base, neg_d))
        for pentagon in PENTAGONS:
            points = [shift(base, z) for z in pentagon]
            for i, y in enumerate(points):
                for j, x in enumerate(points):
                    if i != j:
                        put(y, x, points[(2*i - j) % 5])

    for y in range(275, 352):
        j, s = divmod(y - 275, 11)
        for x in range(275, 352):
            k, t = divmod(x - 275, 11)
            put(y, x, 275 + 11*((4*j + k) % 7) + (2*t - s) % 11)
    for y in range(352, 377):
        w, v = divmod(y - 352, 5)
        for x in range(352, 377):
            b, a = divmod(x - 352, 5)
            put(y, x, 352 + (2*v - a) % 5 + 5*((2*w - b) % 5))
    return table


def verify(table):
    points = range(377)
    assert all(set(row) == set(points) for row in table)
    for y in points:
        for x in points:
            u = table[y][x]
            v = table[u][y]
            w = table[x][v]
            assert table[y][w] == x, (y, x)
    bad = [x for x in points if table[table[table[x][x]][x]][x] != x]
    assert bad == list(range(275))
    assert (table[0][0], table[27][0], table[11][0]) == (27, 11, 50)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python with assertions enabled.")
    table = build()
    verify(table)
    data = "".join(" ".join(map(str, row)) + "\n" for row in table).encode("ascii")
    digest = hashlib.sha256(data).hexdigest()
    assert digest == "b19ebe34159e7744809ed4812fae52d0c69adffff3d00c03bfadd7839092e148"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(data)
    print("E677 holds on all 142129 ordered pairs. E255 fails at 0 through 274.")
    print("0*0 = 27, 27*0 = 11, 11*0 = 50. SHA-256:", digest)
