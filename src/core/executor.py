"""
Tool Executor - Registry and execution of whitelisted Python tools
No shell access, no file writes outside /data
"""
import time
import signal
from functools import wraps
from typing import Dict, Any, Callable, TypeVar, cast
import types

F = TypeVar('F', bound=Callable[..., Any])


class TimeoutError(Exception):
    """Raised when tool execution exceeds timeout"""
    pass


def timeout_handler(signum: int, frame: types.FrameType | None) -> None:
    """Signal handler for timeout"""
    raise TimeoutError("Tool execution timed out")


def tool_timeout(seconds: int) -> Callable[[F], F]:
    """Decorator to enforce tool execution timeout"""
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Set alarm signal (Unix-like systems)
            try:
                if hasattr(signal, 'SIGALRM'):
                    signal.signal(signal.SIGALRM, timeout_handler)  # type: ignore
                    signal.alarm(seconds)  # type: ignore
                    result = func(*args, **kwargs)
                    signal.alarm(0)  # type: ignore - Cancel alarm
                    return result
                else:
                    # Windows doesn't support SIGALRM
                    raise AttributeError("SIGALRM not available")
            except (AttributeError, OSError):
                # Windows doesn't support SIGALRM, use basic timeout
                start_time = time.time()
                result = func(*args, **kwargs)
                elapsed = time.time() - start_time
                if elapsed > seconds:
                    raise TimeoutError("Tool execution timed out")
                return result
        return cast(F, wrapper)
    return decorator


class ToolExecutor:
    """Executor for whitelisted Python tools with safety enforcement"""
    
    def __init__(self, timeout_seconds: int = 30):
        self.timeout_seconds = timeout_seconds
        self.tool_registry = self._register_tools()
    
    def _register_tools(self) -> Dict[str, Callable[[Any], Any]]:
        """Register all available tools at startup"""
        return {
            'summarize_text': self._summarize_text,
            'extract_entities': self._extract_entities,
            'classify_text': self._classify_text,
            'run_python_function': self._run_python_function,
        }
    
    def execute(self, tool_name: str, input_data: Any) -> Dict[str, Any]:
        """
        Execute a whitelisted tool with timeout enforcement
        
        Args:
            tool_name: Name of tool to execute
            input_data: Input data for the tool
            
        Returns:
            Dict with 'success' bool and 'output' or 'error'
        """
        if tool_name not in self.tool_registry:
            return {
                'success': False,
                'error': f"Tool '{tool_name}' not found in registry",
                'available_tools': list(self.tool_registry.keys())
            }
        
        tool_func = self.tool_registry[tool_name]
        
        try:
            # Execute with timeout
            output = self._execute_with_timeout(tool_func, input_data)
            return {
                'success': True,
                'output': output,
                'tool': tool_name
            }
        except TimeoutError:
            return {
                'success': False,
                'error': f"Tool '{tool_name}' exceeded timeout of {self.timeout_seconds}s",
                'tool': tool_name
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Tool '{tool_name}' failed: {str(e)}",
                'tool': tool_name
            }
    
    def _execute_with_timeout(self, func: Callable[[Any], Any], input_data: Any) -> Any:
        """Execute function with timeout enforcement"""
        start_time = time.time()
        result = func(input_data)
        elapsed = time.time() - start_time
        
        if elapsed > self.timeout_seconds:
            raise TimeoutError(f"Execution took {elapsed:.2f}s")
        
        return result
    
    # ========== TOOL IMPLEMENTATIONS ==========
    
    def _summarize_text(self, input_data: Any) -> str:
        """Summarize input text (stub implementation)"""
        text = str(input_data)
        
        if len(text) < 10:
            return f"SUMMARY: Text too short to summarize: {text}"
        
        # Simple rule-based summarization
        sentences = text.split('.')
        if len(sentences) <= 2:
            return f"SUMMARY: {text}"
        
        # Take first 2 sentences
        summary = '. '.join(sentences[:2]).strip() + '.'
        return f"SUMMARY: {summary}"
    
    def _extract_entities(self, input_data: Any) -> Dict[str, list[str]]:
        """Extract entities from text (stub implementation)"""
        text = str(input_data).lower()
        
        # Simple pattern-based entity extraction
        entities: Dict[str, list[str]] = {
            'keywords': [],
            'topics': []
        }
        
        # Extract capitalized words as potential entities
        words = str(input_data).split()
        for word in words:
            if word and word[0].isupper() and len(word) > 3:
                entities['keywords'].append(word)
        
        # Extract common topics
        topics = ['text', 'data', 'analysis', 'summary', 'sentiment']
        for topic in topics:
            if topic in text:
                entities['topics'].append(topic)
        
        return entities
    
    def _classify_text(self, input_data: Any) -> Dict[str, Any]:
        """Classify text sentiment (stub implementation)"""
        text = str(input_data).lower()
        
        # Simple rule-based sentiment
        positive_words = ['good', 'great', 'excellent', 'happy', 'positive']
        negative_words = ['bad', 'terrible', 'awful', 'sad', 'negative']
        
        pos_count = sum(1 for word in positive_words if word in text)
        neg_count = sum(1 for word in negative_words if word in text)
        
        if pos_count > neg_count:
            sentiment = 'positive'
            confidence = min(0.9, 0.5 + (pos_count * 0.1))
        elif neg_count > pos_count:
            sentiment = 'negative'
            confidence = min(0.9, 0.5 + (neg_count * 0.1))
        else:
            sentiment = 'neutral'
            confidence = 0.5
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'word_count': len(text.split())
        }
    
    def _run_python_function(self, input_data: Dict[str, Any]) -> Any:
        """Execute a safe Python function (highly restricted)"""
        # This is a placeholder - in production, this would be heavily sandboxed
        # For now, just return a mock response
        return {
            'status': 'executed',
            'note': 'Python function execution is restricted for safety'
        }
    
    def list_tools(self) -> list[str]:
        """Return list of available tools"""
        return list(self.tool_registry.keys())
