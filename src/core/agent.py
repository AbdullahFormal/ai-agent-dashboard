"""
Agent Controller - Orchestrates task execution through planner and executor
"""
from typing import Dict, Any, Optional
from src.core.planner import TaskPlanner
from src.core.executor import ToolExecutor
from src.utils.logger import AgentLogger
from src.utils.safety import SafetyEnforcer


class AgentExecutionResult:
    """Structured result from agent execution"""
    
    def __init__(self, status: str, output: Optional[Any] = None, 
                 error: Optional[str] = None, steps_executed: int = 0):
        self.status = status  # 'success', 'failure', 'timeout', 'aborted'
        self.output = output
        self.error = error
        self.steps_executed = steps_executed
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'status': self.status,
            'output': self.output,
            'error': self.error,
            'steps_executed': self.steps_executed
        }


class Agent:
    """Main agent controller for task execution"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
        # Initialize components
        self.planner = TaskPlanner(max_steps=config.get('max_steps', 10))
        self.executor = ToolExecutor(timeout_seconds=config.get('step_timeout_seconds', 30))
        self.logger = AgentLogger(
            log_file=config.get('log_file', 'logs/agent_execution.json'),
            log_level=config.get('log_level', 'INFO')
        )
        self.safety = SafetyEnforcer(config)
        
        # Execution state
        self.current_task = None
        self.current_steps: list[Dict[str, Any]] = []
        self.results: list[Dict[str, Any]] = []
    
    def execute(self, task: str) -> AgentExecutionResult:
        """
        Execute a task through full agent pipeline
        
        Args:
            task: User task description
            
        Returns:
            AgentExecutionResult with status and output
        """
        # Reset state
        self.safety.reset()
        self.current_task = task
        self.current_steps = []
        self.results = []
        
        # Log task start
        self.logger.log_task_start(task)
        
        try:
            # STEP 1: Planning
            steps = self._plan_task(task)
            if steps is None:
                return AgentExecutionResult(
                    status='failure',
                    error='Planning failed',
                    steps_executed=0
                )
            
            # STEP 2: Execute steps
            result = self._execute_steps(steps)
            
            # Log completion
            self.logger.log_task_complete(result.status, result.output)
            
            return result
            
        except Exception as e:
            self.logger.log_error("Unexpected error during execution", e)
            return AgentExecutionResult(
                status='failure',
                error=f"Unexpected error: {str(e)}",
                steps_executed=len(self.results)
            )
    
    def _plan_task(self, task: str) -> Optional[list[Dict[str, Any]]]:
        """Plan task into steps with safety checks"""
        try:
            steps = self.planner.plan(task)
            
            # Safety check: validate step count
            is_safe, error_msg = self.safety.check_step_limit(len(steps))
            if not is_safe:
                self.logger.log_error(error_msg)
                return None
            
            self.current_steps = steps
            self.logger.log_planning(steps)
            
            return steps
            
        except ValueError as e:
            self.logger.log_error(f"Invalid task: {str(e)}")
            return None
    
    def _execute_steps(self, steps: list[Dict[str, Any]]) -> AgentExecutionResult:
        """Execute planned steps with retry and failure handling"""
        final_outputs: list[Any] = []
        
        for step in steps:
            step_id = step['step_id']
            action = step['action']
            input_data = step['input']
            
            # Safety check: increment step counter
            is_safe, error_msg = self.safety.increment_step()
            if not is_safe:
                self.logger.log_error(error_msg)
                return AgentExecutionResult(
                    status='aborted',
                    error=error_msg,
                    steps_executed=len(self.results),
                    output=final_outputs
                )
            
            # Log step start
            self.logger.log_step_start(step_id, action)
            
            # Execute step with retries
            result = self._execute_step_with_retry(step_id, action, input_data)
            
            # Store result
            self.results.append(result)
            
            if result['success']:
                self.logger.log_step_complete(step_id, action, result)
                final_outputs.append(result['output'])
            else:
                # Log failure
                error = result.get('error', 'Unknown error')
                self.logger.log_step_failure(step_id, action, error)
                self.safety.record_failure(step_id, error)
                
                # Check if should abort
                should_abort, abort_reason = self.safety.should_abort()
                if should_abort:
                    self.logger.log_error(abort_reason)
                    return AgentExecutionResult(
                        status='aborted',
                        error=abort_reason,
                        steps_executed=len(self.results),
                        output=final_outputs
                    )
        
        # All steps completed
        return AgentExecutionResult(
            status='success',
            output=final_outputs,
            steps_executed=len(self.results)
        )
    
    def _execute_step_with_retry(self, step_id: int, action: str, 
                                  input_data: Any) -> Dict[str, Any]:
        """Execute step with retry logic"""
        max_retries = self.config.get('max_retries', 2)
        result: Dict[str, Any] = {'success': False, 'error': 'No attempts made'}
        
        for attempt in range(max_retries + 1):
            result = self.executor.execute(action, input_data)
            
            if result['success']:
                return result
            
            # Log retry
            if attempt < max_retries:
                self.logger.log_warning(
                    f"Step {step_id} failed (attempt {attempt + 1}/{max_retries + 1}), retrying..."
                )
        
        # All retries exhausted
        return result
    
    def get_execution_state(self) -> Dict[str, Any]:
        """Get current execution state"""
        return {
            'task': self.current_task,
            'planned_steps': len(self.current_steps),
            'executed_steps': len(self.results),
            'safety_state': self.safety.get_state(),
            'last_results': self.results[-3:] if self.results else []
        }
