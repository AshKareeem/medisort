"""Print GS1 DataMatrix labels for the test boxes on one A4 page.

    python -m medisort.labels config/test_boxes.yaml labels.pdf

Print the PDF at 100 % (no "fit to page"), cut along the grey lines and stick
one label lengthwise on the largest face of each box. A label is 51 x 22 mm,
so it fits the narrowest box (25 mm). Each code module is 0.76 mm.
"""

import sys
from pathlib import Path

import numpy as np
import yaml
import zxingcpp
from PIL import Image, ImageDraw, ImageFont

DPI = 300
MODULE_PX = 9  # 0.76 mm at 300 dpi
PAGE_PX = (2480, 3508)  # A4
LABEL_PX = (600, 260)  # 51 x 22 mm
COLS, ROWS = 3, 7
MARGIN_PX = 150


def element_string_hri(box: dict) -> str:
    return f"(01){box['gtin']}(17){box['expiry']}(10){box['batch']}"


def code_image(box: dict) -> Image.Image:
    barcode = zxingcpp.create_barcode(
        element_string_hri(box), zxingcpp.BarcodeFormat.DataMatrix, gs1=True
    )
    return Image.fromarray(np.array(zxingcpp.write_barcode_to_image(barcode, scale=MODULE_PX)))


def label(box: dict, size: tuple[int, int]) -> Image.Image:
    img = Image.new("L", size, 255)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, size[0] - 1, size[1] - 1], outline=190, width=2)
    code = code_image(box)
    img.paste(code, (8, (size[1] - code.height) // 2))
    font = ImageFont.load_default(size=30)
    x, y = code.width + 24, (size[1] - 3 * 40) // 2
    exp = box["expiry"]
    lines = [
        f"#{box['id']}  {box['name']}",
        f"EXP 20{exp[:2]}-{exp[2:4]}" + ("" if exp[4:] == "00" else f"-{exp[4:]}"),
        f"LOT {box['batch']}",
    ]
    for line in lines:
        draw.text((x, y), line, fill=0, font=font)
        y += 40
    return img


def make_sheet(boxes: list[dict]) -> Image.Image:
    if len(boxes) > COLS * ROWS:
        raise ValueError(f"one sheet holds {COLS * ROWS} labels, got {len(boxes)}")
    page = Image.new("L", PAGE_PX, 255)
    for k, box in enumerate(boxes):
        col, row = k % COLS, k // COLS
        xy = (MARGIN_PX + col * (LABEL_PX[0] + 80), MARGIN_PX + row * (LABEL_PX[1] + 80))
        page.paste(label(box, LABEL_PX), xy)
    return page


def main() -> None:
    boxes_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    with open(boxes_path, encoding="utf-8") as f:
        boxes = yaml.safe_load(f)["boxes"]
    make_sheet(boxes).save(out_path, resolution=DPI)
    print(f"wrote {len(boxes)} labels to {out_path}")


if __name__ == "__main__":
    main()
