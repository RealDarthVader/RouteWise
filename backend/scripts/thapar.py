"""Trace the supplied 720 × 1584 campus diagram in its original pixel coordinates."""

from itertools import pairwise
from math import dist

from backend.dataset import DATA, save
from backend.graph import Edge, Node, RoadGraph

# Approximate road distance supplied by the student, from gate to auditorium.
REFERENCE = [(73, 1286), (73, 1166), (73, 1062), (72, 1034)]
METRES_PER_PIXEL = 300 / sum(dist(a, b) for a, b in pairwise(REFERENCE))

# ID, road position, name and optional building centre for click selection.
# Bends are plain coordinate pairs and do not create extra search hops.
ROADS = {
    "Main Entrance Road": [
        ("main_gate", 73, 1286, "Main Entrance", 79, 1350),
        ("parking_turn", 73, 1166),
        ("audi_turn", 73, 1062),
        ("auditorium", 72, 1034, "Main Auditorium", 105, 1030),
        ("market_turn", 72, 994),
        ("park_south", 72, 852),
        ("hostel_q", 72, 780, "Hostel Q", 145, 778),
        ("hostel_pg1", 72, 728, "Hostel PG 1", 145, 726),
        ("hostel_pg2", 72, 675, "Hostel PG 2", 145, 675),
        ("west_cross", 72, 630),
        ("hostel_a", 72, 578, "Hostel A · Agira Hall", 138, 575),
        ("a_turn", 72, 532),
        ("hostel_b", 72, 491, "Hostel B · Amritam Hall", 139, 490),
        ("o_turn", 72, 447),
        ("hostel_o", 72, 402, "Hostel O · Vyom Hall", 138, 404),
        ("c_turn", 72, 358),
        ("hostel_c", 72, 316, "Hostel C · Prithvi Hall", 139, 313),
        ("hostel_d", 72, 225, "Hostel D · Neeraj Hall", 137, 223),
        (72, 170),
        (75, 158),
        (84, 153),
        ("north_bend", 109, 153),
    ],
    "Hostel Loop": [
        "north_bend",
        (287, 153),
        (300, 156),
        (304, 164),
        ("hostel_m", 304, 239, "Hostel M · Anantam Hall", 226, 294),
        ("faculty_turn", 304, 286),
        ("smv", 304, 404, "Shiv Mandir", 260, 404),
        ("hostel_cross", 304, 447),
        ("hostel_j", 304, 499, "Hostel J · Tejas Hall", 225, 499),
        ("hostel_h", 304, 577, "Hostel H · Vyan Hall", 225, 577),
        ("centre", 305, 630),
    ],
    "Hostel Lane": [
        "c_turn",
        (175, 358),
        ("gurudwara", 175, 402, "Gurudwara", 202, 403),
        ("hostel_inner", 175, 447),
        ("a_inner", 175, 532),
        ("hostel_exit", 175, 630),
    ],
    "Agira Lane": ["a_turn", "a_inner"],
    "Vyom Lane": ["o_turn", "hostel_inner", "hostel_cross"],
    "Sports Road": [
        "west_cross",
        "hostel_exit",
        ("central_park", 234, 630, "Central Park", 234, 700),
        "centre",
        ("swimming_pool", 342, 630, "Swimming Pool", 360, 702),
        ("sports_complex", 398, 630, "Sports Complex", 422, 689),
        ("tennis", 430, 630, "Tennis Court", 430, 590),
        ("sports_turn", 464, 630),
        ("field_turn", 494, 630),
        ("cricket", 544, 630, "Cricket Field", 511, 546),
        ("k_turn", 576, 630),
        ("hostel_k", 623, 630, "Hostel K · Ambaram Hall", 625, 560),
        ("east_cross", 670, 630),
    ],
    "Academic Road": [
        "centre",
        ("hostel_g", 305, 738, "Hostel G · Vasudha Hall", 338, 780),
        ("kiwi", 305, 765, "Kravings", 282, 766),
        ("park_turn", 305, 805),
        ("vasudha", 305, 822, "Vasudha Hall", 375, 809),
        ("hostel_n", 305, 870, "Hostel N · Ananta Hall", 340, 871),
        ("e_turn", 305, 904),
        ("lp101", 305, 930, "LP 101–103", 327, 929),
        ("lt", 305, 965, "Lecture Theatre (LT)", 372, 967),
        ("academic_cross", 305, 993),
        ("library", 305, 1025, "Library", 330, 1009),
        ("d_block", 305, 1052, "D Block", 283, 1036),
        ("mechanical", 305, 1126, "Mechanical Workshop", 331, 1125),
        ("electrical", 305, 1246, "Electrical building", 344, 1244),
        ("gate_cross", 305, 1277),
    ],
    "Gate Road": [
        "parking_turn",
        ("parking_split", 85, 1166),
        (117, 1166),
        (128, 1173),
        (131, 1262),
        (136, 1273),
        ("south_bend", 148, 1277),
        "gate_cross",
        ("tslas_gate", 437, 1278, "TSLAS Gate", 461, 1336),
        ("tslas", 516, 1278, "TSLAS", 491, 1190),
        ("east_bend", 573, 1278),
    ],
    "Health Centre Road": [
        "east_bend",
        (573, 1083),
        ("staff_turn", 554, 1065),
        (531, 1048),
        ("workshop_turn", 503, 1024),
        (483, 992),
        ("health_centre", 469, 954, "Health Centre", 516, 959),
        ("cs_block", 465, 928, "CS Block", 428, 962),
        ("btech", 460, 898, "TIFAC Core", 495, 887),
        ("hostel_i", 454, 873, "Hostel I · Ira Hall", 421, 874),
        ("staff_cross", 454, 850),
        ("ira_turn", 455, 822),
        ("poly_turn", 465, 735),
        "sports_turn",
    ],
    "Vasudha Lane": [
        "vasudha",
        ("hostel_e", 402, 822, "Hostel E · Vasudha Hall", 409, 778),
        "ira_turn",
    ],
    "Workshop Link": [
        "workshop_turn",
        ("venture_lab", 470, 1027, "Venture Lab", 478, 1087),
        ("lp110", 434, 1027, "LP 110–111", 424, 1033),
    ],
    "Staff Lane": [
        "staff_cross",
        ("staff_inner", 526, 850),
        ("quarters", 591, 850, "Staff Quarters", 560, 909),
        (604, 909),
        (610, 1020),
        "staff_turn",
    ],
    "Quarters Link": ["staff_inner", ("staff_top", 526, 736)],
    "Viyat Lane": ["quarters", (583, 800), ("l_turn", 583, 736)],
    "Polytechnic Road": [
        "poly_turn",
        "staff_top",
        "l_turn",
        ("hostel_l", 623, 736, "Hostel L · Viyat Hall", 631, 784),
        ("poly_gate", 663, 736, "Polytechnic Gate", 687, 793),
    ],
    "East Road": [
        ("polytechnic", 661, 805, "Polytechnic College", 641, 891),
        "poly_gate",
        "east_cross",
        ("east_track", 680, 391),
        ("east_corner", 685, 286),
    ],
    "Faculty Road": [
        "east_corner",
        ("faculty_housing", 532, 286, "Faculty residences", 476, 232),
        ("track", 395, 286, "Synthetic Track", 397, 340),
        "faculty_turn",
    ],
    "Cricket Loop": [
        "field_turn",
        (518, 620),
        (546, 603),
        (563, 583),
        ("pitch", 570, 557),
        (568, 532),
        (561, 510),
        (545, 493),
        (518, 481),
        ("oat", 439, 461, "Open Air Theatre (OAT)", 394, 434),
    ],
    "Cricket Link": ["pitch", (575, 540), "k_turn"],
    "Campus Market": [
        "market_turn",
        ("atm", 145, 994, "Shop & ATM", 169, 970),
        ("canteen_turn", 204, 994),
        ("b_turn", 215, 994),
        ("c_turn_academic", 272, 993),
        "academic_cross",
    ],
    "Canteen Lane": [
        "canteen_turn",
        ("canteen", 204, 956, "Canteen", 200, 915),
        ("g_block", 230, 956, "G Block", 252, 949),
        ("tan", 230, 904, "TAN", 259, 878),
        ("park_inner", 230, 794),
        "park_turn",
    ],
    "Park Lane": [
        "park_south",
        (161, 858),
        (178, 853),
        (186, 838),
        (190, 772),
        (221, 773),
        "park_inner",
    ],
    "Hostel F Lane": ["tan", ("hostel_f", 273, 904, "Hostel F", 266, 837), "e_turn"],
    "Parking Lane": [
        "parking_split",
        ("parking_inner", 113, 1130),
        ("parking", 154, 1151, "Parking", 180, 1152),
    ],
    "Auditorium Lane": [
        "audi_turn",
        ("audi_inner", 113, 1062),
        "parking_inner",
    ],
    "Academic Lane": [
        "atm",
        ("clp", 145, 1062, "CLP", 173, 1041),
        "audi_inner",
    ],
    "B Block Lane": [
        "b_turn",
        ("b_block", 215, 1061, "B Block", 217, 1048),
        ("directorate", 215, 1092, "Directorate", 179, 1099),
        ("e_block", 215, 1124, "E Block", 237, 1143),
    ],
    "C Block Lane": [
        "c_turn_academic",
        (272, 1040),
        ("c_block", 253, 1040, "C Block", 253, 1040),
        ("cf_cross", 253, 1092),
    ],
    "F Block Lane": [
        "directorate",
        "cf_cross",
        ("f_block", 253, 1124, "F Block access", 273, 1144),
    ],
}


