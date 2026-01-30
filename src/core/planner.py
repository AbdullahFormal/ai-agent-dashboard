"""
Task Planner - Rule-based task decomposition
Converts user tasks into bounded, deterministic step lists
"""
import re
from typing import Dict, Any


class TaskPlanner:
    """Rule-based planner that decomposes tasks into executable steps"""
    
    def __init__(self, max_steps: int = 10):
        self.max_steps = max_steps
        # Rule-based task patterns - deterministic mapping
        # More specific patterns first, then general patterns
        self.task_patterns = {
            r'summarize.*extract.*entities': ['summarize_text', 'extract_entities'],
            r'classify.*extract': ['classify_text', 'extract_entities'],
            r'classify.*sentiment.*extract.*topics': ['classify_text', 'extract_entities'],
            r'summarize.*text.*extract': ['summarize_text', 'extract_entities'],
            r'summarize.*text': ['summarize_text'],
            r'extract.*entities': ['extract_entities'],
            r'classify.*sentiment': ['classify_text'],
            r'extract.*topics': ['extract_entities'],
        }
    
    def plan(self, task: str) -> list[Dict[str, Any]]:
        """
        Convert task string to step list using deterministic rules
        
        Args:
            task: User-provided task description
            
        Returns:
            List of step dictionaries with step_id and action
            
        Raises:
            ValueError: If task is invalid or cannot be planned
        """
        if not task:
            raise ValueError("Task must be a non-empty string")
        
        task_lower = task.lower().strip()
        
        if len(task_lower) < 5:
            raise ValueError("Task description too short (minimum 5 characters)")
        
        # Match task against patterns
        actions = self._match_task_patterns(task_lower)
        
        if not actions:
            raise ValueError(f"Cannot plan task: no matching patterns for '{task}'")
        
        # Enforce max steps
        if len(actions) > self.max_steps:
            raise ValueError(
                f"Task requires {len(actions)} steps but max is {self.max_steps}"
            )
        
        # Build deterministic step list
        steps: list[Dict[str, Any]] = []
        for idx, action in enumerate(actions, start=1):
            steps.append({
                "step_id": idx,
                "action": action,
                "input": task  # Pass original task to each tool
            })
        
        return steps
    
    def _match_task_patterns(self, task: str) -> list[str]:
        """Match task against known patterns and return action list"""
        for pattern, actions in self.task_patterns.items():
            if re.search(pattern, task):
                return actions
        return []
    
    def validate_task(self, task: str) -> bool:
        """Quick validation without full planning"""
        try:
            self.plan(task)
            return True
        except ValueError:
            return False
