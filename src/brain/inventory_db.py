"""
Inventory Database - Track and manage inventory data.
"""

import sqlite3
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from loguru import logger


@dataclass
class InventoryItem:
    """Represents an inventory item."""
    sku: str
    name: str
    quantity: int
    location: str
    last_scanned: datetime
    barcode: Optional[str] = None
    category: Optional[str] = None


class InventoryDatabase:
    """SQLite-based inventory tracking database."""
    
    def __init__(self, db_path: str = "data/inventory/inventory.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                sku TEXT PRIMARY KEY,
                name TEXT,
                quantity INTEGER,
                location TEXT,
                barcode TEXT,
                category TEXT,
                last_scanned TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT,
                location TEXT,
                quantity INTEGER,
                scanned_at TIMESTAMP,
                FOREIGN KEY (sku) REFERENCES items(sku)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS anomalies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT,
                sku TEXT,
                location TEXT,
                description TEXT,
                detected_at TIMESTAMP,
                resolved INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def add_item(self, item: InventoryItem) -> bool:
        """Add or update an inventory item."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO items 
            (sku, name, quantity, location, barcode, category, last_scanned)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (item.sku, item.name, item.quantity, item.location,
              item.barcode, item.category, item.last_scanned))
        
        conn.commit()
        conn.close()
        return True
    
    def get_item(self, sku: str) -> Optional[InventoryItem]:
        """Get item by SKU."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM items WHERE sku = ?', (sku,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return InventoryItem(
                sku=row[0], name=row[1], quantity=row[2],
                location=row[3], barcode=row[4], category=row[5],
                last_scanned=datetime.fromisoformat(row[6]) if row[6] else None
            )
        return None
    
    def update_quantity(self, sku: str, quantity: int) -> bool:
        """Update item quantity after scan."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE items SET quantity = ?, last_scanned = ?
            WHERE sku = ?
        ''', (quantity, datetime.now(), sku))
        
        conn.commit()
        conn.close()
        return True
    
    def record_scan(self, sku: str, location: str, quantity: int):
        """Record a scan in history."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO scan_history (sku, location, quantity, scanned_at)
            VALUES (?, ?, ?, ?)
        ''', (sku, location, quantity, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def record_anomaly(self, anomaly_type: str, sku: str, 
                       location: str, description: str):
        """Record an inventory anomaly."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO anomalies (type, sku, location, description, detected_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (anomaly_type, sku, location, description, datetime.now()))
        
        conn.commit()
        conn.close()
        logger.warning(f"Anomaly recorded: {anomaly_type} - {description}")
    
    def get_all_items(self) -> List[InventoryItem]:
        """Get all inventory items."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM items')
        rows = cursor.fetchall()
        conn.close()
        
        return [InventoryItem(
            sku=r[0], name=r[1], quantity=r[2], location=r[3],
            barcode=r[4], category=r[5],
            last_scanned=datetime.fromisoformat(r[6]) if r[6] else None
        ) for r in rows]
    
    def get_low_stock(self, threshold: int = 10) -> List[InventoryItem]:
        """Get items below stock threshold."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM items WHERE quantity < ?', (threshold,))
        rows = cursor.fetchall()
        conn.close()
        
        return [InventoryItem(
            sku=r[0], name=r[1], quantity=r[2], location=r[3],
            barcode=r[4], category=r[5],
            last_scanned=datetime.fromisoformat(r[6]) if r[6] else None
        ) for r in rows]
