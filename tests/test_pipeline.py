from pathlib import Path

from PIL import Image

from gnu_comic_translator.models import BoundingBox, OCRWord, TextRegion
from gnu_comic_translator.pipeline import Pipeline
from gnu_comic_translator.project import ComicProject


def test_identity_clean_render_and_export(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    Image.new("RGB", (500, 500), "white").save(input_dir / "001.png")
    project = ComicProject.create(
        tmp_path / "project",
        input_dir,
        source_language="en",
        target_language="fr-CA",
        reading_order="ltr",
        ocr_engine="sidecar",
        model="auto",
    )
    page = project.load_page(1)
    page.regions = [
        TextRegion(
            "page-0001-region-001",
            1,
            BoundingBox(50, 50, 400, 250),
            source_text="Hello world",
            words=[OCRWord("Hello", BoundingBox(150, 150, 80, 30), 1.0)],
        )
    ]
    page.stages.update({"detect": True, "ocr": True})
    project.save_page(1, page)
    pipeline = Pipeline(project)
    assert pipeline.translate(translator_name="identity") == 1
    assert pipeline.clean() == 1
    assert pipeline.render() == 1
    result = pipeline.export("cbz")
    assert result.is_file()
