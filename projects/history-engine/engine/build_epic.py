"""Build an EpicDoc timeline (History Unfolded standard v2) from a standard shot list.

Inputs, all inside one episode folder (e.g. projects/bronze-age-writing-doc/epic/):
  shotlist.json     the standard shot list (chapters[].beats[] or beats[]), each beat with
                    id, type (MAP|PAINTING|DIORAMA|ARTEFACT|CARD), duration_s, narration and
                    visual/animation or image_prompt/motion_prompt, optional overlay
  voice.json        {"voice": {...}, "chunks": [{"url", "d": [line seconds...]}],
                     "segs": [{"beat", "text", "pre", "post"}...]}  (segs in chunk order)
  beat_specs.py     SPECS = {beat_id: partial EpicBeat}, optional MUSIC_FILES
  assets/           paintings/<beat id>.jpg, artefacts/*, music/M*.mp3

Outputs (episode folder build/ and remotion/public/episodes/<slug>/):
  timeline.json     props for the EpicDoc composition
  narration_plan.json  where each narration line sits on the timeline (for the audio mix)
  music_plan.json   which music cue plays where
  subtitles.srt
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import unicodedata
from pathlib import Path
from typing import Any

from .config import REMOTION_DIR

FPS = 30
MIN_BEAT_S = 2.0
SUB_MAX_CHARS = 84

# --------------------------------------------------------------------------- scripts

def _aegean_tables() -> tuple[dict[str, str], dict[str, str]]:
    """Transliteration -> glyph for Linear B, and Linear A by the shared AB sign number."""
    lb: dict[str, str] = {}
    lb_num: dict[str, int] = {}
    for cp in range(0x10000, 0x1005E):
        try:
            name = unicodedata.name(chr(cp))
        except ValueError:
            continue
        m = re.match(r"LINEAR B SYLLABLE B(\d+) (\w+)$", name)
        if m:
            val = m.group(2).lower()
            lb[val] = chr(cp)
            lb_num[val] = int(m.group(1))
    la: dict[str, str] = {}
    for val, num in lb_num.items():
        try:
            la[val] = unicodedata.lookup(f"LINEAR A SIGN AB{num:03d}")
        except KeyError:
            pass
    return lb, la


_LB, _LA = _aegean_tables()


def lb(text: str) -> str:
    """'ko-no-so a-mi-ni-so' -> Linear B glyphs (words kept apart by a space)."""
    return " ".join("".join(_LB[s] for s in w.split("-")) for w in text.split())


def la(text: str) -> str:
    """Linear A glyphs for a transliteration, using the Linear B sound values (AB signs only)."""
    return " ".join("".join(_LA[s] for s in w.split("-")) for w in text.split())


# --------------------------------------------------------------------------- loading

def load_shotlist(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Returns (meta, beats) with each beat carrying 'chapter' (index) and 'chapter_title'."""
    if path.is_dir():
        files = sorted(path.glob("*.json"))
        data = {"chapters": [json.loads(f.read_text()) for f in files]}
    else:
        data = json.loads(path.read_text())
    beats: list[dict[str, Any]] = []
    if "chapters" in data:
        for ci, ch in enumerate(data["chapters"]):
            for b in ch.get("beats", []):
                beats.append({**b, "chapter": ci, "chapter_title": ch.get("title", "")})
    else:
        for b in data.get("beats", []):
            beats.append({**b, "chapter": b.get("chapter", 0), "chapter_title": b.get("chapter_title", "")})
    meta = {k: v for k, v in data.items() if k not in ("chapters", "beats")}
    return meta, beats


