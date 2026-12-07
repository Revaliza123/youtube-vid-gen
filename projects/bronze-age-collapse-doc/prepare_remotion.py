import shutil
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "assets" / "images"
AUDIO_DIR = BASE_DIR / "assets" / "audio"
REMOTION_DIR = BASE_DIR / "remotion"
PUBLIC_ASSETS = REMOTION_DIR / "public" / "assets"
SRC_DATA = REMOTION_DIR / "src" / "data"


def main():
    Image.MAX_IMAGE_PIXELS = None
    for img_path in IMAGES_DIR.glob("*"):
        if img_path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        with Image.open(img_path) as im:
            w, h = im.size
            if w > 2400:
                new_h = int(h * (2400 / w))
                resized = im.convert("RGB").resize((2400, new_h), Image.Resampling.LANCZOS)
                resized.save(img_path, quality=92)
                print(f"Resized {img_path.name}: {w}x{h} -> 2400x{new_h}")

    (PUBLIC_ASSETS / "images").mkdir(parents=True, exist_ok=True)
    (PUBLIC_ASSETS / "audio").mkdir(parents=True, exist_ok=True)
    SRC_DATA.mkdir(parents=True, exist_ok=True)

    for img_path in IMAGES_DIR.glob("*"):
        shutil.copy2(img_path, PUBLIC_ASSETS / "images" / img_path.name)
    shutil.copy2(AUDIO_DIR / "final_mix.mp3", PUBLIC_ASSETS / "audio" / "final_mix.mp3")
    shutil.copy2(BASE_DIR / "timeline.json", SRC_DATA / "timeline.json")
    shutil.copy2(BASE_DIR / "shot_list.json", SRC_DATA / "shot_list.json")
    print("Hittites Remotion assets & data synced!")


if __name__ == "__main__":
    main()
