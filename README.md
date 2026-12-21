# MediSort

Software for team 2's Complement's MCC Smart Sorting arm. The arm picks up a medicine box, reads its GS1 DataMatrix code, and drops the box into one of three bins:

| Bin | When |
|---|---|
| A, expired | the expiry date (AI 17) is before today |
| B, recalled | the GTIN (AI 01) and batch (AI 10) are on the recall list |
| C, valid | everything else |

Expired beats recalled. A box is still valid on its expiry day.

This repository is a ROS 2 Jazzy package (`ament_python`) for a Raspberry Pi 4 running Ubuntu Server 24.04. The vision and sorting code is plain Python, so it also runs on a laptop without ROS.

## What's here

| Path | What it does |
|---|---|
| `medisort/gs1.py` | Splits the GS1 element string into fields, checks the GTIN check digit, and turns YYMMDD into a date |
| `medisort/sort_rule.py` | Picks the bin from the fields, today's date and the recall list |
| `medisort/reader.py` | Finds every GS1 DataMatrix in a camera frame (with [zxing-cpp](https://github.com/zxing-cpp/zxing-cpp)) |
| `medisort/labels.py` | Prints the labels for the 20 test boxes on one A4 page |
| `medisort/scan_demo.py` | Live webcam demo: draws each code and its bin |
| `config/test_boxes.yaml` | The 20 test boxes and the bin each must reach on 29 Dec 2026 |
| `config/recall_list.yaml` | Recalled batches |
| `test/` | Unit tests, including "every test box reaches its bin on the final day" |

The test GTINs use GS1 prefix 952, which GS1 reserves for demonstrations.

## Try it on a laptop (Windows, macOS or Linux)

You need Python 3.10 or newer.

```bash
git clone https://github.com/AshKareeem/medisort.git
cd medisort
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
pip install -e . pytest

python -m pytest test                                          # all tests should pass
python -m medisort.labels config/test_boxes.yaml labels.pdf    # print at 100 %, not "fit to page"
python -m medisort.scan_demo config/recall_list.yaml 0 2026-12-29
```

In the demo, hold a printed label in front of the webcam. The last argument pretends today is the day of the final; leave it out to use the real date. Press `q` to quit.

## Run with ROS 2 (Pi or laptop WSL)

Build once, and again after every change:

```bash
cd ~/ros2_ws/src && git clone git@github.com:AshKareeem/medisort.git   # first time only
cd ~/ros2_ws && colcon build --symlink-install && source install/setup.bash
```

Test without a camera. This publishes a still photo of box 6 (a recalled batch) twice a second:

```bash
ros2 launch medisort reader_test.launch.py
```

With a USB webcam:

```bash
ros2 launch medisort reader.launch.py device:=/dev/video0 today:=2026-12-29
```

Watch from any machine on the same network with `ROS_DOMAIN_ID=42`. Never view the raw `/wrist_cam/image` over Wi-Fi: each frame is 2.7 MB and it slows the Pi to a crawl. The node sends a JPEG copy for viewing.

```bash
ros2 topic echo /wrist_cam/bin                     # A, B or C for each code read
ros2 run rqt_image_view rqt_image_view   # pick /wrist_cam/image_annotated/compressed in the list
```

| Node | Subscribes | Publishes |
|---|---|---|
| `code_reader` | `image` | `bin` (std_msgs/String), `image_annotated/compressed` (JPEG) |

## Labels

Each label is 51 × 22 mm, so it fits lengthwise on the narrowest box (25 mm). Each code module is 0.76 mm. At the scan pose the wrist camera is 200 mm away, so at 1280 × 720 a module covers about 4 pixels.

## The date on the Pi

The Pi has no battery-backed clock. It sets its date from the internet when it boots. At the venue, connect it to a phone hotspot before the run, or the expiry check uses the wrong date.

## Coming next

1. Servo driver node for the PCA9685
2. Taught pose table and teach tool
3. Vision node: ArUco markers and box width, both cameras
4. Sorter state machine and launch file
