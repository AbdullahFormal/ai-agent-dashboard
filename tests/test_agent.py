"""
Test Suite for Agent System
"""
import pytest  # type: ignore
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from src.core.planner import TaskPlanner
from src.core.executor import ToolExecutor
from src.core.agent import Agent, AgentExecutionResult


class TestTaskPlanner:
    """Tests for TaskPlanner"""
    
    def test_valid_task_summarize(self):
        """Test valid summarization task"""
        planner = TaskPlanner(max_steps=10)
        steps = planner.plan("Summarize the following text")
        
        assert len(steps) > 0
        assert steps[0]['action'] == 'summarize_text'
        assert steps[0]['step_id'] == 1
    
    def test_valid_task_multiple_steps(self):
        """Test task with multiple steps"""
        planner = TaskPlanner(max_steps=10)
        steps = planner.plan("Summarize text and extract entities")
        
        assert len(steps) == 2
        assert steps[0]['action'] == 'summarize_text'
        assert steps[1]['action'] == 'extract_entities'
    
    def test_invalid_task_empty(self):
        """Test invalid empty task"""
        planner = TaskPlanner(max_steps=10)
        
        with pytest.raises(ValueError, match="non-empty string"):
            planner.plan("")
    
    def test_invalid_task_too_short(self):
        """Test invalid short task"""
        planner = TaskPlanner(max_steps=10)
        
        with pytest.raises(ValueError, match="too short"):
            planner.plan("Hi")
    
    def test_invalid_task_no_pattern_match(self):
        """Test task with no matching patterns"""
        planner = TaskPlanner(max_steps=10)
        
        with pytest.raises(ValueError, match="no matching patterns"):
            planner.plan("This is an invalid task with no actions")
    
    def test_max_steps_exceeded(self):
        """Test task exceeding max steps"""
        planner = TaskPlanner(max_steps=1)
        
        # This would plan 2 steps but max is 1
        with pytest.raises(ValueError, match="requires.*steps.*max"):
            planner.plan("Summarize text and extract entities")


class TestToolExecutor:
    """Tests for ToolExecutor"""
    
    def test_summarize_tool_success(self):
        """Test successful text summarization"""
        executor = ToolExecutor(timeout_seconds=30)
        result = executor.execute('summarize_text', 'This is a long text to summarize.')
        
        assert result['success'] is True
        assert 'SUMMARY' in result['output']
    
    def test_extract_entities_tool(self):
        """Test entity extraction"""
        executor = ToolExecutor(timeout_seconds=30)
        result = executor.execute('extract_entities', 'Extract entities from Text with Analysis')
        
        assert result['success'] is True
        assert 'keywords' in result['output']
        assert 'topics' in result['output']
    
    def test_classify_tool(self):
        """Test text classification"""
        executor = ToolExecutor(timeout_seconds=30)
        result = executor.execute('classify_text', 'This is great and excellent!')
        
        assert result['success'] is True
        assert 'sentiment' in result['output']
        assert result['output']['sentiment'] in ['positive', 'negative', 'neutral']
    
    def test_invalid_tool_name(self):
        """Test execution with invalid tool name"""
        executor = ToolExecutor(timeout_seconds=30)
        result = executor.execute('nonexistent_tool', 'data')
        
        assert result['success'] is False
        assert 'not found' in result['error']
        assert 'available_tools' in result
    
    def test_tool_list(self):
        """Test listing available tools"""
        executor = ToolExecutor(timeout_seconds=30)
        tools = executor.list_tools()
        
        assert 'summarize_text' in tools
        assert 'extract_entities' in tools
        assert 'classify_text' in tools
        assert len(tools) >= 3


class TestAgent:
    """Tests for Agent controller"""
    
    def get_test_config(self):
        """Get test configuration"""
        return {
            'max_steps': 10,
            'step_timeout_seconds': 30,
            'max_retries': 2,
            'llm_mode': 'stub',
            'log_level': 'INFO',
            'log_file': 'logs/test_execution.json'
        }
    
    def test_successful_task_execution(self):
        """Test successful task execution (happy path)"""
        config = self.get_test_config()
        agent = Agent(config)
        
        result = agent.execute("Summarize the following text")
        
        assert result.status == 'success'
        assert result.steps_executed > 0
        assert result.error is None
    
    def test_invalid_task_failure(self):
        """Test failure on invalid task"""
        config = self.get_test_config()
        agent = Agent(config)
        
        result = agent.execute("Invalid task with no patterns")
        
        assert result.status == 'failure'
        assert result.steps_executed == 0
        assert result.error is not None
    
    def test_task_execution_timeout(self):
        """Test task with timeout (simulated via step limit)"""
        config = self.get_test_config()
        config['max_steps'] = 1
        agent = Agent(config)
        
        # Task requires 2 steps but max is 1
        result = agent.execute("Summarize text and extract entities")
        
        # Should fail during planning
        assert result.status == 'failure'
    
    def test_execution_state_tracking(self):
        """Test execution state is properly tracked"""
        config = self.get_test_config()
        agent = Agent(config)
        
        agent.execute("Summarize text")
        state = agent.get_execution_state()
        
        assert 'task' in state
        assert 'planned_steps' in state
        assert 'executed_steps' in state
        assert state['executed_steps'] > 0
    
    def test_multiple_step_execution(self):
        """Test execution with multiple steps"""
        config = self.get_test_config()
        agent = Agent(config)
        
        result = agent.execute("Summarize text and extract entities")
        
        assert result.status == 'success'
        assert result.steps_executed == 2
        assert result.output is not None
        assert len(result.output) == 2


def test_integration_full_pipeline():
    """Integration test for full agent pipeline"""
    config = {
        'max_steps': 10,
        'step_timeout_seconds': 30,
        'max_retries': 2,
        'llm_mode': 'stub',
        'log_level': 'INFO',
        'log_file': 'logs/integration_test.json'
    }
    
    agent = Agent(config)
    
    # Execute valid task
    result = agent.execute("Classify sentiment and extract main topics")
    
    assert result.status == 'success'
    assert result.steps_executed >= 2
    assert result.output is not None
    assert isinstance(result.output, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
