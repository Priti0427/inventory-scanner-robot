"""
Warehouse Simulation - Virtual warehouse environment for testing.

Provides a 2D simulation of a warehouse with:
- Shelves with items
- Robot navigation
- Simulated camera views
- Barcode generation
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import random
import time


@dataclass
class SimItem:
    """Simulated inventory item."""
    sku: str
    name: str
    color: Tuple[int, int, int]
    position: Tuple[int, int]
    size: Tuple[int, int] = (60, 100)


@dataclass
class SimShelf:
    """Simulated shelf."""
    shelf_id: str
    position: Tuple[int, int]
    size: Tuple[int, int]
    items: List[SimItem]


class WarehouseSim:
    """
    2D Warehouse Simulation for testing inventory scanning.
    
    Usage:
        sim = WarehouseSim()
        sim.setup_warehouse()
        
        while True:
            frame = sim.get_camera_view()
            cv2.imshow("Warehouse", frame)
            
            sim.move_robot(dx=5, dy=0)
            
            if cv2.waitKey(30) & 0xFF == ord('q'):
                break
    """
    
    def __init__(self, width: int = 1200, height: int = 800):
        self.width = width
        self.height = height
        self.shelves: List[SimShelf] = []
        self.robot_pos = [100, 400]
        self.robot_angle = 0
        self.camera_fov = 60  # degrees
        self.camera_range = 300  # pixels
        
    def setup_warehouse(self, num_aisles: int = 4, items_per_shelf: int = 5):
        """Create a simulated warehouse layout."""
        self.shelves = []
        
        colors = [
            (255, 100, 100), (100, 255, 100), (100, 100, 255),
            (255, 255, 100), (255, 100, 255), (100, 255, 255),
            (200, 150, 100), (150, 200, 100), (100, 150, 200)
        ]
        
        shelf_width = 800
        shelf_height = 80
        aisle_spacing = 150
        
        for aisle in range(num_aisles):
            y = 100 + aisle * aisle_spacing
            
            items = []
            for i in range(items_per_shelf):
                item = SimItem(
                    sku=f"SKU-{aisle:02d}-{i:03d}",
                    name=f"Item {aisle}-{i}",
                    color=random.choice(colors),
                    position=(200 + i * 140, y + 10),
                    size=(60, 60)
                )
                items.append(item)
            
            shelf = SimShelf(
                shelf_id=f"SHELF-{aisle}",
                position=(150, y),
                size=(shelf_width, shelf_height),
                items=items
            )
            self.shelves.append(shelf)
        
        # Set robot starting position
        self.robot_pos = [100, self.height // 2]
    
    def render(self) -> np.ndarray:
        """Render the full warehouse view (bird's eye)."""
        frame = np.ones((self.height, self.width, 3), dtype=np.uint8) * 240
        
        # Draw shelves
        for shelf in self.shelves:
            x, y = shelf.position
            w, h = shelf.size
            
            # Shelf background
            cv2.rectangle(frame, (x, y), (x + w, y + h), (150, 150, 150), -1)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (100, 100, 100), 2)
            
            # Shelf label
            cv2.putText(frame, shelf.shelf_id, (x + 5, y + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (50, 50, 50), 1)
            
            # Draw items
            for item in shelf.items:
                ix, iy = item.position
                iw, ih = item.size
                cv2.rectangle(frame, (ix, iy), (ix + iw, iy + ih), item.color, -1)
                cv2.rectangle(frame, (ix, iy), (ix + iw, iy + ih), (0, 0, 0), 1)
                
                # Barcode representation
                cv2.rectangle(frame, (ix + 5, iy + ih - 20), 
                             (ix + iw - 5, iy + ih - 5), (255, 255, 255), -1)
        
        # Draw robot
        rx, ry = self.robot_pos
        cv2.circle(frame, (rx, ry), 20, (0, 100, 255), -1)
        cv2.circle(frame, (rx, ry), 20, (0, 50, 200), 2)
        
        # Robot direction indicator
        angle_rad = np.radians(self.robot_angle)
        dx = int(30 * np.cos(angle_rad))
        dy = int(30 * np.sin(angle_rad))
        cv2.arrowedLine(frame, (rx, ry), (rx + dx, ry + dy), (255, 255, 255), 2)
        
        # Draw camera FOV
        self._draw_camera_fov(frame)
        
        # Info overlay
        cv2.putText(frame, f"Robot: ({rx}, {ry}) Angle: {self.robot_angle}°", 
                   (10, self.height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        cv2.putText(frame, "WASD: Move | QE: Rotate | SPACE: Scan | ESC: Quit",
                   (10, self.height - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
        
        return frame
    
    def _draw_camera_fov(self, frame: np.ndarray):
        """Draw camera field of view cone."""
        rx, ry = self.robot_pos
        angle_rad = np.radians(self.robot_angle)
        half_fov = np.radians(self.camera_fov / 2)
        
        # FOV edges
        left_angle = angle_rad - half_fov
        right_angle = angle_rad + half_fov
        
        left_x = int(rx + self.camera_range * np.cos(left_angle))
        left_y = int(ry + self.camera_range * np.sin(left_angle))
        right_x = int(rx + self.camera_range * np.cos(right_angle))
        right_y = int(ry + self.camera_range * np.sin(right_angle))
        
        # Draw FOV cone
        pts = np.array([[rx, ry], [left_x, left_y], [right_x, right_y]], np.int32)
        cv2.fillPoly(frame, [pts], (200, 255, 200, 50))
        cv2.polylines(frame, [pts], True, (0, 200, 0), 1)
    
    def get_camera_view(self) -> np.ndarray:
        """Get simulated camera view from robot's perspective."""
        # Create a view of what the robot "sees"
        view = np.ones((480, 640, 3), dtype=np.uint8) * 200
        
        rx, ry = self.robot_pos
        angle_rad = np.radians(self.robot_angle)
        
        # Find items in FOV
        visible_items = []
        for shelf in self.shelves:
            for item in shelf.items:
                ix, iy = item.position
                iw, ih = item.size
                item_center = (ix + iw // 2, iy + ih // 2)
                
                # Check if item is in FOV
                dx = item_center[0] - rx
                dy = item_center[1] - ry
                distance = np.sqrt(dx**2 + dy**2)
                
                if distance < self.camera_range:
                    item_angle = np.arctan2(dy, dx)
                    angle_diff = abs(item_angle - angle_rad)
                    
                    if angle_diff < np.radians(self.camera_fov / 2):
                        visible_items.append((item, distance))
        
        # Sort by distance
        visible_items.sort(key=lambda x: x[1])
        
        # Render visible items in camera view
        for i, (item, dist) in enumerate(visible_items[:6]):
            # Scale based on distance
            scale = max(0.3, 1 - dist / self.camera_range)
            w = int(100 * scale)
            h = int(150 * scale)
            
            x = 50 + i * 100
            y = 240 - h // 2
            
            cv2.rectangle(view, (x, y), (x + w, y + h), item.color, -1)
            cv2.rectangle(view, (x, y), (x + w, y + h), (0, 0, 0), 2)
            
            # Barcode
            cv2.rectangle(view, (x + 10, y + h - 40), (x + w - 10, y + h - 10), 
                         (255, 255, 255), -1)
            # Barcode lines
            for j in range(8):
                bx = x + 15 + j * 8
                cv2.line(view, (bx, y + h - 35), (bx, y + h - 15), (0, 0, 0), 2)
            
            # SKU label
            cv2.putText(view, item.sku[-7:], (x + 5, y - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        
        # Camera overlay
        cv2.putText(view, f"Camera View | Items: {len(visible_items)}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        cv2.putText(view, time.strftime("%H:%M:%S"), (540, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        
        return view
    
    def move_robot(self, dx: int = 0, dy: int = 0):
        """Move robot by delta."""
        self.robot_pos[0] = max(20, min(self.width - 20, self.robot_pos[0] + dx))
        self.robot_pos[1] = max(20, min(self.height - 20, self.robot_pos[1] + dy))
    
    def rotate_robot(self, angle: int):
        """Rotate robot by angle degrees."""
        self.robot_angle = (self.robot_angle + angle) % 360
    
    def get_items_in_view(self) -> List[SimItem]:
        """Get list of items currently visible to robot."""
        visible = []
        rx, ry = self.robot_pos
        angle_rad = np.radians(self.robot_angle)
        
        for shelf in self.shelves:
            for item in shelf.items:
                ix, iy = item.position
                iw, ih = item.size
                item_center = (ix + iw // 2, iy + ih // 2)
                
                dx = item_center[0] - rx
                dy = item_center[1] - ry
                distance = np.sqrt(dx**2 + dy**2)
                
                if distance < self.camera_range:
                    item_angle = np.arctan2(dy, dx)
                    angle_diff = abs(item_angle - angle_rad)
                    
                    if angle_diff < np.radians(self.camera_fov / 2):
                        visible.append(item)
        
        return visible


def run_simulation():
    """Run interactive warehouse simulation."""
    sim = WarehouseSim()
    sim.setup_warehouse()
    
    print("Warehouse Simulation")
    print("Controls: WASD=Move, QE=Rotate, SPACE=Scan, ESC=Quit")
    
    while True:
        # Render views
        warehouse_view = sim.render()
        camera_view = sim.get_camera_view()
        
        # Display
        cv2.imshow("Warehouse (Bird's Eye)", warehouse_view)
        cv2.imshow("Robot Camera", camera_view)
        
        # Handle input
        key = cv2.waitKey(30) & 0xFF
        
        if key == 27:  # ESC
            break
        elif key == ord('w'):
            angle_rad = np.radians(sim.robot_angle)
            sim.move_robot(int(10 * np.cos(angle_rad)), int(10 * np.sin(angle_rad)))
        elif key == ord('s'):
            angle_rad = np.radians(sim.robot_angle)
            sim.move_robot(int(-10 * np.cos(angle_rad)), int(-10 * np.sin(angle_rad)))
        elif key == ord('a'):
            sim.move_robot(-10, 0)
        elif key == ord('d'):
            sim.move_robot(10, 0)
        elif key == ord('q'):
            sim.rotate_robot(-10)
        elif key == ord('e'):
            sim.rotate_robot(10)
        elif key == ord(' '):
            items = sim.get_items_in_view()
            print(f"Scanned {len(items)} items:")
            for item in items:
                print(f"  - {item.sku}: {item.name}")
    
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run_simulation()
