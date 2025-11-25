"""
Asset Management System for Doodle Jump

This module provides comprehensive asset loading, caching, and management for:
- Sound effects and music
- Images and textures  
- Fonts and typography
- Data files (JSON, etc.)
- Performance optimization with caching
- Error handling and fallbacks
- Memory management
"""

import pygame
import os
import json
from pathlib import Path
from typing import Dict, Any, Optional, Union, List, Callable
from enum import Enum
from dataclasses import dataclass
from abc import ABC, abstractmethod
import threading
import time

class AssetType(Enum):
    """Types of assets that can be managed"""
    SOUND = "sound"
    MUSIC = "music" 
    IMAGE = "image"
    FONT = "font"
    DATA = "data"
    
class AssetLoadState(Enum):
    """States of asset loading"""
    NOT_LOADED = "not_loaded"
    LOADING = "loading"
    LOADED = "loaded"
    ERROR = "error"

class AssetError(Exception):
    """Raised when asset-related errors occur"""
    pass

@dataclass
class AssetInfo:
    """Information about a managed asset"""
    asset_id: str
    asset_type: AssetType
    file_path: Path
    loaded_at: Optional[float] = None
    last_used: Optional[float] = None
    use_count: int = 0
    file_size: Optional[int] = None
    memory_size: Optional[int] = None
    load_state: AssetLoadState = AssetLoadState.NOT_LOADED
    error_message: Optional[str] = None

class AssetLoader(ABC):
    """Abstract base class for asset loaders"""
    
    @abstractmethod
    def can_load(self, file_path: Path) -> bool:
        """Check if this loader can handle the given file"""
        pass
        
    @abstractmethod
    def load(self, file_path: Path, **kwargs) -> Any:
        """Load the asset from file"""
        pass
        
    @abstractmethod
    def get_memory_size(self, asset: Any) -> int:
        """Get memory usage of the loaded asset"""
        pass
        
    @abstractmethod
    def unload(self, asset: Any):
        """Clean up the asset from memory"""
        pass

class SoundLoader(AssetLoader):
    """Loader for sound effects"""
    
    def __init__(self):
        self.supported_extensions = {'.wav', '.mp3', '.ogg'}
        
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
        
    def load(self, file_path: Path, **kwargs) -> pygame.mixer.Sound:
        try:
            sound = pygame.mixer.Sound(str(file_path))
            return sound
        except pygame.error as e:
            raise AssetError(f"Failed to load sound {file_path}: {e}")
            
    def get_memory_size(self, asset: pygame.mixer.Sound) -> int:
        # Estimate sound memory usage
        return asset.get_length() * 44100 * 2 * 2  # Rough estimate for 16-bit stereo
        
    def unload(self, asset: pygame.mixer.Sound):
        # pygame.mixer.Sound objects are automatically managed
        del asset

class MusicLoader(AssetLoader):
    """Loader for background music"""
    
    def __init__(self):
        self.supported_extensions = {'.mp3', '.ogg', '.wav', '.mid', '.midi'}
        
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
        
    def load(self, file_path: Path, **kwargs) -> str:
        # Music is loaded differently - we just return the path
        try:
            pygame.mixer.music.load(str(file_path))
            return str(file_path)  # Return path as the "asset"
        except pygame.error as e:
            raise AssetError(f"Failed to load music {file_path}: {e}")
            
    def get_memory_size(self, asset: str) -> int:
        # Music is streamed, so minimal memory usage
        return 1024  # Rough estimate for streaming buffer
        
    def unload(self, asset: str):
        pygame.mixer.music.stop()

