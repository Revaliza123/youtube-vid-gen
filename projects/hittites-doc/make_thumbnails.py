from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageFilter

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
IMAGES_DIR = BASE_DIR / "assets" / "images"


def save_variant_1_2():
    for name in ("thumbnail_v1.jpg", "thumbnail_v2.jpg"):
        p = OUTPUT_DIR / name
        if p.exists():
            with Image.open(p) as im:
                out = im.convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
                out.save(OUTPUT_DIR / name.replace(".jpg", ".png"))


def make_variant_3():
    """Split/cinematic Lion Gate + cracked cuneiform tablet with 'LOST 3000 YEARS'."""
    lion = Image.open(IMAGES_DIR / "wm_hattusa_lion_gate.jpg").convert("RGB")
    tablet = Image.open(IMAGES_DIR / "wm_cuneiform_tablet.jpg").convert("RGB")

    # Crop & resize to 1920x1080 halves with seamless gradient blend
    lion = lion.resize((1920, 1080), Image.Resampling.LANCZOS)
    tablet = tablet.resize((1920, 1080), Image.Resampling.LANCZOS)

    # Warm sepia/golden-hour color grade
    def grade(im):
        im = ImageEnhance.Color(im).enhance(0.75)
        im = ImageEnhance.Contrast(im).enhance(1.18)
        im = ImageEnhance.Brightness(im).enhance(0.86)
        r, g, b = im.split()
        r = r.point(lambda i: min(255, int(i * 1.12)))
        g = g.point(lambda i: min(255, int(i * 0.98)))
        b = b.point(lambda i: int(i * 0.72))
        return Image.merge("RGB", (r, g, b))

    lion_g = grade(lion)
    tablet_g = grade(tablet)

    # Horizontal gradient mask for smooth split
    mask = Image.new("L", (1920, 1080))
    draw_m = ImageDraw.Draw(mask)
    for x in range(1920):
        if x < 760:
            val = 0
        elif x > 1160:
            val = 255
        else:
            val = int(255 * (x - 760) / 400)
        draw_m.line([(x, 0), (x, 1080)], fill=val)

    comp = Image.composite(tablet_g, lion_g, mask)

    # Dark vignette for mobile text readability
    vig = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dv = ImageDraw.Draw(vig)
    dv.rectangle([0, 320, 1920, 760], fill=(12, 8, 4, 115))
    vig = vig.filter(ImageFilter.GaussianBlur(45))
    comp = Image.alpha_composite(comp.convert("RGBA"), vig)

    # Engraved antique gold serif text: "LOST 3000 YEARS" (3 words)
    draw = ImageDraw.Draw(comp)
    font_paths = [
        r"C:\Windows\Fonts\georgiab.ttf",
        r"C:\Windows\Fonts\timesbd.ttf",
    ]
    font_path = next((fp for fp in font_paths if Path(fp).exists()), None)
    font_big = ImageFont.truetype(font_path, 168) if font_path else ImageFont.load_default()
    font_sub = ImageFont.truetype(font_path, 118) if font_path else ImageFont.load_default()

    def draw_gold_text(text, y, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        x = (1920 - tw) // 2
        # Dark outline
        for dx in range(-6, 7, 2):
            for dy in range(-6, 7, 2):
                draw.text((x + dx, y + dy), text, font=font, fill=(14, 9, 4, 240))
        draw.text((x, y), text, font=font, fill=(238, 196, 104, 255))

    draw_gold_text("LOST", 370, font_big)
    draw_gold_text("3000 YEARS", 555, font_sub)

    comp.convert("RGB").save(OUTPUT_DIR / "thumbnail_v3.png")
    print("Saved thumbnail_v1.png, thumbnail_v2.png, thumbnail_v3.png!")


if __name__ == "__main__":
    save_variant_1_2()
    make_variant_3()
