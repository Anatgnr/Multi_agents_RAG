"""
Configuration loader for agents and tasks.

Loads role definitions and task specifications from YAML config files.
"""

import os
import yaml
import logging
from typing import Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigLoader:
    """Load and manage configuration from YAML files."""
    
    def __init__(self, config_dir: str = None):
        """
        Initialize config loader.
        
        Args:
            config_dir: Path to config directory. Defaults to ./config
        """
        if config_dir is None:
            # Get config dir relative to this file
            config_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "config"
            )
        
        self.config_dir = config_dir
        self.agents_roles = {}
        self.tasks_config = {}
        
        self._load_configs()
    
    def _load_configs(self):
        """Load all configuration files."""
        self._load_agents_roles()
        self._load_tasks_config()
    
    def _load_agents_roles(self):
        """Load agents roles configuration."""
        config_file = os.path.join(self.config_dir, "agents_roles.yaml")
        
        if not os.path.exists(config_file):
            logger.warning(f"Agents roles config not found: {config_file}")
            return
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                self.agents_roles = yaml.safe_load(f) or {}
            logger.info(f"✅ Loaded agents roles from {config_file}")
        except Exception as e:
            logger.error(f"❌ Error loading agents roles config: {e}")
    
    def _load_tasks_config(self):
        """Load tasks configuration."""
        config_file = os.path.join(self.config_dir, "tasks_config.yaml")
        
        if not os.path.exists(config_file):
            logger.warning(f"Tasks config not found: {config_file}")
            return
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                self.tasks_config = yaml.safe_load(f) or {}
            logger.info(f"✅ Loaded tasks config from {config_file}")
        except Exception as e:
            logger.error(f"❌ Error loading tasks config: {e}")
    
    def get_agent_role(self, agent_name: str) -> Dict[str, str]:
        """
        Get role configuration for an agent.
        
        Args:
            agent_name: Name of the agent (e.g., 'ingestion_agent')
        
        Returns:
            Dictionary with 'role', 'goal', 'backstory'
        """
        if agent_name not in self.agents_roles:
            logger.warning(f"Agent role not found: {agent_name}")
            return {"role": "", "goal": "", "backstory": ""}
        
        return self.agents_roles[agent_name]
    
    def get_task_config(self, task_name: str) -> Dict[str, str]:
        """
        Get configuration for a task.
        
        Args:
            task_name: Name of the task (e.g., 'ingest_document_task')
        
        Returns:
            Dictionary with 'description' and 'expected_output'
        """
        if task_name not in self.tasks_config:
            logger.warning(f"Task config not found: {task_name}")
            return {"description": "", "expected_output": ""}
        
        return self.tasks_config[task_name]
    
    def reload(self):
        """Reload all configurations from files."""
        logger.info("🔄 Reloading configurations...")
        self._load_configs()


# Global config loader instance
_config_loader = None


def get_config_loader(config_dir: str = None) -> ConfigLoader:
    """
    Get or create the global config loader instance.
    
    Args:
        config_dir: Path to config directory
    
    Returns:
        ConfigLoader instance
    """
    global _config_loader
    if _config_loader is None:
        _config_loader = ConfigLoader(config_dir)
    return _config_loader


def get_agent_role(agent_name: str) -> Dict[str, str]:
    """
    Get role configuration for an agent.
    
    Args:
        agent_name: Name of the agent
    
    Returns:
        Dictionary with 'role', 'goal', 'backstory'
    """
    return get_config_loader().get_agent_role(agent_name)


def get_task_config(task_name: str) -> Dict[str, str]:
    """
    Get configuration for a task.
    
    Args:
        task_name: Name of the task
    
    Returns:
        Dictionary with 'description' and 'expected_output'
    """
    return get_config_loader().get_task_config(task_name)
