from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..config import TypesettingSection
from ..errors import DependencyError
from ..models import BoundingBox, PageData


class PillowTypesetter:
    name = "pillow"

    def __init__(self, config: TypesettingSection):
        self.config = config
        self.font_path = self._find_font(config.font_path)

    def render(self, image_path: Path, output_path: Path, page: PageData) -> None:
        image = Image.open(image_path).convert("RGB")
        draw = ImageDraw.Draw(image)
        for region in sorted(page.regions, key=lambda item: item.reading_index):
            text = region.translated_text.strip()
            if not text:
                continue
            if self.config.uppercase:
                text = text.upper()
            self._draw_fitted(draw, region.box, text)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path)

    def _draw_fitted(self, draw: ImageDraw.ImageDraw, box: BoundingBox, text: str) -> None:
        margin = self.config.margin
        available_width = max(1, box.width - 2 * margin)
        available_height = max(1, box.height - 2 * margin)
        best: tuple[ImageFont.FreeTypeFont, list[str], int, int] | None = None
        low, high = self.config.min_font_size, self.config.max_font_size
        while low <= high:
            size = (low + high) // 2
            font = ImageFont.truetype(self.font_path, size)
            lines = self._wrap(draw, text, font, available_width)
            line_height = max(1, int(round(size * self.config.line_spacing)))
            total_height = line_height * len(lines)
            max_width = max((self._text_width(draw, line, font) for line in lines), default=0)
            if max_width <= available_width and total_height <= available_height:
                best = (font, lines, line_height, total_height)
                low = size + 1
            else:
                high = size - 1
        if best is None:
            font = ImageFont.truetype(self.font_path, self.config.min_font_size)
            lines = self._wrap(draw, text, font, available_width)
            line_height = max(1, int(self.config.min_font_size * self.config.line_spacing))
            best = (font, lines, line_height, line_height * len(lines))
        font, lines, line_height, total_height = best
        y = box.y + max(margin, (box.height - total_height) // 2)
        for line in lines:
            width = self._text_width(draw, line, font)
            if self.config.text_align == "left":
                x = box.x + margin
            elif self.config.text_align == "right":
                x = box.x2 - margin - width
            else:
                x = box.x + (box.width - width) // 2
            draw.text((x, y), line, font=font, fill="black")
            y += line_height

    @staticmethod
    def _text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
        left, _, right, _ = draw.textbbox((0, 0), text, font=font)
        return right - left

    def _wrap(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        font: ImageFont.FreeTypeFont,
        max_width: int,
    ) -> list[str]:
        lines: list[str] = []
        for paragraph in text.splitlines() or [text]:
            words = paragraph.split()
            if not words:
                lines.append("")
                continue
            current = words[0]
            for word in words[1:]:
                candidate = f"{current} {word}"
                if self._text_width(draw, candidate, font) <= max_width:
                    current = candidate
                else:
                    lines.append(current)
                    current = word
            lines.append(current)
        return lines

    @staticmethod
    def _find_font(configured: str) -> str:
        candidates = [
            configured,
            "DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/local/share/fonts/DejaVuSans.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
        for candidate in candidates:
            if not candidate:
                continue
            if os.path.isabs(candidate) and not Path(candidate).is_file():
                continue
            try:
                ImageFont.truetype(candidate, 12)
                return candidate
            except OSError:
                continue
        raise DependencyError(
            "Aucune police TrueType compatible trouvée. Configurez typesetting.font_path."
        )
