#!/usr/bin/env python3
"""
Desktop Demo - Test inventory scanning with your webcam.

Usage:
    python scripts/run_desktop_demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import cv2
from perception.camera import Camera, CameraConfig
from perception.object_detector import ObjectDetector, DetectorConfig
from scanning.barcode_scanner import BarcodeScanner, ScannerConfig
from brain.inventory_db import InventoryDatabase, InventoryItem
from datetime import datetime


def main():
    print("=" * 50)
    print("InventoryBot - Desktop Demo")
    print("=" * 50)
    print()
    print("This demo uses your webcam to:")
    print("  1. Detect objects")
    print("  2. Scan barcodes/QR codes")
    print("  3. Track inventory")
    print()
    print("Controls:")
    print("  'q' - Quit")
    print("  's' - Save current frame")
    print("  'b' - Toggle barcode scanning")
    print("  'o' - Toggle object detection")
    print()
    
    # Initialize components
    camera = Camera(CameraConfig(device_id=0, width=1280, height=720))
    detector = ObjectDetector(DetectorConfig())
    scanner = BarcodeScanner(ScannerConfig())
    db = InventoryDatabase()
    
    # Start camera
    if not camera.start():
        print("ERROR: Could not start camera")
        print("Make sure your webcam is connected.")
        return
    
    # Load detector model
    print("Loading object detection model...")
    detector_enabled = detector.load_model()
    if not detector_enabled:
        print("WARNING: Object detection not available")
    
    barcode_enabled = True
    
    print("\nStarting demo... Press 'q' to quit.\n")
    
    frame_count = 0
    for frame in camera.stream():
        frame_count += 1
        display = frame.copy()
        
        # Object detection
        if detector_enabled:
            display, detections = detector.detect_and_draw(display)
            cv2.putText(display, f"Objects: {len(detections)}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Barcode scanning
        if barcode_enabled:
            display, barcodes = scanner.scan_and_draw(display)
            
            for barcode in barcodes:
                print(f"[SCAN] {barcode.barcode_type}: {barcode.data}")
                
                # Add to database
                item = InventoryItem(
                    sku=barcode.data,
                    name=f"Scanned Item",
                    quantity=1,
                    location="Desktop",
                    last_scanned=datetime.now(),
                    barcode=barcode.data
                )
                db.add_item(item)
            
            status = "Barcode: ON" if barcode_enabled else "Barcode: OFF"
            cv2.putText(display, status, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # FPS
        cv2.putText(display, f"FPS: {camera.get_fps():.1f}", (10, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Show frame
        cv2.imshow("InventoryBot Demo", display)
        
        # Handle keys
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            filename = f"capture_{frame_count}.jpg"
            cv2.imwrite(filename, frame)
            print(f"Saved: {filename}")
        elif key == ord('b'):
            barcode_enabled = not barcode_enabled
        elif key == ord('o'):
            detector_enabled = not detector_enabled
    
    # Cleanup
    camera.stop()
    cv2.destroyAllWindows()
    
    # Print scan history
    print("\n" + "=" * 50)
    print("Scan History:")
    for data, result in scanner.get_scan_history().items():
        print(f"  {result.barcode_type}: {data}")
    
    print("\nInventory Database:")
    for item in db.get_all_items():
        print(f"  {item.sku}: {item.name} (qty: {item.quantity})")


if __name__ == "__main__":
    main()
