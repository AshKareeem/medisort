"""Parse the GS1 element string inside a medicine box's DataMatrix code.

A GS1 DataMatrix holds a list of fields, each starting with a 2- to 4-digit
Application Identifier (AI):

    01 GTIN (product number, 14 digits)
    17 expiry date (YYMMDD)
    10 batch / lot number (up to 20 characters)
    21 serial number (up to 20 characters)

Fixed-length fields follow each other directly. A variable-length field ends
with the GS character (0x1D) or at the end of the data.
"""

import calendar
from datetime import date

GS = "\x1d"

# AI -> length of its data, for the fixed-length AIs a medicine pack can carry.
FIXED_LENGTH = {
    "00": 18,
    "01": 14,
    "02": 14,
    "11": 6,
    "12": 6,
    "13": 6,
    "15": 6,
    "16": 6,
    "17": 6,
    "20": 2,
}

# Variable-length AIs: AI -> maximum length of its data.
VARIABLE_LENGTH = {
    "10": 20,
    "21": 20,
    "22": 20,
    "30": 8,
    "240": 30,
    "241": 30,
    "710": 20,
    "711": 20,
    "712": 20,
    "713": 20,
    "714": 20,
}


def parse_element_string(raw: str) -> dict[str, str]:
    """Split a raw GS1 element string into {AI: data}.

    Raises ValueError on an AI this parser doesn't know, on a field that is
    too long, on a repeated AI, or on a GTIN with a wrong check digit.
    """
    fields: dict[str, str] = {}
    i = 0
    while i < len(raw):
        ai = _match_ai(raw, i)
        i += len(ai)
        if ai in FIXED_LENGTH:
            end = i + FIXED_LENGTH[ai]
            if end > len(raw):
                raise ValueError(f"AI {ai} needs {FIXED_LENGTH[ai]} characters, data ends first")
            data = raw[i:end]
            i = end
            if i < len(raw) and raw[i] == GS:  # a GS after a fixed field is allowed
                i += 1
        else:
            end = raw.find(GS, i)
            if end == -1:
                end = len(raw)
            data = raw[i:end]
            if not 0 < len(data) <= VARIABLE_LENGTH[ai]:
                raise ValueError(f"AI {ai} data length {len(data)} is outside 1..{VARIABLE_LENGTH[ai]}")
            i = end + 1
        if ai in fields:
            raise ValueError(f"AI {ai} appears twice")
        fields[ai] = data
    if "01" in fields:
        check_gtin(fields["01"])
    return fields


def _match_ai(raw: str, i: int) -> str:
    for n in (2, 3):
        ai = raw[i : i + n]
        if ai in FIXED_LENGTH or ai in VARIABLE_LENGTH:
            return ai
    raise ValueError(f"unknown AI at position {i}: {raw[i:i + 4]!r}")


def check_gtin(gtin: str) -> None:
    """Raise ValueError unless gtin is 14 digits with a correct check digit."""
    if len(gtin) != 14 or not gtin.isdigit():
        raise ValueError(f"GTIN must be 14 digits: {gtin!r}")
    if gtin_check_digit(gtin[:13]) != gtin[13]:
        raise ValueError(f"GTIN check digit is wrong: {gtin}")


def gtin_check_digit(body: str) -> str:
    """GS1 mod-10 check digit for the digits before it."""
    total = sum(int(d) * (3 if k % 2 == 0 else 1) for k, d in enumerate(reversed(body)))
    return str((10 - total % 10) % 10)


def parse_date(yymmdd: str, today: date) -> date:
    """Turn a GS1 YYMMDD date into a date.

    DD = 00 means the last day of the month. The century follows the GS1 rule:
    the year is taken within 49 years before or 50 years after today.
    """
    if len(yymmdd) != 6 or not yymmdd.isdigit():
        raise ValueError(f"date must be YYMMDD: {yymmdd!r}")
    yy, month, day = int(yymmdd[:2]), int(yymmdd[2:4]), int(yymmdd[4:])
    century = today.year // 100 * 100
    diff = yy - today.year % 100
    if diff >= 51:
        century -= 100
    elif diff <= -50:
        century += 100
    year = century + yy
    if day == 0:
        day = calendar.monthrange(year, month)[1]
    return date(year, month, day)
