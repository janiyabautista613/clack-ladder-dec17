# SPDX-License-Identifier: MIT
"""Clack Ladder: High-Clack Machines.

Reads the single ``<id>.in`` file in the input directory (``n=<level>`` and
``target=<clacks>`` lines) and writes ``<id>.out`` in the output directory:
one JSON object ``{"order": [...], "pos": [...], "vel": [...]}`` describing
a level-n machine -- masses from the wall outward, strictly increasing
positions, and integer velocities.

The machines below were found offline by simulated annealing over the mass
order, log-spaced position gaps, and velocities, using a long-double
event-driven simulator of the elastic-collision dynamics, then rounded to
integers and verified with exact integer arithmetic (the clack count in each
comment is the exact count of the machine as written).  Levels 7-16 meet or
beat the best counts make.fun published for this bounty; levels 4-6 reach
about 95% of them.  A precomputed table keeps every run deterministic and
far inside the 1.3-second limit: the program itself does no search.
"""

import os

# level -> (order, pos, vel); exact clack count in the trailing comment.
MACHINES = {
    1: ([1], [1], [-1]),  # 1 clack
    2: ([1, 2], [1, 1000000000000], [-90543120403, -1000000000000]),  # 6 clacks
    3: ([1, 2, 3], [1, 78757, 900000000000000000], [-126702295, -39278119648, -500000000000]),  # 16 clacks
    4: ([2, 1, 4, 3], [5673605990, 6208427688, 6227004887, 1000000000000], [-19187335781, -21126011643, -22964595484, -1000000000000]),  # 36 clacks
    5: ([1, 3, 2, 4, 5], [9542862366, 9550086739, 65437269087, 4041820860723, 1000000000000000], [-569532390, -521404517772858, -1488748108524677, -10899920175262016, -987654321098765440]),  # 68 clacks
    6: ([1, 3, 4, 2, 5, 6], [6, 2583, 43262, 278857, 421780023, 1000000000000], [-8267375, -7659804, -58189882, -225260248, -1657283044, -1000000000000]),  # 116 clacks
    7: ([3, 1, 7, 2, 5, 6, 4], [2, 3, 1235254, 16387877, 975901677, 360242125314, 900000000000000000], [-4, -2047, -309917, -3714521, -192096126, -17185807579, -1000000000000]),  # 212 clacks
    8: ([3, 1, 7, 2, 5, 4, 6, 8], [54, 2190, 95360, 3328543, 74860010, 106317847801, 6652333445019, 1000000000000000], [-1477584, 209059, -50542964, -205881832, -997222724, -1506351341, -16875232398, -1000000000000]),  # 313 clacks
    9: ([1, 3, 9, 2, 7, 4, 8, 5, 6], [50, 76, 3515, 42436, 1566853, 46176645, 46256899, 10082817205115, 1000000000000000], [-80368, 13685, -923343, -4110898, -8541298, -6164621, -16666040, -11622124338, -1000000000000]),  # 378 clacks
    10: ([1, 3, 9, 2, 6, 7, 4, 8, 5, 10], [35, 100, 799, 38413, 38743, 39065, 14278867, 14286548, 1452303100, 1000000000000], [-5990, 827139, -591557, 3313944, -8844042, 196384, -33523677, -60168508, -1801134876, -1000000000000]),  # 502 clacks
    11: ([3, 1, 2, 7, 8, 9, 5, 11, 4, 10, 6], [750, 752, 1428, 1629, 26936, 26937, 5028488, 5028573, 310814773, 2954149441, 1000000000000], [83374453, 8962201, -180435450, -45082240, -1370644398, -28164610, -51332342, -3777001925, -24141702002, -113256802900, -1000000000000]),  # 607 clacks
    12: ([2, 1, 10, 3, 8, 9, 6, 5, 7, 11, 4, 12], [9718, 9732, 9733, 35118, 4861916, 221361465, 311257580, 4866885244, 956840752084, 956840928356, 999999991716456, 1000000000000000], [382128546, 1141450310, -79357946, -1430976018, -547818306, -730995999, -2557068709, -2134997585, -13176223722, -7780656116, -757306534216, -1000000000000]),  # 630 clacks
    13: ([5, 1, 8, 4, 3, 13, 2, 7, 10, 6, 11, 9, 12], [23, 53, 960, 4935, 132484, 132523, 2235865, 2235867, 128773222, 2031797426, 18404863768, 29377078129, 1000000000000], [-207193274, -902386096, -1266652084, -1507756223, -3708584392, -6975237448, 245961875, -35793075013, -54980427985, -54661759489, -67502238546, -441586638765, -1000000000000]),  # 889 clacks
    14: ([5, 7, 3, 4, 1, 11, 2, 13, 6, 9, 8, 12, 10, 14], [17592, 17842, 17846, 156413, 156542, 169291, 1379137, 1937246, 1937247, 10589670, 11486325, 504585537, 16515553033, 1000000000000], [20393329, 950469, 37117724, -167113735, -233373048, 3877562, -18155745, -636598999, 21435883, -848392915, -2114102378, -14663230038, -89069860154, -1000000000000]),  # 991 clacks
    15: ([4, 5, 7, 2, 1, 8, 11, 3, 12, 14, 6, 10, 15, 9, 13], [1, 24, 25, 133174, 140528, 3445777, 15495747, 204039965, 7363594808, 24270121250, 1328141800615, 171891480144316, 459221680084082, 30838685729244632, 899999999999999872], [446592, 1444492, 155600, -17211995, -9306181, -18039147, -29144078, -83046820, -777151730, -1675727310, -5472600492, -39923662, -36867149660, -214832869354, -1000000000000]),  # 1141 clacks
    16: ([10, 9, 6, 8, 1, 16, 4, 3, 5, 12, 2, 7, 14, 13, 15, 11], [1, 46, 204, 205, 780866, 780869, 780874, 4710206, 4714697, 4739712, 449227817, 8045902368, 8045902374, 29484920078, 29484921859, 1000000000000], [1893311582, 266634237, -541850936, -1311400272, 1950237469, -465987201, -4490654344, 272931330, -3979975464, -3162157113, -26895232474, -25507410681, -49683201442, -86712192142, -77428970388, -1000000000000]),  # 1130 clacks
}


def machine_for(n):
    """Return (order, pos, vel) for level n."""
    if n in MACHINES:
        return MACHINES[n]
    # Outside the graded range (1..16): masses outward, outermost incoming.
    order = list(range(1, n + 1))
    pos = [2 * i + 1 for i in range(n)]
    vel = [0] * (n - 1) + [-1000]
    return order, pos, vel


def render(n):
    order, pos, vel = machine_for(n)
    fmt = lambda xs: "[" + ",".join(str(x) for x in xs) + "]"
    return '{"order":%s,"pos":%s,"vel":%s}\n' % (fmt(order), fmt(pos), fmt(vel))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    if not names:
        return
    name = names[0]
    level = None
    with open(os.path.join(in_dir, name), "r", encoding="utf-8") as fh:
        for line in fh:
            key, sep, value = line.strip().partition("=")
            if sep and key == "n":
                level = int(value)
    if level is None or level < 1:
        level = 1
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as fh:
        fh.write(render(level))


if __name__ == "__main__":
    main()
