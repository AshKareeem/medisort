"""Decide which bin a medicine box goes to, from its GS1 fields."""

from datetime import date
from enum import Enum
from pathlib import Path

import yaml

from medisort.gs1 import parse_date


class Bin(Enum):
    EXPIRED = "A"
    RECALLED = "B"
    VALID = "C"


def load_recall_list(path: Path) -> set[tuple[str, str]]:
    """Read the recalled batches as a set of (GTIN, batch) pairs."""
    with open(path, encoding="utf-8") as f:
        entries = yaml.safe_load(f)["recalled"]
    return {(str(e["gtin"]), str(e["batch"])) for e in entries}


def classify(fields: dict[str, str], today: date, recalled: set[tuple[str, str]]) -> Bin:
    """Expired beats recalled, recalled beats valid.

    A box is still valid on its expiry day. Raises KeyError if the code lacks
    the GTIN (01), expiry (17) or batch (10).
    """
    if parse_date(fields["17"], today) < today:
        return Bin.EXPIRED
    if (fields["01"], fields["10"]) in recalled:
        return Bin.RECALLED
    return Bin.VALID
