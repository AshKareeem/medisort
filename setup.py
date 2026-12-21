from glob import glob

from setuptools import find_packages, setup

package_name = "medisort"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/config", glob("config/*.yaml")),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
        ("share/" + package_name + "/test_images", glob("test_images/*.png")),
    ],
    install_requires=["setuptools", "numpy", "opencv-python", "pillow>=10.1", "pyyaml", "zxing-cpp>=2.3"],
    zip_safe=True,
    maintainer="2's Complement",
    maintainer_email="medisort@example.com",
    description="MediSort medicine box sorting arm",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "code_reader = medisort.code_reader_node:main",
            "labels = medisort.labels:main",
            "scan_demo = medisort.scan_demo:main",
        ],
    },
)
