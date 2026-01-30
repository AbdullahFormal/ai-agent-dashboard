"""
Safety Enforcement - Boundaries and limits for agent execution
"""
from typing import Any, Dict
from pathlib import Path


class SafetyEnforcer:
    """Enforce safety boundaries during agent execution"""
    
    def __init__(self, config: Dict[str, Any]):
        self.max_steps = config.get("max_steps", 10)
        self.step_timeout = config.get("step_timeout_seconds", 30)
        self.max_retries = config.get("max_retries", 2)
        self.max_tokens = config.get("max_tokens", 2000)
        self.allowed_write_dirs = config.get("allowed_write_dirs", ["data", "logs"])
        self.abort_on_tool_failure = config.get("abort_on_tool_failure", False)
        
        # Execution state
        self.current_step_count = 0
        self.failed_steps: list[Dict[str, Any]] = []
    
    def check_step_limit(self, planned_steps: int) -> tuple[bool, str]:
        """
        Check if planned steps exceed limit
        
        Returns:
            (is_safe, error_message)
        """
        if planned_steps > self.max_steps:
            return False, f"Planned steps ({planned_steps}) exceed max limit ({self.max_steps})"
        return True, ""
    
    def increment_step(self) -> tuple[bool, str]:
        """
        Increment step counter and check if limit exceeded
        
        Returns:
            (is_safe, error_message)
        """
        self.current_step_count += 1
        if self.current_step_count > self.max_steps:
            return False, f"Exceeded max steps limit ({self.max_steps})"
        return True, ""
    
    def record_failure(self, step_id: int, error: str):
        """Record a failed step"""
        self.failed_steps.append({
            "step_id": step_id,
            "error": error
        })
    
    def should_abort(self) -> tuple[bool, str]:
        """
        Check if execution should abort
        
        Returns:
            (should_abort, reason)
        """
        if self.abort_on_tool_failure and len(self.failed_steps) > 0:
            return True, f"Aborting due to tool failure: {self.failed_steps[-1]['error']}"
        
        if len(self.failed_steps) > self.max_retries:
            return True, f"Too many failures ({len(self.failed_steps)}) exceeded max retries ({self.max_retries})"
        
        return False, ""
    
    def validate_file_write(self, filepath: str) -> tuple[bool, str]:
        """
        Validate if file write is allowed
        
        Returns:
            (is_allowed, error_message)
        """
        path = Path(filepath)
        
        # Check if path is within allowed directories
        for allowed_dir in self.allowed_write_dirs:
            try:
                # Resolve to absolute path and check
                allowed_path = Path(allowed_dir).resolve()
                file_path = path.resolve()
                
                if str(file_path).startswith(str(allowed_path)):
                    return True, ""
            except Exception:
                continue
        
        return False, f"File write to '{filepath}' not allowed. Only {self.allowed_write_dirs} permitted."
    
    def validate_token_count(self, text: str) -> tuple[bool, str]:
        """
        Rough token count validation (4 chars ≈ 1 token)
        
        Returns:
            (is_safe, error_message)
        """
        estimated_tokens = len(text) // 4
        if estimated_tokens > self.max_tokens:
            return False, f"Text too long ({estimated_tokens} tokens) exceeds max ({self.max_tokens})"
        return True, ""
    
    def reset(self):
        """Reset safety state for new execution"""
        self.current_step_count = 0
        self.failed_steps = []
    
    def get_state(self) -> Dict[str, Any]:
        """Get current safety state"""
        return {
            "current_steps": self.current_step_count,
            "max_steps": self.max_steps,
            "failed_steps": len(self.failed_steps),
            "max_retries": self.max_retries
        }
