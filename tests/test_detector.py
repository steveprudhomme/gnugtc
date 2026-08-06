from PIL import Image, ImageDraw

from gnu_comic_translator.config import DetectionSection
from gnu_comic_translator.detection.opencv_white_bubbles import OpenCVWhiteBubbleDetector


def test_detects_isolated_white_bubble() -> None:
    image = Image.new("RGB", (800, 1000), "#444444")
    draw = ImageDraw.Draw(image)
    draw.ellipse((100, 100, 650, 380), fill="white", outline="black", width=4)
    draw.rectangle((250, 200, 480, 220), fill="black")
    detector = OpenCVWhiteBubbleDetector(DetectionSection())
    regions = detector.detect(image, "page-0001", "ltr")
    assert len(regions) >= 1
    assert regions[0].box.width > 400
