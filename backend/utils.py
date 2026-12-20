from typing import SupportsFloat, SupportsIndex, TypeAlias

ConvertibleToFloat: TypeAlias = SupportsFloat | SupportsIndex | str | bytes | bytearray


def parse_whitespace(txt: str):
    return ' '.join(txt.split())


def is_a_number(txt: ConvertibleToFloat):
    try:
        float(txt)
        return True
    except ValueError:
        return txt


def try_parse_as_number(txt: ConvertibleToFloat) -> float | ConvertibleToFloat:
    if is_a_number:
        return float(txt)
    else:
        return txt


def parse_as_lower(txt: str):
    return txt.lower()
