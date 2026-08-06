from pathlib import Path

from PIL import Image

from gnu_comic_translator.project import ComicProject


def test_create_project_imports_images(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    Image.new("RGB", (100, 200), "white").save(input_dir / "2.png")
    Image.new("RGB", (120, 220), "white").save(input_dir / "1.png")
    project = ComicProject.create(
        tmp_path / "project",
        input_dir,
        source_language="en",
        target_language="fr-CA",
        reading_order="ltr",
        ocr_engine="sidecar",
        model="auto",
    )
    assert project.page_count() == 2
    assert project.load_page(1).source_filename == "1.png"
    assert project.load_page(1).width == 120
