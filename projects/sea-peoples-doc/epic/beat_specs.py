"""Beat specs for "Who Were the Sea Peoples?" (History Unfolded standard v2).

Read by engine/build_epic.py. Every MAP, CARD and ARTEFACT beat is described here; PAINTING and
DIORAMA beats get their motion from the shot list.

Faction colours (style bible): Egypt gold-ochre, Hittites dark red, Ugarit / Levant teal,
Sea Peoples slate blue-grey, Libyans sand.

Artefact photos: `src` stays None until engine/fetch_artefacts.py finds an openly licensed photo
for `query` (it writes assets/artefacts/credits.json). Until then the renderer shows a
"photo pending · licence check" plate. Everything marked rights="check" must be cleared before upload.
"""

# --------------------------------------------------------------------------- colours
EGYPT = "#c9962e"
HATTI = "#8b2a1e"
LEVANT = "#2f7f7a"
SEA = "#5a6f85"
LIBYA = "#c8a670"

# --------------------------------------------------------------------------- places (lon, lat)
DELTA = (31.0, 30.9)
ROSETTA = (30.40, 31.45)
DAMIETTA = (31.82, 31.50)
PELUSIUM = (32.55, 31.05)
MEMPHIS = (31.25, 29.85)
THEBES = (32.64, 25.70)
LUXOR = (32.64, 25.70)
MEDINET_HABU = (32.60, 25.72)
HATTUSA = (34.615, 40.020)
UGARIT = (35.78, 35.60)
CYPRUS = (33.20, 35.05)
ENKOMI = (33.88, 35.16)
BYBLOS = (35.65, 34.12)
LUKKA = (29.6, 36.6)
CRETE = (24.9, 35.2)
SICILY = (14.2, 37.5)
SARDINIA = (9.0, 40.0)
AEGEAN = (25.3, 37.4)
ETRURIA = (11.6, 42.8)
MYCENAE = (22.76, 37.73)
CILICIA = (35.2, 37.0)
IBERIA = (-4.0, 40.0)
GAZA = (34.45, 31.50)
ASHKELON = (34.55, 31.67)
ASHDOD = (34.65, 31.80)
EKRON = (34.85, 31.78)
GATH = (34.85, 31.69)
DOR = (34.92, 32.61)
BETH_SHAN = (35.50, 32.50)
DEIR_BALAH = (34.35, 31.42)
URA = (33.93, 36.38)
CEDARS = (36.05, 34.25)
LIBYA_W = (25.5, 30.8)
MARMARICA = (27.3, 31.2)
CARCHEMISH = (38.0, 36.8)
EMAR = (38.1, 36.0)
TARSUS = (34.9, 36.9)

EGYPT_LAND = [(29.0, 31.3), (30.4, 31.55), (31.9, 31.55), (32.6, 31.1), (32.3, 30.0), (31.6, 29.0), (31.2, 27.5),
              (32.4, 25.5), (33.0, 24.0), (32.8, 23.5), (32.2, 24.2), (31.0, 26.5), (30.6, 28.8), (30.0, 30.0), (29.3, 30.6)]
HATTI_LAND = [(30.5, 39.5), (32.0, 41.0), (35.0, 41.3), (37.5, 40.5), (38.5, 38.8), (37.5, 37.2), (35.5, 37.4),
              (33.5, 37.6), (31.5, 38.2)]
UGARIT_LAND = [(35.70, 36.25), (36.35, 36.20), (36.40, 35.30), (35.85, 35.15), (35.72, 35.60)]
LUKKA_LAND = [(28.6, 36.9), (29.4, 37.4), (30.7, 37.1), (30.7, 36.3), (29.6, 36.15), (28.9, 36.5)]
PHILISTIA = [(34.20, 31.30), (34.70, 32.00), (35.05, 31.92), (35.00, 31.45), (34.50, 31.20)]
CANAAN = [(34.2, 31.2), (34.9, 33.0), (35.6, 33.3), (35.95, 32.5), (35.5, 31.0), (34.8, 30.5)]
DROUGHT = [(27.0, 39.5), (31.0, 41.0), (37.0, 40.8), (41.0, 38.0), (40.5, 34.5), (37.0, 32.0), (35.0, 31.0),
           (33.0, 33.0), (29.0, 36.0)]
CRETE_L = [(23.5, 35.3), (24.3, 35.6), (26.3, 35.3), (26.2, 35.0), (24.7, 34.9), (23.6, 35.2)]
SARDINIA_L = [(8.4, 39.0), (8.4, 40.9), (9.3, 41.2), (9.8, 40.6), (9.6, 39.1), (8.9, 38.9)]
IBERIA_L = [(-8.8, 42.0), (-1.8, 43.4), (3.2, 42.2), (0.2, 39.3), (-2.0, 36.8), (-6.3, 36.6), (-8.8, 37.2)]

EMED = (31.5, 34.5)
MED = (18.0, 37.5)


def cam(*keys):
    return [{"t": t, "center": list(c), "span": s} for t, c, s in keys]


