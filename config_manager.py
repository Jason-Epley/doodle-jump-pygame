"""
Enhanced Configuration Management System for Doodle Jump

This module provides a comprehensive configuration management system with:
- Validation and type checking
- Organized configuration structure
- Default value management
- Auto-save functionality
- Configuration migration support
"""

import json
import os
import time
import pygame
from typing import Dict, Any, Optional, Union, List
from enum import Enum
from dataclasses import dataclass, field, asdict
from pathlib import Path

class ConfigurationError(Exception):
    """Raised when configuration-related errors occur"""
    pass

class ConfigSection(Enum):
    """Configuration section identifiers"""
    AUDIO = "audio"
    GRAPHICS = "graphics" 
    CONTROLS = "controls"
    GAMEPLAY = "gameplay"
    ACCESSIBILITY = "accessibility"
    DEVELOPER = "developer"

@dataclass
class AudioConfig:
    """Audio configuration settings"""
    master_volume: float = 0.7
    sfx_volume: float = 0.8
    music_volume: float = 0.6
    music_enabled: bool = True
    audio_quality: str = "high"  # low, medium, high
    audio_buffer_size: int = 1024
    
    def validate(self):
        """Validate audio configuration values"""
        if not 0.0 <= self.master_volume <= 1.0:
            raise ConfigurationError("Master volume must be between 0.0 and 1.0")
        if not 0.0 <= self.sfx_volume <= 1.0:
            raise ConfigurationError("SFX volume must be between 0.0 and 1.0")
        if not 0.0 <= self.music_volume <= 1.0:
            raise ConfigurationError("Music volume must be between 0.0 and 1.0")
        if self.audio_quality not in ["low", "medium", "high"]:
            raise ConfigurationError("Audio quality must be 'low', 'medium', or 'high'")
        if self.audio_buffer_size not in [512, 1024, 2048, 4096]:
            raise ConfigurationError("Audio buffer size must be 512, 1024, 2048, or 4096")

@dataclass 
class GraphicsConfig:
    """Graphics and display configuration settings"""
    screen_width: int = 800
    screen_height: int = 600
    fullscreen: bool = False
    vsync: bool = True
    fps_limit: int = 60
    particles_enabled: bool = True
    particle_density: str = "medium"  # low, medium, high
    colorblind_mode: bool = False
    brightness: float = 1.0
    contrast: float = 1.0
    ui_scale: float = 1.0
    
    def validate(self):
        """Validate graphics configuration values"""
        if self.screen_width < 640 or self.screen_width > 3840:
            raise ConfigurationError("Screen width must be between 640 and 3840")
        if self.screen_height < 480 or self.screen_height > 2160:
            raise ConfigurationError("Screen height must be between 480 and 2160")
        if not 30 <= self.fps_limit <= 240:
            raise ConfigurationError("FPS limit must be between 30 and 240")
        if self.particle_density not in ["low", "medium", "high"]:
            raise ConfigurationError("Particle density must be 'low', 'medium', or 'high'")
        if not 0.1 <= self.brightness <= 2.0:
            raise ConfigurationError("Brightness must be between 0.1 and 2.0")
        if not 0.1 <= self.contrast <= 2.0:
            raise ConfigurationError("Contrast must be between 0.1 and 2.0")
        if not 0.5 <= self.ui_scale <= 2.0:
            raise ConfigurationError("UI scale must be between 0.5 and 2.0")

