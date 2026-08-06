from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageStat

from ..config import CleaningSection
from ..models import BoundingBox, PageData


class WhiteFillCleaner:
    name = "white-fill"

    def __init__(self, config: CleaningSection):
        self.config = config

    def clean(self, image_path: Path, output_path: Path, mask_path: Path, page: PageData) -> None:
        image = Image.open(image_path).convert("RGB")
        mask = Image.new("L", image.size, 0)
        draw = ImageDraw.Draw(image)
        mask_draw = ImageDraw.Draw(mask)
        for region in page.regions:
            for word in region.words:
                box = word.box.padded(self.config.padding, page.width, page.height)
                color = self._sample_color(image, box)
                draw.rectangle((box.x, box.y, box.x2, box.y2), fill=color)
                mask_draw.rectangle((box.x, box.y, box.x2, box.y2), fill=255)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        mask_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path)
        mask.save(mask_path)

    @staticmethod
    def _sample_color(image: Image.Image, box: BoundingBox) -> tuple[int, int, int]:
        pad = 3
        outer = image.crop(
            (
                max(0, box.x - pad),
                max(0, box.y - pad),
                min(image.width, box.x2 + pad),
                min(image.height, box.y2 + pad),
            )
        )
        stat = ImageStat.Stat(outer)
        return tuple(int(value) for value in stat.median[:3])
