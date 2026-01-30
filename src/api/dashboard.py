"""
Streamlit Dashboard - Live execution visibility and task management
"""
import streamlit as st  # type: ignore
import time
import json
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.agent import Agent
from utils.logger import AgentLogger


def load_config():
    """Load agent configuration"""
    config_path = Path(__file__).parent.parent.parent / "configs" / "agent_config.yaml"
    
    if config_path.exists():
        import yaml  # type: ignore
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    else:
        # Default config
        return {
            'max_steps': 10,
            'step_timeout_seconds': 30,
            'max_retries': 2,
            'llm_mode': 'stub',
            'log_level': 'INFO',
            'log_file': 'logs/agent_execution.json'
        }


def init_session_state():
    """Initialize Streamlit session state"""
    if 'agent' not in st.session_state:
        config = load_config()
        st.session_state.agent = Agent(config)
        st.session_state.config = config
    
    if 'execution_logs' not in st.session_state:
        st.session_state.execution_logs = []
    
    if 'is_executing' not in st.session_state:
        st.session_state.is_executing = False
    
    if 'last_result' not in st.session_state:
        st.session_state.last_result = None


def render_header():
    """Render dashboard header"""
    st.title("🤖 AI Agent Dashboard")
    st.markdown("**Controlled, Observable Agent Execution System**")
    st.markdown("---")


def render_task_input():
    """Render task input section"""
    st.subheader("📝 Task Input")
    
    # Example tasks
    with st.expander("Example Tasks"):
        st.markdown("""
        - `Summarize the following text and extract key entities`
        - `Classify sentiment and extract main topics`
        - `Summarize text: Your text here`
        """)
    
    task = st.text_area(
        "Enter your task:",
        height=100,
        placeholder="Example: Summarize the following text...",
        key="task_input"
    )
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        execute_btn = st.button(
            "▶ Execute",
            disabled=st.session_state.is_executing or not task,
            type="primary"
        )
    
    with col2:
        if st.session_state.is_executing:
            st.warning("⏳ Execution in progress...")
    
    return task, execute_btn


def render_config_sidebar():
    """Render configuration sidebar"""
    with st.sidebar:
        st.subheader("⚙️ Configuration")
        
        config = st.session_state.config
        
        st.metric("Max Steps", config.get('max_steps', 10))
        st.metric("Step Timeout", f"{config.get('step_timeout_seconds', 30)}s")
        st.metric("Max Retries", config.get('max_retries', 2))
        
        st.markdown("---")
        st.subheader("🔒 Safety Boundaries")
        st.text(f"LLM Mode: {config.get('llm_mode', 'stub')}")
        st.text(f"Log Level: {config.get('log_level', 'INFO')}")
        
        st.markdown("---")
        if st.button("🔄 Reset Logs"):
            st.session_state.execution_logs = []
            st.session_state.last_result = None
            st.success("Logs cleared!")


def render_execution_logs():
    """Render live execution logs"""
    st.subheader("📊 Execution Logs")
    
    if not st.session_state.execution_logs:
        st.info("No execution logs yet. Enter a task and click Execute.")
        return
    
    # Display logs in reverse chronological order
    log_container = st.container()
    
    with log_container:
        for log_entry in reversed(st.session_state.execution_logs[-20:]):  # Last 20 entries
            log_type = log_entry.get('event', 'unknown')
            
            if log_type == 'task_start':
                st.success(f"🚀 **Task Started**: {log_entry.get('task', '')}")
            
            elif log_type == 'planning_complete':
                steps = log_entry.get('steps', [])
                st.info(f"📋 **Planning Complete**: {len(steps)} steps planned")
                with st.expander("View Steps"):
                    for step in steps:
                        st.text(f"  Step {step['step_id']}: {step['action']}")
            
            elif log_type == 'step_start':
                st.write(f"▶ **Step {log_entry.get('step_id')}**: {log_entry.get('action')}")
            
            elif log_type == 'step_complete':
                st.success(f"✅ **Step {log_entry.get('step_id')} Complete**: {log_entry.get('action')}")
                if log_entry.get('output'):
                    with st.expander("View Output"):
                        st.json(log_entry.get('output'))
            
            elif log_type == 'step_failure':
                st.error(f"❌ **Step {log_entry.get('step_id')} Failed**: {log_entry.get('error')}")
            
            elif log_type == 'task_complete':
                status = log_entry.get('status', 'unknown')
                if status == 'success':
                    st.success(f"🎉 **Task Complete**: {status}")
                else:
                    st.error(f"⚠️ **Task Complete**: {status}")
            
            elif log_type == 'error':
                st.error(f"🔴 **Error**: {log_entry.get('message')}")
            
            elif log_type == 'warning':
                st.warning(f"⚠️ **Warning**: {log_entry.get('message')}")


def render_result_panel():
    """Render final result panel"""
    if st.session_state.last_result is None:
        return
    
    st.subheader("📦 Final Result")
    
    result = st.session_state.last_result
    status = result.get('status', 'unknown')
    
    if status == 'success':
        st.success(f"✅ Status: {status.upper()}")
    else:
        st.error(f"❌ Status: {status.upper()}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Steps Executed", result.get('steps_executed', 0))
    with col2:
        st.metric("Status", status)
    
    if result.get('output'):
        st.subheader("Output")
        st.json(result.get('output'))
    
    if result.get('error'):
        st.error(f"Error: {result.get('error')}")


def execute_task(task: str):
    """Execute task and update logs in real-time"""
    st.session_state.is_executing = True
    st.session_state.execution_logs = []
    
    # Execute task
    result = st.session_state.agent.execute(task)
    
    # Load logs from file
    try:
        log_file = st.session_state.config.get('log_file', 'logs/agent_execution.json')
        log_path = Path(__file__).parent.parent.parent / log_file
        
        if log_path.exists():
            with open(log_path, 'r') as f:
                log_data = json.load(f)
                st.session_state.execution_logs = log_data.get('entries', [])
    except Exception as e:
        st.error(f"Failed to load logs: {e}")
    
    # Store result
    st.session_state.last_result = result.to_dict()
    st.session_state.is_executing = False


def main():
    """Main dashboard application"""
    st.set_page_config(
        page_title="AI Agent Dashboard",
        page_icon="🤖",
        layout="wide"
    )
    
    # Initialize
    init_session_state()
    
    # Render components
    render_header()
    render_config_sidebar()
    
    # Main content
    task, execute_btn = render_task_input()
    
    # Execute task if button clicked
    if execute_btn and task:
        with st.spinner("Executing task..."):
            execute_task(task)
        st.rerun()
    
    # Display logs and results
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        render_execution_logs()
    
    with col2:
        render_result_panel()


if __name__ == "__main__":
    main()
