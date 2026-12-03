import re
from datetime import datetime, timezone

from app.config import get_settings

_FORBIDDEN_URL_CHARS = re.compile(r"""[\s<>"'`]""")


def ensure_utc_naive(value: datetime) -> datetime:
    """
    Convert timezone-aware datetime to naive UTC datetime.
    Naive datetimes are treated as UTC.
    """
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def normalize_photo_url(value: str | None) -> str | None:
    """
    Allow only:
    - local static paths: /static/uploads/<file>
    - absolute http(s) URLs

    Blocks javascript:, data:, protocol-relative URLs and unsafe characters.
    """
    if value is None:
        return None

    url = value.strip()
    if not url:
        return None

    if len(url) > 2048:
        raise ValueError("Photo URL is too long")

    if _FORBIDDEN_URL_CHARS.search(url):
        raise ValueError("Photo URL contains invalid characters")

    if url.startswith("//"):
        raise ValueError("Photo URL is invalid")

    local_prefix = f"{get_settings().static_url_prefix.rstrip('/')}/"

    if url.startswith(local_prefix):
        if ".." in url or "\\" in url:
            raise ValueError("Photo URL is invalid")
        return url

    if url.startswith(("http://", "https://")):
        return url

    raise ValueError("Photo must be an HTTP(S) URL or a local static path")