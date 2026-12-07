"""Multi-source documentary video and archival image fetcher with FFmpeg normalization.

Priority order for video clips (free, no-key-required archival sources first, then optional HD stock APIs):
  1. Wikimedia Commons Video (filetype:video — CC / Public Domain)
  2. Internet Archive Movies (mediatype:movies — archival newsreels & documentaries, range-trimmed via FFmpeg)
  3. Pexels Video API (if PEXELS_API_KEY env var is set)
  4. Pixabay Video API (if PIXABAY_API_KEY env var is set)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests

from .config import HTTP_HEADERS, get_ffmpeg_exe


def download_temp_video(url: str, max_bytes: int = 35 * 1024 * 1024) -> Path | None:
    """Stream-download a remote video via Python requests (using certifi TLS) into a temp file."""
    try:
        with requests.get(url, headers=HTTP_HEADERS, stream=True, timeout=30) as r:
            r.raise_for_status()
            ctype = r.headers.get("content-type", "").lower()
            ext = ".webm" if "webm" in ctype or ".webm" in url.lower() else ".mp4"
            fd, tmp_name = tempfile.mkstemp(prefix="hu_vid_", suffix=ext)
            tmp_path = Path(tmp_name)
            written = 0
            with os.fdopen(fd, "wb") as f:
                for chunk in r.iter_content(chunk_size=256 * 1024):
                    if not chunk:
                        continue
                    f.write(chunk)
                    written += len(chunk)
                    if written >= max_bytes:
                        break
            if written < 30_000:
                tmp_path.unlink(missing_ok=True)
                return None
            return tmp_path
    except Exception as exc:
        print(f"  Download failed: {exc}")
        return None


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def probe_video_duration(ffmpeg_exe: str, path: Path) -> float:
    proc = subprocess.run([ffmpeg_exe, "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not m:
        return 0.0
    h, mn, s = m.groups()
    return int(h) * 3600 + int(mn) * 60 + float(s)


def has_black_frames(ffmpeg_exe: str, path: Path) -> bool:
    """Return True if a normalized clip contains >0.5s of black frames (e.g. YouTube intro card)."""
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(path), "-vf", "blackdetect=d=0.5:pix_th=0.05", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    return "black_start:" in proc.stderr


def normalize_video_clip(
    ffmpeg_exe: str,
    src_input: str,
    dest_mp4: Path,
    start_offset_sec: float = 0.0,
    clip_duration_sec: float = 14.0,
) -> bool:
    """Transcode and trim a local or remote video into 1920x1080 30fps muted H.264 MP4 for Remotion.
    Automatically skips black intro title cards if detected.
    """
    offsets_to_try = [start_offset_sec]
    if start_offset_sec < 20.0:
        offsets_to_try.extend([22.0, 35.0])

    for off in offsets_to_try:
        cmd = [ffmpeg_exe, "-y"]
        if off > 0:
            cmd += ["-ss", f"{off:.2f}"]
        cmd += [
            "-i",
            src_input,
            "-t",
            f"{clip_duration_sec:.2f}",
            "-vf",
            "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-bf",
            "0",
            "-g",
            "30",
            "-fps_mode",
            "cfr",
            "-preset",
            "veryfast",
            "-crf",
            "21",
            "-an",
            "-movflags",
            "+faststart",
            str(dest_mp4),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if proc.returncode != 0 or not dest_mp4.exists() or dest_mp4.stat().st_size < 30_000:
            continue
        if probe_video_duration(ffmpeg_exe, dest_mp4) < 1.5:
            continue
        if not has_black_frames(ffmpeg_exe, dest_mp4):
            return True
    # Fallback: accept last rendered file if duration is valid
    return dest_mp4.exists() and dest_mp4.stat().st_size >= 30_000 and probe_video_duration(ffmpeg_exe, dest_mp4) >= 1.5


def search_wikimedia_video(query: str, limit: int = 8) -> list[dict[str, Any]]:
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"filetype:video {query}",
        "gsrnamespace": 6,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
    }
    resp = requests.get(url, params=params, headers=HTTP_HEADERS, timeout=25)
    resp.raise_for_status()
    pages = resp.json().get("query", {}).get("pages", {})
    results = []
    for page in pages.values():
        infos = page.get("imageinfo", [])
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if not mime.startswith("video/") and mime != "application/ogg":
            continue
        w = int(info.get("width") or 0)
        h = int(info.get("height") or 0)
        if w < 480 or h < 320:
            continue
        meta = info.get("extmetadata", {})
        author = strip_html(meta.get("Artist", {}).get("value", "Wikimedia Commons contributor"))
        lic = strip_html(meta.get("LicenseShortName", {}).get("value", "CC / Public Domain"))
        results.append(
            {
                "platform": "Wikimedia Commons Video",
                "title": page.get("title", ""),
                "dl_url": info.get("url", ""),
                "source_url": info.get("descriptionurl") or info.get("url", ""),
                "author": author[:120] or "Wikimedia Commons contributor",
                "license": lic[:80] or "CC / Public Domain",
                "width": w,
                "height": h,
            }
        )
    query_words = {w for w in re.findall(r"[a-z0-9]{3,}", query.lower())}
    for r in results:
        title_l = r["title"].lower()
        r["_relevance"] = sum(1 for w in query_words if w in title_l)
    results.sort(key=lambda x: (x["_relevance"], x["width"] >= 1280, x["width"]), reverse=True)
    return results


def search_internet_archive_video(query: str, limit: int = 6) -> list[dict[str, Any]]:
    search_url = "https://archive.org/advancedsearch.php"
    params = {
        "q": f"({query}) AND mediatype:movies",
        "fl[]": ["identifier", "title", "creator", "licenseurl"],
        "rows": limit,
        "page": 1,
        "output": "json",
    }
    resp = requests.get(search_url, params=params, headers=HTTP_HEADERS, timeout=25)
    resp.raise_for_status()
    docs = resp.json().get("response", {}).get("docs", [])
    results = []
    for doc in docs:
        ident = doc.get("identifier")
        if not ident:
            continue
        try:
            meta_resp = requests.get(
                f"https://archive.org/metadata/{ident}", headers=HTTP_HEADERS, timeout=20
            )
            meta_resp.raise_for_status()
            meta = meta_resp.json()
        except Exception:
            continue
        files = meta.get("files", [])
        mp4_file = None
        for f in files:
            name = str(f.get("name", ""))
            fmt = str(f.get("format", "")).lower()
            if name.lower().endswith(".mp4") and ("mpeg4" in fmt or "h.264" in fmt or fmt == ""):
                mp4_file = name
                break
        if not mp4_file:
            continue
        creator = doc.get("creator", "Internet Archive contributor")
        if isinstance(creator, list):
            creator = ", ".join(str(c) for c in creator)
        results.append(
            {
                "platform": "Internet Archive",
                "title": str(doc.get("title", ident)),
                "dl_url": f"https://archive.org/download/{ident}/{quote(mp4_file)}",
                "source_url": f"https://archive.org/details/{ident}",
                "author": str(creator)[:120],
                "license": str(doc.get("licenseurl") or "Public Domain / Archival")[:80],
                "width": 1280,
                "height": 720,
            }
        )
    return results


def search_pexels_video(query: str, limit: int = 6) -> list[dict[str, Any]]:
    api_key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not api_key:
        return []
    headers = {"Authorization": api_key, "User-Agent": HTTP_HEADERS["User-Agent"]}
    resp = requests.get(
        "https://api.pexels.com/videos/search",
        params={"query": query, "orientation": "landscape", "per_page": limit},
        headers=headers,
        timeout=25,
    )
    resp.raise_for_status()
    results = []
    for v in resp.json().get("videos", []):
        vfiles = [
            f
            for f in v.get("video_files", [])
            if f.get("file_type") == "video/mp4" and int(f.get("width") or 0) >= 1280
        ]
        if not vfiles:
            continue
        vfiles.sort(key=lambda f: abs(int(f.get("width") or 1920) - 1920))
        picked = vfiles[0]
        user = v.get("user", {})
        results.append(
            {
                "platform": "Pexels Video",
                "title": f"Pexels video {v.get('id')}",
                "dl_url": picked["link"],
                "source_url": v.get("url", picked["link"]),
                "author": str(user.get("name", "Pexels contributor"))[:120],
                "license": "Pexels License (Free)",
                "width": int(picked.get("width") or 1920),
                "height": int(picked.get("height") or 1080),
            }
        )
    return results


def search_pixabay_video(query: str, limit: int = 6) -> list[dict[str, Any]]:
    api_key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not api_key:
        return []
    resp = requests.get(
        "https://pixabay.com/api/videos/",
        params={"key": api_key, "q": query, "per_page": limit},
        headers=HTTP_HEADERS,
        timeout=25,
    )
    resp.raise_for_status()
    results = []
    for hit in resp.json().get("hits", []):
        vids = hit.get("videos", {})
        picked = vids.get("large") or vids.get("medium")
        if not picked or not picked.get("url"):
            continue
        results.append(
            {
                "platform": "Pixabay Video",
                "title": hit.get("tags", f"Pixabay video {hit.get('id')}"),
                "dl_url": picked["url"],
                "source_url": hit.get("pageURL", picked["url"]),
                "author": str(hit.get("user", "Pixabay contributor"))[:120],
                "license": "Pixabay Content License (Free)",
                "width": int(picked.get("width") or 1920),
                "height": int(picked.get("height") or 1080),
            }
        )
    return results


def search_wikimedia_image(query: str, limit: int = 8) -> list[dict[str, Any]]:
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1920,
    }
    resp = requests.get(url, params=params, headers=HTTP_HEADERS, timeout=25)
    resp.raise_for_status()
    pages = resp.json().get("query", {}).get("pages", {})
    results = []
    for page in pages.values():
        infos = page.get("imageinfo", [])
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = int(info.get("width") or 0)
        h = int(info.get("height") or 0)
        if w < 700 or h < 450:
            continue
        meta = info.get("extmetadata", {})
        author = strip_html(meta.get("Artist", {}).get("value", "Wikimedia Commons contributor"))
        lic = strip_html(meta.get("LicenseShortName", {}).get("value", "CC / Public Domain"))
        results.append(
            {
                "platform": "Wikimedia Commons",
                "title": page.get("title", ""),
                "dl_url": info.get("thumburl") or info.get("url"),
                "source_url": info.get("descriptionurl") or info.get("url"),
                "author": author[:120] or "Wikimedia Commons contributor",
                "license": lic[:80] or "CC / Public Domain",
                "width": w,
                "height": h,
                "aspect": round(w / max(h, 1), 2),
            }
        )
    results.sort(key=lambda x: (x["aspect"] >= 1.2, x["width"]), reverse=True)
    return results


def fetch_project_media(project_dir: Path) -> dict[str, Any]:
    plan_path = project_dir / "media_plan.json"
    manifest_path = project_dir / "media_manifest.json"
    videos_dir = project_dir / "assets" / "videos"
    images_dir = project_dir / "assets" / "images"
    videos_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    existing: dict[str, Any] = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.exists()
        else {}
    )
    ffmpeg_exe = get_ffmpeg_exe()

    for key, spec in plan.get("assets", {}).items():
        media_type = spec.get("mediaType", "video")

        # Skip if already fetched and present on disk
        if key in existing and (project_dir / existing[key]["file"]).exists():
            print(f"[SKIP] {key} already cached at {existing[key]['file']}")
            continue

        # Local pre-supplied asset
        if spec.get("localFile"):
            local_p = project_dir / spec["localFile"]
            if media_type == "video":
                out_mp4 = videos_dir / f"{key}.mp4"
                ok = normalize_video_clip(
                    ffmpeg_exe,
                    str(local_p),
                    out_mp4,
                    float(spec.get("startOffsetSec", 0.0)),
                    float(spec.get("clipDurationSec", 14.0)),
                )
                if ok:
                    existing[key] = {
                        "mediaType": "video",
                        "file": f"assets/videos/{out_mp4.name}",
                        "url": spec.get("url", "Local archival footage"),
                        "author": spec.get("author", "History Unfolded"),
                        "license": spec.get("license", "Public Domain / Original"),
                        "title": spec.get("description", key),
                        "platform": "Local",
                    }
                    continue
            else:
                existing[key] = {
                    "mediaType": "image",
                    "file": spec["localFile"],
                    "url": spec.get("url", "Original / Local"),
                    "author": spec.get("author", "History Unfolded"),
                    "license": spec.get("license", "Original"),
                    "title": spec.get("description", key),
                    "platform": "Local",
                }
                continue

        query = spec.get("query", key.replace("_", " "))
        print(f"[{media_type.upper()}] {key}: searching '{query}'...")

        if media_type == "video":
            sources = spec.get(
                "sources", ["wikimedia_video", "internet_archive", "pexels", "pixabay"]
            )
            clip_dur = float(spec.get("clipDurationSec", 14.0))
            start_off = float(spec.get("startOffsetSec", 2.0))
            out_mp4 = videos_dir / f"{key}.mp4"

            fetched = False
            if spec.get("url"):
                # Direct URL provided
                tmp_v = download_temp_video(spec["url"])
                if tmp_v:
                    try:
                        if normalize_video_clip(ffmpeg_exe, str(tmp_v), out_mp4, start_off, clip_dur):
                            existing[key] = {
                                "mediaType": "video",
                                "file": f"assets/videos/{out_mp4.name}",
                                "url": spec.get("sourceUrl", spec["url"]),
                                "author": spec.get("author", "Archival source"),
                                "license": spec.get("license", "CC / Public Domain"),
                                "title": spec.get("description", key),
                                "platform": "Direct URL",
                            }
                            fetched = True
                    finally:
                        tmp_v.unlink(missing_ok=True)

            for src in sources:
                if fetched:
                    break
                try:
                    if src == "wikimedia_video":
                        cands = search_wikimedia_video(query)
                    elif src == "internet_archive":
                        cands = search_internet_archive_video(query)
                    elif src == "pexels":
                        cands = search_pexels_video(query)
                    elif src == "pixabay":
                        cands = search_pixabay_video(query)
                    else:
                        cands = []
                except Exception as exc:
                    print(f"  [{src}] search error: {exc}")
                    continue

                for cand in cands[:3]:
                    dl_url = cand["dl_url"]
                    if not dl_url:
                        continue
                    print(f"  Trying {cand['platform']}: {cand['title'][:60]}...")
                    tmp_v = download_temp_video(dl_url)
                    if not tmp_v:
                        continue
                    try:
                        ok = normalize_video_clip(
                            ffmpeg_exe, str(tmp_v), out_mp4, start_off, clip_dur
                        )
                        if not ok and start_off > 0:
                            ok = normalize_video_clip(
                                ffmpeg_exe, str(tmp_v), out_mp4, 0.0, clip_dur
                            )
                    finally:
                        tmp_v.unlink(missing_ok=True)
                    if ok:
                        existing[key] = {
                            "mediaType": "video",
                            "file": f"assets/videos/{out_mp4.name}",
                            "url": cand["source_url"],
                            "author": cand["author"],
                            "license": cand["license"],
                            "title": cand["title"],
                            "platform": cand["platform"],
                        }
                        print(f"  -> Saved {out_mp4.name} from {cand['platform']}")
                        fetched = True
                        break
                time.sleep(0.25)

            if not fetched:
                print(f"  [WARN] Could not fetch video for {key}; consider using a 3D scene or refining query.")

        elif media_type == "image":
            try:
                cands = search_wikimedia_image(query)
            except Exception as exc:
                print(f"  Image search error: {exc}")
                cands = []
            for cand in cands[:3]:
                ext = ".png" if ".png" in cand["dl_url"].lower() else ".jpg"
                out_img = images_dir / f"wm_{key}{ext}"
                try:
                    r = requests.get(cand["dl_url"], headers=HTTP_HEADERS, timeout=30)
                    r.raise_for_status()
                    out_img.write_bytes(r.content)
                    if out_img.stat().st_size > 12_000:
                        existing[key] = {
                            "mediaType": "image",
                            "file": f"assets/images/{out_img.name}",
                            "url": cand["source_url"],
                            "author": cand["author"],
                            "license": cand["license"],
                            "title": cand["title"],
                            "platform": cand["platform"],
                        }
                        print(f"  -> Saved {out_img.name} ({cand['width']}x{cand['height']})")
                        break
                except Exception as exc:
                    print(f"  Image download failed: {exc}")
            time.sleep(0.25)

    manifest_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    print(f"Media manifest saved: {len(existing)} assets ready in {manifest_path}")
    return existing
