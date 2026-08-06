from gnu_comic_translator.config import TranslationSection
from gnu_comic_translator.models import BoundingBox, TextRegion
from gnu_comic_translator.translation.ollama import OllamaTranslator


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self.data


class FakeSession:
    def get(self, url, timeout):
        return FakeResponse({"models": [{"name": "llama-test"}]})

    def post(self, url, json, timeout):
        assert json["stream"] is False
        return FakeResponse(
            {
                "message": {
                    "content": '{"translations":[{"region_id":"r1","translated_text":"Bonjour"}]}'
                }
            }
        )


def test_ollama_translator_parses_structured_output() -> None:
    translator = OllamaTranslator(TranslationSection(model="auto"), session=FakeSession())
    regions = [TextRegion("r1", 1, BoundingBox(0, 0, 100, 100), source_text="Hello")]
    result = translator.translate(
        regions,
        source_language="en",
        target_language="fr-CA",
        glossary={},
    )
    assert result == {"r1": "Bonjour"}