def generate():
    """Reuse junction IDs across roads. Only named points become destinations."""
    graph = RoadGraph()
    targets = {}

    def project(x, y):
        return ((y - 122) * METRES_PER_PIXEL, (720 - x) * METRES_PER_PIXEL)

    for name, line in ROADS.items():
        previous = None
        points = []
        for entry in line:
            if isinstance(entry, str):
                node = graph.nodes[entry]
            elif len(entry) == 2:
                points.append(project(*entry))
                continue
            else:
                key, x, y, *label = entry
                node = Node(
                    key,
                    label[0] if label else key.replace("_", " ").title(),
                    *project(x, y),
                    "place" if label else "junction",
                )
                graph.add_node(node)
                if label:
                    targets[key] = project(*label[1:])
            points.append((node.x, node.y))
            if previous:
                length = sum(dist(a, b) for a, b in pairwise(points))
                graph.add_edge(
                    Edge(
                        f"{previous}-{node.id}",
                        previous,
                        node.id,
                        length,
                        name,
                        geometry=points,
                    )
                )
            previous = node.id
            points = points[-1:]
    return graph, targets


if __name__ == "__main__":
    graph, targets = generate()
    save(
        graph,
        "Thapar Campus",
        DATA / "thapar.json",
        diagram={"scale": METRES_PER_PIXEL, "targets": targets},
    )
