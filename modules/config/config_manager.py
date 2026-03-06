"""
Configuration manager for EdgeVision Aid.
Loads and provides access to the config.yaml file.
"""
import yaml
import os
from typing import Any, Dict

class ConfigManager:
    """Loads and validates target configuration from a YAML file."""
    
    _instance = None
    _config: Dict[str, Any] = None
    
    def __new__(cls):
        # Implement as a singleton to easily share config access across modules
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self) -> None:
        """Internal method to load config.yaml at instantiation."""
        config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config.yaml')
        config_path = os.path.abspath(config_path)
        
        try:
            with open(config_path, 'r') as file:
                self._config = yaml.safe_load(file)
        except Exception as e:
            print(f"Failed to load config file at {config_path}: {e}")
            self._config = {}

    def get(self, section: str, key: str = None, default: Any = None) -> Any:
        """
        Retrieves a configuration value.
        
        Args:
            section: Top-level key in YAML (e.g., 'camera', 'alerts').
            key: Sub-key under section (e.g., 'fps'). If None, returns entire section dict.
            default: Value to return if section/key is not found.
            
        Returns:
            The requested configuration value.
        """
        if not self._config:
            return default
            
        sec = self._config.get(section)
        if sec is None:
            return default
            
        if key is None:
            return sec
            
        return sec.get(key, default)
