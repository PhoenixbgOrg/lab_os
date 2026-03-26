#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Laboratory OS - Setup Configuration
===================================

Installation: pip install -e .
"""

from setuptools import setup, find_packages
import os

# Read version from package
here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, "README.md"), "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="laboratory-os",
    version="11.0.0",
    author="RitualForge Labs",
    author_email="contact@ritualforge.com",
    description="Professional laboratory and production workflow management",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ritualforge/laboratory-os",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Manufacturing",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Office/Business",
        "Topic :: Scientific/Engineering",
    ],
    python_requires=">=3.8",
    install_requires=[
        "Pillow>=9.0.0",
        "qrcode>=7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "mypy>=0.950",
        ],
    },
    entry_points={
        "console_scripts": [
            "labos=lab_os.gui.app_shell:main",
        ],
        "gui_scripts": [
            "labos-gui=lab_os.gui.app_shell:main",
        ],
    },
    include_package_data=True,
    package_data={
        "lab_os": [
            "resources/*",
            "resources/branding/*",
        ],
    },
    zip_safe=False,
)
