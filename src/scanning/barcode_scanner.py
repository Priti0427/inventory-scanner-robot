"""
Barcode Scanner Module - Detect and decode barcodes and QR codes.

Supports:
- EAN-13, EAN-8, UPC-A, UPC-E
- Code 128, Code 39
- QR Codes
- Data Matrix

Uses pyzbar for decoding and OpenCV for image preprocessing.
"""

import cv2
import numpy as np
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from loguru import logger
import time


@dataclass
class BarcodeResult:
    """Represents a decoded barcode."""
    data: str
    barcode_type: str
    bbox: Tuple[int, int, int, int]  # x, y, width, height
    polygon: List[Tuple[int, int]]
    confidence: float = 1.0
    timestamp: float = 0.0
    
    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


@dataclass
class ScannerConfig:
    """Configuration for barcode scanner."""
    # Supported barcode types
    barcode_types: List[str] = None  # None = all types
    
    # Image preprocessing
    grayscale: bool = True
    contrast_enhancement: bool = True
    noise_reduction: bool = True
    adaptive_threshold: bool = True
    
    # Detection parameters
    min_confidence: float = 0.7
    scan_timeout: float = 5.0
    retry_count: int = 3
    
    # Multi-scale scanning
    multi_scale: bool = True
    scales: List[float] = None
    
    def __post_init__(self):
        if self.barcode_types is None:
            self.barcode_types = [
                "EAN13", "EAN8", "UPCA", "UPCE",
                "CODE128", "CODE39", "QRCODE", "DATAMATRIX"
            ]
        if self.scales is None:
            self.scales = [1.0, 0.75, 0.5, 1.5, 2.0]


