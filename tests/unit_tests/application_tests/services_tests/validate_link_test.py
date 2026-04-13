import pytest

from application.services.validate_link import ValidateLinkServise


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.example.com", False),
        ("https://github.com", True),
        ("https://stackoverflow.com", True),
    ],
)
def test_is_valid(
    validate_link_service: ValidateLinkServise, url: str, expected: bool
) -> None:
    """Проверяет корректность работы метода is_valid()."""
    assert validate_link_service.is_valid(url) == expected
