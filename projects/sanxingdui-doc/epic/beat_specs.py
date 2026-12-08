"""Beat specs for "Sanxingdui: The Bronze Age City That Shouldn't Exist" (History Unfolded standard v2).

Read by engine/build_epic.py. Every MAP, CARD and ARTEFACT beat is described here; PAINTING and
DIORAMA beats get their motion from the shot list. Beats whose script says "REUSE the image from the
previous shot" reuse that painting with a tighter cut-in (`zoom`) instead of a new generation.

Colours: Sanxingdui bronze-gold, Shang dark red, Zhou teal, the burning Mediterranean in fire orange.

Site plans (pits, walls) are schematic: positions follow the published layout only roughly, so the
captions say "schematic". Distances spoken in the narration are shown as labels.

Artefact photos: `src` stays None until engine/fetch_artefacts.py finds an openly licensed photo
for `query` (it writes assets/artefacts/credits.json). Until then the renderer shows a
"photo pending · licence check" plate. Everything marked rights="check" must be cleared before upload.
"""

# --------------------------------------------------------------------------- colours
SXD_C = "#c9962e"
SHANG = "#8b2a1e"
ZHOU = "#2f7f7a"
FIRE = "#d9622b"
RIVER = "#4f7f9c"
GREY = "#8c8576"

# --------------------------------------------------------------------------- places (lon, lat)
SXD = (104.20, 30.99)
GUANGHAN = (104.28, 30.98)
CHENGDU = (104.07, 30.66)
JINSHA = (104.01, 30.69)
ANYANG = (114.35, 36.10)
ZHENGZHOU = (113.65, 34.75)
MUYE = (113.95, 35.35)
FENGHAO = (108.78, 34.22)
HATTUSA = (34.615, 40.020)
UGARIT = (35.78, 35.60)
MYCENAE = (22.76, 37.73)
PYLOS = (21.67, 37.03)
EMED = (30.0, 36.0)
WUCHENG = (115.40, 28.00)
XINGAN = (115.60, 27.75)
GORGE = (103.75, 31.45)

SICHUAN = [(103.2, 30.7), (103.6, 31.6), (104.6, 32.3), (106.0, 32.3), (107.6, 31.6), (108.3, 30.5),
           (107.2, 29.2), (105.6, 28.8), (104.2, 28.9), (103.4, 29.6)]
SHANG_L = [(111.0, 34.3), (112.4, 35.6), (113.8, 37.1), (115.8, 37.6), (117.4, 36.6), (117.1, 34.6),
           (115.6, 33.4), (113.0, 33.5)]
ZHOU_L = [(106.4, 34.0), (106.9, 35.2), (108.9, 35.4), (110.3, 34.7), (109.6, 33.8), (107.6, 33.6)]
YELLOW_R = [(103.8, 36.1), (105.8, 37.4), (106.6, 39.2), (107.6, 40.4), (109.8, 40.6), (111.0, 39.7),
            (110.5, 37.0), (110.4, 35.6), (111.8, 34.8), (113.6, 34.9), (115.5, 35.4), (116.8, 36.5), (118.6, 37.7)]

# city plan (schematic): walls, the Mamu river through the middle, three mounds and the pit zone to the south
WALL = [(104.187, 30.997), (104.213, 30.997), (104.214, 30.977), (104.186, 30.977), (104.187, 30.997)]
CITY_RIVER = [(104.176, 30.9905), (104.190, 30.9910), (104.200, 30.9898), (104.212, 30.9902), (104.224, 30.9895)]
MOUNDS = [(104.1965, 30.9815), (104.2000, 30.9820), (104.2035, 30.9817)]
PITZONE = (104.2000, 30.9795)


def K(n):
    """Pit n, schematic position inside the sacrificial zone (offsets in 1e-4 degrees)."""
    off = {1: (-2.0, 0.6), 2: (1.0, -1.6), 3: (0.6, 1.6), 4: (-3.0, 2.2), 5: (-1.2, 3.2), 6: (-2.2, 4.0),
           7: (2.6, 0.9), 8: (3.2, 2.6)}[n]
    return (PITZONE[0] + off[0] * 1e-4, PITZONE[1] + off[1] * 1e-4)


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


def art(*images, move="push_in", light="raking", **kw):
    a = {"images": list(images), "move": move, "light": light}
    a.update(kw)
    return {"artefact": a}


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


def terr(poly, t, t1, color, opacity=0.42, grow=None):
    L = {"type": "territory", "polygon": [P(p) for p in poly], "t": t, "t1": t1, "color": color, "opacity": opacity}
    if grow:
        L["growFrom"] = P(grow)
    return L


def pin(at, text, t, color=SXD_C, dx=0):
    L = {"type": "pin", "at": P(at), "text": text, "t": t, "color": color}
    if dx:
        L["dx"] = dx
    return L


def glow(at, t, color=SXD_C, radius=80, pulse=True):
    return {"type": "glow", "at": P(at), "t": t, "color": color, "radius": radius, "pulse": pulse}


def date(text):
    return [{"kind": "DATE", "text": text}]


def reuse(prev, zoom=1.3, focus=(0.5, 0.45)):
    return {"painting": {"image": f"paintings/{prev}.jpg", "zoom": zoom, "focus": list(focus)}}


