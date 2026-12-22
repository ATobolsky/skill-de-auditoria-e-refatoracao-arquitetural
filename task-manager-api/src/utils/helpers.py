from datetime import datetime
import re

from src.config.settings import Settings


def format_date(date_obj):
    if date_obj:
        return str(date_obj)
    return None


def calculate_percentage(part, total):
    if total == 0:
        return 0
    return round((part / total) * 100, 2)


def validate_email(email):
    return bool(re.match(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$", email or ""))


def parse_date(date_string):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(date_string, fmt)
        except (TypeError, ValueError):
            continue
    return None


def is_valid_color(color):
    return bool(color and len(color) == 7 and color[0] == "#")


VALID_STATUSES = list(Settings.VALID_STATUSES)
VALID_ROLES = list(Settings.VALID_ROLES)
MAX_TITLE_LENGTH = Settings.MAX_TITLE_LENGTH
MIN_TITLE_LENGTH = Settings.MIN_TITLE_LENGTH
MIN_PASSWORD_LENGTH = Settings.MIN_PASSWORD_LENGTH
DEFAULT_PRIORITY = Settings.DEFAULT_PRIORITY
DEFAULT_COLOR = Settings.DEFAULT_COLOR
