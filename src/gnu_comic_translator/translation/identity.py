from __future__ import annotations

from ..models import TextRegion


class IdentityTranslator:
    name = "identity"

    def translate(
        self,
        regions: list[TextRegion],
        *,
        source_language: str,
        target_language: str,
        glossary: dict[str, str],
    ) -> dict[str, str]:
        return {region.region_id: region.source_text for region in regions}
