"""Live webcam demo: read GS1 DataMatrix codes and show the bin for each box.

    python -m medisort.scan_demo config/recall_list.yaml [camera_index] [YYYY-MM-DD]

The optional date replaces today's date, so you can rehearse the final
(e.g. 2026-12-29). Press q to quit.
"""

import sys
from datetime import date
from pathlib import Path

import cv2

from medisort.gs1 import parse_date
from medisort.reader import read_gs1_codes
from medisort.sort_rule import Bin, classify, load_recall_list

COLOURS = {Bin.EXPIRED: (0, 0, 255), Bin.RECALLED: (0, 165, 255), Bin.VALID: (0, 200, 0)}


def main() -> None:
    recalled = load_recall_list(Path(sys.argv[1]))
    camera_index = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    today = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else date.today()
    print(f"sorting as of {today}")

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open camera {camera_index}")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    while True:
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError("camera returned no frame")
        for code in read_gs1_codes(frame):
            sort_bin = classify(code.fields, today, recalled)
            colour = COLOURS[sort_bin]
            corners = code.corners.reshape(-1, 1, 2).astype(int)
            cv2.polylines(frame, [corners], True, colour, 3)
            x, y = corners[0, 0]
            expiry = parse_date(code.fields["17"], today)
            text = f"bin {sort_bin.value} {sort_bin.name}  lot {code.fields['10']}  exp {expiry}"
            cv2.putText(frame, text, (x, y - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.7, colour, 2)
        cv2.imshow("MediSort scan demo", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
