import json
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "assets" / "images"
AUDIO_DIR = BASE_DIR / "assets" / "audio"
REMOTION_DIR = BASE_DIR / "remotion"
PUBLIC_ASSETS = REMOTION_DIR / "public" / "assets"
SRC_DATA = REMOTION_DIR / "src" / "data"

GENERATED_COPIES = {
    r"C:\Users\ASUS\.gemini\antigravity\brain\7cd8b2fd-5ec2-4890-aad0-740240a487b3\ancient_indian_port_1795968286501.jpg": "gen_classical_port.jpg",
    r"C:\Users\ASUS\.gemini\antigravity\brain\7cd8b2fd-5ec2-4890-aad0-740240a487b3\silk_road_mountain_caravan_1795968304166.jpg": "gen_silk_road.jpg",
    r"C:\Users\ASUS\.gemini\antigravity\brain\7cd8b2fd-5ec2-4890-aad0-740240a487b3\indus_valley_migration_1795968317837.jpg": "gen_indus_migration.jpg",
}


def main():
    for src, dst_name in GENERATED_COPIES.items():
        shutil.copy2(src, IMAGES_DIR / dst_name)

    # Update media_manifest.json with generated reconstructions
    manifest_path = BASE_DIR / "media_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    manifest["indus_01"] = ["assets/images/gen_indus_city.jpg"] + manifest.get("indus_01", [])
    manifest["indus_03"] = manifest.get("indus_03", []) + ["assets/images/gen_indus_migration.jpg"]
    manifest["vedic_01"] = ["assets/images/gen_vedic_fire.jpg"] + manifest.get("vedic_01", [])
    manifest["maurya_03"] = ["assets/images/gen_kalinga_ashoka.jpg"] + manifest.get("maurya_03", [])
    manifest["classical_01"] = [
        "assets/images/gen_classical_port.jpg",
        "assets/images/gen_silk_road.jpg",
    ]
    manifest["chola_01"] = manifest.get("chola_01", []) + ["assets/images/gen_chola_fleet.jpg"]

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Optimize oversized images (>2400px) so Remotion renders fast and cleanly
    Image.MAX_IMAGE_PIXELS = None
    for img_path in IMAGES_DIR.glob("*"):
        if img_path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        try:
            with Image.open(img_path) as im:
                w, h = im.size
                if w > 2400:
                    new_h = int(h * (2400 / w))
                    resized = im.convert("RGB").resize((2400, new_h), Image.Resampling.LANCZOS)
                    resized.save(img_path, quality=92)
                    print(f"Resized {img_path.name}: {w}x{h} -> 2400x{new_h}")
        except Exception as exc:
            print(f"Warning resizing {img_path.name}: {exc}")

    # Convert final_mix.wav to final_mix.mp3
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    wav_path = AUDIO_DIR / "final_mix.wav"
    mp3_path = AUDIO_DIR / "final_mix.mp3"
    subprocess.run(
        [ffmpeg_exe, "-y", "-i", str(wav_path), "-b:a", "192k", str(mp3_path)],
        check=True,
        capture_output=True,
    )
    print(f"Converted {mp3_path}")

    # Sync to Remotion public/assets and src/data
    (PUBLIC_ASSETS / "images").mkdir(parents=True, exist_ok=True)
    (PUBLIC_ASSETS / "audio").mkdir(parents=True, exist_ok=True)
    SRC_DATA.mkdir(parents=True, exist_ok=True)

    for img_path in IMAGES_DIR.glob("*"):
        shutil.copy2(img_path, PUBLIC_ASSETS / "images" / img_path.name)
    shutil.copy2(mp3_path, PUBLIC_ASSETS / "audio" / "final_mix.mp3")
    shutil.copy2(BASE_DIR / "timeline.json", SRC_DATA / "timeline.json")
    shutil.copy2(manifest_path, SRC_DATA / "media_manifest.json")
    print("Remotion public assets & data synced!")


if __name__ == "__main__":
    main()
