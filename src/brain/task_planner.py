"""
Task Planner - Plan and schedule scanning missions.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum
from loguru import logger


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ScanTask:
    """A scanning task for the robot."""
    task_id: str
    location: str
    priority: int
    status: TaskStatus = TaskStatus.PENDING
    items_scanned: int = 0
    anomalies_found: int = 0


class TaskPlanner:
    """Plans optimal scanning routes and schedules."""
    
    def __init__(self):
        self.tasks: List[ScanTask] = []
        self.current_task: Optional[ScanTask] = None
    
    def create_full_scan(self, warehouse_config: Dict) -> List[ScanTask]:
        """Create tasks for full warehouse scan."""
        tasks = []
        zones = warehouse_config.get('shelves', {}).get('zones', [])
        
        for i, zone in enumerate(zones):
            task = ScanTask(
                task_id=f"scan_{i}",
                location=zone.get('name', f'Zone {i}'),
                priority=zone.get('priority', 5)
            )
            tasks.append(task)
        
        # Sort by priority
        tasks.sort(key=lambda t: t.priority)
        self.tasks = tasks
        return tasks
    
    def get_next_task(self) -> Optional[ScanTask]:
        """Get next pending task."""
        for task in self.tasks:
            if task.status == TaskStatus.PENDING:
                task.status = TaskStatus.IN_PROGRESS
                self.current_task = task
                return task
        return None
    
    def complete_task(self, task_id: str, items: int, anomalies: int):
        """Mark task as completed."""
        for task in self.tasks:
            if task.task_id == task_id:
                task.status = TaskStatus.COMPLETED
                task.items_scanned = items
                task.anomalies_found = anomalies
                logger.info(f"Task {task_id} completed: {items} items, {anomalies} anomalies")
                break
    
    def get_progress(self) -> Dict:
        """Get overall scanning progress."""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED)
        
        return {
            "total_tasks": total,
            "completed": completed,
            "progress_percent": (completed / total * 100) if total > 0 else 0,
            "items_scanned": sum(t.items_scanned for t in self.tasks),
            "anomalies_found": sum(t.anomalies_found for t in self.tasks)
        }
