from gnu_comic_translator.models import BoundingBox, OCRWord, PageData, TextRegion


def test_page_round_trip() -> None:
    page = PageData(
        page_id="page-0001",
        source_filename="001.png",
        width=800,
        height=1000,
        regions=[
            TextRegion(
                region_id="page-0001-region-001",
                reading_index=1,
                box=BoundingBox(10, 20, 300, 200),
                source_text="Hello",
                words=[OCRWord("Hello", BoundingBox(40, 60, 100, 30), 0.9)],
            )
        ],
    )
    restored = PageData.from_dict(page.to_dict())
    restored.validate()
    assert restored.to_dict() == page.to_dict()