def reuse_dio(prev):
    return {"diorama": {"image": f"paintings/{prev}.jpg", "glide": "forward"}}


def wall_layers(t, t1=None, rampart=False):
    t1 = t + 0.4 if t1 is None else t1
    L = [{"type": "route", "path": path(*WALL), "t": t, "t1": t1, "color": SXD_C, "width": 8 if rampart else 5,
          "arrow": False, "curve": 0.0}]
    return L


def mounds(t, labels=True):
    L = [{"type": "dots", "t": t, "stagger": 0.05, "color": "#7a6a45", "labels": False,
          "points": [{"at": P(m)} for m in MOUNDS]}]
    if labels:
        L.append(label((MOUNDS[1][0], MOUNDS[1][1] - 0.0016), "three mounds", t + 0.1, "site", 30))
    return L


def pits(ids, t, step=0.06, color=SXD_C):
    out = []
    for i, n in enumerate(ids):
        out.append({"type": "pin", "at": P(K(n)), "text": f"Pit {n}", "t": t + i * step, "color": color})
    return out


PLAN_CAM = (PITZONE[0] + 0.00005, PITZONE[1] + 0.00012)

# --------------------------------------------------------------------------- photos
SM = "Sanxingdui Museum, Guanghan"
JM = "Jinsha Site Museum, Chengdu"
MASK = photo("Bronze mask with protruding eyes, Pit 2", "Sanxingdui bronze mask protruding eyes", SM)
MASK_EYES = photo("Bronze mask with protruding eyes, Pit 2", "Sanxingdui bronze mask protruding eyes", SM, focus=(0.5, 0.4))
MASK_SIDE = photo("The protruding-eye mask in profile", "Sanxingdui mask protruding eyes side view", SM)
MASK_GALLERY = photo("The great mask on display", "Sanxingdui Museum bronze mask gallery", SM)
TREE = photo("Bronze Tree No. 1, Pit 2", "Sanxingdui bronze tree No. 1", SM)
HEADS = photo("Bronze heads, Pit 2", "Sanxingdui bronze heads", SM)
GOLDHEAD = photo("Bronze head with gold-foil mask", "Sanxingdui bronze head gold foil mask", SM)
STANDING = photo("Bronze standing figure, Pit 2", "Sanxingdui bronze standing figure", SM)
JADE = photo("Jade blades (zhang) and discs", "Sanxingdui jade zhang blade bi disc", SM)
DING = photo("Shang bronze ding with taotie pattern", "Shang dynasty bronze ding taotie")
STAFF = photo("Gold staff, Pit 1", "Sanxingdui gold staff", SM)
STAFF_BAND = photo("Engraved band of the gold staff", "Sanxingdui gold staff engraving fish birds arrow", SM)
FRAG = photo("Damaged bronze as excavated", "Sanxingdui damaged bronze excavation")
ZUN = photo("Bronze zun wine vessel, Sanxingdui", "Sanxingdui bronze zun vessel", SM)
ORACLE = photo("Shang oracle bone with incised characters", "Shang oracle bone inscription")
HUAYANG = photo("Chronicles of Huayang (Huayang Guozhi), printed edition", "Huayang Guozhi printed edition page")
HALF_GOLD = photo("Half of a gold mask, Pit 5 (2021)", "Sanxingdui half gold mask 2021", SM)
ALTAR = photo("Bronze altar, Pit 8", "Sanxingdui bronze altar pit 8", SM)
DRAGON = photo("Pig-snouted bronze dragon", "Sanxingdui pig nosed dragon bronze", SM)
GOLDMASK3 = photo("Gold masks from the new pits", "Sanxingdui gold mask pit 3", SM)
HAIRPIN = photo("Bronze head with hairpin hairstyle", "Sanxingdui bronze head hairpin", SM)
BRAID = photo("Bronze head with braid and flat cap", "Sanxingdui bronze head braid flat top", SM)
JINSHA_FIG = photo("Small bronze standing figure, Jinsha", "Jinsha bronze standing figure", JM)
JINSHA_DISC = photo("Gold sun and immortal birds disc, Jinsha", "Jinsha gold sun bird disc", JM)
KNEEL = photo("Kneeling bronze figure with a vessel on its head, Pit 3", "Sanxingdui kneeling figure vessel on head", SM)
KNEEL_BASE = photo("Kneeling figure, the broken base", "Sanxingdui kneeling figure vessel on head", SM, focus=(0.5, 0.75))
BEAST = photo("Bronze beast, Pit 8", "Sanxingdui bronze beast pit 8", SM)
JOINED = photo("The priest on the beast, reassembled", "Sanxingdui kneeling figure riding beast reassembled", SM)


def world(t=0.0):
    return [label((30.0, 33.5), "Mediterranean", t, "sea", 30), label((104.5, 33.5), "Sichuan", t, "region")]


