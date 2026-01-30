"""
Structured Logging System - JSON-based, replayable execution logs
"""
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from pathlib import Path


class AgentLogger:
    """Structured JSON logger for agent execution"""
    
    def __init__(self, log_file: str = "logs/agent_execution.json", log_level: str = "INFO"):
        self.log_file = log_file
        self.log_level = log_level.upper()
        self.log_levels = {"DEBUG": 0, "INFO": 1, "WARNING": 2, "ERROR": 3}
        self.current_level = self.log_levels.get(self.log_level, 1)
        
        # Ensure log directory exists
        log_dir = Path(log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize log file
        self._init_log_file()
    
    def _init_log_file(self):
        """Initialize or reset log file"""
        with open(self.log_file, 'w') as f:
            json.dump({
                "session_start": self._timestamp(),
                "entries": []
            }, f, indent=2)
    
    def _timestamp(self) -> str:
        """Generate ISO format timestamp"""
        return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    
    def _should_log(self, level: str) -> bool:
        """Check if message should be logged based on level"""
        msg_level = self.log_levels.get(level.upper(), 1)
        return msg_level >= self.current_level
    
    def _write_entry(self, entry: Dict[str, Any]):
        """Append entry to log file"""
        try:
            # Read current log
            with open(self.log_file, 'r') as f:
                log_data = json.load(f)
            
            # Append new entry
            log_data["entries"].append(entry)
            
            # Write back
            with open(self.log_file, 'w') as f:
                json.dump(log_data, f, indent=2)
        except Exception as e:
            # Fallback: print to console if logging fails
            print(f"[LOG ERROR] {e}: {entry}")
    
    def log_task_start(self, task: str):
        """Log task execution start"""
        if not self._should_log("INFO"):
            return
        
        entry = {
            "timestamp": self._timestamp(),
            "level": "INFO",
            "event": "task_start",
            "task": task
        }
        self._write_entry(entry)
    
    def log_planning(self, steps: list[Dict[str, Any]]):
        """Log planned steps"""
        if not self._should_log("INFO"):
            return
        
        entry = {
            "timestamp": self._timestamp(),
            "level": "INFO",
            "event": "planning_complete",
            "step_count": len(steps),
            "steps": steps
        }
        self._write_entry(entry)
    
    def log_step_start(self, step_id: int, action: str):
        """Log step execution start"""
        if not self._should_log("INFO"):
            return
        
        entry = {
            "timestamp": self._timestamp(),
            "level": "INFO",
            "event": "step_start",
            "step_id": step_id,
            "action": action
        }
        self._write_entry(entry)
    
    def log_step_complete(self, step_id: int, action: str, result: Dict[str, Any]):
        """Log successful step completion"""
        if not self._should_log("INFO"):
            return
        
        entry = {
            "timestamp": self._timestamp(),
            "level": "INFO",
            "event": "step_complete",
            "step_id": step_id,
            "action": action,
            "success": result.get("success", False),
            "output": result.get("output")
        }
        self._write_entry(entry)
    
    def log_step_failure(self, step_id: int, action: str, error: str):
        """Log step failure"""
        entry = {
            "timestamp": self._timestamp(),
            "level": "ERROR",
            "event": "step_failure",
            "step_id": step_id,
            "action": action,
            "error": error
        }
        self._write_entry(entry)
    
    def log_task_complete(self, status: str, result: Optional[Any] = None):
        """Log task completion"""
        if not self._should_log("INFO"):
            return
        
        entry = {
            "timestamp": self._timestamp(),
            "level": "INFO",
            "event": "task_complete",
            "status": status,
            "result": result
        }
        self._write_entry(entry)
    
    def log_error(self, message: str, error: Optional[Exception] = None):
        """Log error message"""
        entry = {
            "timestamp": self._timestamp(),
            "level": "ERROR",
            "event": "error",
            "message": message,
            "error": str(error) if error else None
        }
        self._write_entry(entry)
    
    def log_warning(self, message: str):
        """Log warning message"""
        if not self._should_log("WARNING"):
            return
        
        entry = {
            "timestamp": self._timestamp(),
            "level": "WARNING",
            "event": "warning",
            "message": message
        }
        self._write_entry(entry)
    
    def get_logs(self) -> Dict[str, Any]:
        """Retrieve all logs"""
        try:
            with open(self.log_file, 'r') as f:
                return json.load(f)
        except Exception:
            return {"session_start": self._timestamp(), "entries": []}
