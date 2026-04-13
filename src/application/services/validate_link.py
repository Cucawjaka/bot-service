from urllib.parse import urlparse

SUPPORTED_SITES = ("github.com", "stackoverflow.com")


class ValidateLinkServise:
    """Сервис для проверки валидности ссылок."""

    def is_valid(self, link: str | None) -> bool:
        """Проверяет, является ли ссылка валидной.

        Args:
            link (str): ссылка для проверки

        Returns:
            bool: True, если ссылка валидная, иначе False

        """
        if not link:
            return False

        parsed = urlparse(link.strip())

        return parsed.scheme in {"http", "https"} and parsed.netloc in SUPPORTED_SITES
