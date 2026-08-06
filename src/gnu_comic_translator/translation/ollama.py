from __future__ import annotations

import json
import re
from typing import Any

import requests

from ..config import TranslationSection
from ..errors import ExternalServiceError, ValidationError
from ..models import TextRegion
from ..utils import chunked


class OllamaClient:
    def __init__(self, base_url: str, timeout_seconds: int = 300, session: Any = None):
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.session = session or requests.Session()

    def list_models(self) -> list[str]:
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=15)
            response.raise_for_status()
            data = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise ExternalServiceError(
                f"Ollama est inaccessible à {self.base_url}: {exc}"
            ) from exc
        return [str(item.get("name")) for item in data.get("models", []) if item.get("name")]

    def resolve_model(self, requested: str) -> str:
        models = self.list_models()
        if not models:
            raise ExternalServiceError("Aucun modèle n'est installé dans Ollama.")
        if requested and requested != "auto":
            if requested not in models:
                raise ExternalServiceError(
                    f"Modèle Ollama introuvable: {requested}. Modèles: {', '.join(models)}"
                )
            return requested
        for model in models:
            if "llama" in model.casefold():
                return model
        return models[0]

    def chat(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = self.session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            return response.json()
        except requests.Timeout as exc:
            raise ExternalServiceError(
                f"Ollama n'a pas répondu en {self.timeout_seconds} secondes."
            ) from exc
        except (requests.RequestException, ValueError) as exc:
            raise ExternalServiceError(f"Erreur de communication avec Ollama: {exc}") from exc


class OllamaTranslator:
    name = "ollama"

    def __init__(self, config: TranslationSection, session: Any = None):
        self.config = config
        self.client = OllamaClient(config.base_url, config.timeout_seconds, session=session)
        self.model = self.client.resolve_model(config.model)

    def translate(
        self,
        regions: list[TextRegion],
        *,
        source_language: str,
        target_language: str,
        glossary: dict[str, str],
    ) -> dict[str, str]:
        nonempty = [region for region in regions if region.source_text.strip()]
        translations: dict[str, str] = {}
        for batch in chunked(nonempty, self.config.batch_size):
            translations.update(
                self._translate_batch(batch, source_language, target_language, glossary)
            )
        return translations

    def _translate_batch(
        self,
        regions: list[TextRegion],
        source_language: str,
        target_language: str,
        glossary: dict[str, str],
    ) -> dict[str, str]:
        ids = [region.region_id for region in regions]
        schema = {
            "type": "object",
            "properties": {
                "translations": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "region_id": {"type": "string", "enum": ids},
                            "translated_text": {"type": "string"},
                        },
                        "required": ["region_id", "translated_text"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["translations"],
            "additionalProperties": False,
        }
        system = (
            "Tu es un traducteur professionnel de dialogues de comics et mangas. "
            "Traduis fidèlement, naturellement et brièvement. Préserve les noms propres, "
            "la ponctuation expressive, le ton du personnage et chaque region_id. "
            "N'ajoute aucune explication. Retourne uniquement la structure JSON demandée."
        )
        user_data = {
            "source_language": source_language,
            "target_language": target_language,
            "glossary": glossary,
            "segments": [
                {
                    "region_id": region.region_id,
                    "reading_index": region.reading_index,
                    "text": region.source_text,
                }
                for region in regions
            ],
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps(user_data, ensure_ascii=False)},
            ],
            "stream": False,
            "format": schema,
            "options": {"temperature": self.config.temperature},
        }
        response = self.client.chat(payload)
        try:
            content = str(response["message"]["content"])
        except (KeyError, TypeError) as exc:
            raise ExternalServiceError("Réponse Ollama sans message.content.") from exc
        data = self._parse_json(content)
        result: dict[str, str] = {}
        for item in data.get("translations", []):
            region_id = str(item.get("region_id", ""))
            if region_id not in ids:
                raise ValidationError(f"Ollama a retourné un identifiant inconnu: {region_id}")
            if region_id in result:
                raise ValidationError(f"Ollama a répété l'identifiant: {region_id}")
            result[region_id] = str(item.get("translated_text", "")).strip()
        missing = [region_id for region_id in ids if region_id not in result]
        if missing:
            raise ValidationError(f"Traductions absentes dans la réponse Ollama: {missing}")
        return result

    @staticmethod
    def _parse_json(content: str) -> dict[str, Any]:
        stripped = content.strip()
        fenced = re.match(r"^```(?:json)?\s*(.*?)\s*```$", stripped, flags=re.DOTALL)
        if fenced:
            stripped = fenced.group(1)
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ExternalServiceError(f"JSON invalide retourné par Ollama: {exc}") from exc
        if not isinstance(data, dict):
            raise ExternalServiceError("La réponse structurée d'Ollama n'est pas un objet JSON.")
        return data
