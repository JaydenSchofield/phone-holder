# Phone Stand Generator

A Python script that generates 3D-printable phone stand STL files using procedural CAD. Designed for the Pixel 10 Pro with optimizations for minimal filament usage.

**Project Date:** February 2026

## How It Works

The script uses the Trimesh library to procedurally generate a phone stand with:
- **Near-vertical angle** (~80 degrees from horizontal) for comfortable viewing
- **Minimal frame design** to reduce filament usage
- **Rounded corners** for a smooth, professional look
- **Reinforced joints** with weld gussets at pillar bases
- **Stable base** with proper weight distribution

Design parameters are easily customizable:
- Phone dimensions (default: Pixel 10 Pro at 72mm width)
- Stand angle (default: 80 degrees)
- Lip depth for case compatibility
- Corner rounding radius

## Installation

```bash
# Clone the repository
git clone https://github.com/JaydenSchofield/phone-holder.git
cd phone-holder

# Install dependencies
pip install trimesh numpy
```

## Usage

```bash
# Generate the minimal stand design
python phone_stand.py

# Generate the swimming variant
python phone_stand_swimming.py
```

Output files:
- `prototype_v1_minimal.stl` - Standard minimal design
- `prototype_v2_swimming.stl` - Swimming-specific variant

## Printing Recommendations

- **Printer**: Tested on Bambu Lab printers
- **Material**: PLA (~15-20g estimated)
- **Infill**: 15-20% recommended
- **Supports**: Not required (designed for easy printing)

## Tech Stack

- Python 3.x
- Trimesh (3D mesh processing)
- NumPy (numerical operations)

## Project Structure

```
phone holder/
├── phone_stand.py           # Main stand generator
├── phone_stand_swimming.py  # Swimming variant
├── prototype_v1_minimal.stl # Generated STL output
└── prototype_v2_swimming.stl
```

## License

MIT