class ImageLoader(AssetLoader):
    """Loader for images and textures"""
    
    def __init__(self):
        self.supported_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tga'}
        
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
        
    def load(self, file_path: Path, **kwargs) -> pygame.Surface:
        try:
            image = pygame.image.load(str(file_path))
            
            # Apply optional transformations
            if kwargs.get('convert_alpha', True):
                image = image.convert_alpha()
            elif kwargs.get('convert', False):
                image = image.convert()
                
            if 'scale' in kwargs:
                scale = kwargs['scale']
                if isinstance(scale, tuple):
                    image = pygame.transform.scale(image, scale)
                else:
                    width = int(image.get_width() * scale)
                    height = int(image.get_height() * scale)
                    image = pygame.transform.scale(image, (width, height))
                    
            return image
        except pygame.error as e:
            raise AssetError(f"Failed to load image {file_path}: {e}")
            
    def get_memory_size(self, asset: pygame.Surface) -> int:
        return asset.get_width() * asset.get_height() * asset.get_bytesperPixel()
        
    def unload(self, asset: pygame.Surface):
        del asset

class FontLoader(AssetLoader):
    """Loader for fonts"""
    
    def __init__(self):
        self.supported_extensions = {'.ttf', '.otf'}
        
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
        
    def load(self, file_path: Path, **kwargs) -> pygame.font.Font:
        try:
            size = kwargs.get('size', 24)
            font = pygame.font.Font(str(file_path), size)
            return font
        except pygame.error as e:
            raise AssetError(f"Failed to load font {file_path}: {e}")
            
    def get_memory_size(self, asset: pygame.font.Font) -> int:
        # Rough estimate based on font size
        return asset.get_height() * 256 * 4  # Estimate for character cache
        
    def unload(self, asset: pygame.font.Font):
        del asset

class DataLoader(AssetLoader):
    """Loader for data files (JSON, etc.)"""
    
    def __init__(self):
        self.supported_extensions = {'.json', '.txt', '.csv', '.xml'}
        
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
        
    def load(self, file_path: Path, **kwargs) -> Any:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() == '.json':
                    return json.load(f)
                else:
                    return f.read()
        except (IOError, json.JSONDecodeError) as e:
            raise AssetError(f"Failed to load data file {file_path}: {e}")
            
    def get_memory_size(self, asset: Any) -> int:
        if isinstance(asset, str):
            return len(asset.encode('utf-8'))
        else:
            return len(str(asset).encode('utf-8'))  # Rough estimate
            
    def unload(self, asset: Any):
        del asset

class AssetCache:
    """LRU cache for managing loaded assets"""
    
    def __init__(self, max_memory_mb: int = 100):
        """
        Initialize asset cache
        
        Args:
            max_memory_mb: Maximum memory usage in MB
        """
        self.max_memory_bytes = max_memory_mb * 1024 * 1024
        self.assets: Dict[str, Any] = {}
        self.asset_info: Dict[str, AssetInfo] = {}
        self._lock = threading.Lock()
        
    def get(self, asset_id: str) -> Optional[Any]:
        """Get asset from cache"""
        with self._lock:
            if asset_id in self.assets:
                # Update last used time
                self.asset_info[asset_id].last_used = time.time()
                self.asset_info[asset_id].use_count += 1
                return self.assets[asset_id]
            return None
            
    def put(self, asset_id: str, asset: Any, asset_info: AssetInfo):
        """Put asset in cache, evicting old assets if necessary"""
        with self._lock:
            # Remove old version if exists
            if asset_id in self.assets:
                self.remove(asset_id)
                
            # Add new asset
            self.assets[asset_id] = asset
            self.asset_info[asset_id] = asset_info
            asset_info.last_used = time.time()
            asset_info.use_count += 1
            
            # Evict old assets if over memory limit
            self._evict_if_needed()
            
    def remove(self, asset_id: str) -> bool:
        """Remove asset from cache"""
        with self._lock:
            if asset_id in self.assets:
                del self.assets[asset_id]
                del self.asset_info[asset_id]
                return True
            return False
            
    def clear(self):
        """Clear all cached assets"""
        with self._lock:
            self.assets.clear()
            self.asset_info.clear()
            
    def get_memory_usage(self) -> int:
        """Get total memory usage in bytes"""
        with self._lock:
            return sum(info.memory_size or 0 for info in self.asset_info.values())
            
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            total_memory = self.get_memory_usage()
            asset_count = len(self.assets)
            
            return {
                'asset_count': asset_count,
                'memory_usage_mb': total_memory / (1024 * 1024),
                'memory_limit_mb': self.max_memory_bytes / (1024 * 1024),
                'memory_usage_percent': (total_memory / self.max_memory_bytes) * 100 if self.max_memory_bytes > 0 else 0,
                'assets': list(self.asset_info.keys())
            }
            
    def _evict_if_needed(self):
        """Evict least recently used assets if over memory limit"""
        current_memory = self.get_memory_usage()
        
        if current_memory <= self.max_memory_bytes:
            return
            
        # Sort by last used time (oldest first)
        assets_by_age = sorted(
            self.asset_info.items(),
            key=lambda x: x[1].last_used or 0
        )
        
        # Evict oldest assets until under limit
        for asset_id, _ in assets_by_age:
            if self.get_memory_usage() <= self.max_memory_bytes:
                break
            self.remove(asset_id)

