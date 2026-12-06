import re
import uuid
from datetime import datetime
from urllib.parse import urlsplit, urlunsplit

import base62

from py_url_shortner_diplomat.models import errors as models_errors
from py_url_shortner_diplomat.models import link as models_link

# constants
UUID_BITS = 128  # number of bits in a UUID
CODE_BITS = 41  # Largest number of bits that fits in 7 base-62 digits
CODE_LENGTH = 7  # Maximum characters
URL_MAX_LENGTH = 2048  # Maximum length of a URL
ALLOWED_SCHEMES = {"http", "https"}
SCHEME_PREFIX = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://")


def _get_int_from_id(link_id: uuid.UUID) -> int:
    return link_id.int >> (UUID_BITS - CODE_BITS)


def generate_code(link_id: uuid.UUID) -> str:
    int_id = _get_int_from_id(link_id)
    encoded_int_id = base62.encode(int_id)
    return encoded_int_id


def normalize_url(url: str) -> str:
    url = url.strip()
    if not url:
        raise models_errors.InvalidUrlError("URL is empty")
    if len(url) > URL_MAX_LENGTH:  # guard check
        raise models_errors.InvalidUrlError("URL is too long")
    if any(c.isspace() for c in url):
        raise models_errors.InvalidUrlError("URL contains whitespaces")

    if not SCHEME_PREFIX.match(url):
        url = "https://" + url

    try:
        parts = urlsplit(url)
        _ = (
            parts.port
        )  # should not be used, but is required to satisfy the type checker

    except ValueError:
        raise models_errors.InvalidUrlError("URL cannot be parsed") from None

    if parts.username is not None or parts.password is not None:
        raise models_errors.InvalidUrlError("Credentials not allowed")

    if parts.scheme not in ALLOWED_SCHEMES:
        raise models_errors.InvalidUrlError("URL scheme not allowed")

    if parts.hostname is None:
        raise models_errors.InvalidUrlError("URL missing hostname")

    return urlunsplit(parts._replace(netloc=parts.netloc.lower()))


def create_link(
    link_id: uuid.UUID, target_url: str, created_at: datetime
) -> models_link.Link:

    normalized_url = normalize_url(target_url)
    code = generate_code(link_id)

    if len(code) > CODE_LENGTH:
        raise ValueError("Code is too long")

    return models_link.Link(
        link_id=link_id, code=code, target_url=normalized_url, created_at=created_at
    )
