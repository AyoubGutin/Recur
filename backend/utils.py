from typing import SupportsFloat, SupportsIndex, TypeAlias

from datetime import datetime, UTC

ConvertibleToFloat: TypeAlias = SupportsFloat | SupportsIndex | str | bytes | bytearray


def parse_whitespace(txt: str):
    return ' '.join(txt.split())


def is_a_number(txt: ConvertibleToFloat):
    try:
        float(txt)
        return True
    except ValueError:
        return False


def try_parse_as_number(txt: ConvertibleToFloat) -> float | ConvertibleToFloat:
    if is_a_number(txt):
        return float(txt)
    else:
        return txt


def parse_as_lower(txt: str):
    return txt.lower()


def now_utc():
    return datetime.now(UTC).isoformat(timespec='microseconds')