class BarcodeScanner:
    """
    Barcode and QR code scanner using pyzbar.
    
    Example usage:
        scanner = BarcodeScanner()
        
        # Scan single frame
        results = scanner.scan(frame)
        for barcode in results:
            print(f"Found: {barcode.data} ({barcode.barcode_type})")
        
        # Continuous scanning
        for barcode in scanner.scan_continuous(camera):
            print(f"Scanned: {barcode.data}")
    """
    
    def __init__(self, config: Optional[ScannerConfig] = None):
        """Initialize scanner with configuration."""
        self.config = config or ScannerConfig()
        self._pyzbar_available = False
        self._scan_history: Dict[str, BarcodeResult] = {}
        self._check_dependencies()
        
    def _check_dependencies(self):
        """Check if required libraries are available."""
        try:
            from pyzbar import pyzbar
            self._pyzbar_available = True
            logger.info("pyzbar library available")
        except ImportError:
            logger.warning("pyzbar not installed. Run: pip install pyzbar")
            logger.warning("On macOS, also run: brew install zbar")
            self._pyzbar_available = False
    
    def scan(self, frame: np.ndarray) -> List[BarcodeResult]:
        """
        Scan a frame for barcodes.
        
        Args:
            frame: Input image as numpy array (BGR format).
            
        Returns:
            List of BarcodeResult objects.
        """
        if not self._pyzbar_available:
            return self._fallback_scan(frame)
        
        from pyzbar import pyzbar
        
        results = []
        
        # Try multiple preprocessing approaches
        images_to_scan = self._preprocess(frame)
        
        for img in images_to_scan:
            try:
                barcodes = pyzbar.decode(img)
                
                for barcode in barcodes:
                    # Extract data
                    data = barcode.data.decode('utf-8')
                    barcode_type = barcode.type
                    
                    # Get bounding box
                    rect = barcode.rect
                    bbox = (rect.left, rect.top, rect.width, rect.height)
                    
                    # Get polygon points
                    polygon = [(p.x, p.y) for p in barcode.polygon]
                    
                    result = BarcodeResult(
                        data=data,
                        barcode_type=barcode_type,
                        bbox=bbox,
                        polygon=polygon
                    )
                    
                    # Avoid duplicates
                    if data not in [r.data for r in results]:
                        results.append(result)
                        self._scan_history[data] = result
                        
            except Exception as e:
                logger.debug(f"Scan attempt failed: {e}")
                continue
        
        return results
    
    def _preprocess(self, frame: np.ndarray) -> List[np.ndarray]:
        """
        Apply various preprocessing techniques to improve barcode detection.
        
        Args:
            frame: Input image.
            
        Returns:
            List of preprocessed images to scan.
        """
        images = [frame]
        
        # Convert to grayscale
        if self.config.grayscale:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            images.append(gray)
            
            # Contrast enhancement
            if self.config.contrast_enhancement:
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                enhanced = clahe.apply(gray)
                images.append(enhanced)
            
            # Noise reduction
            if self.config.noise_reduction:
                denoised = cv2.GaussianBlur(gray, (5, 5), 0)
                images.append(denoised)
            
            # Adaptive threshold
            if self.config.adaptive_threshold:
                thresh = cv2.adaptiveThreshold(
                    gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY, 11, 2
                )
                images.append(thresh)
        
        # Multi-scale scanning
        if self.config.multi_scale:
            for scale in self.config.scales:
                if scale != 1.0:
                    h, w = frame.shape[:2]
                    new_size = (int(w * scale), int(h * scale))
                    scaled = cv2.resize(frame, new_size)
                    images.append(scaled)
        
        return images
    
    def _fallback_scan(self, frame: np.ndarray) -> List[BarcodeResult]:
        """
        Fallback barcode detection when pyzbar is not available.
        Uses OpenCV to detect barcode-like patterns.
        """
        logger.warning("Using fallback scanner (limited functionality)")
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect barcode-like patterns using gradient analysis
        gradX = cv2.Sobel(gray, ddepth=cv2.CV_32F, dx=1, dy=0, ksize=-1)
        gradY = cv2.Sobel(gray, ddepth=cv2.CV_32F, dx=0, dy=1, ksize=-1)
        
        gradient = cv2.subtract(gradX, gradY)
        gradient = cv2.convertScaleAbs(gradient)
        
        # Blur and threshold
        blurred = cv2.blur(gradient, (9, 9))
        _, thresh = cv2.threshold(blurred, 225, 255, cv2.THRESH_BINARY)
        
        # Find contours
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (21, 7))
        closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_SIMPLE)
        
        results = []
        for contour in contours:
            rect = cv2.minAreaRect(contour)
            box = cv2.boxPoints(rect)
            box = np.int0(box)
            
            # Filter by aspect ratio (barcodes are typically wide)
            width = rect[1][0]
            height = rect[1][1]
            if width > 0 and height > 0:
                aspect_ratio = max(width, height) / min(width, height)
                if aspect_ratio > 2:  # Barcode-like aspect ratio
                    x, y, w, h = cv2.boundingRect(contour)
                    results.append(BarcodeResult(
                        data="[DETECTED - Install pyzbar to decode]",
                        barcode_type="UNKNOWN",
                        bbox=(x, y, w, h),
                        polygon=[(p[0], p[1]) for p in box],
                        confidence=0.5
                    ))
        
        return results
    
    def scan_and_draw(self, frame: np.ndarray) -> Tuple[np.ndarray, List[BarcodeResult]]:
        """
        Scan for barcodes and draw results on frame.
        
        Args:
            frame: Input image.
            
        Returns:
            Tuple of (annotated frame, list of results).
        """
        results = self.scan(frame)
        annotated = frame.copy()
        
        for barcode in results:
            # Draw polygon
            if barcode.polygon:
                pts = np.array(barcode.polygon, np.int32)
                pts = pts.reshape((-1, 1, 2))
                cv2.polylines(annotated, [pts], True, (0, 255, 0), 2)
            
            # Draw bounding box
            x, y, w, h = barcode.bbox
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Draw label
            label = f"{barcode.barcode_type}: {barcode.data[:20]}"
            cv2.putText(annotated, label, (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return annotated, results
    
    def scan_continuous(self, camera, timeout: float = None) -> List[BarcodeResult]:
        """
        Continuously scan until barcode found or timeout.
        
        Args:
            camera: Camera object with read() method.
            timeout: Maximum time to scan (None = use config timeout).
            
        Returns:
            List of found barcodes.
        """
        timeout = timeout or self.config.scan_timeout
        start_time = time.time()
        all_results = []
        
        while time.time() - start_time < timeout:
            ret, frame = camera.read()
            if not ret:
                continue
                
            results = self.scan(frame)
            if results:
                all_results.extend(results)
                # Remove duplicates
                seen = set()
                unique_results = []
                for r in all_results:
                    if r.data not in seen:
                        seen.add(r.data)
                        unique_results.append(r)
                return unique_results
        
        return all_results
    
    def get_scan_history(self) -> Dict[str, BarcodeResult]:
        """Get history of all scanned barcodes."""
        return self._scan_history.copy()
    
    def clear_history(self):
        """Clear scan history."""
        self._scan_history.clear()


class QRCodeScanner(BarcodeScanner):
    """Specialized scanner for QR codes with data parsing."""
    
    def __init__(self, config: Optional[ScannerConfig] = None):
        if config is None:
            config = ScannerConfig(barcode_types=["QRCODE"])
        super().__init__(config)
    
    def parse_inventory_qr(self, qr_data: str) -> Optional[Dict[str, Any]]:
        """
        Parse QR code data in inventory format.
        
        Expected format (JSON):
        {
            "sku": "ABC123",
            "name": "Product Name",
            "quantity": 10,
            "location": "A1-B2",
            "expiry": "2025-12-31"
        }
        """
        import json
        
        try:
            data = json.loads(qr_data)
            return data
        except json.JSONDecodeError:
            # Try URL format: sku=ABC123&name=Product
            if '=' in qr_data:
                params = {}
                for pair in qr_data.split('&'):
                    if '=' in pair:
                        key, value = pair.split('=', 1)
                        params[key] = value
                return params if params else None
            return None


# Test function
def test_barcode_scanner():
    """Test barcode scanning with webcam."""
    from ..perception.camera import Camera, CameraConfig
    
    camera = Camera(CameraConfig())
    scanner = BarcodeScanner()
    
    if not camera.start():
        print("Failed to start camera")
        return
    
    print("Scanning for barcodes. Press 'q' to quit.")
    print("Hold a barcode in front of the camera.")
    
    for frame in camera.stream():
        annotated, results = scanner.scan_and_draw(frame)
        
        # Show scan status
        status = f"Found: {len(results)} barcodes" if results else "Scanning..."
        cv2.putText(annotated, status, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Print results
        for barcode in results:
            print(f"  {barcode.barcode_type}: {barcode.data}")
        
        cv2.imshow("Barcode Scanner", annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    camera.stop()
    cv2.destroyAllWindows()
    
    # Print scan history
    print("\nScan History:")
    for data, result in scanner.get_scan_history().items():
        print(f"  {result.barcode_type}: {data}")


if __name__ == "__main__":
    test_barcode_scanner()
