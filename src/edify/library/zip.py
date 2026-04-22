import re

from .support.zip import ZIP_LOCALES

locales = [locale["abbrev"] for locale in ZIP_LOCALES]


def zip(zip: str, locale: str = "US") -> bool:
    """Check if a string is a valid zip code.

    Args:
        zip (str): The string to check.
        locale (str): (optional) The locale to check against. Defaults to "US".
    Returns:
        bool: True if the string is a valid zip code, False otherwise.
    """
    pass