@dataclass
class ControlsConfig:
    """Control scheme configuration"""
    key_bindings: Dict[str, List[int]] = field(default_factory=lambda: {
        "move_left": [pygame.K_LEFT, pygame.K_a],
        "move_right": [pygame.K_RIGHT, pygame.K_d], 
        "pause": [pygame.K_p, pygame.K_PAUSE],
        "restart": [pygame.K_SPACE],
        "quick_restart": [pygame.K_r],
        "screenshot": [pygame.K_F12],
        "menu_up": [pygame.K_UP],
        "menu_down": [pygame.K_DOWN], 
        "menu_select": [pygame.K_RETURN, pygame.K_SPACE],
        "menu_back": [pygame.K_ESCAPE],
        "fullscreen": [pygame.K_F11]
    })
    mouse_sensitivity: float = 1.0
    joystick_enabled: bool = True
    joystick_deadzone: float = 0.1
    
    def validate(self):
        """Validate controls configuration"""
        required_actions = [
            "move_left", "move_right", "pause", "restart", "quick_restart", 
            "screenshot", "menu_up", "menu_down", "menu_select", "menu_back", "fullscreen"
        ]
        for action in required_actions:
            if action not in self.key_bindings:
                raise ConfigurationError(f"Missing key binding for action: {action}")
            if not isinstance(self.key_bindings[action], list) or len(self.key_bindings[action]) == 0:
                raise ConfigurationError(f"Key binding for {action} must be a non-empty list")
        
        if not 0.1 <= self.mouse_sensitivity <= 5.0:
            raise ConfigurationError("Mouse sensitivity must be between 0.1 and 5.0")
        if not 0.0 <= self.joystick_deadzone <= 0.9:
            raise ConfigurationError("Joystick deadzone must be between 0.0 and 0.9")

@dataclass
class GameplayConfig:
    """Gameplay-related configuration"""
    difficulty: str = "medium"  # easy, medium, hard, extreme
    auto_save: bool = True
    auto_save_interval: int = 30  # seconds
    tutorial_enabled: bool = True
    tutorial_completed: bool = False
    show_fps: bool = False
    show_debug_info: bool = False
    platform_generation_seed: Optional[int] = None  # None for random
    typing_mode_default_difficulty: str = "medium"
    
    def validate(self):
        """Validate gameplay configuration"""
        if self.difficulty not in ["easy", "medium", "hard", "extreme"]:
            raise ConfigurationError("Difficulty must be 'easy', 'medium', 'hard', or 'extreme'")
        if not 10 <= self.auto_save_interval <= 300:
            raise ConfigurationError("Auto-save interval must be between 10 and 300 seconds")
        if self.typing_mode_default_difficulty not in ["easy", "medium", "hard", "extreme"]:
            raise ConfigurationError("Typing mode difficulty must be 'easy', 'medium', 'hard', or 'extreme'")

@dataclass
class AccessibilityConfig:
    """Accessibility-related configuration"""
    high_contrast: bool = False
    large_fonts: bool = False
    screen_reader_support: bool = False
    reduced_motion: bool = False
    color_blind_friendly: bool = False
    audio_cues_enabled: bool = True
    subtitle_mode: bool = False
    
    def validate(self):
        """Validate accessibility configuration"""
        # All boolean values, no specific validation needed beyond type checking
        pass

@dataclass
class DeveloperConfig:
    """Developer and debugging configuration"""
    debug_mode: bool = False
    log_level: str = "info"  # debug, info, warning, error
    performance_monitoring: bool = False
    collision_visualization: bool = False
    spatial_grid_visualization: bool = False
    frame_time_graph: bool = False
    memory_usage_display: bool = False
    
    def validate(self):
        """Validate developer configuration"""
        if self.log_level not in ["debug", "info", "warning", "error"]:
            raise ConfigurationError("Log level must be 'debug', 'info', 'warning', or 'error'")

@dataclass
class GameConfiguration:
    """Complete game configuration"""
    version: str = "1.0.0"
    config_version: int = 1
    audio: AudioConfig = field(default_factory=AudioConfig)
    graphics: GraphicsConfig = field(default_factory=GraphicsConfig)
    controls: ControlsConfig = field(default_factory=ControlsConfig)
    gameplay: GameplayConfig = field(default_factory=GameplayConfig)
    accessibility: AccessibilityConfig = field(default_factory=AccessibilityConfig)
    developer: DeveloperConfig = field(default_factory=DeveloperConfig)
    
    def validate(self):
        """Validate entire configuration"""
        self.audio.validate()
        self.graphics.validate()
        self.controls.validate()
        self.gameplay.validate()
        self.accessibility.validate()
        self.developer.validate()

