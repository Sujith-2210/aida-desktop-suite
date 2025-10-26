#!/usr/bin/env python3
"""
Test script to verify core setup and interfaces.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from aida.agents.base import AgentManager, BaseAgent, AgentResult, AgentStatus
from aida.utils.config import ConfigManager, AidaConfig
from aida.utils.platform import PlatformManager
from aida.models.common import FileCategory, CATEGORY_MAPPINGS


class TestAgent(BaseAgent):
    """Test agent implementation for verification."""
    
    def initialize(self) -> AgentResult:
        return AgentResult(success=True, message="Test agent initialized")
    
    def execute(self, operation: str, **kwargs) -> AgentResult:
        return AgentResult(success=True, message=f"Executed {operation}")
    
    def get_supported_operations(self) -> list[str]:
        return ["test_operation"]


def test_agent_system():
    """Test the agent system."""
    print("Testing Agent System...")
    
    # Test agent manager
    manager = AgentManager()
    test_agent = TestAgent("test_agent")
    
    # Register agent
    assert manager.register_agent(test_agent), "Failed to register agent"
    
    # Get agent
    retrieved_agent = manager.get_agent("test_agent")
    assert retrieved_agent is not None, "Failed to retrieve agent"
    assert retrieved_agent.agent_id == "test_agent", "Agent ID mismatch"
    
    # Test agent operations
    result = test_agent.initialize()
    assert result.success, "Agent initialization failed"
    
    result = test_agent.execute("test_operation")
    assert result.success, "Agent execution failed"
    
    # Test status
    status = test_agent.get_status()
    assert status["agent_id"] == "test_agent", "Status agent ID mismatch"
    
    print("✓ Agent system tests passed")


def test_config_system():
    """Test the configuration system."""
    print("Testing Configuration System...")
    
    # Test config manager
    config_manager = ConfigManager()
    config = config_manager.load_config()
    
    assert isinstance(config, AidaConfig), "Config is not AidaConfig instance"
    assert config.system is not None, "System config is None"
    assert config.agents is not None, "Agents config is None"
    
    # Test config values
    assert config.system.log_level == "INFO", "Default log level incorrect"
    assert config.agents.desktop_agent is not None, "Desktop agent config is None"
    
    print("✓ Configuration system tests passed")


def test_platform_system():
    """Test the platform system."""
    print("Testing Platform System...")
    
    # Test platform manager
    os_type = PlatformManager.get_os_type()
    assert os_type is not None, "OS type detection failed"
    
    system_info = PlatformManager.get_system_info()
    assert system_info.os_type is not None, "System info OS type is None"
    assert system_info.hostname is not None, "Hostname is None"
    
    # Test directory functions
    temp_dirs = PlatformManager.get_temp_directories()
    assert isinstance(temp_dirs, list), "Temp directories is not a list"
    
    user_dirs = PlatformManager.get_user_directories()
    assert isinstance(user_dirs, dict), "User directories is not a dict"
    assert 'home' in user_dirs, "Home directory not found"
    
    print("✓ Platform system tests passed")


def test_data_models():
    """Test the data models."""
    print("Testing Data Models...")
    
    # Test file categories
    assert FileCategory.IMAGES in CATEGORY_MAPPINGS, "Images category not in mappings"
    assert '.jpg' in CATEGORY_MAPPINGS[FileCategory.IMAGES], "JPG extension not in images"
    
    # Test that all categories have mappings
    for category in FileCategory:
        if category != FileCategory.OTHER:
            assert category in CATEGORY_MAPPINGS, f"Category {category} not in mappings"
    
    print("✓ Data models tests passed")


def main():
    """Run all tests."""
    print("AIDA Core Setup Verification")
    print("=" * 40)
    
    try:
        test_agent_system()
        test_config_system()
        test_platform_system()
        test_data_models()
        
        print("\n✓ All core setup tests passed!")
        print("Project structure and core interfaces are working correctly.")
        return 0
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())