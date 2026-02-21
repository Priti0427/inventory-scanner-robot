#!/usr/bin/env python3
"""
Run Simulation - Start the warehouse simulation environment.

Usage:
    python scripts/run_simulation.py
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from simulation.warehouse_sim import run_simulation

if __name__ == "__main__":
    print("=" * 50)
    print("InventoryBot - Warehouse Simulation")
    print("=" * 50)
    print()
    run_simulation()