class ConfigurationManager:
    """Manages game configuration with validation, persistence, and migration"""
    
    def __init__(self, config_file: str = "game_config.json", backup_count: int = 3):
        """
        Initialize configuration manager
        
        Args:
            config_file: Path to configuration file
            backup_count: Number of backup files to maintain
        """
        self.config_file = Path(config_file)
        self.backup_count = backup_count
        self.config = GameConfiguration()
        self._watchers = {}  # For change notifications
        
        # Create config directory if needed
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
    def load(self) -> bool:
        """
        Load configuration from file
        
        Returns:
            True if loaded successfully, False if using defaults
        """
        try:
            if not self.config_file.exists():
                print(f"Configuration file {self.config_file} not found, using defaults")
                self.save()  # Create default config file
                return False
                
            with open(self.config_file, 'r') as f:
                data = json.load(f)
                
            # Handle configuration migration if needed
            if self._needs_migration(data):
                print("Configuration needs migration, updating...")
                data = self._migrate_config(data)
                
            # Load configuration sections
            self._load_from_dict(data)
            
            # Validate loaded configuration
            self.config.validate()
            
            print(f"Configuration loaded successfully from {self.config_file}")
            return True
            
        except (FileNotFoundError, json.JSONDecodeError, ConfigurationError) as e:
            print(f"Error loading configuration: {e}")
            print("Using default configuration")
            self.config = GameConfiguration()  # Reset to defaults
            self.save()  # Save defaults
            return False
            
    def save(self) -> bool:
        """
        Save configuration to file
        
        Returns:
            True if saved successfully, False otherwise
        """
        try:
            # Validate before saving
            self.config.validate()
            
            # Create backup of existing config
            if self.config_file.exists():
                self._create_backup()
                
            # Save configuration
            config_dict = self._to_dict()
            with open(self.config_file, 'w') as f:
                json.dump(config_dict, f, indent=4, sort_keys=True)
                
            print(f"Configuration saved to {self.config_file}")
            return True
            
        except (ConfigurationError, IOError) as e:
            print(f"Error saving configuration: {e}")
            return False
            
    def get(self, section: Union[ConfigSection, str], key: Optional[str] = None) -> Any:
        """
        Get configuration value
        
        Args:
            section: Configuration section
            key: Specific key within section (if None, returns entire section)
            
        Returns:
            Configuration value or section
        """
        section_name = section.value if isinstance(section, ConfigSection) else section
        section_obj = getattr(self.config, section_name, None)
        
        if section_obj is None:
            raise ConfigurationError(f"Unknown configuration section: {section_name}")
            
        if key is None:
            return section_obj
        
        if not hasattr(section_obj, key):
            raise ConfigurationError(f"Unknown key '{key}' in section '{section_name}'")
            
        return getattr(section_obj, key)
        
    def set(self, section: Union[ConfigSection, str], key: str, value: Any) -> bool:
        """
        Set configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            value: New value
            
        Returns:
            True if set successfully, False otherwise
        """
        try:
            section_name = section.value if isinstance(section, ConfigSection) else section
            section_obj = getattr(self.config, section_name, None)
            
            if section_obj is None:
                raise ConfigurationError(f"Unknown configuration section: {section_name}")
                
            if not hasattr(section_obj, key):
                raise ConfigurationError(f"Unknown key '{key}' in section '{section_name}'")
                
            old_value = getattr(section_obj, key)
            setattr(section_obj, key, value)
            
            # Validate the change
            section_obj.validate()
            
            # Notify watchers if value changed
            if old_value != value:
                self._notify_watchers(section_name, key, old_value, value)
                
            return True
            
        except ConfigurationError as e:
            print(f"Error setting configuration: {e}")
            return False
            
    def watch(self, section: str, key: str, callback):
        """Register a callback for configuration changes"""
        watch_key = f"{section}.{key}"
        if watch_key not in self._watchers:
            self._watchers[watch_key] = []
        self._watchers[watch_key].append(callback)
        
    def reset_section(self, section: Union[ConfigSection, str]) -> bool:
        """Reset a configuration section to defaults"""
        try:
            section_name = section.value if isinstance(section, ConfigSection) else section
            
            # Create new default section
            if section_name == "audio":
                setattr(self.config, section_name, AudioConfig())
            elif section_name == "graphics":
                setattr(self.config, section_name, GraphicsConfig())
            elif section_name == "controls":
                setattr(self.config, section_name, ControlsConfig())
            elif section_name == "gameplay":
                setattr(self.config, section_name, GameplayConfig())
            elif section_name == "accessibility":
                setattr(self.config, section_name, AccessibilityConfig())
            elif section_name == "developer":
                setattr(self.config, section_name, DeveloperConfig())
            else:
                raise ConfigurationError(f"Unknown section: {section_name}")
                
            print(f"Reset {section_name} configuration to defaults")
            return True
            
        except ConfigurationError as e:
            print(f"Error resetting configuration: {e}")
            return False
            
    def export_config(self, export_file: str) -> bool:
        """Export configuration to a different file"""
        try:
            config_dict = self._to_dict()
            with open(export_file, 'w') as f:
                json.dump(config_dict, f, indent=4, sort_keys=True)
            print(f"Configuration exported to {export_file}")
            return True
        except IOError as e:
            print(f"Error exporting configuration: {e}")
            return False
            
    def import_config(self, import_file: str) -> bool:
        """Import configuration from a different file"""
        try:
            with open(import_file, 'r') as f:
                data = json.load(f)
                
            # Handle migration if needed
            if self._needs_migration(data):
                data = self._migrate_config(data)
                
            self._load_from_dict(data)
            self.config.validate()
            
            print(f"Configuration imported from {import_file}")
            return True
        except (FileNotFoundError, json.JSONDecodeError, ConfigurationError) as e:
            print(f"Error importing configuration: {e}")
            return False
            
    def _load_from_dict(self, data: dict):
        """Load configuration from dictionary"""
        # Load each section
        if "audio" in data:
            audio_data = data["audio"]
            self.config.audio = AudioConfig(**{k: v for k, v in audio_data.items() if hasattr(AudioConfig, k)})
            
        if "graphics" in data:
            graphics_data = data["graphics"] 
            self.config.graphics = GraphicsConfig(**{k: v for k, v in graphics_data.items() if hasattr(GraphicsConfig, k)})
            
        if "controls" in data:
            controls_data = data["controls"]
            self.config.controls = ControlsConfig(**{k: v for k, v in controls_data.items() if hasattr(ControlsConfig, k)})
            
        if "gameplay" in data:
            gameplay_data = data["gameplay"]
            self.config.gameplay = GameplayConfig(**{k: v for k, v in gameplay_data.items() if hasattr(GameplayConfig, k)})
            
        if "accessibility" in data:
            accessibility_data = data["accessibility"]
            self.config.accessibility = AccessibilityConfig(**{k: v for k, v in accessibility_data.items() if hasattr(AccessibilityConfig, k)})
            
        if "developer" in data:
            developer_data = data["developer"]
            self.config.developer = DeveloperConfig(**{k: v for k, v in developer_data.items() if hasattr(DeveloperConfig, k)})
            
        # Load metadata
        self.config.version = data.get("version", "1.0.0")
        self.config.config_version = data.get("config_version", 1)
        
    def _to_dict(self) -> dict:
        """Convert configuration to dictionary"""
        return {
            "version": self.config.version,
            "config_version": self.config.config_version,
            "audio": asdict(self.config.audio),
            "graphics": asdict(self.config.graphics),
            "controls": asdict(self.config.controls),
            "gameplay": asdict(self.config.gameplay),
            "accessibility": asdict(self.config.accessibility),
            "developer": asdict(self.config.developer)
        }
        
    def _needs_migration(self, data: dict) -> bool:
        """Check if configuration needs migration"""
        file_version = data.get("config_version", 0)
        current_version = self.config.config_version
        return file_version < current_version
        
    def _migrate_config(self, data: dict) -> dict:
        """Migrate old configuration format to current format"""
        file_version = data.get("config_version", 0)
        
        # Example migration from version 0 to 1
        if file_version == 0:
            # Migrate old flat structure to new sectioned structure
            migrated_data = {
                "version": "1.0.0",
                "config_version": 1,
                "audio": {
                    "master_volume": data.get("master_volume", 0.7),
                    "sfx_volume": data.get("sfx_volume", 0.8),
                    "music_volume": data.get("music_volume", 0.6),
                    "music_enabled": data.get("music_enabled", True),
                    "audio_quality": "high",
                    "audio_buffer_size": 1024
                },
                "graphics": {
                    "screen_width": 800,
                    "screen_height": 600,
                    "fullscreen": data.get("fullscreen", False),
                    "vsync": True,
                    "fps_limit": 60,
                    "particles_enabled": data.get("particles_enabled", True),
                    "particle_density": "medium",
                    "colorblind_mode": data.get("colorblind_mode", False),
                    "brightness": 1.0,
                    "contrast": 1.0,
                    "ui_scale": 1.0
                },
                "controls": {
                    "key_bindings": data.get("key_bindings", {}),
                    "mouse_sensitivity": 1.0,
                    "joystick_enabled": True,
                    "joystick_deadzone": 0.1
                },
                "gameplay": {
                    "difficulty": "medium",
                    "auto_save": True,
                    "auto_save_interval": 30,
                    "tutorial_enabled": data.get("tutorial_enabled", True),
                    "tutorial_completed": data.get("tutorial_completed", False),
                    "show_fps": False,
                    "show_debug_info": False,
                    "platform_generation_seed": None,
                    "typing_mode_default_difficulty": "medium"
                },
                "accessibility": {
                    "high_contrast": False,
                    "large_fonts": False,
                    "screen_reader_support": False,
                    "reduced_motion": False,
                    "color_blind_friendly": data.get("colorblind_mode", False),
                    "audio_cues_enabled": True,
                    "subtitle_mode": False
                },
                "developer": {
                    "debug_mode": False,
                    "log_level": "info",
                    "performance_monitoring": False,
                    "collision_visualization": False,
                    "spatial_grid_visualization": False,
                    "frame_time_graph": False,
                    "memory_usage_display": False
                }
            }
            return migrated_data
            
        return data
        
    def _create_backup(self):
        """Create backup of current configuration file"""
        try:
            backup_dir = self.config_file.parent / "config_backups"
            backup_dir.mkdir(exist_ok=True)
            
            # Create timestamped backup
            timestamp = str(int(time.time()))
            backup_file = backup_dir / f"{self.config_file.stem}_{timestamp}.json"
            
            # Copy current config to backup
            import shutil
            shutil.copy2(self.config_file, backup_file)
            
            # Clean up old backups
            self._cleanup_old_backups(backup_dir)
            
        except Exception as e:
            print(f"Warning: Could not create config backup: {e}")
            
    def _cleanup_old_backups(self, backup_dir: Path):
        """Remove old backup files, keeping only the most recent ones"""
        try:
            backup_files = list(backup_dir.glob(f"{self.config_file.stem}_*.json"))
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Remove excess backups
            for old_backup in backup_files[self.backup_count:]:
                old_backup.unlink()
                
        except Exception as e:
            print(f"Warning: Could not cleanup old backups: {e}")
            
    def _notify_watchers(self, section: str, key: str, old_value: Any, new_value: Any):
        """Notify registered watchers of configuration changes"""
        watch_key = f"{section}.{key}"
        if watch_key in self._watchers:
            for callback in self._watchers[watch_key]:
                try:
                    callback(section, key, old_value, new_value)
                except Exception as e:
                    print(f"Error in configuration watcher: {e}")
                    

# Global configuration instance
_config_manager: Optional[ConfigurationManager] = None

def get_config_manager() -> ConfigurationManager:
    """Get the global configuration manager instance"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigurationManager()
        _config_manager.load()
    return _config_manager

def get_config() -> GameConfiguration:
    """Get the current game configuration"""
    return get_config_manager().config