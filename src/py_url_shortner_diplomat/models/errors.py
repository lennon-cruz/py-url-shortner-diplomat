class DomainError(Exception):
    """Base class for domain errors."""


class InvalidUrlError(DomainError):
    """The URL given by the user is not acceptable."""