def load_specs(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("episode_beat_specs", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_time(s: str) -> float:
    parts = [float(p) for p in str(s).split(":")]
    t = 0.0
    for p in parts:
        t = t * 60 + p
    return t


# --------------------------------------------------------------------------- defaults

_MOVES = [
    ("pull", "pull_out"), ("tilt up", "pan_up"), ("crane up", "pan_up"), ("tilt down", "pan_down"),
    ("pan left", "pan_left"), ("pan right", "pan_right"), ("dolly along", "pan_right"), ("dolly past", "push_in"),
    ("dolly", "pan_right"), ("drift", "drift"), ("static", "hold"), ("push", "push_in"), ("rack focus", "push_in"),
]


def default_move(text: str) -> str:
    t = text.lower()
    for key, mv in _MOVES:
        if key in t:
            return mv
    return "push_in"


def default_particles(text: str) -> list[str]:
    t = text.lower()
    out = []
    for key, p in (("ember", "embers"), ("fire", "embers"), ("flame", "embers"), ("smoke", "smoke"), ("fog", "fog"),
                   ("mist", "fog"), ("haze", "fog"), ("cloud", "fog"), ("rain", "rain"), ("spark", "sparks"), ("dust", "dust")):
        if key in t and p not in out:
            out.append(p)
    return out or ["dust"]


def default_glide(text: str) -> str:
    t = text.lower()
    if "orbit" in t:
        return "orbit_left"
    if "descent" in t or "descend" in t:
        return "crane_down"
    return "forward"


def parse_overlay(raw: str | None) -> list[dict[str, Any]]:
    if not raw:
        return []
    m = re.match(r'\s*(DATE|NAMEPLATE|NUMBER|CAPTION)\s*:\s*"?(.*?)"?\s*$', raw)
    if not m:
        return []
    kind, text = m.group(1), m.group(2)
    if kind == "NAMEPLATE" and " — " in text:
        name, sub = text.split(" — ", 1)
        return [{"kind": kind, "text": name, "sub": sub}]
    return [{"kind": kind, "text": text}]


def chapter_card(title: str) -> dict[str, Any]:
    if " — " in title:
        num, name = title.split(" — ", 1)
        return {"kind": "chapter", "numeral": num.strip(), "title": name.strip()}
    return {"kind": "chapter", "numeral": "", "title": title}


# --------------------------------------------------------------------------- subtitles

def split_sub(text: str, start: float, end: float) -> list[tuple[float, float, str]]:
    text = text.strip()
    if len(text) <= SUB_MAX_CHARS:
        return [(start, end, text)]
    pieces = re.split(r"(?<=[.,;:?!—])\s+", text)
    chunks: list[str] = []
    cur = ""
    for p in pieces:
        if cur and len(cur) + 1 + len(p) > SUB_MAX_CHARS:
            chunks.append(cur)
            cur = p
        else:
            cur = f"{cur} {p}".strip()
    if cur:
        chunks.append(cur)
    # a chunk still too long: split on words
    final: list[str] = []
    for c in chunks:
        while len(c) > SUB_MAX_CHARS:
            cut = c.rfind(" ", 0, SUB_MAX_CHARS)
            cut = cut if cut > 20 else SUB_MAX_CHARS
            final.append(c[:cut].strip())
            c = c[cut:].strip()
        final.append(c)
    total = sum(len(c) for c in final) or 1
    out = []
    t = start
    for c in final:
        d = (end - start) * len(c) / total
        out.append((t, t + d, c))
        t += d
    return out


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# --------------------------------------------------------------------------- build

def build_epic(episode_dir: Path, slug: str | None = None, show_subtitles: bool = False) -> Path:
    episode_dir = episode_dir.resolve()
    slug = slug or episode_dir.parent.name.removesuffix("-doc")
    meta, beats = load_shotlist(episode_dir / "shotlist.json")
    voice = json.loads((episode_dir / "voice.json").read_text())
    mod = load_specs(episode_dir / "beat_specs.py")
    SPECS: dict[str, dict[str, Any]] = getattr(mod, "SPECS", {})
    from .fetch_artefacts import apply_credits

    apply_credits(SPECS, episode_dir)

    # ---- narration lines in voice order, with their place inside each chunk
    durs = [d for ch in voice["chunks"] for d in ch["d"]]
    segs = voice["segs"]
    if len(durs) != len(segs):
        raise ValueError(f"voice.json: {len(segs)} lines but {len(durs)} durations")
    lines = []
    k = 0
    for ci, ch in enumerate(voice["chunks"]):
        src = 0.0
        for li, d in enumerate(ch["d"]):
            s = segs[k]
            lines.append({**s, "chunk": ci, "line": li, "src": src, "d": d})
            src += d
            k += 1
    by_beat: dict[str, list[dict[str, Any]]] = {}
    for ln in lines:
        by_beat.setdefault(ln["beat"], []).append(ln)

    # ---- group "(continues)" beats with the beat they continue
    groups: list[list[dict[str, Any]]] = []
    for b in beats:
        cont = b.get("narration", "").strip().lower() == "(continues)"
        if cont and groups:
            groups[-1].append(b)
        else:
            groups.append([b])

    timeline_beats: list[dict[str, Any]] = []
    subs: list[tuple[float, float, str]] = []
    plan: list[dict[str, Any]] = []
    beat_start: dict[str, float] = {}
    t = 0.0
    for g in groups:
        head = g[0]
        glines = [ln for b in g for ln in by_beat.get(b["id"], [])]
        script = [max(0.5, float(b.get("duration_s", 4))) for b in g]
        if glines:
            total = sum(ln["pre"] + ln["d"] + ln["post"] for ln in glines)
        else:
            total = sum(script)
        total = max(total, MIN_BEAT_S * len(g))
        # place narration
        lt = t
        for ln in glines:
            lt += ln["pre"]
            plan.append({"chunk": ln["chunk"], "line": ln["line"], "src": round(ln["src"], 4), "d": round(ln["d"], 4), "at": round(lt, 4), "beat": ln["beat"], "text": ln["text"]})
            subs.extend(split_sub(ln["text"], lt, lt + ln["d"]))
            lt += ln["d"] + ln["post"]
        # split the group's time between its beats by script length
        spec0 = SPECS.get(head["id"], {})
        merge = head["type"] in ("CARD", "ARTEFACT") and len(g) > 1 and not spec0.get("keep")
        members = [g] if merge else [[b] for b in g]
        weights = [sum(script[g.index(b)] for b in m) for m in members]
        wsum = sum(weights)
        mt = t
        for m, w in zip(members, weights):
            d = total * w / wsum
            b = m[0]
            for x in m:
                beat_start[x["id"]] = mt
            nb = make_beat(b, m, mt, d, SPECS, timeline_beats)
            # the second shot of a continued painting moves differently from the first
            if m is not members[0] and nb["type"] == "PAINTING" and timeline_beats[-1]["type"] == "PAINTING" \
                    and "move" not in SPECS.get(b["id"], {}).get("painting", {}) \
                    and timeline_beats[-1]["painting"]["move"] == nb["painting"]["move"]:
                nb["painting"]["move"] = {"push_in": "drift", "drift": "push_in", "hold": "drift"}.get(nb["painting"]["move"], "push_in")
            timeline_beats.append(nb)
            mt += d
        t += total

    # ---- transitions: dip around chapter/title cards
    for i, b in enumerate(timeline_beats):
        if b.get("transitionIn"):
            continue
        prev = timeline_beats[i - 1] if i else None
        if b["type"] == "CARD" and b["card"]["kind"] in ("chapter", "title"):
            b["transitionIn"] = "dip"
        elif prev and prev["type"] == "CARD" and prev["card"]["kind"] in ("chapter", "title"):
            b["transitionIn"] = "dip"
        else:
            b["transitionIn"] = "fade"

    # ---- frames
    total_frames = 0
    for b in timeline_beats:
        f0 = round(b.pop("_t") * FPS)
        f1 = round(b.pop("_t1") * FPS)
        b["from"] = f0
        b["dur"] = max(1, f1 - f0)
        total_frames = max(total_frames, f1)

    assets_base = f"episodes/{slug}"
    timeline = {
        "title": meta.get("video", slug),
        "channel": meta.get("channel", "History Unfolded"),
        "fps": FPS,
        "width": 1920,
        "height": 1080,
        "durationInFrames": total_frames,
        "assetsBase": assets_base,
        "beats": timeline_beats,
        "subtitles": [{"from": round(a * FPS), "to": round(b * FPS), "text": s} for a, b, s in subs],
        "showSubtitles": show_subtitles,
        "look": "full",
    }

    # ---- music cues: script entry time -> the beat that starts there -> its real start
    music = []
    cues = meta.get("music_cues", [])
    script_starts = sorted(((parse_time(b.get("start", "0")), b["id"]) for b in beats), key=lambda x: x[0])
    def beat_at(ts: float) -> str:
        best = script_starts[0][1]
        for s0, bid in script_starts:
            if s0 <= ts + 0.25:
                best = bid
        return best
    total_s = total_frames / FPS
    for i, c in enumerate(cues):
        bid = beat_at(parse_time(c["entry"]))
        start = beat_start.get(bid, 0.0)
        music.append({"cue": c["cue"], "file": f"music/{c['cue']}.mp3", "start": round(start, 3), "beat": bid, "mood": c.get("mood", "")})
    for i, m in enumerate(music):
        m["end"] = music[i + 1]["start"] if i + 1 < len(music) else round(total_s, 3)

    # ---- write
    build = episode_dir / "build"
    build.mkdir(exist_ok=True)
    (build / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
    (build / "narration_plan.json").write_text(json.dumps({"voice": voice.get("voice", {}), "chunks": [c["url"] for c in voice["chunks"]], "lines": plan}, ensure_ascii=False, indent=1))
    (build / "music_plan.json").write_text(json.dumps(music, indent=1))
    (build / "subtitles.srt").write_text("\n".join(f"{i + 1}\n{srt_time(a)} --> {srt_time(b)}\n{s}\n" for i, (a, b, s) in enumerate(subs)))

    # assets for Remotion (public/ is what the renderer can read)
    pub = REMOTION_DIR / "public" / assets_base
    for sub in ("paintings", "artefacts"):
        src = episode_dir / "assets" / sub
        if src.exists():
            shutil.copytree(src, pub / sub, dirs_exist_ok=True)
    (pub / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False))
    (build / "props.json").write_text(json.dumps({"timeline": timeline}, ensure_ascii=False))
    rights = [f"{b['id']}: {img.get('title')} ({img.get('rights', 'check')})" for b in timeline_beats
              for img in (b.get("artefact") or {}).get("images", []) if img.get("rights") != "ok"]
    (build / "rights_to_check.txt").write_text("\n".join(rights) + "\n")
    print(f"[epic] {len(timeline_beats)} beats, {total_s / 60:.1f} min, {len(subs)} subtitles -> {build}")
    return build / "timeline.json"


def make_beat(b: dict[str, Any], members: list[dict[str, Any]], t: float, d: float, SPECS: dict[str, Any], done: list[dict[str, Any]]) -> dict[str, Any]:
    spec = dict(SPECS.get(b["id"], {}))
    spec.pop("keep", None)
    typ = spec.pop("type", b["type"])
    beat: dict[str, Any] = {"id": b["id"], "type": typ, "chapter": b["chapter"], "_t": t, "_t1": t + d}
    ov: list[dict[str, Any]] = []
    for m in members:
        ov += parse_overlay(m.get("overlay"))
    motion = " ".join(str(b.get(k, "")) for k in ("motion_prompt", "animation", "visual", "image_prompt"))
    if typ == "PAINTING":
        p = {"image": f"paintings/{b['id']}.jpg", "move": default_move(b.get("motion_prompt") or b.get("animation", "")), "particles": default_particles(motion)}
        p.update(spec.pop("painting", {}))
        beat["painting"] = p
    elif typ == "DIORAMA":
        p = {"image": f"paintings/{b['id']}.jpg", "move": "drift", "glide": default_glide(motion), "particles": default_particles(motion)}
        p.update(spec.pop("diorama", {}))
        beat["diorama"] = p
    elif typ == "CARD":
        card = spec.pop("card", None)
        if card is None and str(b.get("overlay", "")).startswith("CHAPTER CARD"):
            card = chapter_card(b.get("chapter_title", ""))
        if card is None:
            raise ValueError(f"{b['id']}: CARD beat needs a card spec in beat_specs.py")
        beat["card"] = card
        if card["kind"] == "number":
            ov = [o for o in ov if o["kind"] != "NUMBER"]
    elif typ == "MAP":
        if "map" not in spec:
            raise ValueError(f"{b['id']}: MAP beat needs a map spec in beat_specs.py")
        beat["map"] = spec.pop("map")
    elif typ == "ARTEFACT":
        if "artefact" not in spec:
            raise ValueError(f"{b['id']}: ARTEFACT beat needs an artefact spec in beat_specs.py")
        beat["artefact"] = spec.pop("artefact")
    extra = spec.pop("overlays", None)
    if extra is not None:
        ov = extra
    if ov:
        beat["overlays"] = ov
    beat.update(spec)
    return beat


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir")
    ap.add_argument("--slug")
    ap.add_argument("--subtitles", action="store_true")
    a = ap.parse_args()
    build_epic(Path(a.episode_dir), a.slug, a.subtitles)
