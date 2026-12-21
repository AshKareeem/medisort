# Laptop setup (Windows 11 + WSL2)

The laptop runs ROS 2 Jazzy inside a WSL2 Ubuntu 24.04 called `medisort`, for RViz, rqt, Gazebo and debugging. Everything the arm needs runs on the Pi; the laptop only watches and sends commands.

## 1. Ubuntu in WSL (PowerShell)

```powershell
wsl --install -d Ubuntu-24.04 --name medisort --location D:\WSL\medisort --no-launch
```

`%USERPROFILE%\.wslconfig` (a file, not a folder):

```ini
[wsl2]
networkingMode=mirrored
```

Mirrored networking puts WSL on the same network as Windows, so ROS 2 discovery reaches the Pi.

## 2. Let ROS 2 traffic into WSL (admin PowerShell)

```powershell
New-NetFirewallHyperVRule -Name MediSort-ROS2 -DisplayName "MediSort ROS 2" -Direction Inbound -VMCreatorId "{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}" -Protocol UDP -LocalPorts 17900-18150 -Action Allow
wsl --shutdown
```

Ports 17900-18150 are the ROS 2 (DDS) ports for `ROS_DOMAIN_ID=42`. Remove with `Remove-NetFirewallHyperVRule -Name MediSort-ROS2`.

## 3. Inside WSL

As root (`wsl -d medisort -u root`): create user `ash` in groups sudo, dialout, video; set a password with `passwd ash`; write `/etc/wsl.conf`:

```ini
[boot]
systemd=true
[user]
default=ash
```

Then the same ROS apt setup as `pi/setup_pi.sh` steps 1-2, and:

```bash
sudo apt-get install -y ros-jazzy-desktop ros-dev-tools ros-jazzy-ros-gz ros-jazzy-rqt-image-view ros-jazzy-image-publisher ros-jazzy-v4l2-camera ros-jazzy-compressed-image-transport \
  ros-jazzy-joint-state-publisher-gui ros-jazzy-xacro \
  python3-opencv python3-yaml python3-pil python3-pytest python3-pip
sudo rosdep init && rosdep update
pip3 install --user --break-system-packages "zxing-cpp>=2.3"
mkdir -p ~/ros2_ws/src
```

Copy `pi/fastdds_medisort.xml` to `~/.ros/`, and add the same `~/.bashrc` block as `pi/setup_pi.sh` step 6 (`ROS_DOMAIN_ID=42`, `FASTRTPS_DEFAULT_PROFILES_FILE`). Both machines need the same profile, or large messages such as camera images get lost on the way.

Use the NVIDIA card for RViz and Gazebo (without this, WSL renders in software):

```bash
echo 'export GALLIUM_DRIVER=d3d12 MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA' >> ~/.bashrc
```

## 4. Check

Laptop (`wsl -d medisort`): `ros2 topic echo /hello std_msgs/msg/String`
Pi (ssh): `ros2 topic pub -r 1 /hello std_msgs/msg/String "{data: hi}"`

Both machines must be on the same network. Venue and campus Wi-Fi often block discovery: bring your own hotspot or router.
