"""
Generate installer assets (icon.ico and banner.bmp).
Run once before building the installer: python installer/assets/generate_assets.py
Requires: pip install Pillow
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = Path(__file__).parent


def make_icon():
    """Create a 256x256 app icon in ICO format."""
    sizes = [256, 128, 64, 48, 32, 16]
    images = []

    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Blue circle background
        margin = size // 8
        draw.ellipse(
            [margin, margin, size - margin, size - margin],
            fill=(30, 100, 200, 255)
        )

        # White "R" letter in center
        font_size = size // 2
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except OSError:
            font = ImageFont.load_default()

        text = "R"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (size - text_w) // 2 - bbox[0]
        y = (size - text_h) // 2 - bbox[1]
        draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)

        images.append(img)

    icon_path = ASSETS_DIR / "icon.ico"
    images[0].save(
        icon_path,
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=images[1:]
    )
    print(f"Created: {icon_path}")


def make_banner():
    """Create a 497x55 installer banner in BMP format (Inno Setup WizardSmallImageFile size)."""
    width, height = 497, 55
    img = Image.new("RGB", (width, height), (20, 60, 140))
    draw = ImageDraw.Draw(img)

    # Gradient-like right panel
    for x in range(width // 2, width):
        ratio = (x - width // 2) / (width // 2)
        r = int(20 + 30 * ratio)
        g = int(60 + 40 * ratio)
        b = int(140 + 60 * ratio)
        draw.line([(x, 0), (x, height)], fill=(r, g, b))

    # App name text
    try:
        font = ImageFont.truetype("arial.ttf", 22)
        small_font = ImageFont.truetype("arial.ttf", 12)
    except OSError:
        font = ImageFont.load_default()
        small_font = font

    draw.text((16, 10), "Local RAG", fill=(255, 255, 255), font=font)
    draw.text((16, 36), "Classroom AI — Offline Document Q&A", fill=(180, 210, 255), font=small_font)

    banner_path = ASSETS_DIR / "banner.bmp"
    img.save(banner_path, format="BMP")
    print(f"Created: {banner_path}")


if __name__ == "__main__":
    make_icon()
    make_banner()
    print("Assets generated successfully.")
