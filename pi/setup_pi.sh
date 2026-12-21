#!/usr/bin/env bash
# Set up a Raspberry Pi 4 running Ubuntu Server 24.04 (64-bit) for MediSort.
# Run on the Pi as the normal user (not root):  bash setup_pi.sh
# It is safe to run again: every step checks or overwrites.
set -euo pipefail

source /etc/os-release
[ "$VERSION_CODENAME" = "noble" ] || { echo "Needs Ubuntu 24.04 (noble), found $VERSION_CODENAME"; exit 1; }
[ "$(uname -m)" = "aarch64" ] || { echo "Needs 64-bit (aarch64), found $(uname -m)"; exit 1; }

echo "== 1. Ubuntu updates source, locale and base tools"
# Some Pi images ship without noble-updates; ROS 2 packages need libraries from it.
if ! grep -rqs 'noble-updates' /etc/apt/sources.list /etc/apt/sources.list.d/; then
  sudo tee /etc/apt/sources.list.d/ubuntu-updates.sources >/dev/null <<'SRC'
Types: deb
URIs: http://ports.ubuntu.com/ubuntu-ports/
Suites: noble-updates
Components: main restricted universe multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg
SRC
fi
sudo apt-get update
sudo apt-get install -y locales software-properties-common curl git
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
sudo add-apt-repository -y universe

echo "== 2. ROS 2 apt source (official ros2-apt-source package)"
ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F '"tag_name"' | awk -F'"' '{print $4}')
curl -L -o /tmp/ros2-apt-source.deb \
  "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.${VERSION_CODENAME}_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
sudo apt-get update
sudo apt-get full-upgrade -y

echo "== 3. ROS 2 Jazzy (base, no GUI) and build tools"
sudo apt-get install -y ros-jazzy-ros-base ros-dev-tools \
  ros-jazzy-cv-bridge ros-jazzy-image-publisher ros-jazzy-v4l2-camera
[ -f /etc/ros/rosdep/sources.list.d/20-default.list ] || sudo rosdep init
rosdep update

echo "== 4. Hardware and vision libraries"
# i2c-tools: i2cdetect to find the PCA9685 (address 0x40)
# python3-smbus2: talk to the PCA9685 over I2C
# python3-lgpio / gpiozero: E-stop, OE pin, FC-51 sensors
# v4l-utils: list cameras and their resolutions
sudo apt-get install -y i2c-tools python3-smbus2 python3-lgpio python3-gpiozero v4l-utils \
  python3-opencv python3-numpy python3-yaml python3-pil python3-pytest python3-pip
# zxing-cpp (DataMatrix reader) is not packaged for Ubuntu; install it for this user.
pip3 install --user --break-system-packages "zxing-cpp>=2.3"

echo "== 5. I2C on, and permissions for I2C, GPIO and cameras"
CONFIG=/boot/firmware/config.txt
grep -q '^dtparam=i2c_arm=on' "$CONFIG" || echo 'dtparam=i2c_arm=on' | sudo tee -a "$CONFIG"
for g in i2c dialout video gpio; do
  if getent group "$g" >/dev/null; then sudo usermod -aG "$g" "$USER"; fi
done

echo "== 6. ROS environment in every new shell"
# Small UDP packets so large messages reach the laptop (see fastdds_medisort.xml).
mkdir -p ~/.ros
cp "$(dirname "$0")/fastdds_medisort.xml" ~/.ros/fastdds_medisort.xml
# ROS_DOMAIN_ID keeps our topics apart from other teams' robots on the same Wi-Fi.
grep -q 'medisort ROS setup' ~/.bashrc || cat >> ~/.bashrc <<'RC'
# medisort ROS setup
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=42
export FASTRTPS_DEFAULT_PROFILES_FILE=~/.ros/fastdds_medisort.xml
[ -f ~/ros2_ws/install/setup.bash ] && source ~/ros2_ws/install/setup.bash
RC
mkdir -p ~/ros2_ws/src

echo "== Done. Reboot now (sudo reboot) so I2C and the new groups take effect."
