# InventoryBot - Autonomous Warehouse Inventory Scanning Robot

An open-source autonomous robot for real-time warehouse inventory auditing using computer vision, barcode scanning, and intelligent navigation.

## Project Vision

Build an autonomous robot that:
- Navigates warehouse aisles independently
- Scans and counts inventory on shelves
- Detects misplaced, missing, or low-stock items
- Reports findings via dashboard and API
- Learns and improves over time

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     InventoryBot System                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   PERCEPTION │  │  NAVIGATION  │  │   SCANNING   │          │
│  │              │  │              │  │              │          │
│  │ • Camera     │  │ • SLAM       │  │ • Barcode    │          │
│  │ • LiDAR      │  │ • Path Plan  │  │ • QR Code    │          │
│  │ • Depth      │  │ • Obstacle   │  │ • RFID       │          │
│  │ • Object Det │  │ • Localize   │  │ • OCR        │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                 │                 │                   │
│         └────────────┬────┴────────────────┘                   │
│                      │                                          │
│              ┌───────▼───────┐                                  │
│              │     BRAIN     │                                  │
│              │               │                                  │
│              │ • Task Planner│                                  │
│              │ • Inventory DB│                                  │
│              │ • Anomaly Det │                                  │
│              │ • Learning    │                                  │
│              └───────┬───────┘                                  │
│                      │                                          │
│              ┌───────▼───────┐                                  │
│              │   INTERFACE   │                                  │
│              │               │                                  │
│              │ • REST API    │                                  │
│              │ • Dashboard   │                                  │
│              │ • Alerts      │                                  │
│              │ • Reports     │                                  │
│              └───────────────┘                                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Project Structure

```
inventory-scanner-robot/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── config/
│   ├── robot_config.yaml     # Robot hardware configuration
│   ├── warehouse_config.yaml # Warehouse layout settings
│   └── scanning_config.yaml  # Scanning parameters
│
├── src/
│   ├── perception/           # Vision & Sensing
│   │   ├── camera.py         # Camera capture & streaming
│   │   └── object_detector.py # Object detection (YOLO)
│   │
│   ├── scanning/             # Inventory Scanning
│   │   ├── barcode_scanner.py # Barcode/QR detection
│   │   └── item_counter.py   # Vision-based counting
│   │
│   ├── brain/                # Intelligence & Decision Making
│   │   ├── task_planner.py   # Mission planning
│   │   └── inventory_db.py   # Inventory database
│   │
│   └── simulation/           # Simulation Environment
│       └── warehouse_sim.py  # Virtual warehouse
│
├── scripts/
│   ├── run_simulation.py     # Start simulation
│   └── run_desktop_demo.py   # Test with webcam
│
└── docs/                     # Documentation
```

## Getting Started

### Prerequisites

- Python 3.10+
- OpenCV
- NumPy

### Installation

```bash
# Clone the repository
git clone https://github.com/Priti0427/inventory-scanner-robot.git
cd inventory-scanner-robot

# Install dependencies
pip install opencv-python numpy loguru

# Run simulation
python scripts/run_simulation.py
```

### Simulation Controls

| Key | Action |
|-----|--------|
| W | Move forward |
| S | Move backward |
| A | Move left |
| D | Move right |
| Q | Rotate left |
| E | Rotate right |
| SPACE | Scan items in view |
| ESC | Quit |

## Technology Stack

### Core
- **Python 3.10+** - Primary language
- **OpenCV** - Computer vision
- **PyTorch** - Deep learning (optional)

### Perception
- **YOLOv8** - Object detection
- **pyzbar** - Barcode decoding
- **EasyOCR** - Text recognition

### Database
- **SQLite** - Local inventory storage

## Features

### Current
- [x] 2D warehouse simulation
- [x] Robot navigation (keyboard control)
- [x] Simulated camera view
- [x] Item scanning
- [x] Barcode scanner module
- [x] Inventory database

### Planned
- [ ] SLAM implementation
- [ ] Autonomous navigation
- [ ] Real hardware integration
- [ ] Web dashboard
- [ ] Multi-robot support

## Hardware Requirements (For Physical Robot)

### Basic Setup (~$100-150)
- Raspberry Pi 5 or Jetson Orin Nano
- USB Camera
- Robot chassis with motors
- Arduino for motor control

### Full Setup (~$300-500)
- LiDAR (RPLidar A1)
- Barcode scanner module
- RFID reader (optional)
- Stereo/depth camera

## Research Areas

This project explores several interesting research problems:

1. **Dynamic SLAM** - Mapping in changing warehouse environments
2. **Vision-Language Models** - Understanding inventory without barcodes
3. **Coverage Path Planning** - Efficient scanning routes
4. **Anomaly Detection** - Finding misplaced or missing items
5. **Sim-to-Real Transfer** - Training in simulation, deploying to real robots

## License

MIT License - Open for research and commercial use.

## Contributing

Contributions welcome! Please open an issue or submit a pull request.
