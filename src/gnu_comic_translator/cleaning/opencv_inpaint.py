from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from ..config import CleaningSection
from ..models import PageData


class OpenCVInpaintCleaner:
    name = "opencv-inpaint"

    def __init__(self, config: CleaningSection):
        self.config = config

    def clean(self, image_path: Path, output_path: Path, mask_path: Path, page: PageData) -> None:
        bgr = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if bgr is None:
            with Image.open(image_path) as pil:
                rgb = np.asarray(pil.convert("RGB"))
            bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        mask = np.zeros((page.height, page.width), dtype=np.uint8)
        for region in page.regions:
            for word in region.words:
                box = word.box.padded(self.config.padding, page.width, page.height)
                cv2.rectangle(mask, (box.x, box.y), (box.x2, box.y2), 255, thickness=-1)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        mask_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(mask_path), mask)
        if np.any(mask):
            cleaned = cv2.inpaint(bgr, mask, self.config.inpaint_radius, cv2.INPAINT_TELEA)
        else:
            cleaned = bgr
        cv2.imwrite(str(output_path), cleaned)
