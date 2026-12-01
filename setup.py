from setuptools import find_packages, setup

package_name = "following_block"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
    ],
    install_requires=["setuptools", "pyserial"],
    zip_safe=True,
    maintainer="User",
    maintainer_email="user@example.com",
    description="ROS 2 node to follow a detected block using YOLO.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "follow_block = following_block.follow_block_node:main",
            "arduino_motor = following_block.arduino_motor_node:main",
        ],
    },
)
