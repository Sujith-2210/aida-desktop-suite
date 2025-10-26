"""
Base interfaces and abstract classes for agent architecture.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from enum import Enum
from dataclasses import dataclass
from datetime import datetime


class AgentStatus(Enum):
    """Agent operational status enumeration."""
    IDLE = "idle"
    PROCESSING = "processing"
    ERROR = "error"
    COMPLETED = "completed"


@dataclass
class AgentResult:
    """Base result structure for agent operations."""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    execution_time: Optional[float] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class BaseAgent(ABC):
    """
    Abstract base class for all AIDA agents.
    
    Defines the standard interface that all agents must implement
    to ensure consistent behavior and interoperability.
    """
    
    def __init__(self, agent_id: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the base agent.
        
        Args:
            agent_id: Unique identifier for the agent
            config: Optional configuration dictionary
        """
        self.agent_id = agent_id
        self.config = config or {}
        self.status = AgentStatus.IDLE
        self._last_operation = None
        self._progress = 0.0
    
    @abstractmethod
    def initialize(self) -> AgentResult:
        """
        Initialize the agent and prepare it for operation.
        
        Returns:
            AgentResult indicating success or failure of initialization
        """
        pass
    
    @abstractmethod
    def execute(self, operation: str, **kwargs) -> AgentResult:
        """
        Execute a specific operation supported by the agent.
        
        Args:
            operation: The operation to execute
            **kwargs: Operation-specific parameters
            
        Returns:
            AgentResult containing operation results
        """
        pass
    
    @abstractmethod
    def get_supported_operations(self) -> list[str]:
        """
        Get list of operations supported by this agent.
        
        Returns:
            List of supported operation names
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current agent status information.
        
        Returns:
            Dictionary containing status information
        """
        return {
            "agent_id": self.agent_id,
            "status": self.status.value,
            "current_operation": self._last_operation,
            "progress_percentage": self._progress,
            "last_update": datetime.now()
        }
    
    def update_progress(self, progress: float, operation: Optional[str] = None):
        """
        Update agent progress and current operation.
        
        Args:
            progress: Progress percentage (0.0 to 100.0)
            operation: Optional current operation description
        """
        self._progress = max(0.0, min(100.0, progress))
        if operation:
            self._last_operation = operation
    
    def set_status(self, status: AgentStatus):
        """
        Set the agent status.
        
        Args:
            status: New agent status
        """
        self.status = status
    
    def shutdown(self) -> AgentResult:
        """
        Shutdown the agent and cleanup resources.
        
        Returns:
            AgentResult indicating success or failure of shutdown
        """
        self.status = AgentStatus.IDLE
        self._last_operation = None
        self._progress = 0.0
        return AgentResult(success=True, message="Agent shutdown completed")


class AgentEvent:
    """Represents an event in the agent system."""
    
    def __init__(self, event_type: str, agent_id: str, data: Optional[Dict[str, Any]] = None):
        self.event_type = event_type
        self.agent_id = agent_id
        self.data = data or {}
        self.timestamp = datetime.now()