SPECS = {
    # ============================== COLD OPEN ==============================
    "CO-01": {"overlays": date("c. 1200-1150 BC"), "map": {
        "camera": cam((0, (27.0, 36.5), 26), (1, (31.0, 37.8), 16)),
        "layers": [
            label((22.0, 34.6), "Mediterranean Sea", 0.0, "sea", 34),
            label((33.5, 39.4), "Anatolia", 0.05, "region"),
            {"type": "fires", "points": [P(HATTUSA), P(UGARIT), P(MYCENAE), P(PYLOS)], "t": 0.2, "stagger": 0.12},
            label(HATTUSA, "Hattusa", 0.25, "site", 30, dy=-40),
            label(UGARIT, "Ugarit", 0.37, "site", 30, dx=60),
            label(MYCENAE, "Mycenae", 0.49, "site", 30, dy=-40),
            label(PYLOS, "Pylos", 0.61, "site", 30, dy=40),
        ]}},
    "CO-03": {"map": {
        "camera": cam((0, (34.0, 36.0), 22), (0.7, (98.0, 31.5), 24), (1, (104.5, 30.8), 14)),
        "layers": [
            {"type": "fires", "points": [P(HATTUSA), P(UGARIT)], "t": 0.0, "stagger": 0.02},
            {"type": "route", "path": path((36.0, 35.0), (70.0, 35.5), (103.5, 31.0)), "t": 0.1, "t1": 0.75,
             "color": SXD_C, "dashed": True, "arrow": False, "curve": 0.06, "label": "more than 6,000 km"},
            terr(SICHUAN, 0.7, 0.9, SXD_C, 0.4, grow=SXD),
            glow(SXD, 0.75, SXD_C, 110),
            label((105.6, 29.6), "Sichuan Basin", 0.8, "region"),
            label((100.0, 32.6), "Tibetan Plateau", 0.85, "site", 28, color=GREY),
            label((107.5, 33.4), "Qinling Mountains", 0.88, "site", 28, color=GREY),
        ]}},
    "CO-06": art(MASK, TREE, HEADS, move="push_in", light="sweep"),
    "CO-11": {"map": {
        "camera": cam((0, (110.0, 33.0), 18), (1, (109.0, 33.5), 24)),
        "layers": [
            {"type": "route", "path": path(*YELLOW_R), "t": 0.0, "t1": 0.3, "color": SXD_C, "width": 7, "arrow": False, "curve": 0.0},
            label((112.5, 36.0), "Yellow River", 0.15, "gold", 34),
            terr(SICHUAN, 0.0, 0.0, GREY, 0.18),
            glow(SXD, 0.55, SXD_C, 120),
            terr(SICHUAN, 0.6, 0.85, SXD_C, 0.42, grow=SXD),
            label((105.6, 29.6), "Sichuan Basin", 0.7, "region"),
        ]}},
    "CO-12": art(MASK_EYES, move="push_in", light="raking"),
    "CO-13": {"card": {"kind": "title", "title": "Sanxingdui", "subtitle": "The Bronze Age City That Shouldn't Exist"}},

    # ============================== I. THE FARMER'S DITCH ==============================
    "CI-02": {"overlays": date("Late 1920s"), "map": {
        "camera": cam((0, (104.4, 30.6), 5.0), (1, (104.18, 30.85), 0.9)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, SXD_C, 0.25),
            pin(CHENGDU, "Chengdu", 0.1, GREY),
            pin(GUANGHAN, "Guanghan", 0.3, SXD_C, dx=50),
            {"type": "route", "path": path(CHENGDU, GUANGHAN), "t": 0.4, "t1": 0.6, "color": GREY, "dashed": True,
             "arrow": False, "curve": 0.0, "label": "about 40 km"},
            {"type": "dots", "t": 0.7, "stagger": 0.05, "color": "#7a6a45", "labels": False,
             "points": [{"at": P((SXD[0] - 0.012, SXD[1] - 0.008))}, {"at": P((SXD[0], SXD[1] - 0.007))},
                        {"at": P((SXD[0] + 0.012, SXD[1] - 0.008))}]},
            label((SXD[0], SXD[1] - 0.05), "three mounds", 0.75, "site", 28),
        ]}},
    "CI-05": {"card": {"kind": "text", "text": "1927", "sub": "long given as 1929 · archive research"}},
    "CI-06": art(JADE, move="pan_right"),
    "CI-08": reuse("CI-07", 1.3, (0.45, 0.4)),
    "CI-11": reuse_dio("CI-10"),
    "CI-12": {"map": {
        "camera": cam((0, (104.200, 30.982), 0.018), (1, SXD, 0.05)),
        "layers": [
            *mounds(0.0),
            *wall_layers(0.45, 0.9),
            label((104.215, 30.999), "city wall", 0.85, "gold", 34),
        ]}},

    # ============================== II. SUMMER, 1986 ==============================
    "CII-02": {"map": {
        "camera": cam((0, SXD, 0.06), (1, (104.200, 30.987), 0.045)),
        "layers": [
            *mounds(0.0, labels=False),
            *wall_layers(0.25, 0.7, rampart=True),
            {"type": "route", "path": path(*CITY_RIVER), "t": 0.2, "t1": 0.4, "color": RIVER, "width": 5, "arrow": False, "curve": 0.0},
            label((104.200, 30.9995), "rampart up to 40 m thick at its base", 0.7, "gold", 32),
            label((104.200, 30.974), "site plan (schematic)", 0.8, "site", 24, color=GREY),
        ]}},
    "CII-05": reuse("CII-04", 1.3, (0.5, 0.6)),
    "CII-06": {"overlays": date("14 August 1986"), "map": {
        "camera": cam((0, PLAN_CAM, 0.0020), (1, PLAN_CAM, 0.0015)),
        "layers": [
            *pits([1], 0.05),
            glow(K(1), 0.05, SXD_C, 50, False),
            *pits([2], 0.4),
            glow(K(2), 0.42, FIRE, 70),
            {"type": "route", "path": path(K(1), K(2)), "t": 0.45, "t1": 0.6, "color": GREY, "dashed": True,
             "arrow": False, "curve": 0.0, "label": "20-30 m"},
            label((PITZONE[0], PITZONE[1] - 0.00035), "pits (schematic)", 0.7, "site", 24, color=GREY),
        ]}},
    "CII-08": reuse("CII-07", 1.3, (0.5, 0.55)),
    "CII-10": art(STANDING, move="pan_up"),
    "CII-12": {"card": {"kind": "number", "value": 2.62, "decimals": 2, "suffix": " m",
                        "label": "tall with his pedestal · about 180 kg"}},
    "CII-13": {"map": {
        "camera": cam((0, SXD, 14), (1, (70.0, 32.0), 110)),
        "layers": [
            glow(SXD, 0.0, SXD_C, 120),
            pin(SXD, "Sanxingdui", 0.05),
            label((SXD[0], SXD[1] + 8.0), "tallest surviving bronze human figure of its age", 0.45, "gold", 34),
        ]}},
    "CII-14": art(HEADS, GOLDHEAD, move="pan_right"),
    "CII-16": art(MASK, move="pull_out", light="sweep"),
    "CII-17": art(MASK_SIDE, move="pan_left"),
    "CII-19": {"map": {
        "camera": cam((0, (106.0, 31.5), 9), (1, (110.5, 34.0), 15)),
        "layers": [
            terr(SICHUAN, 0.0, 0.1, SXD_C, 0.42),
            label((105.6, 29.6), "Sichuan Basin", 0.05, "region"),
            terr(SHANG_L, 0.3, 0.6, SHANG, 0.42),
            {"type": "route", "path": path(*YELLOW_R), "t": 0.3, "t1": 0.7, "color": RIVER, "width": 5, "arrow": False, "curve": 0.0},
            label((114.6, 36.0), "Shang heartland", 0.55, "region"),
            label((109.5, 38.2), "Yellow River", 0.65, "sea", 30),
        ]}},
    "CII-20": art(DING, move="push_in"),
    "CII-21": art(DING, HEADS, move="push_in"),
    "CII-22": {"map": {
        "camera": cam((0, PLAN_CAM, 0.0018), (1, K(2), 0.0010)),
        "layers": [
            *pits([1, 2], 0.0, 0.0),
            glow(K(2), 0.1, FIRE, 80),
            label((K(2)[0], K(2)[1] + 0.00016), "pieces of a bronze tree", 0.45, "gold", 34),
        ]}},
    "CII-23": art(TREE, move="pan_up"),
    "CII-25": reuse("CII-24", 1.3, (0.65, 0.35)),
    "CII-26": art(STAFF, move="pan_right"),
    "CII-27": art(STAFF_BAND, move="pan_right"),
    "CII-30": reuse("CII-29", 1.3, (0.5, 0.65)),
    "CII-31": art(FRAG, move="push_in", fadeToBlack=True),

    # ============================== III. A CITY WITHOUT WORDS ==============================
    "CIII-02": {"map": {
        "camera": cam((0, (108.0, 33.0), 18), (1, (104.8, 30.8), 7)),
        "layers": [
            terr(SICHUAN, 0.0, 0.2, SXD_C, 0.3),
            glow(SXD, 0.35, SXD_C, 90),
            pin(SXD, "Sanxingdui", 0.4),
            label((SXD[0], SXD[1] - 1.2), "founded c. 1600 BC", 0.6, "gold", 34),
        ]}},
    "CIII-03": {"map": {
        "camera": cam((0, (109.0, 33.5), 16), (1, (104.6, 30.9), 5)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, SXD_C, 0.3),
            terr(SHANG_L, 0.05, 0.4, SHANG, 0.42, grow=ZHENGZHOU),
            label((114.6, 36.0), "Shang", 0.3, "region"),
            pin(SXD, "Sanxingdui", 0.1),
            label((SXD[0], SXD[1] - 0.9), "about 3.5 sq km within the walls", 0.7, "gold", 32),
        ]}},
    "CIII-04": {"map": {
        "camera": cam((0, (104.200, 30.992), 0.05), (1, (104.200, 30.983), 0.045)),
        "layers": [
            *wall_layers(0.0, 0.3),
            {"type": "route", "path": path(*CITY_RIVER), "t": 0.2, "t1": 0.45, "color": RIVER, "width": 5, "arrow": False, "curve": 0.0},
            label((104.200, 30.9935), "palaces & workshops", 0.45, "region"),
            label((104.200, 30.9835), "sacred zone & pits", 0.65, "region"),
            glow(PITZONE, 0.7, FIRE, 60),
            label((104.200, 30.974), "city plan (schematic)", 0.8, "site", 24, color=GREY),
        ]}},
    "CIII-07": {"map": {
        "camera": cam((0, (106.0, 31.0), 9), (1, (108.5, 30.0), 22)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, SXD_C, 0.3),
            terr(SHANG_L, 0.0, 0.1, SHANG, 0.4),
            label((114.6, 36.0), "Shang", 0.05, "region"),
            pin(SXD, "Sanxingdui", 0.0),
            {"type": "route", "path": path(ZHENGZHOU, (109.0, 33.5), SXD), "t": 0.15, "t1": 0.45, "color": SHANG,
             "dashed": True, "curve": 0.1, "label": "about 1,200 km"},
            {"type": "route", "path": path((101.0, 23.5), (102.5, 27.5), SXD), "t": 0.35, "t1": 0.6, "color": SXD_C, "curve": 0.1},
            label((101.0, 23.0), "ivory", 0.55, "site", 30),
            {"type": "route", "path": path((110.0, 21.5), (107.5, 26.0), SXD), "t": 0.5, "t1": 0.75, "color": SXD_C, "curve": -0.1},
            label((110.5, 21.0), "cowrie shells", 0.7, "site", 30),
            label((111.5, 32.5), "bronze vessel styles", 0.45, "site", 30, color=SHANG),
        ]}},
    "CIII-08": art(ZUN, move="pan_left"),
    "CIII-09": {"card": {"kind": "quote", "style": "voice",
                         "attribution": "Rowan Flad, archaeologist, Harvard University · Archaeology magazine, 2024",
                         "lines": ["Sichuan was left out of the grand narrative of the origins of Chinese history."]}},
    "CIII-10": {"map": {
        "camera": cam((0, (109.0, 33.5), 16), (1, ANYANG, 4)),
        "layers": [
            terr(SHANG_L, 0.0, 0.0, SHANG, 0.4),
            pin(SXD, "Sanxingdui", 0.0),
            glow(ANYANG, 0.4, SHANG, 70),
            pin(ANYANG, "Anyang", 0.45, SHANG),
        ]}},
    "CIII-11": art(ORACLE, move="pan_right"),
    "CIII-13": {"card": {"kind": "slots", "count": 3, "glyphs": "???", "label": "NAME · DATE · KING"}},
    "CIII-15": {"card": {"kind": "quote", "style": "voice",
                         "attribution": "Yu Lei, Sichuan Provincial Institute of Cultural Relics and Archaeology",
                         "lines": ["It's hard to imagine that the people could create their city",
                                   "and complex bronzes without any written records."]}},

    # ============================== IV. THE KING WITH UPRIGHT EYES ==============================
    "CIV-02": {"map": {
        "camera": cam((0, (105.0, 30.8), 7), (1, (104.6, 30.7), 4.5)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, SXD_C, 0.25),
            {"type": "darken", "t": 0.1, "t1": 0.6, "amount": 0.35},
            label((104.8, 30.6), "Shu", 0.35, "gold", 90),
        ]}},
    "CIV-04": art(HUAYANG, move="push_in"),
    "CIV-06": {"card": {"kind": "quote", "style": "inscription",
                        "attribution": "Chang Qu, Chronicles of Huayang, 4th century AD",
                        "lines": ["There was a Marquis of Shu, Cancong.", "His eyes were upright.",
                                  "He was the first to call himself king."]}},
    "CIV-07": art(MASK_EYES, move="push_in"),
    "CIV-08": art(MASK_GALLERY, move="push_in"),
    "CIV-09": art(MASK_GALLERY, move="pan_left", light="sweep"),
    "CIV-12": {"map": {
        "camera": cam((0, (104.4, 30.8), 3.2), (1, SXD, 1.6)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, SXD_C, 0.25),
            pin(SXD, "Sanxingdui", 0.0),
            glow(SXD, 0.2, SXD_C, 120),
            label((SXD[0], SXD[1] + 0.45), "Yufu, the Fish-Cormorant king (legend)", 0.25, "gold", 36),
            {"type": "route", "path": path((103.6, 31.4), SXD, (104.6, 30.4)), "t": 0.5, "t1": 0.85, "color": RIVER,
             "width": 5, "arrow": False, "curve": 0.05},
        ]}},
    "CIV-13": {"card": {"kind": "scale", "left": "c. 1100 BC", "right": "4th century AD", "band": [0.02, 0.98],
                        "markers": [{"pos": 0.02, "label": "pits filled"},
                                    {"pos": 0.98, "label": "Chang Qu writes", "highlight": True}],
                        "caption": "more than 1,000 years apart"}},
    "CIV-16": {"card": {"kind": "quote", "style": "voice",
                        "attribution": "Li Bai, 'Hard Roads to Shu', 8th century AD",
                        "lines": ["Cancong and Yufu:", "how lost in mist the founding of their realm."]}},
    "CIV-17": {"overlays": date("c. 1046 BC"), "map": {
        "camera": cam((0, (109.0, 33.0), 16), (1, (112.0, 34.5), 10)),
        "layers": [
            terr(SHANG_L, 0.0, 0.0, SHANG, 0.42),
            label((115.0, 36.6), "Shang", 0.0, "region"),
            terr(ZHOU_L, 0.0, 0.1, ZHOU, 0.45),
            label((108.3, 35.6), "Zhou", 0.05, "region"),
            {"type": "route", "path": path(FENGHAO, (111.5, 35.2), MUYE), "t": 0.15, "t1": 0.55, "color": ZHOU, "width": 6, "curve": 0.05},
            {"type": "route", "path": path((107.5, 33.0), (110.5, 34.2), MUYE), "t": 0.25, "t1": 0.6, "color": ZHOU, "width": 4, "curve": -0.1},
            {"type": "route", "path": path(SXD, (108.5, 32.5), MUYE), "t": 0.4, "t1": 0.75, "color": SXD_C, "dashed": True,
             "curve": 0.12, "label": "Shu?"},
            pin(MUYE, "Muye", 0.6, SHANG, dx=40),
        ]}},
    "CIV-18": {"card": {"kind": "quote", "style": "inscription",
                        "attribution": "Book of Documents, 'Speech at Mu'",
                        "lines": ["...the men of Yong, Shu, Qiang, Mao,", "Wei, Lu, Peng and Pu."]}},
    # Greek-looking temple on the hill (top right): cut in on the diggers and the survey flag
    "CIV-21": {"painting": {"image": "paintings/CIV-21.jpg", "zoom": 1.5, "focus": [0.35, 0.64], "move": "pan_right"}},
    "CIV-20": {"type": "CARD", "card": {"kind": "scale", "left": "1200 BC", "right": "1000 BC", "band": [0.5, 0.75],
                                        "markers": [{"pos": 0.6, "label": "pits filled c. 1100-1050 BC"},
                                                    {"pos": 0.77, "label": "Battle of Muye c. 1046 BC", "highlight": True}],
                                        "caption": "the dates sit side by side"}},

    # ============================== V. EIGHT PITS ==============================
    "CV-03": reuse_dio("CV-02"),
    # the AI image put a Greek-looking temple on the hill (top right): a tighter cut-in keeps it out of frame
    "CV-05": {"painting": {"image": "paintings/CV-05.jpg", "zoom": 1.5, "focus": [0.4, 0.62], "move": "push_in"}},
    # a European-looking village at the right edge: shown as a painting, cut in on the joining fragments
    "CV-11": {"type": "PAINTING", "painting": {"image": "paintings/CV-11.jpg", "zoom": 1.8, "focus": [0.46, 0.42], "move": "push_in"}},
    "CVI-02": {"painting": {"image": "paintings/CVI-02.jpg", "zoom": 1.6, "focus": [0.6, 0.72]}},
    "CV-04": {"map": {
        "camera": cam((0, PLAN_CAM, 0.0019), (1, PLAN_CAM, 0.0016)),
        "layers": [
            *pits([1, 2], 0.0, 0.0),
            glow(K(1), 0.0, SXD_C, 40, False),
            glow(K(2), 0.0, SXD_C, 40, False),
            *pits([3, 4, 5, 6, 7, 8], 0.15, 0.08, FIRE),
            label((PITZONE[0], PITZONE[1] + 0.00055), "8 pits", 0.75, "gold", 40),
            label((PITZONE[0], PITZONE[1] - 0.00035), "schematic", 0.8, "site", 24, color=GREY),
        ]}},
    "CV-06": art(HALF_GOLD, move="push_in"),
    "CV-07": art(HALF_GOLD, GOLDHEAD, move="pan_right"),
    "CV-08": art(GOLDHEAD, move="pan_left", light="sweep"),
    "CV-09": {"card": {"kind": "number", "value": 13000, "suffix": "+", "label": "numbered objects from the new pits by 2022"}},
    "CV-10": art(ALTAR, DRAGON, GOLDMASK3, move="push_in"),
    "CV-12": {"map": {
        "camera": cam((0, PLAN_CAM, 0.0017), (1, PLAN_CAM, 0.0017)),
        "layers": [
            *pits([1, 2, 3, 4, 5, 6, 7, 8], 0.0, 0.0),
            {"type": "route", "path": path(K(1), K(2), K(7), K(3), K(8), K(4), K(1)), "t": 0.15, "t1": 0.8,
             "color": "#f0c76a", "width": 4, "arrow": False, "curve": 0.0},
            label((PITZONE[0], PITZONE[1] + 0.00055), "pieces of the same objects", 0.7, "gold", 34),
        ]}},
    "CV-15": {"card": {"kind": "text", "text": "1201-1012 BC", "sub": "radiocarbon · announced 2025"}},
    "CV-16": {"type": "CARD", "card": {"kind": "scale", "left": "1250 BC", "right": "1000 BC", "band": [0.6, 0.8],
                                       "markers": [{"pos": 0.196, "label": "1201 BC"}, {"pos": 0.952, "label": "1012 BC"},
                                                   {"pos": 0.7, "label": "c. 1100-1050 BC (burnt bamboo)", "highlight": True}],
                                       "caption": "radiocarbon ranges for the burial"}},
    "CV-17": {"overlays": date("c. 1200-1000 BC"), "map": {
        "camera": cam((0, (68.0, 34.0), 70), (1, (68.0, 33.0), 95)),
        "layers": [
            {"type": "fires", "points": [P(HATTUSA), P(UGARIT), P(MYCENAE), P(PYLOS)], "t": 0.05, "stagger": 0.05},
            label((28.0, 31.5), "Mediterranean collapse", 0.2, "region"),
            glow(SXD, 0.35, SXD_C, 110),
            pin(SXD, "Sanxingdui pits", 0.4, FIRE),
        ]}},

    # ============================== VI. WHY BURY THE GODS? ==============================
    "CVI-05": {"card": {"kind": "names", "caption": "Three explanations", "names": ["1  Disaster", "2  Revolution", "3  Ritual"],
                        "start": 0.2, "step": 0.15}},
    "CVI-08": art(HAIRPIN, BRAID, move="push_in"),
    "CVI-10": {"map": {
        "camera": cam((0, (109.0, 33.0), 15), (1, (109.5, 33.5), 16)),
        "layers": [
            terr(SHANG_L, 0.0, 0.0, SHANG, 0.4),
            label((115.0, 36.6), "Shang", 0.0, "region"),
            terr(ZHOU_L, 0.0, 0.0, ZHOU, 0.42),
            label((108.3, 35.6), "Zhou", 0.0, "region"),
            pin(SXD, "Sanxingdui", 0.0),
            {"type": "route", "path": path(SXD, (110.0, 33.0), ANYANG), "t": 0.1, "t1": 0.55, "color": SHANG, "dashed": True,
             "curve": 0.1, "endText": True},
            {"type": "route", "path": path(SXD, (106.5, 32.8), FENGHAO), "t": 0.25, "t1": 0.7, "color": ZHOU, "dashed": True,
             "curve": -0.1, "endText": True},
        ]}},
    "CVI-12": {"overlays": [{"kind": "CAPTION", "text": "3  Ritual"}]},
    "CVI-14": {"card": {"kind": "options", "title": "Three explanations", "options": ["Disaster", "Revolution", "Ritual"]}},
    "CVI-16": reuse_dio("CVI-15"),
    "CVI-19": {"map": {
        "camera": cam((0, (104.0, 31.1), 1.6), (1, (104.05, 30.95), 2.2)),
        "layers": [
            pin(SXD, "Sanxingdui", 0.0),
            {"type": "route", "path": path(GORGE, (103.95, 31.2), SXD, (104.4, 30.85)), "t": 0.0, "t1": 0.0, "color": RIVER,
             "width": 6, "arrow": False, "curve": 0.05, "fadeAt": 0.25},
            {"type": "route", "path": path(GORGE, (103.85, 31.05), (103.98, 30.8), JINSHA), "t": 0.3, "t1": 0.7, "color": RIVER,
             "width": 6, "curve": 0.05},
            {"type": "darken", "t": 0.5, "t1": 0.8, "amount": 0.3, "keep": P(JINSHA), "keepRadius": 160},
            {"type": "dots", "t": 0.75, "color": "#e8d9b0", "labels": False, "points": [{"at": P(JINSHA)}]},
        ]}},
    "CVI-20": {"card": {"kind": "quote", "style": "voice",
                        "attribution": "Fan Niannian, river scientist, Tsinghua University · a hypothesis",
                        "lines": ["The current explanations for why it disappeared are war and flood,",
                                  "but both are not very convincing."]}},
    "CVI-21": {"overlays": date("2001"), "map": {
        "camera": cam((0, (104.05, 30.85), 1.2), (1, JINSHA, 0.5)),
        "layers": [
            pin(SXD, "Sanxingdui", 0.0, GREY),
            pin(CHENGDU, "Chengdu", 0.05, GREY, dx=60),
            glow(JINSHA, 0.15, SXD_C, 90),
            pin(JINSHA, "Jinsha", 0.2, SXD_C, dx=-50),
            {"type": "icon", "icon": "disc", "at": P((JINSHA[0] - 0.08, JINSHA[1] - 0.06)), "t": 0.55, "size": 52},
            label((JINSHA[0] - 0.08, JINSHA[1] - 0.11), "gold masks", 0.58, "site", 28),
            label((JINSHA[0] + 0.1, JINSHA[1] - 0.09), "elephant tusks", 0.5, "site", 28),
        ]}},
    "CVI-22": art(JINSHA_FIG, STANDING, move="push_in"),
    "CVI-23": art(JINSHA_DISC, move="push_in", light="sweep"),

    # ============================== AFTERMATH ==============================
    "AF-01": {"map": {
        "camera": cam((0, (112.0, 35.0), 10), (1, (110.0, 33.5), 16)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, GREY, 0.2),
            {"type": "route", "path": path(*YELLOW_R), "t": 0.05, "t1": 0.4, "color": SXD_C, "width": 8, "arrow": False, "curve": 0.0},
            label((113.0, 36.0), "Yellow River", 0.3, "gold", 34),
        ]}},
    "AF-02": {"map": {
        "camera": cam((0, (110.0, 33.5), 16), (1, (109.0, 32.5), 22)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, GREY, 0.2),
            {"type": "route", "path": path(*YELLOW_R), "t": 0.0, "t1": 0.0, "color": SXD_C, "width": 8, "arrow": False, "curve": 0.0},
            {"type": "route", "path": path((113.0, 35.0), (117.5, 31.0)), "t": 0.15, "t1": 0.45, "color": SXD_C, "curve": 0.05},
            {"type": "route", "path": path((112.0, 35.0), (113.0, 29.5)), "t": 0.2, "t1": 0.5, "color": SXD_C, "curve": -0.05},
            {"type": "route", "path": path((114.5, 35.5), (118.5, 39.5)), "t": 0.25, "t1": 0.55, "color": SXD_C, "curve": 0.05},
            {"type": "route", "path": path((110.5, 35.0), (106.5, 33.0)), "t": 0.3, "t1": 0.6, "color": SXD_C, "curve": 0.05},
            label((105.6, 29.6), "Sichuan: a footnote", 0.75, "site", 30, color=GREY),
        ]}},
    "AF-03": {"map": {
        "camera": cam((0, (105.0, 30.8), 7), (0.5, (105.0, 30.8), 7), (1, (110.0, 32.0), 20)),
        "layers": [
            terr(SICHUAN, 0.0, 0.25, SXD_C, 0.5, grow=SXD),
            pin(SXD, "Sanxingdui", 0.1),
            terr(SHANG_L, 0.0, 0.0, SHANG, 0.35),
            {"type": "route", "path": path(SXD, (109.0, 33.5), ZHENGZHOU), "t": 0.3, "t1": 0.5, "color": GREY, "dashed": True,
             "arrow": False, "curve": 0.08, "label": "contact"},
            glow(WUCHENG, 0.6, "#c07a3a", 70),
            pin(WUCHENG, "Wucheng", 0.62, "#c07a3a", dx=60),
            glow(XINGAN, 0.65, "#c07a3a", 60),
            pin(XINGAN, "Xin'gan", 0.67, "#c07a3a", dx=-60),
            glow(ANYANG, 0.7, SHANG, 60),
        ]}},
    "AF-04": {"map": {
        "camera": cam((0, (110.0, 32.0), 20), (1, (109.0, 31.5), 24)),
        "layers": [
            terr(SICHUAN, 0.0, 0.0, SXD_C, 0.5),
            pin(SXD, "Sanxingdui", 0.0),
            terr(SHANG_L, 0.0, 0.0, SHANG, 0.35),
            label((115.0, 36.6), "Shang", 0.0, "region"),
            pin(WUCHENG, "Wucheng", 0.0, "#c07a3a", dx=60),
            pin(XINGAN, "Xin'gan", 0.0, "#c07a3a", dx=-60),
            label((109.5, 27.0), "many centres", 0.45, "gold", 40),
        ]}},
    "AF-05": art(MASK, move="hold"),
    "AF-06": art(MASK_EYES, move="push_in", light="none", fadeToBlack=True),
    "AF-09": reuse("AF-08", 1.3, (0.4, 0.5)),
    "AF-10": {"map": {
        "camera": cam((0, (68.0, 34.0), 85), (1, (68.0, 33.0), 100)),
        "layers": [
            {"type": "fires", "points": [P(HATTUSA), P(UGARIT), P(MYCENAE), P(PYLOS)], "t": 0.05, "stagger": 0.05},
            label((28.0, 31.5), "palaces burning", 0.15, "region"),
            glow(SXD, 0.3, SXD_C, 120),
            pin(SXD, "Sanxingdui", 0.32, FIRE),
            label((80.0, 22.0), "neither knew the other existed", 0.7, "gold", 34),
        ]}},

    # ============================== EPILOGUE ==============================
    "EP-02": art(KNEEL, move="pan_up"),
    "EP-03": art(KNEEL, move="pan_left", light="sweep"),
    "EP-04": art(KNEEL_BASE, move="push_in"),
    "EP-05": art(BEAST, move="pan_right"),
    "EP-08": {"map": {
        "camera": cam((0, PLAN_CAM, 0.0017), (1, PLAN_CAM, 0.0013)),
        "layers": [
            *pits([1, 2, 4, 5, 6, 7], 0.0, 0.0, GREY),
            *pits([3], 0.1, 0.0, FIRE),
            label((K(3)[0], K(3)[1] + 0.00012), "kneeling priest", 0.2, "gold", 30),
            *pits([8], 0.35, 0.0, FIRE),
            label((K(8)[0], K(8)[1] + 0.00012), "bronze beast", 0.45, "gold", 30),
            {"type": "route", "path": path(K(3), K(8)), "t": 0.55, "t1": 0.8, "color": "#f0c76a", "dashed": True,
             "arrow": False, "curve": 0.2},
        ]}},
    "EP-09": art(JOINED, move="push_in", light="sweep"),
    # Fujian-style round houses at the right edge: cut in to keep only the dig shelters and the valley
    "EP-11": {"type": "PAINTING", "painting": {"image": "paintings/EP-11.jpg", "zoom": 1.35, "focus": [0.42, 0.55], "move": "push_in"}},
    "EP-12": {"card": {"kind": "endscreen", "channel": "History Unfolded",
                       "tiles": ["Who Were the Sea Peoples?", "The Bronze Age Writing No One Can Read"]}},
}
