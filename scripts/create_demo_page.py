from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main() -> None:
    out = Path("demo-input")
    out.mkdir(exist_ok=True)
    image = Image.new("RGB", (900, 1200), "#555555")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((100, 100, 800, 390), radius=80, fill="white", outline="black", width=8)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 50)
    except OSError:
        font = ImageFont.load_default()
    draw.multiline_text((200, 180), "HELLO!\nTHIS IS A TEST.", fill="black", font=font, spacing=10)
    image.save(out / "001.png")
    print(out / "001.png")


if __name__ == "__main__":
    main()
