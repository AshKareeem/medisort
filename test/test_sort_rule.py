from datetime import date
from pathlib import Path

import yaml

from medisort.sort_rule import Bin, classify, load_recall_list

CONFIG = Path(__file__).parent.parent / "config"
FINAL_DAY = date(2026, 12, 29)


def test_every_test_box_reaches_its_bin_on_the_final_day():
    recalled = load_recall_list(CONFIG / "recall_list.yaml")
    boxes = yaml.safe_load((CONFIG / "test_boxes.yaml").read_text())["boxes"]
    for box in boxes:
        fields = {"01": box["gtin"], "17": box["expiry"], "10": box["batch"]}
        assert classify(fields, FINAL_DAY, recalled) == Bin(box["bin"]), box


def test_valid_on_expiry_day_expired_the_day_after():
    fields = {"01": "09520000000011", "17": "261229", "10": "X"}
    assert classify(fields, date(2026, 12, 29), set()) == Bin.VALID
    assert classify(fields, date(2026, 12, 30), set()) == Bin.EXPIRED


def test_expired_beats_recalled():
    fields = {"01": "09520000000011", "17": "250101", "10": "X"}
    assert classify(fields, FINAL_DAY, {("09520000000011", "X")}) == Bin.EXPIRED
