"""
Camera Module - Capture and stream video from various camera sources.

Supports:
- USB webcams
- Raspberry Pi Camera
- Intel RealSense
- OAK-D cameras

This module provides a unified interface for camera access across different
hardware platforms, making it easy to switch between simulation and real hardware.
"""

import cv2
import numpy as np
from typing import Optional, Tuple, Generator
from dataclasses import dataclass
from loguru import logger
import threading
import queue
import time


@dataclass
class CameraConfig:
    """Camera configuration parameters."""
    device_id: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30
    camera_type: str = "usb"  # usb, picamera, realsense, oak-d, simulation


class Camera:
    """
    Unified camera interface for capturing frames from various sources.
    
    Example usage:
        camera = Camera(CameraConfig(device_id=0))
        camera.start()
        
        for frame in camera.stream():
            # Process frame
            cv2.imshow("Camera", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
        camera.stop()
    """
    
    def __init__(self, config: Optional[CameraConfig] = None):
        """Initialize camera with configuration."""
        self.config = config or CameraConfig()
        self.cap: Optional[cv2.VideoCapture] = None
        self._running = False
        self._frame_queue: queue.Queue = queue.Queue(maxsize=2)
        self._capture_thread: Optional[threading.Thread] = None
        self._last_frame: Optional[np.ndarray] = None
        self._frame_count = 0
        self._start_time = 0.0
        
    def start(self) -> bool:
        """
        Start the camera capture.
        
        Returns:
            True if camera started successfully, False otherwise.
        """
        if self._running:
            logger.warning("Camera already running")
            return True
            
        try:
            if self.config.camera_type == "simulation":
                logger.info("Starting simulated camera")
                self._running = True
                return True
                
            # Initialize OpenCV capture
            self.cap = cv2.VideoCapture(self.config.device_id)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera {self.config.device_id}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
            self.cap.set(cv2.CAP_PROP_FPS, self.config.fps)
            
            # Verify settings
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = int(self.cap.get(cv2.CAP_PROP_FPS))
            
            logger.info(f"Camera started: {actual_width}x{actual_height} @ {actual_fps}fps")
            
            self._running = True
            self._start_time = time.time()
            
            # Start capture thread for non-blocking operation
            self._capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._capture_thread.start()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start camera: {e}")
            return False
    
    def stop(self):
        """Stop the camera capture and release resources."""
        self._running = False
        
        if self._capture_thread:
            self._capture_thread.join(timeout=1.0)
            self._capture_thread = None
            
        if self.cap:
            self.cap.release()
            self.cap = None
            
        logger.info("Camera stopped")
    
    def _capture_loop(self):
        """Background thread for continuous frame capture."""
        while self._running and self.cap:
            ret, frame = self.cap.read()
            
            if ret:
                self._frame_count += 1
                self._last_frame = frame
                
                # Non-blocking put - drop old frames if queue is full
                try:
                    self._frame_queue.put_nowait(frame)
                except queue.Full:
                    try:
                        self._frame_queue.get_nowait()
                        self._frame_queue.put_nowait(frame)
                    except queue.Empty:
                        pass
            else:
                logger.warning("Failed to capture frame")
                time.sleep(0.01)
    
    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a single frame from the camera.
        
        Returns:
            Tuple of (success, frame). Frame is None if capture failed.
        """
        if not self._running:
            return False, None
            
        if self.config.camera_type == "simulation":
            return True, self._generate_simulated_frame()
        
        try:
            frame = self._frame_queue.get(timeout=1.0)
            return True, frame
        except queue.Empty:
            return False, self._last_frame
    
    def stream(self) -> Generator[np.ndarray, None, None]:
        """
        Generator that yields frames continuously.
        
        Yields:
            numpy array containing the frame image.
        """
        while self._running:
            ret, frame = self.read()
            if ret and frame is not None:
                yield frame
            else:
                time.sleep(0.01)
    
    def capture_image(self, filepath: str) -> bool:
        """
        Capture and save a single image.
        
        Args:
            filepath: Path to save the image.
            
        Returns:
            True if image saved successfully.
        """
        ret, frame = self.read()
        if ret and frame is not None:
            cv2.imwrite(filepath, frame)
            logger.info(f"Image saved to {filepath}")
            return True
        return False
    
    def _generate_simulated_frame(self) -> np.ndarray:
        """Generate a simulated frame for testing without hardware."""
        frame = np.zeros((self.config.height, self.config.width, 3), dtype=np.uint8)
        
        # Add some visual elements for testing
        # Simulated shelf with items
        cv2.rectangle(frame, (100, 200), (1180, 600), (50, 50, 50), -1)  # Shelf background
        
        # Simulated items on shelf
        colors = [(0, 0, 255), (0, 255, 0), (255, 0, 0), (255, 255, 0), (255, 0, 255)]
        for i, color in enumerate(colors):
            x = 150 + i * 200
            cv2.rectangle(frame, (x, 250), (x + 150, 550), color, -1)
            
            # Add simulated barcode
            cv2.rectangle(frame, (x + 30, 450), (x + 120, 520), (255, 255, 255), -1)
            for j in range(10):
                if j % 2 == 0:
                    cv2.line(frame, (x + 35 + j * 8, 455), (x + 35 + j * 8, 515), (0, 0, 0), 2)
        
        # Add timestamp
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, f"SIMULATION - {timestamp}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Add frame counter
        cv2.putText(frame, f"Frame: {self._frame_count}", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        self._frame_count += 1
        return frame
    
    def get_fps(self) -> float:
        """Get the actual frames per second being captured."""
        if self._start_time == 0 or self._frame_count == 0:
            return 0.0
        elapsed = time.time() - self._start_time
        return self._frame_count / elapsed if elapsed > 0 else 0.0
    
    @property
    def is_running(self) -> bool:
        """Check if camera is currently running."""
        return self._running
    
    @property
    def frame_size(self) -> Tuple[int, int]:
        """Get the frame dimensions (width, height)."""
        return self.config.width, self.config.height


# Convenience function for quick testing
def test_camera(device_id: int = 0, duration: int = 10):
    """
    Test camera capture for a specified duration.
    
    Args:
        device_id: Camera device ID.
        duration: Test duration in seconds.
    """
    config = CameraConfig(device_id=device_id)
    camera = Camera(config)
    
    if not camera.start():
        print("Failed to start camera")
        return
    
    print(f"Testing camera for {duration} seconds. Press 'q' to quit.")
    
    start_time = time.time()
    while time.time() - start_time < duration:
        ret, frame = camera.read()
        if ret and frame is not None:
            # Display FPS
            fps = camera.get_fps()
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow("Camera Test", frame)
            
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    camera.stop()
    cv2.destroyAllWindows()
    print(f"Test complete. Average FPS: {camera.get_fps():.1f}")


if __name__ == "__main__":
    test_camera()
