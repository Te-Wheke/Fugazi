from __future__ import annotations

from setuptools import find_packages, setup


setup(
    name="fugazi",
    version="0.1.0",
    description="Offline-first defensive Bluetooth intelligence and leak-analysis platform",
    packages=find_packages("src"),
    package_dir={"": "src"},
    install_requires=[
        "bleak>=0.22",
        "cryptography>=42",
    ],
    extras_require={
        "dev": ["pytest>=8"],
        "tui": ["textual>=0.78"],
        "bluetooth": [
            "dbus-fast>=2.24.0; platform_system == 'Linux'",
            "pyobjc-core>=10.1; platform_system == 'Darwin'",
            "pyobjc-framework-Cocoa>=10.1; platform_system == 'Darwin'",
            "pyobjc-framework-CoreBluetooth>=10.1; platform_system == 'Darwin'",
        ],
        "bluetooth-linux": ["dbus-fast>=2.24.0; platform_system == 'Linux'"],
        "bluetooth-macos": [
            "pyobjc-core>=10.1; platform_system == 'Darwin'",
            "pyobjc-framework-Cocoa>=10.1; platform_system == 'Darwin'",
            "pyobjc-framework-CoreBluetooth>=10.1; platform_system == 'Darwin'",
        ],
    },
    entry_points={"console_scripts": ["fugazi-tui=fugazi.cli.tui:main"]},
)