class AgentManager:
    """
    Enhanced agent manager with lifecycle control, event handling, and inter-agent communication.
    
    Provides:
    - Agent registry and initialization system
    - Agent status monitoring and event handling
    - Inter-agent communication protocols
    - Lifecycle management with error recovery
    """
    
    def __init__(self):
        self._agents: Dict[str, BaseAgent] = {}
        self._event_handlers: Dict[str, List[callable]] = {}
        self._agent_dependencies: Dict[str, List[str]] = {}
        self._initialization_order: List[str] = []
        self._status_callbacks: List[callable] = []
        self._communication_channels: Dict[str, Dict[str, Any]] = {}
        
        # Event types
        self.EVENT_AGENT_REGISTERED = "agent_registered"
        self.EVENT_AGENT_INITIALIZED = "agent_initialized"
        self.EVENT_AGENT_STATUS_CHANGED = "agent_status_changed"
        self.EVENT_AGENT_ERROR = "agent_error"
        self.EVENT_AGENT_SHUTDOWN = "agent_shutdown"
        self.EVENT_INTER_AGENT_MESSAGE = "inter_agent_message"
    
    def register_agent(self, agent: BaseAgent, dependencies: Optional[List[str]] = None) -> bool:
        """
        Register an agent with the manager.
        
        Args:
            agent: Agent instance to register
            dependencies: List of agent IDs this agent depends on
            
        Returns:
            True if registration successful, False otherwise
        """
        if agent.agent_id in self._agents:
            return False
        
        self._agents[agent.agent_id] = agent
        self._agent_dependencies[agent.agent_id] = dependencies or []
        
        # Update initialization order based on dependencies
        self._update_initialization_order()
        
        # Emit registration event
        self._emit_event(self.EVENT_AGENT_REGISTERED, agent.agent_id, {
            "agent_type": type(agent).__name__,
            "dependencies": dependencies or []
        })
        
        return True
    
    def unregister_agent(self, agent_id: str) -> bool:
        """
        Unregister an agent from the manager.
        
        Args:
            agent_id: ID of agent to unregister
            
        Returns:
            True if unregistration successful, False otherwise
        """
        if agent_id not in self._agents:
            return False
        
        agent = self._agents[agent_id]
        
        # Shutdown agent
        shutdown_result = agent.shutdown()
        
        # Remove from registry
        del self._agents[agent_id]
        del self._agent_dependencies[agent_id]
        
        # Update initialization order
        self._update_initialization_order()
        
        # Clean up communication channels
        if agent_id in self._communication_channels:
            del self._communication_channels[agent_id]
        
        # Emit shutdown event
        self._emit_event(self.EVENT_AGENT_SHUTDOWN, agent_id, {
            "shutdown_success": shutdown_result.success
        })
        
        return True
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """
        Get agent by ID.
        
        Args:
            agent_id: ID of agent to retrieve
            
        Returns:
            Agent instance or None if not found
        """
        return self._agents.get(agent_id)
    
    def get_all_agents(self) -> Dict[str, BaseAgent]:
        """
        Get all registered agents.
        
        Returns:
            Dictionary of agent_id -> agent mappings
        """
        return self._agents.copy()
    
    def initialize_all_agents(self) -> Dict[str, AgentResult]:
        """
        Initialize all registered agents in dependency order.
        
        Returns:
            Dictionary of agent_id -> initialization result mappings
        """
        results = {}
        
        # Initialize agents in dependency order
        for agent_id in self._initialization_order:
            if agent_id in self._agents:
                agent = self._agents[agent_id]
                
                # Check if dependencies are initialized
                dependencies_ready = self._check_dependencies_ready(agent_id)
                if not dependencies_ready:
                    results[agent_id] = AgentResult(
                        success=False,
                        message=f"Dependencies not ready for agent {agent_id}"
                    )
                    continue
                
                # Initialize agent
                result = agent.initialize()
                results[agent_id] = result
                
                # Emit initialization event
                self._emit_event(self.EVENT_AGENT_INITIALIZED, agent_id, {
                    "success": result.success,
                    "message": result.message
                })
                
                # Set up status monitoring
                self._setup_agent_monitoring(agent_id)
        
        return results
    
    def shutdown_all_agents(self) -> Dict[str, AgentResult]:
        """
        Shutdown all registered agents in reverse dependency order.
        
        Returns:
            Dictionary of agent_id -> shutdown result mappings
        """
        results = {}
        
        # Shutdown in reverse order
        shutdown_order = list(reversed(self._initialization_order))
        
        for agent_id in shutdown_order:
            if agent_id in self._agents:
                agent = self._agents[agent_id]
                result = agent.shutdown()
                results[agent_id] = result
                
                # Emit shutdown event
                self._emit_event(self.EVENT_AGENT_SHUTDOWN, agent_id, {
                    "success": result.success,
                    "message": result.message
                })
        
        return results
    
    def add_event_handler(self, event_type: str, handler: callable) -> None:
        """
        Add an event handler for a specific event type.
        
        Args:
            event_type: Type of event to handle
            handler: Callable to handle the event
        """
        if event_type not in self._event_handlers:
            self._event_handlers[event_type] = []
        self._event_handlers[event_type].append(handler)
    
    def remove_event_handler(self, event_type: str, handler: callable) -> bool:
        """
        Remove an event handler.
        
        Args:
            event_type: Type of event
            handler: Handler to remove
            
        Returns:
            True if handler was removed, False otherwise
        """
        if event_type in self._event_handlers:
            try:
                self._event_handlers[event_type].remove(handler)
                return True
            except ValueError:
                pass
        return False
    
    def add_status_callback(self, callback: callable) -> None:
        """
        Add a callback for agent status changes.
        
        Args:
            callback: Function to call when agent status changes
        """
        self._status_callbacks.append(callback)
    
    def send_message(self, from_agent: str, to_agent: str, message_type: str, data: Any) -> bool:
        """
        Send a message between agents.
        
        Args:
            from_agent: ID of sending agent
            to_agent: ID of receiving agent
            message_type: Type of message
            data: Message data
            
        Returns:
            True if message was sent successfully
        """
        if to_agent not in self._agents:
            return False
        
        # Store message in communication channel
        if to_agent not in self._communication_channels:
            self._communication_channels[to_agent] = {"messages": []}
        
        message = {
            "from": from_agent,
            "to": to_agent,
            "type": message_type,
            "data": data,
            "timestamp": datetime.now()
        }
        
        self._communication_channels[to_agent]["messages"].append(message)
        
        # Emit inter-agent message event
        self._emit_event(self.EVENT_INTER_AGENT_MESSAGE, to_agent, {
            "from_agent": from_agent,
            "message_type": message_type,
            "message": message
        })
        
        return True
    
    def get_messages(self, agent_id: str, message_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get messages for an agent.
        
        Args:
            agent_id: ID of agent to get messages for
            message_type: Optional filter by message type
            
        Returns:
            List of messages
        """
        if agent_id not in self._communication_channels:
            return []
        
        messages = self._communication_channels[agent_id]["messages"]
        
        if message_type:
            messages = [msg for msg in messages if msg["type"] == message_type]
        
        return messages
    
    def clear_messages(self, agent_id: str) -> None:
        """
        Clear messages for an agent.
        
        Args:
            agent_id: ID of agent to clear messages for
        """
        if agent_id in self._communication_channels:
            self._communication_channels[agent_id]["messages"] = []
    
    def get_agent_status_summary(self) -> Dict[str, Any]:
        """
        Get a summary of all agent statuses.
        
        Returns:
            Dictionary with agent status information
        """
        summary = {
            "total_agents": len(self._agents),
            "agents": {},
            "status_counts": {
                "idle": 0,
                "processing": 0,
                "error": 0,
                "completed": 0
            }
        }
        
        for agent_id, agent in self._agents.items():
            status_info = agent.get_status()
            summary["agents"][agent_id] = status_info
            
            status = status_info["status"]
            if status in summary["status_counts"]:
                summary["status_counts"][status] += 1
        
        return summary
    
    def _update_initialization_order(self) -> None:
        """Update the initialization order based on dependencies."""
        # Simple topological sort
        visited = set()
        temp_visited = set()
        order = []
        
        def visit(agent_id: str):
            if agent_id in temp_visited:
                # Circular dependency detected
                return
            if agent_id in visited:
                return
            
            temp_visited.add(agent_id)
            
            # Visit dependencies first
            for dep_id in self._agent_dependencies.get(agent_id, []):
                if dep_id in self._agents:
                    visit(dep_id)
            
            temp_visited.remove(agent_id)
            visited.add(agent_id)
            order.append(agent_id)
        
        # Visit all agents
        for agent_id in self._agents.keys():
            if agent_id not in visited:
                visit(agent_id)
        
        self._initialization_order = order
    
    def _check_dependencies_ready(self, agent_id: str) -> bool:
        """Check if all dependencies for an agent are ready."""
        dependencies = self._agent_dependencies.get(agent_id, [])
        
        for dep_id in dependencies:
            if dep_id not in self._agents:
                return False
            
            dep_agent = self._agents[dep_id]
            if dep_agent.status == AgentStatus.ERROR:
                return False
        
        return True
    
    def _setup_agent_monitoring(self, agent_id: str) -> None:
        """Set up monitoring for an agent."""
        # This would typically involve setting up periodic status checks
        # For now, we'll just ensure the agent is in our monitoring list
        pass
    
    def _emit_event(self, event_type: str, agent_id: str, data: Dict[str, Any]) -> None:
        """Emit an event to all registered handlers."""
        event = AgentEvent(event_type, agent_id, data)
        
        # Call event handlers
        if event_type in self._event_handlers:
            for handler in self._event_handlers[event_type]:
                try:
                    handler(event)
                except Exception as e:
                    # Log error but don't let it break the system
                    pass
        
        # Call status callbacks for status change events
        if event_type == self.EVENT_AGENT_STATUS_CHANGED:
            for callback in self._status_callbacks:
                try:
                    callback(agent_id, data)
                except Exception as e:
                    # Log error but don't let it break the system
                    pass