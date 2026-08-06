class GCTError(Exception):
    """Erreur attendue et présentable à l'utilisateur."""


class ConfigurationError(GCTError):
    """Configuration absente ou invalide."""


class DependencyError(GCTError):
    """Dépendance facultative indisponible."""


class ExternalServiceError(GCTError):
    """Service externe local inaccessible ou réponse invalide."""


class ValidationError(GCTError):
    """Données de projet invalides."""
