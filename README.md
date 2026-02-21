# InventoryBot - Autonomous Warehouse Inventory Scanning Robot

An open-source autonomous robot for real-time warehouse inventory auditing using computer vision, RFID/barcode scanning, and intelligent navigation.

## 🎯 Project Vision

Build an autonomous robot that:
- Navigates warehouse aisles independently
- Scans and counts inventory on shelves
- Detects misplaced, missing, or low-stock items
- Reports findings via dashboard and API
- Learns and improves over time

## 🏗️ Architecture Overview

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

## 📁 Project Structure

```
inventory-scanner-robot/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── setup.py                  # Package setup
├── config/
│   ├── robot_config.yaml     # Robot hardware configuration
│   ├── warehouse_config.yaml # Warehouse layout settings
│   └── scanning_config.yaml  # Scanning parameters
│
├── src/
│   ├── __init__.py
│   │
│   ├── perception/           # 👁️ Vision & Sensing
│   │   ├── __init__.py
│   │   ├── camera.py         # Camera capture & streaming
│   │   ├── lidar.py          # LiDAR processing
│   │   ├── depth.py          # Depth estimation
│   │   └── object_detector.py # Object detection (YOLO/VLM)
│   │
│   ├── navigation/           # 🗺️ Movement & Mapping
│   │   ├── __init__.py
│   │   ├── slam.py           # Simultaneous Localization & Mapping
│   │   ├── path_planner.py   # A*, RRT path planning
│   │   ├── obstacle_avoider.py # Real-time obstacle avoidance
│   │   ├── localization.py   # Robot position tracking
│   │   └── motion_controller.py # Motor control interface
│   │
│   ├── scanning/             # 📊 Inventory Scanning
│   │   ├── __init__.py
│   │   ├── barcode_scanner.py # Barcode/QR detection
│   │   ├── rfid_reader.py    # RFID tag reading
│   │   ├── ocr_reader.py     # Text recognition on labels
│   │   ├── shelf_analyzer.py # Shelf occupancy analysis
│   │   └── item_counter.py   # Vision-based counting
│   │
│   ├── brain/                # 🧠 Intelligence & Decision Making
│   │   ├── __init__.py
│   │   ├── task_planner.py   # Mission planning
│   │   ├── inventory_db.py   # Inventory database
│   │   ├── anomaly_detector.py # Detect discrepancies
│   │   ├── learning.py       # Continuous improvement
│   │   └── vlm_interface.py  # Vision-Language Model integration
│   │
│   ├── hardware/             # 🔧 Hardware Abstraction
│   │   ├── __init__.py
│   │   ├── robot_base.py     # Base robot interface
│   │   ├── motor_driver.py   # Motor control
│   │   ├── sensor_hub.py     # Sensor management
│   │   └── arduino_bridge.py # Arduino communication
│   │
│   └── interface/            # 🖥️ User Interface
│       ├── __init__.py
│       ├── api.py            # REST API (FastAPI)
│       ├── dashboard.py      # Web dashboard
│       ├── alerts.py         # Notification system
│       └── reports.py        # Report generation
│
├── simulation/               # 🎮 Simulation Environment
│   ├── __init__.py
│   ├── warehouse_sim.py      # Virtual warehouse
│   ├── robot_sim.py          # Simulated robot
│   ├── sensor_sim.py         # Simulated sensors
│   └── worlds/               # Warehouse layouts
│       ├── small_warehouse.yaml
│       ├── medium_warehouse.yaml
│       └── large_warehouse.yaml
│
├── models/                   # 🤖 ML Models
│   ├── object_detection/     # YOLO, etc.
│   ├── barcode_detection/    # Barcode models
│   └── vlm/                  # Vision-Language Models
│
├── data/                     # 📦 Data Storage
│   ├── inventory/            # Inventory records
│   ├── maps/                 # Warehouse maps
│   ├── scans/                # Scan history
│   └── training/             # Training data
│
├── tests/                    # ✅ Test Suite
│   ├── test_perception.py
│   ├── test_navigation.py
│   ├── test_scanning.py
│   └── test_integration.py
│
├── scripts/                  # 🛠️ Utility Scripts
│   ├── run_simulation.py     # Start simulation
│   ├── run_robot.py          # Start real robot
│   ├── calibrate_camera.py   # Camera calibration
│   └── train_detector.py     # Train custom models
│
├── docs/                     # 📚 Documentation
│   ├── setup_guide.md
│   ├── hardware_guide.md
│   ├── api_reference.md
│   └── research_notes.md
│
└── dashboard/                # 🌐 Web Dashboard (React/Vue)
    ├── package.json
    ├── src/
    └── public/
```

