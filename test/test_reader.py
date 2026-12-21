from pathlib import Path

import cv2
import numpy as np
import yaml

from medisort.labels import code_image, make_sheet
from medisort.reader import read_gs1_codes

CONFIG = Path(__file__).parent.parent / "config"
BOXES = yaml.safe_load((CONFIG / "test_boxes.yaml").read_text())["boxes"]


def test_reads_one_label_rotated_and_small():
    box = BOXES[5]
    code = np.array(code_image(box))
    frame = np.full((720, 1280), 255, np.uint8)
    small = cv2.resize(code, None, fx=0.45, fy=0.45, interpolation=cv2.INTER_AREA)  # ~4 px per module
    h, w = small.shape
    frame[300 : 300 + h, 600 : 600 + w] = small
    rot = cv2.getRotationMatrix2D((640, 360), 33, 1.0)
    frame = cv2.warpAffine(frame, rot, (1280, 720), borderValue=255)
    codes = read_gs1_codes(cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR))
    assert [c.fields for c in codes] == [{"01": box["gtin"], "17": box["expiry"], "10": box["batch"]}]


def test_reads_all_labels_on_the_sheet():
    sheet = np.array(make_sheet(BOXES))
    batches = sorted(c.fields["10"] for c in read_gs1_codes(sheet))
    assert batches == sorted(b["batch"] for b in BOXES)
