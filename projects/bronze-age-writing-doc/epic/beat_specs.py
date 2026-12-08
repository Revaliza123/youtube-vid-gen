"""Beat specs for "The Bronze Age Writing No One Can Read" (History Unfolded standard v2).

Read by engine/build_epic.py. Every MAP, CARD and ARTEFACT beat is described here; PAINTING and
DIORAMA beats get their motion from the shot list and only appear here when they need more.

Artefact photos: `src` stays None until engine/fetch_artefacts.py finds an openly licensed photo
for `query` (it writes assets/artefacts/credits.json). Until then the renderer shows the
procedural stand-in in `render` (labelled "illustration" on screen) or a "photo pending" plate.
Everything marked rights="check" must be cleared before upload.
"""

from engine.build_epic import la, lb

# --------------------------------------------------------------------------- places (lon, lat)
KNOSSOS = (25.163, 35.298)
PHAISTOS = (24.814, 35.051)
HAGIA_TRIADA = (24.794, 35.059)
MALLIA = (25.492, 35.293)
ZAKROS = (26.262, 35.098)
GOURNIA = (25.791, 35.107)
PALAIKASTRO = (26.258, 35.198)
CHANIA = (24.018, 35.514)
ARCHANES = (25.161, 35.239)
AMNISOS = (25.205, 35.333)
TYLISSOS = (25.018, 35.300)
CANDIA = (25.134, 35.339)
PYLOS = (21.668, 37.027)
KEA = (24.330, 37.630)
THERA = (25.400, 36.350)
MELOS = (24.420, 36.690)
KYTHERA = (22.990, 36.260)
SAMOTHRACE = (25.530, 40.480)
MILETUS = (27.280, 37.530)
HARAPPA = (72.865, 30.628)
MOHENJO = (68.138, 27.329)
DHOLAVIRA = (70.214, 23.887)
LOTHAL = (72.249, 22.522)
INDUS_MOUTH = (67.6, 24.1)
OXFORD = (-1.258, 51.752)
LONDON = (-0.128, 51.507)
PICCADILLY = (-0.139, 51.509)
NEW_YORK = (-74.0, 40.71)
BROOKLYN = (-73.95, 40.65)
HATTUSA = (34.615, 40.020)
CHENNAI = (80.27, 13.08)
AGADE = (44.3, 33.1)
DILMUN = (50.55, 26.07)
MAGAN = (57.0, 22.6)
UGARIT = (35.78, 35.60)
ANATOLIA = (31.5, 38.6)

INDUS_AREA = [(66.6, 25.0), (67.4, 28.6), (68.8, 30.6), (70.3, 32.6), (72.6, 33.6), (74.9, 32.4), (76.6, 30.6), (77.6, 29.4),
              (76.9, 27.6), (74.6, 25.8), (73.6, 24.2), (72.9, 21.4), (70.8, 21.2), (69.2, 22.6), (68.3, 23.4)]
DRAVIDIAN = [(73.8, 16.4), (75.8, 18.2), (78.2, 18.8), (81.2, 18.4), (83.6, 18.6), (82.2, 16.4), (80.4, 14.6), (80.2, 12.6),
             (79.9, 10.4), (79.0, 9.0), (77.5, 8.0), (76.4, 9.4), (75.4, 11.6), (74.6, 13.6)]
TAMIL_NADU = [(76.3, 11.6), (77.0, 12.9), (78.5, 13.3), (80.35, 13.5), (80.3, 12.0), (79.85, 10.3), (79.0, 9.2), (77.55, 8.1),
              (77.1, 8.6), (77.2, 10.2)]

CRETE_SITES = [KNOSSOS, PHAISTOS, HAGIA_TRIADA, MALLIA, ZAKROS, GOURNIA, PALAIKASTRO, CHANIA, ARCHANES, TYLISSOS]
LINEAR_A_FINDS = [KNOSSOS, PHAISTOS, HAGIA_TRIADA, MALLIA, ZAKROS, GOURNIA, PALAIKASTRO, CHANIA, ARCHANES, KEA, THERA,
                  MELOS, KYTHERA, SAMOTHRACE, MILETUS, TYLISSOS]

CRETE_VIEW = (24.95, 35.2)
AEGEAN_VIEW = (25.6, 37.8)


def cam(*keys):
    return [{"t": t, "center": list(c), "span": s} for t, c, s in keys]


def P(x):
    return list(x)


def path(*pts):
    return [list(p) for p in pts]


# --------------------------------------------------------------------------- artefact helpers
LB_TABLET = {"kind": "tablet", "script": "linb", "lines": [lb("ko-no-so"), lb("a-mi-ni-so"), lb("tu-ri-so"), lb("pa-i-to")], "shape": "page", "tint": "warm"}
LA_TABLET = {"kind": "tablet", "script": "lina", "lines": [la("ka-u-de-ta"), la("re-za"), la("tu-ju-ma"), la("ku-ro")], "shape": "page", "tint": "warm"}
LA_TABLET_COLD = {**LA_TABLET, "tint": "cold"}


