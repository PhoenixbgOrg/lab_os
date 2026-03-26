# Laboratory OS

**Professional Laboratory and Production Workflow Management**

[![Version](https://img.shields.io/badge/version-11.0.0-blue.svg)](https://github.com/ritualforge/laboratory-os)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## Overview

Laboratory OS is a unified desktop application for RitualForge Labs that manages multiple product families through a single, coherent platform. It provides professional workflow management for production, quality control, labeling, and inventory.

## Supported Product Families

| Product | Status | Description |
|---------|--------|-------------|
| 🦟 Outdoor Tablets | ✅ Complete | Repellent tablets (Thasos formula family) |
| 🌸 Liquid Perfumes | ✅ Complete | EDP/EDT with maturation tracking |
| 🧴 Solid Perfume Sticks | ⚠️ Staged | Wax-based solid fragrances |
| 🕯️ Candles | ✅ Complete | Container candles with cure workflow |
| 🚗 Car Fresheners | ⚠️ Staged | Vehicle-oriented liquid fresheners |
| 🏠 Home Fresheners | ⚠️ Staged | Passive wax-based home aroma |
| 🐭 Rodent Wax Cubes | ⚠️ Staged | Functional deterrent wax products |

## Features

- **Multi-Product Platform** - Unified interface for all product families
- **Batch Management** - Create, track, and manage production batches
- **Workflow Tracking** - Monitor production stages from start to finish
- **Quality Control** - Record QC data and track product quality
- **Label Generation** - Product-aware label creation
- **Material Management** - Centralized warehouse with grade/purity tracking
- **Export Capabilities** - JSON, CSV, and ZIP export formats
- **Admin Panel** - Comprehensive system configuration

## Installation

### Requirements

- Python 3.8 or higher
- tkinter (usually included with Python)
- Pillow (optional, for label generation)
- qrcode (optional, for QR codes)

### Quick Start

```bash
# Clone or download the repository
cd laboratory-os

# Install dependencies
pip install -r requirements.txt

# Launch the application
python main.py

# Or via package
python -m lab_os
```

### Development Installation

```bash
pip install -e .
```

## Usage

### Launching

```bash
# Method 1: Direct launch
python main.py

# Method 2: Package launch
python -m lab_os

# Method 3: After installation
labos
```

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | New batch |
| `Ctrl+E` | Export settings |
| `F5` | Refresh current view |
| `Alt+F4` | Exit application |

## Project Structure

```
laboratory-os/
├── main.py              # Root entry point
├── lab_os/              # Main application package
│   ├── __init__.py
│   ├── __main__.py      # Package entry point
│   ├── core/            # Core infrastructure
│   ├── domain/          # Domain models
│   ├── services/        # Business logic
│   └── gui/             # User interface
├── docs/                # Documentation
├── archive/             # Archive/reference files
├── resources/           # Branding and assets
├── requirements.txt     # Dependencies
└── setup.py            # Package configuration
```

## Documentation

See the `docs/` directory for detailed documentation:

- `docs/architecture/` - Architecture and design docs
- `docs/modules/` - Module-specific documentation
- `docs/export/` - Label and export system docs
- `docs/admin/` - Admin panel documentation

## Configuration

Configuration files are stored in:
- Linux/macOS: `~/.labos_configs/`
- Windows: `%USERPROFILE%\.labos_configs\`

Exports are saved to:
- Linux/macOS: `~/labos_exports/`
- Windows: `%USERPROFILE%\labos_exports\`

## Platform Support

| Platform | Status | Notes |
|----------|--------|-------|
| Linux | ✅ Primary | Fully supported |
| Windows | ✅ Supported | Fully supported |
| macOS | ⚠️ Secondary | Should work, limited testing |

## Contributing

This is an internal project for RitualForge Labs. For issues or suggestions, contact the development team.

## License

MIT License - See LICENSE file for details.

---

**RitualForge Labs** - Crafting natural products with precision and care.
