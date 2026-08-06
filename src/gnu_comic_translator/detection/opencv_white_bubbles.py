from __future__ import annotations

import cv2
import numpy as np
from PIL import Image

from ..config import DetectionSection
from ..models import BoundingBox, TextRegion


class OpenCVWhiteBubbleDetector:
    name = "opencv-white-bubbles"

    def __init__(self, config: DetectionSection):
        self.config = config

    def detect(self, image: Image.Image, page_id: str, reading_order: str) -> list[TextRegion]:
        rgb = np.asarray(image.convert("RGB"))
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        height, width = gray.shape
        total_area = width * height

        white = cv2.inRange(gray, self.config.white_threshold, 255)
        close_size = max(3, int(round(min(width, height) * 0.004)))
        if close_size % 2 == 0:
            close_size += 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_size, close_size))
        white = cv2.morphologyEx(white, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(white, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        candidates: list[tuple[BoundingBox, float]] = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if w < self.config.min_width or h < self.config.min_height:
                continue
            area_ratio = (w * h) / total_area
            if not self.config.min_area_ratio <= area_ratio <= self.config.max_area_ratio:
                continue
            if x <= 1 or y <= 1 or x + w >= width - 1 or y + h >= height - 1:
                continue
            contour_area = cv2.contourArea(contour)
            fill_ratio = contour_area / max(1, w * h)
            if fill_ratio < 0.45:
                continue
            crop = gray[y : y + h, x : x + w]
            dark_ratio = float(np.mean(crop < 170))
            if not 0.001 <= dark_ratio <= 0.35:
                continue
            pad = self.config.padding
            box = BoundingBox(
                max(0, x - pad),
                max(0, y - pad),
                min(width, x + w + pad) - max(0, x - pad),
                min(height, y + h + pad) - max(0, y - pad),
            )
            score = fill_ratio + min(dark_ratio * 3, 0.3)
            candidates.append((box, score))

        candidates = self._deduplicate(candidates)
        boxes = [box for box, _ in candidates]
        boxes = self._sort_reading_order(boxes, reading_order)
        return [
            TextRegion(
                region_id=f"{page_id}-region-{index:03d}",
                reading_index=index,
                box=box,
                metadata={"detector": self.name},
            )
            for index, box in enumerate(boxes, start=1)
        ]

    @staticmethod
    def _intersection_over_union(a: BoundingBox, b: BoundingBox) -> float:
        x1, y1 = max(a.x, b.x), max(a.y, b.y)
        x2, y2 = min(a.x2, b.x2), min(a.y2, b.y2)
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        union = a.area + b.area - intersection
        return intersection / union if union else 0.0

    def _deduplicate(
        self, candidates: list[tuple[BoundingBox, float]]
    ) -> list[tuple[BoundingBox, float]]:
        kept: list[tuple[BoundingBox, float]] = []
        for box, score in sorted(candidates, key=lambda item: item[1], reverse=True):
            if all(self._intersection_over_union(box, other) < 0.65 for other, _ in kept):
                kept.append((box, score))
        return kept

    @staticmethod
    def _sort_reading_order(boxes: list[BoundingBox], order: str) -> list[BoundingBox]:
        if not boxes:
            return []
        median_height = float(np.median([box.height for box in boxes]))
        row_size = max(1.0, median_height * 0.7)

        def key(box: BoundingBox) -> tuple[int, int]:
            row = int(box.y / row_size)
            horizontal = box.x if order == "ltr" else -box.x
            return row, horizontal

        return sorted(boxes, key=key)
