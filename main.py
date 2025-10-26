#!/usr/bin/env python3
"""
AIDA Desktop Assistant Suite - Main Entry Point

This is the main entry point for the AIDA (AI Desktop Assistant Suite) application.
It initializes the system, loads configuration, and starts the Control Panel GUI.
"""

import sys
import logging
from pathlib import Path
from typing import Any

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from aida.utils.config import config_manager
from aida.utils.platform import platform_manager
from aida.agents.base import AgentManager


def setup_logging(log_level: str = "INFO"):
    """
    Set up logging configuration.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('aida.log')
        ]
    )


def initialize_system():
    """
    Initialize the AIDA system.
    
    Returns:
        Tuple of (config, agent_manager, success)
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Load system configuration
        logger.info("Initializing AIDA application...")
        
        # Initialize application with enhanced configuration management
        if not config_manager.initialize_application():
            logger.error("Failed to initialize application")
            return False
        
        # Load configuration
        config = config_manager.get_config()
        if not config:
            logger.error("Failed to load configuration")
            return False
        
        # Set up logging with configured level
        setup_logging(config.system.log_level)
        
        # Get system information
        system_info = platform_manager.get_system_info()
        logger.info(f"Running on {system_info.os_type.value} {system_info.os_version}")
        
        # Get application directories
        app_data_dir = config_manager.get_app_data_dir()
        user_data_dir = config_manager.get_user_data_dir()
        
        logger.info(f"Application data directory: {app_data_dir}")
        logger.info(f"User data directory: {user_data_dir}")
        
        # Check system capabilities
        capabilities = platform_manager.check_system_capabilities()
        logger.info(f"System capabilities: {capabilities}")
        
        if not capabilities.get('gui_available', False):
            logger.warning("GUI environment not detected - running in console mode")
        
        if not capabilities.get('temp_write_access', False):
            logger.warning("Limited temporary directory access - some features may be restricted")
        
        # Initialize agent manager
        logger.info("Initializing agent manager...")
        agent_manager = AgentManager()
        
        # Register agents with the manager
        logger.info("Registering agents...")
        success = register_agents(agent_manager, config)
        
        if not success:
            logger.error("Failed to register agents")
            return None, None, False
        
        logger.info("System initialization completed successfully")
        return config, agent_manager, True
        
    except Exception as e:
        logger.error(f"System initialization failed: {e}")
        return None, None, False


def register_agents(agent_manager: AgentManager, config: Any) -> bool:
    """
    Register all AIDA agents with the agent manager.
    
    Args:
        agent_manager: Agent manager instance
        config: System configuration
        
    Returns:
        True if all agents registered successfully
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Import agent classes
        from aida.agents.desktop_automation import DesktopAutomationAgent
        from aida.agents.knowledge_base import KnowledgeBaseAgent
        from aida.agents.email_sorting import EmailSortingAgent
        
        # Create agent instances with configuration
        desktop_agent = DesktopAutomationAgent(config.agents.desktop_agent)
        knowledge_agent = KnowledgeBaseAgent("knowledge_base", config.agents.knowledge_agent)
        email_agent = EmailSortingAgent("email_sorting", config.agents.email_agent.__dict__)
        
        # Register agents (knowledge base has no dependencies, others might depend on it)
        success = True
        
        # Register knowledge base agent first (no dependencies)
        if not agent_manager.register_agent(knowledge_agent):
            logger.error("Failed to register Knowledge Base Agent")
            success = False
        
        # Register desktop automation agent (no dependencies)
        if not agent_manager.register_agent(desktop_agent):
            logger.error("Failed to register Desktop Automation Agent")
            success = False
        
        # Register email sorting agent (no dependencies)
        if not agent_manager.register_agent(email_agent):
            logger.error("Failed to register Email Sorting Agent")
            success = False
        
        if success:
            logger.info("All agents registered successfully")
            
            # Set up event handlers
            setup_agent_event_handlers(agent_manager)
            
            # Initialize all agents
            logger.info("Initializing all agents...")
            init_results = agent_manager.initialize_all_agents()
            
            # Check initialization results
            failed_agents = []
            for agent_id, result in init_results.items():
                if not result.success:
                    failed_agents.append(agent_id)
                    logger.error(f"Failed to initialize agent {agent_id}: {result.message}")
                else:
                    logger.info(f"Successfully initialized agent {agent_id}")
            
            if failed_agents:
                logger.warning(f"Some agents failed to initialize: {failed_agents}")
                # Continue anyway - some functionality may still work
            else:
                logger.info("All agents initialized successfully")
        
        return success
        
    except ImportError as e:
        logger.error(f"Failed to import agent classes: {e}")
        return False
    except Exception as e:
        logger.error(f"Failed to register agents: {e}")
        return False


def setup_agent_event_handlers(agent_manager: AgentManager) -> None:
    """
    Set up event handlers for agent lifecycle events.
    
    Args:
        agent_manager: Agent manager instance
    """
    logger = logging.getLogger(__name__)
    
    def on_agent_registered(event):
        logger.info(f"Agent registered: {event.agent_id} ({event.data.get('agent_type')})")
    
    def on_agent_initialized(event):
        if event.data.get('success'):
            logger.info(f"Agent initialized successfully: {event.agent_id}")
        else:
            logger.error(f"Agent initialization failed: {event.agent_id} - {event.data.get('message')}")
    
    def on_agent_status_changed(event):
        logger.debug(f"Agent status changed: {event.agent_id} - {event.data}")
    
    def on_agent_error(event):
        logger.error(f"Agent error: {event.agent_id} - {event.data}")
    
    def on_agent_shutdown(event):
        logger.info(f"Agent shutdown: {event.agent_id}")
    
    # Register event handlers
    agent_manager.add_event_handler(agent_manager.EVENT_AGENT_REGISTERED, on_agent_registered)
    agent_manager.add_event_handler(agent_manager.EVENT_AGENT_INITIALIZED, on_agent_initialized)
    agent_manager.add_event_handler(agent_manager.EVENT_AGENT_STATUS_CHANGED, on_agent_status_changed)
    agent_manager.add_event_handler(agent_manager.EVENT_AGENT_ERROR, on_agent_error)
    agent_manager.add_event_handler(agent_manager.EVENT_AGENT_SHUTDOWN, on_agent_shutdown)


def main():
    """
    Main application entry point.
    """
    print("AIDA Desktop Assistant Suite")
    print("=" * 40)
    
    # Initialize system
    config, agent_manager, success = initialize_system()
    
    if not success:
        print("Failed to initialize AIDA system. Check logs for details.")
        sys.exit(1)
    
    print("System initialized successfully!")
    print(f"Configuration loaded from: {config_manager.config_dir}")
    
    # Start Control Panel GUI
    try:
        from aida.gui.control_panel import start_control_panel
        print("\nStarting Control Panel GUI...")
        
        control_panel = start_control_panel(agent_manager, config)
        control_panel.run()
        
    except ImportError as e:
        print(f"Failed to import GUI components: {e}")
        print("Running in console mode...")
        return 1
    except Exception as e:
        print(f"Failed to start Control Panel: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())