def photo(title, query, museum=None, render=None, rights="check", focus=None):
    img = {"src": None, "title": title, "query": query, "rights": rights}
    if museum:
        img["museum"] = museum
    if render:
        img["render"] = render
    if focus:
        img["focus"] = list(focus)
    return img


KNOSSOS_LB = photo("Linear B tablets, Knossos", "Linear B tablet Knossos", "Heraklion Archaeological Museum", LB_TABLET)
HT_LA = photo("Linear A tablet, Hagia Triada", "Linear A tablet Hagia Triada", "Heraklion Archaeological Museum", LA_TABLET)
UNICORN_SEAL = photo("Indus seal with one-horned bull", "Indus seal unicorn Mohenjo-daro", None,
                     {"kind": "seal", "animal": "bull", "signs": ["jar", "fish", "ii", "wheel", "cup"]})
PHAISTOS_DISC = photo("Phaistos Disc", "Phaistos Disc", "Heraklion Archaeological Museum", {"kind": "disc"})

# --------------------------------------------------------------------------- specs
SPECS = {
    # ============================== COLD OPEN ==============================
    "cold_open-001": {"map": {
        "camera": cam((0, (28.0, 36.5), 26), (0.85, KNOSSOS, 3.2), (1, KNOSSOS, 3.0)),
        "layers": [
            {"type": "label", "at": P((28.0, 34.2)), "text": "Mediterranean Sea", "style": "sea", "t": 0.0, "size": 34},
            {"type": "label", "at": P((24.6, 35.0)), "text": "Crete", "style": "region", "t": 0.2},
            {"type": "glow", "at": P(KNOSSOS), "t": 0.55, "color": "#d9b25f", "radius": 60},
            {"type": "pin", "at": P(KNOSSOS), "text": "Knossos", "t": 0.62},
        ]}},
    "cold_open-005": {"artefact": {"images": [KNOSSOS_LB], "move": "pan_right", "light": "raking"}},
    "cold_open-007": {"map": {
        "camera": cam((0, KNOSSOS, 4), (0.25, (35, 33), 30), (0.75, (55, 29), 52), (1, (62, 28), 48)),
        "layers": [
            {"type": "pin", "at": P(KNOSSOS), "text": "Knossos", "t": 0.0},
            {"type": "route", "path": path(KNOSSOS, (44, 31), MOHENJO), "t": 0.25, "t1": 0.8, "dashed": True, "label": "≈4,100 km", "curve": 0.06},
            {"type": "dots", "points": [{"at": P(HARAPPA), "text": "Harappa"}, {"at": P(MOHENJO), "text": "Mohenjo-daro", "dx": -40}], "t": 0.72, "stagger": 0.06, "color": "#5b7a3a", "labels": True},
        ]},
        "overlays": [{"kind": "DATE", "text": "Indus valley — 1924", "at": 0.7}]},
    "cold_open-009": {"artefact": {"images": [UNICORN_SEAL], "move": "push_in", "light": "raking"}},
    "cold_open-010": {"map": {
        "camera": cam((0, (48, 31), 46), (1, (48, 31), 60)),
        "layers": [
            {"type": "glow", "at": P(KNOSSOS), "t": 0.0, "color": "#e09a3a", "radius": 90, "pulse": True},
            {"type": "glow", "at": P(MOHENJO), "t": 0.1, "color": "#6fa04a", "radius": 120, "pulse": True},
            {"type": "route", "path": path(KNOSSOS, MOHENJO), "t": 0.15, "t1": 0.6, "color": "#d9b25f", "width": 2, "curve": 0.08},
            {"type": "icon", "icon": "tablet", "at": P((25.2, 37.6)), "t": 0.45},
            {"type": "icon", "icon": "seal", "at": P((69.5, 30.2)), "t": 0.55},
            {"type": "label", "at": P((25.0, 33.4)), "text": "Linear A", "style": "gold", "t": 0.5},
            {"type": "label", "at": P((68.5, 25.2)), "text": "Indus script", "style": "gold", "t": 0.6},
        ]}},
    "cold_open-011": {"artefact": {
        "images": [
            photo("Egyptian hieroglyphic relief", "Egyptian hieroglyphs relief"),
            photo("Babylonian cuneiform tablet", "Babylonian cuneiform clay tablet"),
            photo("Hittite cuneiform tablet", "Hittite cuneiform tablet Hattusa"),
        ], "move": "push_in", "light": "sweep"}},
    "cold_open-015": {"artefact": {
        "images": [
            photo("Linear B tablet", "Linear B tablet Knossos", None, LB_TABLET),
            photo("Linear A tablet", "Linear A tablet", None, LA_TABLET_COLD),
        ], "move": "drift", "light": "warm_to_cold"}},
    "cold_open-016": {"card": {"kind": "title", "title": "The Bronze Age Writing No One Can Read", "subtitle": "History Unfolded"}},

    # ============================== I ==============================
    "ch1-019": {"map": {
        "camera": cam((0, (12, 45), 34), (0.65, (14, 42), 34), (1, (24.9, 35.6), 9)),
        "layers": [
            {"type": "pin", "at": P(OXFORD), "text": "Oxford", "t": 0.0},
            {"type": "route", "path": path(OXFORD, (6, 44), (18, 39), KNOSSOS), "t": 0.1, "t1": 0.7, "traveller": "seal", "curve": 0.05},
            {"type": "pin", "at": P(KNOSSOS), "text": "Crete", "t": 0.7},
        ]}},
    "ch1-022": {"artefact": {"images": [photo("Bull-Leaping fresco, Knossos", "Bull-Leaping fresco Knossos", "Heraklion Archaeological Museum")], "move": "pan_right", "light": "raking"}},
    "ch1-023": {"map": {
        "camera": cam((0, CRETE_VIEW, 3.6), (1, CRETE_VIEW, 3.3)),
        "layers": [
            {"type": "label", "at": P((24.4, 35.65)), "text": "Crete", "style": "region", "t": 0.0},
            {"type": "dots", "t": 0.15, "stagger": 0.14, "color": "#c4822e", "labels": True, "points": [
                {"at": P(KNOSSOS), "text": "Knossos"}, {"at": P(PHAISTOS), "text": "Phaistos", "dx": 40, "dy": 34},
                {"at": P(HAGIA_TRIADA), "text": "Hagia Triada", "dx": -60, "dy": -28}, {"at": P(MALLIA), "text": "Mallia"}]},
        ]}},
    "ch1-024": {"artefact": {"images": [HT_LA], "move": "push_in", "light": "raking"}},
    "ch1-025": {"card": {"kind": "imagepair", "left": HT_LA, "right": KNOSSOS_LB, "leftLabel": "Linear A", "rightLabel": "Linear B"}},
    "ch1-029": {"artefact": {"images": [photo("Arthur Evans at Knossos, early 1900s", "Arthur Evans Knossos excavation photograph", None, None, "check")], "move": "push_in", "light": "none"}},

    # ============================== II ==============================
    "ch2-032": {"map": {
        "camera": cam((0, (-25, 44), 110), (0.6, (-38, 44), 100), (1, BROOKLYN, 8)),
        "layers": [
            {"type": "route", "path": path(KNOSSOS, LONDON), "t": 0.0, "t1": 0.3, "dashed": True, "curve": 0.08},
            {"type": "route", "path": path(LONDON, NEW_YORK), "t": 0.3, "t1": 0.65, "dashed": True, "curve": -0.12},
            {"type": "pin", "at": P(LONDON), "text": "London", "t": 0.28},
            {"type": "pin", "at": P(BROOKLYN), "text": "Brooklyn", "t": 0.65},
        ]}},
    "ch2-036": {"card": {"kind": "number", "value": 180000, "prefix": "≈", "label": "index cards", "backdrop": "cards"}},
    "ch2-039": {"card": {"kind": "signgroups", "script": "linb", "caption": "Same beginning, changing endings", "groups": [
        {"glyphs": lb("ko-no-so"), "translit": "ko-no-so", "highlightFrom": 2},
        {"glyphs": lb("ko-no-si-jo"), "translit": "ko-no-si-jo", "highlightFrom": 2},
        {"glyphs": lb("ko-no-si-ja"), "translit": "ko-no-si-ja", "highlightFrom": 2}]}},
    "ch2-042": {"map": {
        "camera": cam((0, (-38, 46), 95), (1, LONDON, 10)),
        "layers": [
            {"type": "pin", "at": P(NEW_YORK), "text": "New York", "t": 0.0, "fade": 0.6},
            {"type": "route", "path": path(NEW_YORK, LONDON), "t": 0.05, "t1": 0.6, "dashed": True, "curve": 0.12},
            {"type": "glow", "at": P(LONDON), "t": 0.55, "flicker": True, "radius": 60},
            {"type": "pin", "at": P(LONDON), "text": "London", "t": 0.55},
        ]}},

    # ============================== III ==============================
    "ch3-044": {"map": {
        "camera": cam((0, (-1.5, 52.5), 12), (1, PICCADILLY, 2.0)),
        "layers": [
            {"type": "label", "at": P((-1.8, 52.8)), "text": "England", "style": "region", "t": 0.0},
            {"type": "pin", "at": P(PICCADILLY), "text": "Burlington House, Piccadilly", "t": 0.45},
        ]}},
    "ch3-050": {"card": {"kind": "grid", "rows": ["?", "?", "?", "?"], "cols": ["?", "?", "?", "?", "?"]}},
    "ch3-052": {"map": {
        "camera": cam((0, (-30, 47), 105), (1, (-30, 47), 112)),
        "layers": [
            {"type": "pin", "at": P(LONDON), "text": "London", "t": 0.0},
            *[{"type": "route", "path": path(LONDON, c), "t": 0.08 + i * 0.1, "t1": 0.4 + i * 0.1, "traveller": "envelope", "arrow": True, "curve": cv}
              for i, (c, cv) in enumerate([(NEW_YORK, -0.12), ((-84.5, 39.1), -0.14), ((2.35, 48.86), 0.2), ((10.75, 59.91), 0.15), ((23.73, 37.98), 0.1), ((13.4, 52.52), -0.1)])],
        ]}},
    "ch3-053": {"map": {
        "camera": cam((0, (25.1, 35.25), 2.2), (1, (25.1, 35.25), 2.0)),
        "layers": [
            {"type": "label", "at": P(KNOSSOS), "text": "Knossos", "style": "gold", "t": 0.1, "size": 42},
            {"type": "label", "at": P(AMNISOS), "text": "Amnisos", "style": "gold", "t": 0.35, "size": 42, "dy": -30},
            {"type": "label", "at": P(TYLISSOS), "text": "Tylissos", "style": "gold", "t": 0.6, "size": 42},
        ]},
        "overlays": [{"kind": "DATE", "text": "1952", "at": 0.05}]},
    "ch3-054": {"card": {"kind": "grid", "rows": ["k", "n", "s", "t"], "cols": ["a", "e", "i", "o", "u"], "fillAt": 0.1,
                         "fill": [{"r": 0, "c": 3, "glyph": lb("ko"), "value": "ko"}, {"r": 1, "c": 3, "glyph": lb("no"), "value": "no"},
                                  {"r": 2, "c": 3, "glyph": lb("so"), "value": "so"}, {"r": 2, "c": 2, "glyph": lb("si"), "value": "si"},
                                  {"r": 3, "c": 0, "glyph": lb("ta"), "value": "ta"}, {"r": 1, "c": 0, "glyph": lb("na"), "value": "na"},
                                  {"r": 0, "c": 0, "glyph": lb("ka"), "value": "ka"}, {"r": 3, "c": 2, "glyph": lb("ti"), "value": "ti"}],
                         "greek": ["Κνωσός", "τρίπους", "ποιμήν"]}},
    "ch3-056": {"card": {"kind": "quote", "style": "voice", "attribution": "Michael Ventris, BBC broadcast, 1 July 1952", "lines": [
        "“…the Knossos and Pylos tablets must, after all, be written in Greek…",
        "a difficult and archaic Greek, seeing that it's 500 years older than Homer…",
        "but Greek nevertheless.”"]}},
    "ch3-058": {"map": {
        "camera": cam((0, CRETE_VIEW, 4), (1, (22.6, 36.4), 5.5)),
        "layers": [
            {"type": "pin", "at": P(KNOSSOS), "text": "Knossos", "t": 0.0, "fade": 0.5},
            {"type": "route", "path": path(KNOSSOS, PYLOS), "t": 0.15, "t1": 0.65, "dashed": True, "curve": 0.15},
            {"type": "pin", "at": P(PYLOS), "text": "Pylos", "t": 0.65},
        ]}},
    "ch3-059": {"artefact": {
        "images": [photo("Pylos tablet Ta 641", "Pylos tablet Ta 641 tripod", "National Archaeological Museum, Athens",
                         {"kind": "tablet", "script": "linb", "shape": "leaf", "tint": "warm", "lines": [lb("ti-ri-po-de") + "  " + lb("ke-re-si-jo")]})],
        "move": "push_in", "light": "raking",
        "marks": [{"kind": "circle", "x": 0.37, "y": 0.5, "w": 0.24, "h": 0.2, "t": 0.45, "label": "ti-ri-po-de"}]},
        "overlays": [{"kind": "CAPTION", "text": "ti-ri-po-de = tripodes, ‘tripods’", "at": 0.5}]},
    "ch3-062": {"map": {
        "camera": cam((0, CRETE_VIEW, 3.6), (1, CRETE_VIEW, 3.4)),
        "layers": [
            {"type": "glow", "at": P(KNOSSOS), "t": 0.0, "color": "#5a86b8", "radius": 80},
            {"type": "pin", "at": P(KNOSSOS), "text": "Knossos · Linear B", "t": 0.05, "color": "#5a86b8"},
            {"type": "dots", "t": 0.25, "stagger": 0.05, "color": "#c4822e", "grey": 0.7,
             "points": [{"at": P(p)} for p in [PHAISTOS, HAGIA_TRIADA, MALLIA, ZAKROS, GOURNIA, PALAIKASTRO, CHANIA, ARCHANES]]},
            {"type": "icon", "icon": "key", "at": P((25.3, 34.7)), "t": 0.45, "spin": True, "size": 70},
        ]}},

    # ============================== IV ==============================
    "ch4-064": {"artefact": {"images": [photo("Linear A tablet, Hagia Triada (detail)", "Linear A tablet Hagia Triada", "Heraklion Archaeological Museum", LA_TABLET, focus=(0.5, 0.4))], "move": "push_in", "light": "raking"}},
    "ch4-065": {"card": {"kind": "signpairs", "leftLabel": "Linear A", "rightLabel": "Linear B", "pairs": [
        {"a": la(s), "b": lb(s), "value": s} for s in ["da", "ka", "pa", "ta", "ro", "ku", "sa", "ti"]]}},
    "ch4-067": {"card": {"kind": "syllables", "image": HT_LA, "script": "lina", "glyphs": la("ka-u-de-ta"), "syllables": ["ka", "u", "de", "ta"]}},
    "ch4-069": {"map": {
        "camera": cam((0, AEGEAN_VIEW, 16.5), (1, AEGEAN_VIEW, 15.5)),
        "layers": [
            {"type": "label", "at": P((25.4, 38.4)), "text": "Aegean Sea", "style": "sea", "t": 0.0},
            {"type": "dots", "t": 0.1, "stagger": 0.035, "color": "#c4822e", "points": [{"at": P(p)} for p in LINEAR_A_FINDS]},
        ]}},
    "ch4-070": {"map": {
        "camera": cam((0, AEGEAN_VIEW, 15.5), (0.5, (24.9, 35.2), 3.2), (1, (24.85, 35.15), 2.8)),
        "layers": [
            {"type": "dots", "t": 0.0, "stagger": 0.0, "color": "#c4822e", "points": [{"at": P(p)} for p in LINEAR_A_FINDS], "slideTo": P(HAGIA_TRIADA), "slideAt": 0.45},
            {"type": "glow", "at": P(HAGIA_TRIADA), "t": 0.4, "pulse": True, "radius": 90},
            {"type": "pin", "at": P(HAGIA_TRIADA), "text": "Hagia Triada", "t": 0.5},
        ]}},
    "ch4-071": {"artefact": {"images": [photo("Linear A account tablet ending in KU-RO", "Linear A tablet Hagia Triada ku-ro", "Heraklion Archaeological Museum", {**LA_TABLET, "underline": 3})],
                             "move": "push_in", "light": "raking"},
                "overlays": [{"kind": "CAPTION", "text": "ku-ro = ‘total’", "at": 0.55}]},
    "ch4-073": {"artefact": {"images": [photo("Minoan stone libation table", "Minoan libation table inscription Linear A", "Heraklion Archaeological Museum",
                                              {"kind": "tablet", "script": "lina", "shape": "page", "tint": "warm",
                                               "lines": [la("ja-sa-sa-ra-me"), la("u-na-ka-na-si"), la("i-pi-na-ma"), la("si-ru-te")]})],
                             "move": "pan_left", "light": "sweep"}},
    "ch4-075": {"map": {
        "camera": cam((0, (29.5, 36.0), 18), (1, (30.0, 36.0), 17)),
        "layers": [
            {"type": "pin", "at": P(KNOSSOS), "text": "Crete", "t": 0.0},
            {"type": "label", "at": P(ANATOLIA), "text": "Anatolia", "style": "region", "t": 0.05},
            {"type": "label", "at": P((36.2, 33.2)), "text": "Levant", "style": "region", "t": 0.1},
            {"type": "route", "path": path(KNOSSOS, ANATOLIA), "t": 0.1, "t1": 0.45, "dashed": True, "endText": "?", "fadeAt": 0.82},
            {"type": "route", "path": path(KNOSSOS, UGARIT), "t": 0.3, "t1": 0.65, "dashed": True, "endText": "?", "fadeAt": 0.85},
        ]}},
    "ch4-076": {"map": {
        "camera": cam((0, CRETE_VIEW, 3.8), (1, CRETE_VIEW, 3.5)),
        "layers": [{"type": "fires", "points": [P(p) for p in CRETE_SITES], "t": 0.05, "stagger": 0.07}]},
        "overlays": [{"kind": "DATE", "text": "c. 1450 BC", "at": 0.1}]},
    "ch4-078": {"artefact": {"images": [photo("Ivory sceptre ring with Linear A, Knossos (published 2025)", "Knossos ivory sceptre Linear A 2025", None,
                                              {"kind": "tablet", "script": "lina", "shape": "leaf", "tint": "warm", "lines": [la("ja-sa-sa-ra-me") + " " + la("a-ta-i")]}, "missing")],
                             "move": "push_in", "light": "rim"}},
    "ch4-081": {"map": {
        "camera": cam((0, CRETE_VIEW, 5), (0.35, (40, 32), 40), (1, (69.5, 27), 16)),
        "layers": [
            {"type": "territory", "polygon": [P(p) for p in INDUS_AREA], "t": 0.55, "t1": 0.85, "color": "#5b7a3a", "opacity": 0.35},
            {"type": "darken", "t": 0.7, "t1": 1.0, "amount": 0.55},
        ]}},

    # ============================== V ==============================
    "ch5-083": {"artefact": {"images": [photo("Cunningham's drawing of a Harappa seal, 1875", "Cunningham 1875 Harappa seal drawing Archaeological Survey report", None,
                                              {"kind": "seal", "animal": "bull", "signs": ["fish", "jar", "iii", "man"]}, "check")],
                             "move": "push_in", "light": "none"}},
    "ch5-085": {"artefact": {"images": [photo("Harappa seal (detail)", "Cunningham 1875 Harappa seal drawing", None,
                                              {"kind": "seal", "animal": "bull", "signs": ["fish", "jar", "iii", "man"], "highlight": [0, 1, 2, 3]}, "check", focus=(0.5, 0.3))],
                             "move": "pan_up", "light": "raking"}},
    "ch5-087": {"artefact": {"images": [photo("The Illustrated London News, 20 September 1924", "Illustrated London News 1924 Mohenjo-daro Marshall", None, None, "check")], "move": "pan_down", "light": "none"}},
    "ch5-088": {"map": {
        "camera": cam((0, (71, 26.4), 24), (1, (71, 26.6), 21)),
        "layers": [
            {"type": "label", "at": P((64.8, 22.6)), "text": "Arabian Sea", "style": "sea", "t": 0.0},
            {"type": "territory", "polygon": [P(p) for p in INDUS_AREA], "t": 0.05, "t1": 0.5, "color": "#5b7a3a", "opacity": 0.4, "growFrom": P(MOHENJO), "clipLand": True},
            {"type": "dots", "t": 0.45, "stagger": 0.08, "color": "#3e5a26", "labels": True, "points": [
                {"at": P(HARAPPA), "text": "Harappa"}, {"at": P(MOHENJO), "text": "Mohenjo-daro", "dx": -30},
                {"at": P(DHOLAVIRA), "text": "Dholavira", "dx": -30}, {"at": P(LOTHAL), "text": "Lothal", "dx": 30}]},
        ]}},
    "ch5-090": {"artefact": {"images": [
        photo("Indus seals", "Indus seals Mohenjo-daro collection", None, {"kind": "seal", "animal": "bull", "signs": ["jar", "fish", "ii", "wheel", "cup"]}),
        photo("Indus seals", "Indus seal elephant", None, {"kind": "seal", "animal": "elephant", "signs": ["man", "jar", "iii"]}),
        photo("Indus seals", "Indus seal", None, {"kind": "seal", "animal": "none", "signs": ["fish", "fish", "ii", "jar", "cup", "wheel"]})],
        "move": "drift", "light": "raking"}},
    "ch5-092": {"artefact": {"images": [
        photo("Seal with one-horned bull", "Indus seal unicorn", None, {"kind": "seal", "animal": "bull", "signs": ["jar", "fish", "ii", "wheel", "cup"]}),
        photo("Seal with elephant", "Indus seal elephant", None, {"kind": "seal", "animal": "elephant", "signs": ["man", "jar", "iii", "fish"]}),
        photo("Seal with tiger", "Indus seal tiger", None, {"kind": "seal", "animal": "tiger", "signs": ["cup", "ii", "fish", "jar"]})],
        "move": "push_in", "light": "raking",
        "marks": [{"kind": "arrow_rtl", "x": 0.36, "y": 0.27, "w": 0.28, "t": 0.3}]}},
    "ch5-094": {"card": {"kind": "slots", "count": 5, "label": "≈5 signs per inscription"}},
    "ch5-095": {"map": {
        "camera": cam((0, (57, 27), 30), (1, (56, 27), 28)),
        "layers": [
            {"type": "label", "at": P((52, 27.6)), "text": "Persian Gulf", "style": "sea", "t": 0.0, "size": 26},
            {"type": "route", "path": path(INDUS_MOUTH, (60, 24.6), (56.5, 26.4), (51.5, 27.6), (48.5, 29.8), AGADE), "t": 0.05, "t1": 0.75, "traveller": "seal", "arrow": True, "curve": 0.0},
            {"type": "icon", "icon": "boat", "at": P((58.5, 24.8)), "t": 0.4},
        ]}},
    "ch5-096": {"map": {
        "camera": cam((0, (57, 27), 30), (1, (57, 27.5), 29)),
        "layers": [
            {"type": "label", "at": P((69, 27.5)), "text": "Meluhha?", "style": "gold", "t": 0.05, "size": 46},
            {"type": "label", "at": P(MAGAN), "text": "Magan", "style": "gold", "t": 0.3, "size": 40},
            {"type": "label", "at": P(DILMUN), "text": "Dilmun", "style": "gold", "t": 0.5, "size": 40, "dy": -26},
            {"type": "label", "at": P(AGADE), "text": "Agade", "style": "gold", "t": 0.7, "size": 40},
        ]}},
    "ch5-097": {"artefact": {"images": [photo("Bronze head of an Akkadian ruler, Nineveh", "Akkadian bronze head Nineveh Iraq Museum", "Iraq Museum, Baghdad", None, "check")],
                             "move": "push_in", "light": "rim"}},
    "ch5-098": {"card": {"kind": "quote", "style": "inscription", "attribution": "Sargon of Akkad, royal inscription", "lines": [
        "“The boats of Meluhha, the boats of Magan,", "and the boats of Dilmun", "at the quay of Agade he tied up.”"]}},
    "ch5-102": {"artefact": {"images": [photo("Dholavira signboard signs", "Dholavira signboard Indus inscription", "Archaeological Survey of India", None, "check")],
                             "move": "pan_left", "light": "sweep"}},
    "ch5-105": {"card": {"kind": "options", "options": ["city?", "ruler?", "god?"], "title": "Ten signs above the north gate"}},
    "ch5-106": {"map": {
        "camera": cam((0, (70, 27), 16), (1, (69.6, 27.4), 11)),
        "layers": [
            {"type": "territory", "polygon": [P(p) for p in INDUS_AREA], "t": 0.0, "t1": 0.0, "color": "#5b7a3a", "opacity": 0.35},
            {"type": "darken", "t": 0.05, "t1": 0.55, "amount": 0.8, "keep": P(MOHENJO), "keepRadius": 160},
            {"type": "icon", "icon": "seal", "at": P(MOHENJO), "t": 0.2, "size": 64},
        ]}},

    # ============================== VI ==============================
    "ch6-110": {"artefact": {"images": [photo("Indus seals", "Indus seal inscription", None,
                                              {"kind": "seal", "animal": "bull", "signs": ["jar", "fish", "wheel", "man", "cup"], "highlight": [2, 3]})],
                             "move": "push_in", "light": "raking"}},
    "ch6-111": {"card": {"kind": "morph", "stages": ["indus:seal signs", "shield:heraldry", "road:road signs"]}},
    "ch6-112": {"card": {"kind": "journal", "journal": "Science", "year": "2009", "title": "Entropic evidence for linguistic structure in the Indus script", "authors": "Rao et al."}},
    "ch6-113": {"card": {"kind": "bars", "glyphs": ["◇", "⋔", "‖", "⊕", "∪"], "values": [0.55, 0.8, 0.35, 0.7, 0.45], "caption": "How predictable is the next sign?"}},
    "ch6-114": {"card": {"kind": "scale", "left": "rigid", "right": "random", "band": [0.35, 0.62], "caption": "Illustrative, after Rao et al. 2009",
                         "markers": [{"label": "Sumerian", "pos": 0.42}, {"label": "Sanskrit", "pos": 0.55}, {"label": "English", "pos": 0.48},
                                     {"label": "Indus", "pos": 0.5, "highlight": True}]}},
    "ch6-116": {"map": {
        "camera": cam((0, (79, 20), 24), (1, CHENNAI, 6)),
        "layers": [
            {"type": "label", "at": P((78.5, 23.5)), "text": "India", "style": "region", "t": 0.0},
            {"type": "pin", "at": P(CHENNAI), "text": "Chennai", "t": 0.35},
        ]}},
    "ch6-119": {"map": {
        "camera": cam((0, (75, 22), 26), (1, (75, 22), 24)),
        "layers": [
            {"type": "territory", "polygon": [P(p) for p in DRAVIDIAN], "t": 0.0, "t1": 0.45, "color": "#8a5a2b", "opacity": 0.4, "label": "Dravidian languages", "growFrom": P((78, 11)), "clipLand": True},
            {"type": "territory", "polygon": [P(p) for p in INDUS_AREA], "t": 0.3, "t1": 0.5, "color": "#5b7a3a", "opacity": 0.25},
            {"type": "route", "path": path((77.5, 15.5), MOHENJO), "t": 0.5, "t1": 0.85, "dashed": True, "endText": "?", "curve": -0.1},
        ]}},
    "ch6-120": {"card": {"kind": "text", "text": "Dravidian?", "stamp": "HYPOTHESIS"}},
    "ch6-121": {"artefact": {"images": [photo("The Rosetta Stone", "Rosetta Stone British Museum", "British Museum", None, "check")], "move": "pan_down", "light": "raking"}},
    "ch6-123": {"artefact": {"images": [photo("Indus seal", "Indus seal", None, {"kind": "seal", "animal": "bull", "signs": ["jar", "fish", "ii", "wheel", "cup"]})],
                             "move": "pull_out", "light": "rim"}},
    "ch6-124": {"map": {
        "camera": cam((0, (78.4, 10.8), 11), (1, (78.5, 10.9), 10)),
        "layers": [
            {"type": "territory", "polygon": [P(p) for p in TAMIL_NADU], "t": 0.0, "t1": 0.3, "color": "#8a5a2b", "opacity": 0.35, "label": "Tamil Nadu", "clipLand": True},
            {"type": "pin", "at": P(CHENNAI), "text": "Chennai", "t": 0.2},
        ]},
        "overlays": [{"kind": "DATE", "text": "January 2025", "at": 0.05}, {"kind": "NUMBER", "text": "$1,000,000", "sub": "prize for a decipherment", "at": 0.55}]},
    "ch6-125": {"card": {"kind": "quote", "style": "voice", "lines": ["“It remains a mystery even after 100 years.”"], "attribution": "M. K. Stalin, Chief Minister of Tamil Nadu, January 2025"}},
    "ch6-126": {"card": {"kind": "text", "text": "No accepted decipherment"}},

    # ============================== VII ==============================
    "ch7-128": {"map": {
        "camera": cam((0, (33, 39), 16), (1, HATTUSA, 4)),
        "layers": [
            {"type": "label", "at": P((31.2, 38.4)), "text": "Anatolia", "style": "region", "t": 0.0},
            {"type": "pin", "at": P(HATTUSA), "text": "Hattusa", "t": 0.3},
            {"type": "icon", "icon": "tablet", "at": P((34.9, 40.45)), "t": 0.45, "stack": 5},
        ]}},
    "ch7-129": {"artefact": {"images": [photo("Hittite cuneiform tablet", "Hittite cuneiform tablet", None, None, "check")], "move": "push_in", "light": "raking"}},
    "ch7-131": {"card": {"kind": "quote", "style": "inscription", "lines": ["nu NINDA-an ezzatteni, watar-ma ekutteni"],
                         "translation": ["“now you will eat bread, and drink water”"], "attribution": "Hittite text, as read by Bedřich Hrozný"}},
    "ch7-132": {"card": {"kind": "links", "caption": "The first Hittite words to be read", "pairs": [
        {"from": "NINDA", "to": "bread"}, {"from": "watar", "to": "water", "glow": [0, 1, 2, 4]}]}},
    "ch7-133": {"map": {
        "camera": cam((0, (45, 44), 60), (1, (45, 42), 70)),
        "layers": [
            {"type": "glow", "at": P((45, 47)), "t": 0.0, "radius": 120, "color": "#d9b25f"},
            {"type": "route", "path": path((45, 47), (33, 39.5)), "t": 0.1, "t1": 0.45, "label": "Anatolia", "curve": 0.1},
            {"type": "route", "path": path((45, 47), (25, 50), (8, 49)), "t": 0.2, "t1": 0.6, "label": "Europe", "curve": 0.05},
            {"type": "route", "path": path((45, 47), (60, 38), (76, 28)), "t": 0.3, "t1": 0.7, "label": "India", "curve": 0.05},
        ]}},
    "ch7-134": {"card": {"kind": "table", "columns": ["Hittite", "Linear A", "Indus"], "rows": [
        {"label": "Script sounds known", "cells": ["✓", "✓", "✗"]},
        {"label": "Language known", "cells": ["✓", "✗", "✗"]},
        {"label": "Enough text", "cells": ["✓", "✗", "✗"]}]}},
    "ch7-140": {"map": {
        "camera": cam((0, (48, 31), 52), (1, (48, 31), 62)),
        "layers": [
            {"type": "glow", "at": P(KNOSSOS), "t": 0.0, "color": "#e09a3a", "radius": 90, "pulse": True},
            {"type": "glow", "at": P(MOHENJO), "t": 0.0, "color": "#6fa04a", "radius": 120, "pulse": True},
            {"type": "label", "at": P((25.0, 33.4)), "text": "Linear A", "style": "gold", "t": 0.1},
            {"type": "label", "at": P((68.5, 25.2)), "text": "Indus script", "style": "gold", "t": 0.2},
        ]}},

    # ============================== EPILOGUE ==============================
    "epilogue-143": {"map": {
        "camera": cam((0, CRETE_VIEW, 4), (1, PHAISTOS, 1.8)),
        "layers": [{"type": "pin", "at": P(PHAISTOS), "text": "Phaistos", "t": 0.3}]}},
    "epilogue-145": {"artefact": {"images": [PHAISTOS_DISC], "move": "drift", "light": "raking"}},
    "epilogue-146": {"artefact": {"images": [{**PHAISTOS_DISC, "focus": [0.38, 0.42]}], "move": "push_in", "light": "raking"}},
    "epilogue-150": {"map": {
        "camera": cam((0, CRETE_VIEW, 3.6), (1, CRETE_VIEW, 3.3)),
        "layers": [{"type": "dots", "t": 0.05, "stagger": 0.05, "color": "#c4822e", "grey": 0.45, "points": [{"at": P(p)} for p in CRETE_SITES + [AMNISOS]]}]}},
    "epilogue-151": {"artefact": {"images": [PHAISTOS_DISC], "move": "pull_out", "light": "rim", "fadeToBlack": True}},
    "epilogue-152": {"card": {"kind": "endscreen", "channel": "History Unfolded", "tiles": ["The Bronze Age Collapse", "How the Alphabet Conquered the World"]}},
}