## 🚀 Getting Started

### Phase 1: Software-Only (Today)
```bash
# Clone and setup
cd inventory-scanner-robot
pip install -r requirements.txt

# Run simulation
python scripts/run_simulation.py

# Test with webcam
python scripts/run_desktop_demo.py
```

### Phase 2: Add Basic Hardware (~$100-150)
- Raspberry Pi 5 or Jetson Orin Nano
- USB Camera
- Robot chassis with motors
- Arduino for motor control

### Phase 3: Full System (~$300-500)
- Add LiDAR (RPLidar A1)
- Barcode scanner module
- RFID reader (optional)
- Better camera (stereo/depth)

## 🔬 Research Collaboration Opportunities

### Potential IISc Collaboration Areas

| Research Area | IISc Lab/Faculty | Why Collaborate |
|---------------|------------------|-----------------|
| **SLAM & Navigation** | RBCCPS - Shishir Kolathaya | Novel algorithms for dynamic warehouse environments |
| **Multi-Robot Coordination** | Aerospace - Debasish Ghose | Fleet management, swarm behavior |
| **Computer Vision** | CDS - Various faculty | Object detection, shelf analysis |
| **Reinforcement Learning** | RBCCPS | Learning optimal scanning paths |
| **Safe Autonomy** | RBCCPS - Pushpak Jagtap | Formal verification of robot behavior |

### Publishable Research Problems

1. **Dynamic SLAM in Changing Environments**
   - Warehouses change constantly (items move, workers present)
   - Novel: SLAM that adapts to daily changes

2. **Vision-Language Models for Inventory**
   - Use VLMs to understand shelf contents without barcodes
   - "What items are on this shelf?" → Natural language inventory

3. **Optimal Coverage Path Planning**
   - How to scan entire warehouse most efficiently?
   - Consider: battery life, priority zones, time constraints

4. **Anomaly Detection in Inventory**
   - Detect misplaced items using visual similarity
   - Predict stockouts before they happen

5. **Sim-to-Real Transfer**
   - Train in simulation, deploy to real warehouse
   - Bridge the reality gap

### How to Approach IISc

1. **Prepare**: Have working simulation + clear research questions
2. **Contact**: Email faculty with specific collaboration proposal
3. **Apply**: ARTPARK Spark program for formal support
4. **Publish**: Co-author papers to build credibility

## 🛠️ Technology Stack

### Core
- **Python 3.10+** - Primary language
- **ROS2 Humble** - Robot middleware (optional, for advanced features)
- **OpenCV** - Computer vision
- **PyTorch** - Deep learning

### Perception
- **YOLOv8/v9** - Object detection
- **Moondream2/SmolVLM** - Vision-language understanding
- **pyzbar** - Barcode decoding
- **EasyOCR** - Text recognition

### Navigation
- **SLAM Toolbox** - Mapping
- **Nav2** - Path planning (ROS2)
- **PyBullet** - Physics simulation

### Interface
- **FastAPI** - REST API
- **React/Streamlit** - Dashboard
- **SQLite/PostgreSQL** - Database

## 📊 Key Metrics to Track

| Metric | Target | Why It Matters |
|--------|--------|----------------|
| Scan Accuracy | >95% | Core value proposition |
| Coverage Rate | 100 items/hour | Efficiency |
| Navigation Success | >99% | Reliability |
| False Positive Rate | <2% | Trust |
| Battery Life | 4+ hours | Practical deployment |

## 🗓️ Development Roadmap

### Month 1-2: Foundation
- [x] Project structure
- [ ] Basic simulation environment
- [ ] Camera integration
- [ ] Barcode scanning
- [ ] Simple navigation

### Month 3-4: Intelligence
- [ ] SLAM implementation
- [ ] Object detection
- [ ] Inventory database
- [ ] Anomaly detection
- [ ] Web dashboard

### Month 5-6: Hardware Integration
- [ ] Raspberry Pi/Jetson deployment
- [ ] Motor control
- [ ] LiDAR integration
- [ ] Real-world testing

### Month 7+: Advanced Features
- [ ] VLM integration
- [ ] Multi-robot support
- [ ] Learning from corrections
- [ ] Production deployment

## 📄 License

MIT License - Open for research and commercial use.

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines.

## 📞 Contact

- **Project Lead**: [Your Name]
- **Email**: [your.email@example.com]
- **Research Collaboration**: Open to IISc, ARTPARK partnerships