def P(x):
    return list(x)


def path(*pts):
    return [list(p) for p in pts]


def photo(title, query, museum=None, rights="check", focus=None):
    img = {"src": None, "title": title, "query": query, "rights": rights}
    if museum:
        img["museum"] = museum
    if focus:
        img["focus"] = list(focus)
    return img


def art(*images, move="push_in", light="raking"):
    return {"artefact": {"images": list(images), "move": move, "light": light}}


MH = "Medinet Habu, Luxor (west bank)"
MH_CAPTIVES = photo("Foreign captives, Medinet Habu reliefs", "Medinet Habu relief captives Sea Peoples", MH)
MH_FEATHER = photo("Captive in a feathered headdress, Medinet Habu", "Medinet Habu Peleset feathered headdress relief", MH)
MH_SEA_BATTLE = photo("The sea battle, Medinet Habu north wall", "Medinet Habu naval battle relief", MH)
MH_LAND_BATTLE = photo("The land battle, Medinet Habu", "Medinet Habu land battle relief Sea Peoples", MH)


def label(at, text, t, style="site", size=None, color=None, dx=0, dy=0):
    L = {"type": "label", "at": P(at), "text": text, "style": style, "t": t}
    if size:
        L["size"] = size
    if color:
        L["color"] = color
    if dx:
        L["dx"] = dx
    if dy:
        L["dy"] = dy
    return L


def terr(poly, t, t1, color, opacity=0.42, label_=None, grow=None):
    L = {"type": "territory", "polygon": [P(p) for p in poly], "t": t, "t1": t1, "color": color, "opacity": opacity}
    if label_:
        L["label"] = label_
    if grow:
        L["growFrom"] = P(grow)
    return L


def boats(points, t, step=0.05):
    return [{"type": "icon", "icon": "boat", "at": P(p), "t": t + i * step, "size": 44} for i, p in enumerate(points)]


SEA_NAMES = [("Peleset", (31.0, 33.0)), ("Tjeker", (34.0, 33.4)), ("Shekelesh", (17.0, 36.0)), ("Denyen", (32.5, 36.2)),
             ("Weshesh", (27.5, 33.8)), ("Sherden", (11.0, 38.2)), ("Lukka", (28.0, 35.8)), ("Teresh", (14.5, 40.5)),
             ("Ekwesh", (21.0, 36.2))]

