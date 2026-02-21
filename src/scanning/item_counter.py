"""
Item Counter Module - Vision-based inventory counting.

Uses object detection and tracking to count items on shelves.
"""

import cv2
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from loguru import logger


@dataclass
class CountResult:
    """Result of item counting."""
    total_count: int
    counts_by_class: Dict[str, int]
    shelf_counts: Dict[int, int]
    confidence: float
    timestamp: float


class ItemCounter:
    """Vision-based item counter for inventory."""
    
    def __init__(self, detector=None):
        self.detector = detector
        self.previous_counts: Dict[str, int] = {}
    
    def count_items(self, frame: np.ndarray) -> CountResult:
        """Count all items in frame."""
        import time
        
        if self.detector is None:
            logger.warning("No detector configured")
            return CountResult(0, {}, {}, 0.0, time.time())
        
        counts = self.detector.count_objects(frame)
        total = sum(counts.values())
        
        return CountResult(
            total_count=total,
            counts_by_class=counts,
            shelf_counts={},
            confidence=0.9,
            timestamp=time.time()
        )
    
    def detect_changes(self, frame: np.ndarray) -> Dict[str, int]:
        """Detect changes from previous count."""
        result = self.count_items(frame)
        changes = {}
        
        for cls, count in result.counts_by_class.items():
            prev = self.previous_counts.get(cls, 0)
            if count != prev:
                changes[cls] = count - prev
        
        self.previous_counts = result.counts_by_class.copy()
        return changes
