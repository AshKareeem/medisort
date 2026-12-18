"""Find and decode GS1 DataMatrix codes in a camera frame."""

from dataclasses import dataclass

import numpy as np
import zxingcpp

from medisort.gs1 import parse_element_string


@dataclass
class Gs1Code:
    fields: dict[str, str]
    corners: np.ndarray  # 4 x 2 pixel corners, clockwise from top-left of the code


def read_gs1_codes(image: np.ndarray) -> list[Gs1Code]:
    """Return every GS1 DataMatrix in a BGR or grey image.

    DataMatrix codes that are not GS1 are ignored.
    """
    codes = []
    for result in zxingcpp.read_barcodes(image, formats=zxingcpp.BarcodeFormat.DataMatrix):
        if result.content_type != zxingcpp.ContentType.GS1:
            continue
        p = result.position
        corners = np.array(
            [[c.x, c.y] for c in (p.top_left, p.top_right, p.bottom_right, p.bottom_left)]
        )
        codes.append(Gs1Code(parse_element_string(result.bytes.decode("ascii")), corners))
    return codes