class AssetManager:
    """Comprehensive asset management system"""
    
    def __init__(self, base_path: str = ".", cache_size_mb: int = 100):
        """
        Initialize asset manager
        
        Args:
            base_path: Base directory for asset loading
            cache_size_mb: Maximum cache size in megabytes
        """
        self.base_path = Path(base_path)
        self.cache = AssetCache(cache_size_mb)
        self.loaders: List[AssetLoader] = []
        self.asset_registry: Dict[str, AssetInfo] = {}
        self.fallback_assets: Dict[AssetType, Any] = {}
        self._load_callbacks: Dict[str, List[Callable]] = {}
        self._lock = threading.Lock()
        
        # Initialize default loaders
        self._init_default_loaders()
        
        # Create default fallback assets
        self._create_fallback_assets()
        
    def _init_default_loaders(self):
        """Initialize default asset loaders"""
        self.loaders = [
            SoundLoader(),
            MusicLoader(), 
            ImageLoader(),
            FontLoader(),
            DataLoader()
        ]
        
    def _create_fallback_assets(self):
        """Create fallback assets for when loading fails"""
        try:
            # Create fallback sound (silence)
            fallback_sound = pygame.mixer.Sound(buffer=bytes(1024))  # 1KB of silence
            self.fallback_assets[AssetType.SOUND] = fallback_sound
            
            # Create fallback image (solid color)
            fallback_image = pygame.Surface((64, 64))
            fallback_image.fill((255, 0, 255))  # Magenta to indicate missing asset
            self.fallback_assets[AssetType.IMAGE] = fallback_image
            
            # Create fallback font (system default)
            try:
                fallback_font = pygame.font.Font(None, 24)
                self.fallback_assets[AssetType.FONT] = fallback_font
            except:
                pass  # System font might not be available
                
        except Exception as e:
            print(f"Warning: Could not create all fallback assets: {e}")
            
    def register_asset(self, asset_id: str, file_path: Union[str, Path], asset_type: AssetType) -> bool:
        """
        Register an asset for management
        
        Args:
            asset_id: Unique identifier for the asset
            file_path: Path to the asset file
            asset_type: Type of asset
            
        Returns:
            True if registered successfully, False otherwise
        """
        try:
            full_path = self.base_path / file_path if isinstance(file_path, str) else file_path
            
            # Check if file exists
            if not full_path.exists():
                print(f"Warning: Asset file not found: {full_path}")
                return False
                
            # Get file size
            file_size = full_path.stat().st_size
            
            # Create asset info
            asset_info = AssetInfo(
                asset_id=asset_id,
                asset_type=asset_type,
                file_path=full_path,
                file_size=file_size
            )
            
            with self._lock:
                self.asset_registry[asset_id] = asset_info
                
            print(f"Registered asset: {asset_id} -> {full_path}")
            return True
            
        except Exception as e:
            print(f"Error registering asset {asset_id}: {e}")
            return False
            
    def load_asset(self, asset_id: str, **kwargs) -> Any:
        """
        Load an asset by ID
        
        Args:
            asset_id: Asset identifier
            **kwargs: Additional loading parameters
            
        Returns:
            Loaded asset or fallback asset
        """
        # Check cache first
        cached_asset = self.cache.get(asset_id)
        if cached_asset is not None:
            return cached_asset
            
        # Get asset info
        with self._lock:
            asset_info = self.asset_registry.get(asset_id)
            
        if asset_info is None:
            print(f"Warning: Unknown asset ID: {asset_id}")
            return self._get_fallback_asset(AssetType.IMAGE)  # Default fallback
            
        # Update load state
        asset_info.load_state = AssetLoadState.LOADING
        
        try:
            # Find appropriate loader
            loader = self._find_loader(asset_info.file_path)
            if loader is None:
                raise AssetError(f"No loader available for {asset_info.file_path}")
                
            # Load the asset
            asset = loader.load(asset_info.file_path, **kwargs)
            
            # Update asset info
            asset_info.loaded_at = time.time()
            asset_info.memory_size = loader.get_memory_size(asset)
            asset_info.load_state = AssetLoadState.LOADED
            asset_info.error_message = None
            
            # Cache the asset
            self.cache.put(asset_id, asset, asset_info)
            
            # Notify callbacks
            self._notify_load_callbacks(asset_id, True, asset)
            
            print(f"Loaded asset: {asset_id}")
            return asset
            
        except Exception as e:
            print(f"Error loading asset {asset_id}: {e}")
            asset_info.load_state = AssetLoadState.ERROR
            asset_info.error_message = str(e)
            
            # Notify callbacks
            self._notify_load_callbacks(asset_id, False, None)
            
            # Return fallback asset
            return self._get_fallback_asset(asset_info.asset_type)
            
    def unload_asset(self, asset_id: str) -> bool:
        """
        Unload an asset from memory
        
        Args:
            asset_id: Asset identifier
            
        Returns:
            True if unloaded successfully, False otherwise
        """
        return self.cache.remove(asset_id)
        
    def preload_assets(self, asset_ids: List[str], callback: Optional[Callable] = None):
        """
        Preload multiple assets (can be done in background)
        
        Args:
            asset_ids: List of asset IDs to preload
            callback: Optional callback for progress updates
        """
        def preload_worker():
            total_assets = len(asset_ids)
            loaded_count = 0
            
            for asset_id in asset_ids:
                try:
                    self.load_asset(asset_id)
                    loaded_count += 1
                    if callback:
                        callback(loaded_count, total_assets, asset_id, True)
                except Exception as e:
                    print(f"Failed to preload asset {asset_id}: {e}")
                    if callback:
                        callback(loaded_count, total_assets, asset_id, False)
                        
        # Run preloading in background thread
        thread = threading.Thread(target=preload_worker, daemon=True)
        thread.start()
        
    def get_asset_info(self, asset_id: str) -> Optional[AssetInfo]:
        """Get information about a registered asset"""
        with self._lock:
            return self.asset_registry.get(asset_id)
            
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return self.cache.get_cache_stats()
        
    def register_load_callback(self, asset_id: str, callback: Callable):
        """Register callback for asset load completion"""
        if asset_id not in self._load_callbacks:
            self._load_callbacks[asset_id] = []
        self._load_callbacks[asset_id].append(callback)
        
    def clear_cache(self):
        """Clear all cached assets"""
        self.cache.clear()
        
    def register_directory(self, directory: Union[str, Path], recursive: bool = True, 
                          asset_type: Optional[AssetType] = None) -> int:
        """
        Register all assets in a directory
        
        Args:
            directory: Directory path to scan
            recursive: Whether to scan subdirectories
            asset_type: Optional asset type filter
            
        Returns:
            Number of assets registered
        """
        dir_path = self.base_path / directory if isinstance(directory, str) else directory
        
        if not dir_path.exists() or not dir_path.is_dir():
            print(f"Warning: Directory not found: {dir_path}")
            return 0
            
        registered_count = 0
        
        # Get file pattern based on recursive flag
        pattern = "**/*" if recursive else "*"
        
        for file_path in dir_path.glob(pattern):
            if not file_path.is_file():
                continue
                
            # Determine asset type from file extension
            detected_type = self._detect_asset_type(file_path)
            if asset_type is not None and detected_type != asset_type:
                continue
                
            if detected_type is not None:
                # Create asset ID from relative path
                relative_path = file_path.relative_to(self.base_path)
                asset_id = str(relative_path).replace('\\', '/').replace('.', '_')
                
                if self.register_asset(asset_id, file_path, detected_type):
                    registered_count += 1
                    
        print(f"Registered {registered_count} assets from {dir_path}")
        return registered_count
        
    def _find_loader(self, file_path: Path) -> Optional[AssetLoader]:
        """Find appropriate loader for a file"""
        for loader in self.loaders:
            if loader.can_load(file_path):
                return loader
        return None
        
    def _detect_asset_type(self, file_path: Path) -> Optional[AssetType]:
        """Detect asset type from file extension"""
        ext = file_path.suffix.lower()
        
        if ext in {'.wav', '.mp3', '.ogg'}:
            return AssetType.SOUND
        elif ext in {'.mp3', '.ogg', '.wav', '.mid', '.midi'}:
            return AssetType.MUSIC  # Could be sound or music - context dependent
        elif ext in {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tga'}:
            return AssetType.IMAGE
        elif ext in {'.ttf', '.otf'}:
            return AssetType.FONT
        elif ext in {'.json', '.txt', '.csv', '.xml'}:
            return AssetType.DATA
            
        return None
        
    def _get_fallback_asset(self, asset_type: AssetType) -> Any:
        """Get fallback asset for given type"""
        return self.fallback_assets.get(asset_type)
        
    def _notify_load_callbacks(self, asset_id: str, success: bool, asset: Any):
        """Notify registered callbacks of asset load completion"""
        if asset_id in self._load_callbacks:
            for callback in self._load_callbacks[asset_id]:
                try:
                    callback(asset_id, success, asset)
                except Exception as e:
                    print(f"Error in asset load callback: {e}")

# Convenience functions for common asset operations

def create_asset_manager(base_path: str = ".", cache_size_mb: int = 100) -> AssetManager:
    """Create and configure an asset manager"""
    return AssetManager(base_path, cache_size_mb)

def register_sound_directory(manager: AssetManager, sounds_dir: str = "sounds") -> int:
    """Register all sound files in a directory"""
    return manager.register_directory(sounds_dir, recursive=True, asset_type=AssetType.SOUND)

def register_image_directory(manager: AssetManager, images_dir: str = "images") -> int:
    """Register all image files in a directory"""  
    return manager.register_directory(images_dir, recursive=True, asset_type=AssetType.IMAGE)

def register_font_directory(manager: AssetManager, fonts_dir: str = "fonts") -> int:
    """Register all font files in a directory"""
    return manager.register_directory(fonts_dir, recursive=True, asset_type=AssetType.FONT)

# Global asset manager instance
_asset_manager: Optional[AssetManager] = None

def get_asset_manager() -> AssetManager:
    """Get the global asset manager instance"""
    global _asset_manager
    if _asset_manager is None:
        _asset_manager = AssetManager()
        # Auto-register common directories
        try:
            register_sound_directory(_asset_manager)
            register_image_directory(_asset_manager)
            register_font_directory(_asset_manager)
        except Exception as e:
            print(f"Warning: Could not auto-register asset directories: {e}")
    return _asset_manager

def load_asset(asset_id: str, **kwargs) -> Any:
    """Load asset using global asset manager"""
    return get_asset_manager().load_asset(asset_id, **kwargs)

def register_asset(asset_id: str, file_path: Union[str, Path], asset_type: AssetType) -> bool:
    """Register asset using global asset manager"""
    return get_asset_manager().register_asset(asset_id, file_path, asset_type)