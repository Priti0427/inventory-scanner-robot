"""
Object Detector Module - Detect and classify objects using deep learning.

Supports:
- YOLOv8/v9 for fast object detection
- Custom trained models for inventory items
- Vision-Language Models for advanced understanding

This module handles all object detection tasks including:
- Detecting items on shelves
- Identifying product categories
- Counting items
- Detecting anomalies (misplaced items, damage)
"""

import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from pathlib import Path
from loguru import logger
import time


@dataclass
class Detection:
    """Represents a single detected object."""
    class_id: int
    class_name: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    center: Tuple[int, int] = field(default=(0, 0))
    area: int = 0
    
    def __post_init__(self):
        x1, y1, x2, y2 = self.bbox
        self.center = ((x1 + x2) // 2, (y1 + y2) // 2)
        self.area = (x2 - x1) * (y2 - y1)


@dataclass
class DetectorConfig:
    """Configuration for object detector."""
    model_path: str = "yolov8n.pt"  # Default to YOLOv8 nano
    confidence_threshold: float = 0.5
    nms_threshold: float = 0.4
    device: str = "auto"  # auto, cpu, cuda, mps
    input_size: Tuple[int, int] = (640, 640)
    
    # Classes to detect (None = all classes)
    target_classes: Optional[List[str]] = None


class ObjectDetector:
    """
    Object detection using YOLO models.
    
    Example usage:
        detector = ObjectDetector(DetectorConfig())
        detector.load_model()
        
        detections = detector.detect(frame)
        for det in detections:
            print(f"Found {det.class_name} with {det.confidence:.2f} confidence")
    """
    
    def __init__(self, config: Optional[DetectorConfig] = None):
        """Initialize detector with configuration."""
        self.config = config or DetectorConfig()
        self.model = None
        self.class_names: List[str] = []
        self._is_loaded = False
        
    def load_model(self) -> bool:
        """
        Load the detection model.
        
        Returns:
            True if model loaded successfully.
        """
        try:
            from ultralytics import YOLO
            
            model_path = Path(self.config.model_path)
            
            # Download default model if not exists
            if not model_path.exists() and self.config.model_path == "yolov8n.pt":
                logger.info("Downloading YOLOv8n model...")
                
            self.model = YOLO(self.config.model_path)
            
            # Get class names
            self.class_names = list(self.model.names.values())
            
            logger.info(f"Model loaded: {self.config.model_path}")
            logger.info(f"Classes: {len(self.class_names)}")
            
            self._is_loaded = True
            return True
            
        except ImportError:
            logger.error("ultralytics not installed. Run: pip install ultralytics")
            return False
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return False
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """
        Detect objects in a frame.
        
        Args:
            frame: Input image as numpy array (BGR format).
            
        Returns:
            List of Detection objects.
        """
        if not self._is_loaded:
            logger.warning("Model not loaded. Call load_model() first.")
            return []
        
        try:
            # Run inference
            results = self.model(
                frame,
                conf=self.config.confidence_threshold,
                iou=self.config.nms_threshold,
                verbose=False
            )
            
            detections = []
            
            for result in results:
                boxes = result.boxes
                
                if boxes is None:
                    continue
                    
                for i in range(len(boxes)):
                    # Get bounding box
                    bbox = boxes.xyxy[i].cpu().numpy().astype(int)
                    x1, y1, x2, y2 = bbox
                    
                    # Get class and confidence
                    class_id = int(boxes.cls[i].cpu().numpy())
                    confidence = float(boxes.conf[i].cpu().numpy())
                    class_name = self.class_names[class_id]
                    
                    # Filter by target classes if specified
                    if self.config.target_classes:
                        if class_name not in self.config.target_classes:
                            continue
                    
                    detection = Detection(
                        class_id=class_id,
                        class_name=class_name,
                        confidence=confidence,
                        bbox=(x1, y1, x2, y2)
                    )
                    detections.append(detection)
            
            return detections
            
        except Exception as e:
            logger.error(f"Detection failed: {e}")
            return []
    
    def detect_and_draw(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Detection]]:
        """
        Detect objects and draw bounding boxes on frame.
        
        Args:
            frame: Input image.
            
        Returns:
            Tuple of (annotated frame, list of detections).
        """
        detections = self.detect(frame)
        annotated = frame.copy()
        
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            
            # Draw bounding box
            color = self._get_color(det.class_id)
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{det.class_name}: {det.confidence:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            
            cv2.rectangle(annotated, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), color, -1)
            cv2.putText(annotated, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return annotated, detections
    
    def count_objects(self, frame: np.ndarray) -> Dict[str, int]:
        """
        Count objects by class in a frame.
        
        Args:
            frame: Input image.
            
        Returns:
            Dictionary mapping class names to counts.
        """
        detections = self.detect(frame)
        counts: Dict[str, int] = {}
        
        for det in detections:
            counts[det.class_name] = counts.get(det.class_name, 0) + 1
            
        return counts
    
    def _get_color(self, class_id: int) -> Tuple[int, int, int]:
        """Get a consistent color for a class ID."""
        colors = [
            (255, 0, 0), (0, 255, 0), (0, 0, 255),
            (255, 255, 0), (255, 0, 255), (0, 255, 255),
            (128, 0, 0), (0, 128, 0), (0, 0, 128),
            (128, 128, 0), (128, 0, 128), (0, 128, 128),
        ]
        return colors[class_id % len(colors)]
    
    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._is_loaded


class InventoryDetector(ObjectDetector):
    """
    Specialized detector for inventory items.
    
    Extends ObjectDetector with inventory-specific features:
    - Shelf detection
    - Item counting per shelf level
    - Empty space detection
    - Anomaly detection
    """
    
    def __init__(self, config: Optional[DetectorConfig] = None):
        super().__init__(config)
        self.shelf_regions: List[Tuple[int, int, int, int]] = []
        
    def detect_shelves(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect shelf regions in the frame.
        
        Uses edge detection and line finding to identify horizontal shelves.
        
        Args:
            frame: Input image.
            
        Returns:
            List of shelf bounding boxes (x1, y1, x2, y2).
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Detect horizontal lines (shelves)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100, 
                                minLineLength=100, maxLineGap=10)
        
        shelf_y_positions = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                # Check if line is roughly horizontal
                if abs(y2 - y1) < 20:
                    shelf_y_positions.append((y1 + y2) // 2)
        
        # Cluster nearby y positions
        shelf_y_positions = sorted(set(shelf_y_positions))
        
        # Create shelf regions
        height, width = frame.shape[:2]
        shelves = []
        
        for i, y in enumerate(shelf_y_positions):
            y_top = shelf_y_positions[i-1] if i > 0 else 0
            y_bottom = y
            if y_bottom - y_top > 50:  # Minimum shelf height
                shelves.append((0, y_top, width, y_bottom))
        
        self.shelf_regions = shelves
        return shelves
    
    def count_items_per_shelf(self, frame: np.ndarray) -> Dict[int, Dict[str, int]]:
        """
        Count items on each detected shelf.
        
        Args:
            frame: Input image.
            
        Returns:
            Dictionary mapping shelf index to item counts.
        """
        if not self.shelf_regions:
            self.detect_shelves(frame)
        
        detections = self.detect(frame)
        shelf_counts: Dict[int, Dict[str, int]] = {}
        
        for i, shelf in enumerate(self.shelf_regions):
            shelf_counts[i] = {}
            x1, y1, x2, y2 = shelf
            
            for det in detections:
                # Check if detection center is within shelf region
                cx, cy = det.center
                if y1 <= cy <= y2:
                    class_name = det.class_name
                    shelf_counts[i][class_name] = shelf_counts[i].get(class_name, 0) + 1
        
        return shelf_counts
    
    def detect_empty_spaces(self, frame: np.ndarray, 
                           min_empty_width: int = 100) -> List[Tuple[int, int, int, int]]:
        """
        Detect empty spaces on shelves where items could be placed.
        
        Args:
            frame: Input image.
            min_empty_width: Minimum width to consider as empty space.
            
        Returns:
            List of empty space bounding boxes.
        """
        if not self.shelf_regions:
            self.detect_shelves(frame)
            
        detections = self.detect(frame)
        empty_spaces = []
        
        for shelf in self.shelf_regions:
            sx1, sy1, sx2, sy2 = shelf
            
            # Get all detections on this shelf
            shelf_detections = [d for d in detections 
                               if sy1 <= d.center[1] <= sy2]
            
            # Sort by x position
            shelf_detections.sort(key=lambda d: d.bbox[0])
            
            # Find gaps between items
            prev_x2 = sx1
            for det in shelf_detections:
                x1 = det.bbox[0]
                if x1 - prev_x2 > min_empty_width:
                    empty_spaces.append((prev_x2, sy1, x1, sy2))
                prev_x2 = det.bbox[2]
            
            # Check gap at end of shelf
            if sx2 - prev_x2 > min_empty_width:
                empty_spaces.append((prev_x2, sy1, sx2, sy2))
        
        return empty_spaces


# Test function
def test_detector():
    """Test object detection with webcam."""
    from .camera import Camera, CameraConfig
    
    camera = Camera(CameraConfig())
    detector = ObjectDetector(DetectorConfig())
    
    if not camera.start():
        print("Failed to start camera")
        return
        
    if not detector.load_model():
        print("Failed to load model")
        camera.stop()
        return
    
    print("Running object detection. Press 'q' to quit.")
    
    for frame in camera.stream():
        annotated, detections = detector.detect_and_draw(frame)
        
        # Show detection count
        cv2.putText(annotated, f"Objects: {len(detections)}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        cv2.imshow("Object Detection", annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    camera.stop()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    test_detector()