SPECS = {
    # ============================== COLD OPEN ==============================
    "CO-01": {"map": {
        "camera": cam((0, EMED, 22), (0.75, DELTA, 5.0), (1, DELTA, 4.6)),
        "layers": [
            label((25.0, 33.6), "Mediterranean Sea", 0.0, "sea", 34),
            terr(EGYPT_LAND, 0.25, 0.6, EGYPT, 0.45, grow=DELTA),
            label((30.6, 27.6), "Egypt", 0.3, "region"),
            {"type": "glow", "at": P(DELTA), "t": 0.55, "color": EGYPT, "radius": 90, "pulse": True},
            {"type": "dots", "t": 0.7, "stagger": 0.05, "color": EGYPT, "labels": True, "points": [
                {"at": P(ROSETTA), "text": "Rosetta mouth"}, {"at": P(DAMIETTA), "text": "Damietta mouth"},
                {"at": P(PELUSIUM), "text": "Pelusiac mouth", "dx": 40}]},
        ]}},
    "CO-07": {"map": {
        "camera": cam((0, (33.5, 36.0), 17), (1, (32.5, 34.0), 19)),
        "layers": [
            terr(HATTI_LAND, 0.0, 0.0, HATTI, 0.45),
            label((34.0, 39.2), "Hittite Empire", 0.0, "region"),
            {"type": "darken", "t": 0.1, "t1": 0.35, "amount": 0.0},
            {"type": "pin", "at": P(HATTUSA), "text": "Hattusa", "t": 0.02, "color": HATTI, "fade": 0.3},
            {"type": "fires", "points": [P(UGARIT)], "t": 0.33},
            label(UGARIT, "Ugarit", 0.33, "gold", 36, dx=60),
            {"type": "fires", "points": [P(ENKOMI)], "t": 0.55},
            label((33.0, 34.6), "Cyprus", 0.55, "region"),
            {"type": "route", "path": path((30.0, 37.0), (31.5, 33.0), DAMIETTA), "t": 0.68, "t1": 0.95, "color": SEA, "width": 5, "curve": 0.1},
            {"type": "route", "path": path((35.5, 34.6), (34.4, 32.4), PELUSIUM), "t": 0.72, "t1": 0.97, "color": SEA, "width": 5, "curve": -0.1},
            terr(EGYPT_LAND, 0.0, 0.1, EGYPT, 0.35),
        ]}},
    "CO-11": art(MH_CAPTIVES),
    "CO-12": art(MH_FEATHER, move="push_in", light="sweep"),
    "CO-13": {"card": {"kind": "title", "title": "Who Were the Sea Peoples?", "subtitle": "History Unfolded"}},

    # ============================== I. THE FACES ON THE WALL ==============================
    "C1-02": art(photo("Medinet Habu, first pylon", "Medinet Habu first pylon temple", MH), move="pan_right", light="sweep"),
    "C1-03": {"map": {
        "camera": cam((0, (32.3, 27.5), 9), (0.6, THEBES, 1.4), (1, THEBES, 1.2)),
        "layers": [
            label((32.95, 25.68), "Luxor", 0.3, "site", 34),
            label((32.80, 26.05), "Nile", 0.35, "sea", 30),
            {"type": "glow", "at": P(MEDINET_HABU), "t": 0.5, "color": EGYPT, "radius": 70, "pulse": True},
            {"type": "pin", "at": P(MEDINET_HABU), "text": "Medinet Habu", "t": 0.52, "color": EGYPT, "dx": -40},
            label((32.30, 25.95), "west bank", 0.6, "gold", 30),
        ]}},
    "C1-04": art(MH_SEA_BATTLE, move="pan_right", light="sweep"),
    "C1-07": art(photo("Ox-carts with women and children, Medinet Habu", "Medinet Habu ox cart relief Sea Peoples families", MH)),
    "C1-09": {"card": {"kind": "quote", "style": "voice", "attribution": "Ramesses III, Medinet Habu inscription, Year 8", "lines": [
        "The foreign countries made a conspiracy in their islands...",
        "No land could stand before their arms."]}},
    "C1-10": {"card": {"kind": "names", "caption": "Named on the walls of Medinet Habu",
                       "names": ["Peleset", "Tjeker", "Shekelesh", "Denyen", "Weshesh"], "start": 0.3, "step": 0.13}},
    "C1-12": {"map": {
        "camera": cam((0, (24.0, 36.5), 30), (1, (22.0, 37.0), 34)),
        "layers": [
            label((19.5, 34.0), "Mediterranean Sea", 0.0, "sea", 34),
            *[{"type": "icon", "icon": "question", "at": P(p), "t": 0.1 + i * 0.1, "size": 60}
              for i, p in enumerate([CRETE, CYPRUS, SICILY, SARDINIA, AEGEAN])],
            *[label(p, n, 0.15 + i * 0.1, "site", 26, dy=46) for i, (n, p) in enumerate(
                [("Crete", CRETE), ("Cyprus", CYPRUS), ("Sicily", SICILY), ("Sardinia", SARDINIA), ("Aegean islands", AEGEAN)])],
        ]}},

    # ============================== II. NORTHERNERS FROM ALL LANDS ==============================
    "C2-02": {"map": {
        "camera": cam((0, (32.0, 34.5), 20), (1, (33.0, 35.0), 17)),
        "layers": [
            terr(EGYPT_LAND, 0.05, 0.3, EGYPT, 0.42),
            label((30.6, 27.6), "Egypt", 0.1, "region"),
            terr(HATTI_LAND, 0.15, 0.4, HATTI, 0.42),
            label((34.0, 39.2), "Hatti", 0.2, "region"),
            {"type": "pin", "at": P(CYPRUS), "text": "Alashiya (Cyprus)", "t": 0.35, "color": LEVANT},
            {"type": "pin", "at": P(BYBLOS), "text": "Byblos", "t": 0.45, "color": LEVANT, "dx": 50},
            {"type": "pin", "at": P((30.9, 27.65)), "text": "Amarna", "t": 0.55, "color": EGYPT, "dx": -40},
            {"type": "route", "path": path(CYPRUS, (31.5, 31.0), (30.9, 27.65)), "t": 0.6, "t1": 0.9, "traveller": "tablet", "color": EGYPT, "curve": 0.08},
        ]}},
    "C2-03": art(photo("An Amarna letter (clay tablet)", "Amarna letter clay tablet cuneiform"), light="raking"),
    "C2-05": {"map": {
        "camera": cam((0, (31.0, 36.0), 12), (1, (29.8, 36.7), 6)),
        "layers": [
            label((27.0, 38.6), "Anatolia", 0.0, "region"),
            terr(LUKKA_LAND, 0.1, 0.4, SEA, 0.5),
            {"type": "glow", "at": P(LUKKA), "t": 0.15, "color": SEA, "radius": 110, "pulse": True},
            label((29.7, 36.75), "Lukka", 0.25, "gold", 44),
            label((29.7, 36.1), "later: Lycia", 0.6, "site", 30),
        ]}},
    "C2-10": {"map": {
        "camera": cam((0, (29.0, 31.0), 10), (1, (29.8, 30.9), 7)),
        "layers": [
            terr(EGYPT_LAND, 0.0, 0.0, EGYPT, 0.4),
            label((25.8, 29.6), "Libyans", 0.05, "region", color="#8a6d3b"),
            {"type": "route", "path": path(LIBYA_W, (28.0, 30.9), (29.9, 30.9)), "t": 0.15, "t1": 0.65, "color": LIBYA, "width": 7, "curve": 0.05},
            {"type": "route", "path": path((25.8, 31.4), (28.2, 31.3), ROSETTA), "t": 0.3, "t1": 0.75, "color": SEA, "width": 5, "curve": -0.05},
            label((27.6, 31.75), "allies from the sea", 0.55, "site", 28, color=SEA),
            {"type": "glow", "at": P((30.2, 30.9)), "t": 0.7, "color": "#e09a3a", "radius": 80, "pulse": True},
        ]}},
    "C2-07": art(photo("Sherden guards in horned helmets (Ramesses II reliefs)", "Sherden horned helmet relief Ramesses II")),
    "C2-15": {"map": {
        "camera": cam((0, (32.0, 34.0), 16), (1, (33.0, 35.5), 14)),
        "layers": [
            terr(EGYPT_LAND, 0.0, 0.0, EGYPT, 0.4),
            terr(HATTI_LAND, 0.0, 0.0, HATTI, 0.42),
            label((34.0, 39.2), "Hatti", 0.0, "region"),
            {"type": "route", "path": path(DAMIETTA, (32.8, 33.5), URA), "t": 0.1, "t1": 0.55, "traveller": "boat", "color": EGYPT, "curve": 0.12},
            {"type": "route", "path": path(PELUSIUM, (34.0, 33.8), URA), "t": 0.25, "t1": 0.7, "traveller": "boat", "color": EGYPT, "curve": -0.12},
            {"type": "pin", "at": P(URA), "text": "Ura", "t": 0.5, "color": HATTI},
            label((32.0, 33.0), "grain ships", 0.35, "gold", 32),
            {"type": "glow", "at": P(HATTUSA), "t": 0.6, "color": "#e8d9b0", "radius": 140, "flicker": True},
            {"type": "darken", "t": 0.8, "t1": 1.0, "amount": 0.35, "keep": P(HATTUSA), "keepRadius": 220},
        ]}},

    # ============================== III. THE LAST LETTERS OF UGARIT ==============================
    "C3-02": {"map": {
        "camera": cam((0, (34.0, 36.0), 14), (1, (35.0, 35.8), 9)),
        "layers": [
            terr(HATTI_LAND, 0.0, 0.2, HATTI, 0.4),
            label((34.0, 39.2), "Hatti", 0.05, "region"),
            terr(UGARIT_LAND, 0.1, 0.3, LEVANT, 0.6),
            {"type": "pin", "at": P(UGARIT), "text": "Ugarit", "t": 0.12, "color": LEVANT, "dx": 40},
            label((33.0, 34.6), "Cyprus", 0.25, "region"),
            label((29.7, 36.4), "Lukka", 0.3, "region"),
            {"type": "route", "path": path(UGARIT, ENKOMI), "t": 0.4, "t1": 0.6, "color": LEVANT, "dashed": True, "arrow": False, "curve": 0.1},
            {"type": "route", "path": path(UGARIT, (31.5, 36.0), LUKKA), "t": 0.45, "t1": 0.75, "color": LEVANT, "dashed": True, "arrow": False, "curve": 0.08},
            {"type": "route", "path": path(UGARIT, CARCHEMISH), "t": 0.5, "t1": 0.7, "color": LEVANT, "dashed": True, "arrow": False, "curve": -0.1},
            {"type": "route", "path": path(UGARIT, BYBLOS, (34.4, 31.6)), "t": 0.55, "t1": 0.85, "color": LEVANT, "dashed": True, "arrow": False, "curve": 0.05},
        ]}},
    "C3-04": art(photo("Clay tablets from the archives of Ugarit", "Ugarit clay tablets archive Ras Shamra")),
    "C3-08": {"card": {"kind": "quote", "style": "inscription", "attribution": "Letter from the Hittite king to Ugarit · tablet RS 34.129",
                       "lines": ["...the Shikila, who live on ships."]}},
    "C3-09": {"map": {
        "camera": cam((0, (31.0, 34.5), 20), (1, (31.5, 34.5), 21)),
        "layers": [
            *boats([(35.4, 35.0), (28.5, 36.2), (33.2, 34.3), (34.0, 32.4), (26.5, 34.6), (30.2, 31.6), (35.2, 36.4),
                    (31.2, 35.7), (24.0, 36.0), (32.5, 31.5)], 0.05, 0.08),
        ]}},
    "C3-11": {"card": {"kind": "quote", "style": "inscription", "attribution": "Ammurapi of Ugarit to the king of Alashiya · RS 20.238", "lines": [
        "My father, behold, the enemy's ships came;",
        "my cities were burned...",
        "The seven ships of the enemy that came here",
        "inflicted much damage upon us."]}},
    "C3-13": {"map": {
        "camera": cam((0, (33.5, 36.5), 13), (1, (33.0, 36.5), 14)),
        "layers": [
            terr(HATTI_LAND, 0.0, 0.0, HATTI, 0.4),
            terr(UGARIT_LAND, 0.0, 0.0, LEVANT, 0.6),
            {"type": "pin", "at": P(UGARIT), "text": "Ugarit", "t": 0.0, "color": LEVANT, "dx": 40},
            {"type": "route", "path": path(UGARIT, (36.2, 37.8), (35.0, 39.3)), "t": 0.1, "t1": 0.5, "color": LEVANT, "width": 6, "curve": 0.05},
            label((36.6, 38.4), "the army", 0.4, "site", 28),
            {"type": "route", "path": path(UGARIT, (32.5, 35.9), (30.2, 36.1)), "t": 0.35, "t1": 0.75, "traveller": "boat", "color": LEVANT, "curve": 0.1},
            label((31.5, 35.5), "the fleet", 0.65, "site", 28),
            {"type": "darken", "t": 0.75, "t1": 1.0, "amount": 0.45, "keep": P(UGARIT), "keepRadius": 120},
        ]}},
    "C3-16": {"map": {
        "camera": cam((0, (34.0, 37.0), 14), (1, (34.0, 37.5), 15)),
        "layers": [
            {"type": "fires", "points": [P(UGARIT)], "t": 0.0},
            label(UGARIT, "Ugarit", 0.0, "gold", 34, dx=60),
            terr(HATTI_LAND, 0.0, 0.0, HATTI, 0.42),
            {"type": "darken", "t": 0.15, "t1": 0.6, "amount": 0.45},
            {"type": "pin", "at": P(HATTUSA), "text": "Hattusa abandoned", "t": 0.3, "color": "#6b5a4a", "fade": 0.85},
        ]}},

    # ============================== IV. YEAR EIGHT ==============================
    "C4-02": {"map": {
        "camera": cam((0, (34.5, 35.0), 14), (1, (33.5, 32.5), 12)),
        "layers": [
            terr(EGYPT_LAND, 0.0, 0.2, EGYPT, 0.42),
            label((30.6, 28.6), "Egypt", 0.05, "region"),
            {"type": "route", "path": path((35.6, 36.6), (35.9, 34.6), (35.0, 32.5), (34.2, 31.2), PELUSIUM), "t": 0.1, "t1": 0.85,
             "color": SEA, "width": 8, "curve": 0.0},
            {"type": "route", "path": path((33.5, 36.0), (34.2, 34.0), (33.6, 32.0), DAMIETTA), "t": 0.2, "t1": 0.95,
             "traveller": "boat", "color": SEA, "dashed": True, "curve": 0.05},
            label((36.6, 33.6), "by land", 0.4, "site", 28, color=SEA),
            label((32.6, 33.9), "by sea", 0.5, "site", 28, color=SEA),
        ]}},
    "C4-05": {"map": {
        "camera": cam((0, DELTA, 4.5), (1, (31.1, 31.1), 3.6)),
        "layers": [
            terr(EGYPT_LAND, 0.0, 0.0, EGYPT, 0.35),
            *boats([ROSETTA, (30.9, 31.5), DAMIETTA, (32.2, 31.3), PELUSIUM, (30.6, 31.3), (31.5, 31.35)], 0.05, 0.07),
            {"type": "glow", "at": P(DELTA), "t": 0.2, "color": EGYPT, "radius": 120},
        ]}},
    "C4-06": art(MH_LAND_BATTLE, move="pan_right", light="sweep"),
    "C4-10": {"card": {"kind": "text", "text": "Then the sea."}},
    "C4-11": {"map": {
        "camera": cam((0, (31.85, 31.75), 3.2), (1, (31.83, 31.6), 2.4)),
        "layers": [
            label((31.35, 31.25), "Damietta branch", 0.0, "sea", 26),
            {"type": "route", "path": path((31.9, 32.35), (31.87, 31.95), (31.83, 31.56)), "t": 0.0, "t1": 0.35, "traveller": "boat", "color": SEA, "width": 5, "curve": 0.0},
            label((32.3, 32.2), "invaders' fleet", 0.1, "site", 28, color=SEA),
            {"type": "route", "path": path((31.35, 31.6), (31.72, 31.62)), "t": 0.4, "t1": 0.7, "traveller": "boat", "color": EGYPT, "curve": 0.15},
            {"type": "route", "path": path((32.35, 31.6), (31.95, 31.62)), "t": 0.45, "t1": 0.75, "traveller": "boat", "color": EGYPT, "curve": -0.15},
            {"type": "route", "path": path((31.4, 31.95), (31.74, 31.74)), "t": 0.5, "t1": 0.8, "traveller": "boat", "color": EGYPT, "curve": 0.15},
            {"type": "route", "path": path((32.3, 31.95), (31.93, 31.74)), "t": 0.55, "t1": 0.85, "traveller": "boat", "color": EGYPT, "curve": -0.15},
            label((31.3, 31.85), "Egyptian galleys", 0.6, "gold", 28),
            {"type": "glow", "at": P((31.83, 31.62)), "t": 0.8, "color": "#e09a3a", "radius": 90, "pulse": True},
        ]}},
    "C4-17": {"card": {"kind": "quote", "style": "inscription", "attribution": "Papyrus Harris I · translation after J. H. Breasted", "lines": [
        "I slew the Denyen in their isles;",
        "the Tjeker and the Peleset were made ashes...",
        "I settled them in strongholds, bound in my name."]}},
    "C4-18": {"map": {
        "camera": cam((0, (32.5, 30.8), 8), (1, (33.5, 31.3), 6)),
        "layers": [
            terr(EGYPT_LAND, 0.0, 0.0, EGYPT, 0.35),
            {"type": "dots", "t": 0.1, "stagger": 0.08, "color": EGYPT, "labels": True, "points": [
                {"at": P(PELUSIUM), "text": "stronghold"}, {"at": P(DEIR_BALAH), "text": "Deir el-Balah", "dx": -30},
                {"at": P(BETH_SHAN), "text": "Beth Shan"}, {"at": P((31.3, 30.6)), "text": "stronghold"}]},
            {"type": "route", "path": path((34.0, 32.8), (34.4, 31.6), DEIR_BALAH), "t": 0.45, "t1": 0.8, "color": SEA, "width": 4, "curve": 0.1},
            {"type": "route", "path": path((33.5, 32.6), (32.4, 31.4), PELUSIUM), "t": 0.5, "t1": 0.85, "color": SEA, "width": 4, "curve": -0.1},
            {"type": "route", "path": path((35.0, 33.2), (35.4, 32.8), BETH_SHAN), "t": 0.55, "t1": 0.9, "color": SEA, "width": 4, "curve": 0.1},
        ]}},

    # ============================== V. NAMES WITHOUT HOMELANDS ==============================
    "C5-02": {"map": {
        "camera": cam((0, MED, 40), (1, MED, 38)),
        "layers": [label(p, n, 0.05 + i * 0.08, "gold", 34, color=SEA) for i, (n, p) in enumerate(SEA_NAMES)]},
    },
    "C5-03": art(photo("Hieroglyphic text, Medinet Habu", "Medinet Habu hieroglyphic inscription wall", MH), move="pan_right"),
    "C5-04": {"map": {
        "camera": cam((0, (27.0, 36.0), 14), (1, (28.5, 36.4), 9)),
        "layers": [
            label((27.5, 35.0), "Lukka", 0.0, "gold", 40, color=SEA),
            {"type": "route", "path": path((27.5, 35.2), LUKKA), "t": 0.15, "t1": 0.45, "color": SEA, "width": 5, "curve": 0.2},
            terr(LUKKA_LAND, 0.4, 0.6, SEA, 0.5),
            label((29.7, 37.6), "Lycia", 0.45, "region"),
            label((28.2, 34.4), "STRONG", 0.6, "gold", 46, color="#5f8f4e"),
        ]}},
    "C5-05": {"map": {
        "camera": cam((0, (33.0, 32.5), 9), (1, (34.2, 31.7), 4)),
        "layers": [
            label((32.0, 32.6), "Peleset", 0.0, "gold", 40, color=SEA),
            {"type": "route", "path": path((32.5, 32.4), ASHKELON), "t": 0.15, "t1": 0.45, "color": SEA, "width": 5, "curve": 0.2},
            terr(PHILISTIA, 0.4, 0.6, SEA, 0.55),
            label((35.3, 31.4), "Philistines", 0.45, "region"),
            label((33.3, 31.3), "STRONG", 0.75, "gold", 46, color="#5f8f4e"),
        ]}},
    "C5-06": art(photo("Nuragic bronze warrior with horned helmet, Sardinia", "Nuragic bronze warrior figurine horned helmet",
                       "Museo Archeologico Nazionale, Cagliari")),
    "C5-07": {"map": {
        "camera": cam((0, (14.0, 38.0), 22), (1, (11.0, 39.0), 16)),
        "layers": [
            label((13.5, 36.6), "Sherden", 0.0, "gold", 40, color=SEA),
            terr(SARDINIA_L, 0.1, 0.4, SEA, 0.45),
            label((9.0, 41.6), "Sardinia", 0.15, "region"),
            {"type": "route", "path": path((12.8, 37.0), (9.8, 39.5)), "t": 0.25, "t1": 0.5, "color": SEA, "width": 5, "curve": 0.15},
            {"type": "route", "path": path((9.8, 39.5), (12.8, 37.0)), "t": 0.35, "t1": 0.6, "color": SEA, "width": 5, "curve": 0.15},
            label((12.5, 40.6), "POSSIBLE", 0.6, "gold", 46, color="#d98a2b"),
        ]}},
    "C5-08": {"map": {
        "camera": cam((0, (16.0, 38.5), 22), (1, (15.0, 39.5), 20)),
        "layers": [
            label((18.5, 35.4), "Shekelesh", 0.0, "gold", 38, color=SEA),
            {"type": "route", "path": path((18.0, 35.7), SICILY), "t": 0.1, "t1": 0.35, "color": SEA, "dashed": True, "curve": 0.15},
            label((14.0, 37.95), "Sicily", 0.3, "region"),
            label((19.5, 41.8), "Teresh", 0.35, "gold", 38, color=SEA),
            {"type": "route", "path": path((19.0, 41.6), ETRURIA), "t": 0.45, "t1": 0.65, "color": SEA, "dashed": True, "curve": -0.15},
            label((11.0, 43.6), "Etruria", 0.6, "region"),
            label((16.0, 34.0), "GUESS", 0.78, "gold", 46, color="#a3352a"),
        ]}},
    "C5-09": {"map": {
        "camera": cam((0, (28.0, 36.5), 18), (1, (28.5, 36.8), 17)),
        "layers": [
            label((24.0, 34.2), "Ekwesh", 0.0, "gold", 38, color=SEA),
            {"type": "route", "path": path((23.6, 34.5), MYCENAE), "t": 0.08, "t1": 0.3, "color": SEA, "dashed": True, "curve": 0.15},
            label((22.0, 38.5), "Achaeans", 0.25, "region"),
            label((32.5, 34.0), "Denyen", 0.3, "gold", 38, color=SEA),
            {"type": "route", "path": path((32.6, 34.3), (27.0, 37.6)), "t": 0.38, "t1": 0.58, "color": SEA, "dashed": True, "curve": 0.2},
            {"type": "route", "path": path((33.0, 34.3), CILICIA), "t": 0.42, "t1": 0.6, "color": SEA, "dashed": True, "curve": -0.15},
            label((35.6, 37.6), "Danuna", 0.55, "region"),
            label((29.0, 34.3), "DEBATED", 0.68, "gold", 46, color="#d98a2b"),
            label((25.6, 34.0), "Weshesh", 0.82, "gold", 34, color=SEA),
            {"type": "icon", "icon": "question", "at": P((26.9, 34.15)), "t": 0.86, "size": 50},
        ]}},

    # ============================== VI. THE PHILISTINE SECRET ==============================
    "C6-02": {"map": {
        "camera": cam((0, (34.2, 32.2), 5), (1, (34.65, 31.65), 1.6)),
        "layers": [
            label((34.0, 32.0), "Canaan", 0.0, "region"),
            {"type": "dots", "t": 0.25, "stagger": 0.1, "color": SEA, "labels": True, "points": [
                {"at": P(GAZA), "text": "Gaza", "dx": -30}, {"at": P(ASHKELON), "text": "Ashkelon", "dx": -50},
                {"at": P(ASHDOD), "text": "Ashdod", "dx": -40}, {"at": P(EKRON), "text": "Ekron", "dx": 40},
                {"at": P(GATH), "text": "Gath", "dx": 40, "dy": 40}]},
        ]}},
    "C6-03": art(photo("Philistine bichrome pottery", "Philistine bichrome pottery Ashdod")),
    "C6-06": {"map": {
        "camera": cam((0, (32.7, 31.0), 5.5), (1, (33.4, 31.2), 5)),
        "layers": [
            terr(EGYPT_LAND, 0.0, 0.0, EGYPT, 0.35),
            terr(PHILISTIA, 0.0, 0.2, SEA, 0.5),
            {"type": "route", "path": path((31.4, 31.1), (33.2, 31.6), ASHKELON), "t": 0.15, "t1": 0.6, "color": SEA, "width": 5, "curve": 0.2},
            label((32.4, 31.9), "settled", 0.45, "gold", 36),
            label((32.8, 30.3), "or local?", 0.75, "site", 30),
        ]}},
    "C6-10": {"card": {"kind": "number", "value": 10, "label": "people buried at Ashkelon · about 600 years"}},
    "C6-12": {"map": {
        "camera": cam((0, (15.0, 37.0), 46), (1, (18.0, 36.5), 44)),
        "layers": [
            terr(CRETE_L, 0.0, 0.2, SEA, 0.3),
            terr(SARDINIA_L, 0.05, 0.25, SEA, 0.3),
            terr(IBERIA_L, 0.1, 0.3, SEA, 0.22),
            label((4.0, 44.0), "southern Europe", 0.1, "region"),
            *[{"type": "route", "path": path(a, ASHKELON), "t": 0.25 + i * 0.07, "t1": 0.55 + i * 0.07, "color": SEA, "dashed": True,
               "arrow": False, "curve": 0.12, "fadeAt": 0.82} for i, a in enumerate([CRETE, SARDINIA, IBERIA])],
            {"type": "pin", "at": P(ASHKELON), "text": "Ashkelon", "t": 0.2, "color": SEA},
        ]}},

    # ============================== VII. RAIDERS OR REFUGEES? ==============================
    "C7-03": {"map": {
        "camera": cam((0, (32.5, 36.0), 18), (1, (33.0, 36.0), 16)),
        "layers": [
            terr(DROUGHT, 0.05, 0.4, "#9c6a35", 0.2),
            label((34.0, 39.8), "drought", 0.25, "gold", 36),
            *[{"type": "glow", "at": P(p), "t": 0.4 + i * 0.06, "color": "#e09a3a", "radius": 70, "pulse": True}
              for i, p in enumerate([UGARIT, MYCENAE, HATTUSA, ENKOMI])],
            label((24.0, 38.6), "earthquakes", 0.55, "site", 28),
            {"type": "route", "path": path(ENKOMI, (31.0, 34.0), (27.0, 35.4)), "t": 0.6, "t1": 0.85, "color": "#8a6d3b", "dashed": True,
             "arrow": False, "curve": 0.05, "fadeAt": 0.9},
            {"type": "route", "path": path(UGARIT, CARCHEMISH), "t": 0.62, "t1": 0.82, "color": "#8a6d3b", "dashed": True,
             "arrow": False, "curve": 0.0, "fadeAt": 0.92},
        ]}},
    "C7-06": {"map": {
        "camera": cam((0, (31.0, 35.5), 18), (1, (31.5, 35.2), 16)),
        "layers": [
            {"type": "route", "path": path(ENKOMI, (29.0, 35.0), CRETE, MYCENAE), "t": 0.0, "t1": 0.3, "color": "#b5651d", "width": 5,
             "arrow": False, "curve": 0.05, "fadeAt": 0.55, "label": "copper"},
            {"type": "route", "path": path((40.0, 36.5), EMAR, UGARIT, ENKOMI), "t": 0.1, "t1": 0.4, "color": "#7a8a90", "width": 5,
             "arrow": False, "curve": 0.05, "fadeAt": 0.65, "label": "tin"},
            {"type": "route", "path": path(UGARIT, BYBLOS, DAMIETTA), "t": 0.15, "t1": 0.4, "color": "#b5651d", "width": 4,
             "arrow": False, "curve": 0.05, "fadeAt": 0.7},
            {"type": "icon", "icon": "question", "at": P((29.5, 35.4)), "t": 0.6, "size": 48},
            {"type": "icon", "icon": "question", "at": P((37.0, 35.9)), "t": 0.68, "size": 48},
        ]}},
    "C7-11": art(photo("Mummy of Ramesses III (photograph, 1912)", "Ramesses III mummy photograph 1912 Elliot Smith",
                       "Egyptian Museum, Cairo")),
    "C7-12": {"map": {
        "camera": cam((0, (33.8, 31.6), 6), (1, (34.6, 31.8), 4)),
        "layers": [
            {"type": "territory", "polygon": [P(p) for p in CANAAN], "t": 0.0, "t1": 0.0, "color": EGYPT, "opacity": 0.4},
            {"type": "darken", "t": 0.1, "t1": 0.45, "amount": 0.3},
            terr(PHILISTIA, 0.35, 0.75, SEA, 0.65, grow=ASHKELON),
            label((34.0, 31.2), "Philistia", 0.7, "region"),
            label((35.7, 32.3), "Palestine", 0.85, "gold", 34),
        ]}},

    # ============================== EPILOGUE ==============================
    "EP-02": {"map": {
        "camera": cam((0, (32.6, 28.5), 13), (1, (34.0, 32.5), 9)),
        "layers": [
            {"type": "pin", "at": P(THEBES), "text": "Thebes", "t": 0.0, "color": EGYPT},
            {"type": "route", "path": path(THEBES, (31.5, 27.0), MEMPHIS, (31.4, 31.2), PELUSIUM, (34.3, 31.4), DOR),
             "t": 0.1, "t1": 0.9, "color": EGYPT, "dashed": True, "traveller": "boat", "curve": 0.0},
            {"type": "pin", "at": P(DOR), "text": "Dor", "t": 0.85, "color": SEA, "dx": 40},
        ]}},
    "EP-06": {"map": {
        "camera": cam((0, (34.6, 33.3), 4), (1, (35.6, 34.1), 2.4)),
        "layers": [
            {"type": "pin", "at": P(DOR), "text": "Dor", "t": 0.0, "color": SEA, "dx": 40},
            {"type": "route", "path": path(DOR, (34.9, 33.3), BYBLOS), "t": 0.0, "t1": 0.45, "color": EGYPT, "dashed": True, "traveller": "boat", "curve": 0.05},
            {"type": "pin", "at": P(BYBLOS), "text": "Byblos", "t": 0.42, "color": LEVANT, "dx": -40},
            {"type": "glow", "at": P(CEDARS), "t": 0.5, "color": "#5f8f4e", "radius": 60},
            label(CEDARS, "cedar forests", 0.55, "site", 38, color="#4f7a3e", dx=30),
        ]}},
    "EP-10": art(MH_FEATHER, light="sweep"),
    "EP-12": art(photo("Face of a captive, Medinet Habu", "Medinet Habu captive face relief detail", MH), move="push_in"),
    "EP-13": {"card": {"kind": "endscreen", "channel": "History Unfolded",
                       "tiles": ["The Bronze Age Writing No One Can Read", "The Bronze Age Collapse"]}},
}
