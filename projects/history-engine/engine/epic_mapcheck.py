"""Browser-free framing check for MAP beats: draws each map's land and layer points with the
renderer's camera maths and lists pins/labels that land off screen.

  python -m engine.epic_mapcheck ../bronze-age-writing-doc/epic/build/timeline.json map_sheet.jpg
"""
from .config import REMOTION_DIR
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
pub = str(REMOTION_DIR / 'public')
land = json.load(open(f'{pub}/geo/land.json')); land_hi = json.load(open(f'{pub}/geo/land_hi.json'))
tl = json.load(open(sys.argv[1]))
def merc(lon, lat):
    return math.radians(lon), math.log(math.tan(math.pi/4 + math.radians(max(-85, min(85, lat)))/2))
def cam_at(keys, t):
    keys = sorted(keys, key=lambda k: k['t'])
    if t <= keys[0]['t']: k = keys[0]; return k['center'], k['span']
    for a, b in zip(keys, keys[1:]):
        if t <= b['t']:
            u = (t - a['t']) / max(1e-6, b['t'] - a['t']); u = u*u*(3-2*u)
            c = [a['center'][i] + (b['center'][i]-a['center'][i])*u for i in (0,1)]
            s = math.exp(math.log(a['span']) + (math.log(b['span'])-math.log(a['span']))*u)
            return c, s
    k = keys[-1]; return k['center'], k['span']
def proj(c, s):
    k = W*180/(math.pi*s); cx, cy = merc(*c)
    return lambda lon, lat: (W/2 + (merc(lon,lat)[0]-cx)*k, H/2 - (merc(lon,lat)[1]-cy)*k)
def pts(L):
    out = []
    for key in ('at','path','points','polygon','keep','slideTo'):
        v = L.get(key)
        if v is None: continue
        if key == 'points': out += [p['at'] if isinstance(p, dict) else p for p in v]
        elif key in ('path','polygon'): out += v
        else: out.append(v)
    return out
font = ImageFont.load_default()
sheet = []
problems = []
for b in tl['beats']:
    if b['type'] != 'MAP': continue
    m = b['map']
    for t in (0.1, 0.95):
        c, s = cam_at(m['camera'], t); P = proj(c, s)
        im = Image.new('RGB', (W, H), (150, 172, 166)); d = ImageDraw.Draw(im)
        for f in (land_hi if s < 14 else land)['features']:
            g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            for poly in polys:
                ring = poly[0]
                xs = [P(*q) for q in ring]
                if all(x < -200 or x > W+200 for x, _ in xs) or all(y < -200 or y > H+200 for _, y in xs): continue
                d.polygon(xs, fill=(222, 200, 160), outline=(90, 70, 50))
        for L in m['layers']:
            if (L.get('t') or 0) > t: continue
            ps = pts(L)
            col = (180, 40, 30) if L['type'] in ('pin','label','dots') else (40, 60, 140)
            if L['type'] in ('route',) and len(ps) > 1: d.line([P(*p) for p in ps], fill=col, width=4)
            if L['type'] == 'territory': d.polygon([P(*p) for p in ps], outline=(40, 120, 40))
            for p in ps:
                x, y = P(*p)
                d.ellipse([x-8, y-8, x+8, y+8], fill=col)
                if t > 0.5 and not (60 < x < W-60 and 60 < y < H-60) and L['type'] not in ('territory','route','darken'):
                    problems.append(f"{b['id']} {L['type']} {L.get('text','')} off-frame at t={t}: ({x:.0f},{y:.0f})")
            if L.get('text'):
                x, y = P(*ps[0]); d.text((x+12, y-24), L['text'], fill=(0,0,0), font=font)
        d.text((20, 20), f"{b['id']} t={t} span={s:.1f}", fill=(0,0,0), font=font)
        sheet.append(im.resize((480, 270)))
cols = 6; rows = math.ceil(len(sheet)/cols)
out = Image.new('RGB', (480*cols, 270*rows), 'white')
for i, im in enumerate(sheet): out.paste(im, ((i % cols)*480, (i//cols)*270))
out.save(sys.argv[2], quality=80)
print('\n'.join(problems) or 'all layer points in frame')
