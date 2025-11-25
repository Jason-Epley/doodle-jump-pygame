"""
Doodle Jump - Pygame Implementation
"""

# Imports
import pygame
import time
import random
import math
# Imports
from enum import Enum
from collections import deque
# Only import available constants
from constants import SCREEN_WIDTH, SCREEN_HEIGHT

# Define missing constants here
# Timing and color constants
FPS = 60
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
# Physics constants
JUMP_POWER = -25
GRAVITY = 0.3
DOODLER_SPEED = 6
# Color constants
BROWN = (139, 69, 19)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
ORANGE = (255, 165, 0)
LIGHT_BLUE = (173, 216, 230)
PURPLE = (128, 0, 128)
WHITE = (255, 255, 255)
PINK = (255, 192, 203)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)

# Colorblind-friendly color constants
CB_GREEN = (0, 100, 0)
CB_BLUE = (0, 0, 150)
CB_RED = (200, 0, 0)
CB_YELLOW = (200, 200, 0)
CB_BROWN = (120, 60, 20)
CB_LIGHT_BLUE = (100, 200, 255)
CB_DARK_GREEN = (0, 100, 0)
CB_ORANGE = (255, 140, 0)
CB_PURPLE = (100, 0, 100)

# Additional color for UI
DARK_GREEN = (0, 100, 0)

# Utility imports for file operations
import os
import json
# ...other imports as needed...

# ...existing code...

class Game:
    # ...existing code...
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            # Handle reset confirmation timer (in all game states)
            if self.reset_confirmation_active and self.reset_confirmation_timer > 0:
                self.reset_confirmation_timer -= 1
                if self.reset_confirmation_timer <= 0:
                    self.reset_confirmation_active = False
            if self.game_state == GameState.PLAYING and not self.paused:
                # Update game objects
                self.all_sprites.update()
                # Increment frame counter for grace-period logic
                if hasattr(self, 'frames_since_start'):
                    self.frames_since_start += 1
                # Update bounce cooldown to prevent infinite loops
                if self.bounce_cooldown > 0:
                    self.bounce_cooldown -= 1
                    if self.bounce_cooldown == 0:
                        self.last_bounce_platform = None
                # Update sprite tracking for dirty rectangle system (before movement)
                self.update_sprite_tracking()
                # Ensure background music keeps playing (check every few seconds)
                self.check_music_playback()
                # Optimize platform management for performance
                platform_stats = self.optimize_platforms()
                # Aggressive sprite cleanup for all object types
                sprite_stats = self.aggressive_sprite_cleanup()
                # Update spatial grid for efficient collision detection (only when needed)
                if sprite_stats.get('cleanup_triggered', False) or platform_stats.get('cleanup_triggered', False):
                    self.update_spatial_grid()
                # Throttled spatial structure update for performance
                self.update_spatial_structures()
                self.handle_collisions()
                typing_result = self.handle_typing_challenge()
                if typing_result == "game_over":
                    # Typing mode game over - trigger game over state
                    if self.game_start_time:
                        duration = time.time() - self.game_start_time
                        # record_game_end expects (score, duration, game_mode)
                        self.statistics.record_game_end(self.score, duration, self.game_mode)
                    # Check for new high score before transitioning to game over
                    self.new_high_score = self.add_high_score(self.score, self.game_mode)
                    if self.new_high_score:
                        self.celebration_timer = 180  # 3 seconds at 60 FPS
                        self.statistics.record_achievement("new_high_score", self.score)
                    # Save statistics
                    self.save_statistics()
                    self.game_state = GameState.GAME_OVER
                    # Do not return; continue loop to show game over screen
                self.update_camera()
                self.check_game_over()
                # Update tutorial system
                if self.settings.get("tutorial_enabled", True):
                    self.tutorial.update()
                # Update visual effects with optimized teleport effects management
                teleport_stats = self.optimize_teleport_effects()
                self.particle_system.update()
                # Monitor particle system performance and auto-adjust if needed
                self._monitor_particle_performance()
                # Adaptive performance monitoring and optimization
                self._monitor_and_adapt_performance()
            # Always update screenshot timer if active
            if self.screenshot_timer > 0:
                self.screenshot_timer -= 1
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()
class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    INSTRUCTIONS = "instructions"
    STATISTICS = "statistics"
    SETTINGS = "settings"
    PLAY_GAME_SELECT = "play_game_select"
    DIFFICULTY_SELECT = "difficulty_select"

class GameMode(Enum):
    NORMAL = "normal"
    HARD = "hard"
    TYPING = "typing"

class TypingDifficulty(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXTREME = "extreme"

class PlatformType(Enum):
    STATIC = "static"
    MOVING = "moving"
    BREAKABLE = "breakable"
    SPRING = "spring"
    JETPACK = "jetpack"
    ICE = "ice"
    CONVEYOR = "conveyor"
    PORTAL = "portal"
    DISAPPEARING = "disappearing"

class PowerupType(Enum):
    ROCKET = "rocket"
    MAGNET = "magnet"
    SHIELD = "shield"
    TIME_SLOW = "time_slow"

class TutorialStep(Enum):
    WELCOME = "welcome"
    BASIC_MOVEMENT = "basic_movement"
    JUMPING = "jumping"
    PLATFORMS = "platforms"
    POWERUPS = "powerups"
    SCORING = "scoring"
    COMPLETED = "completed"

# ============================================================================
# TUTORIAL AND HELP SYSTEM
# ============================================================================

class Tutorial:
    """Interactive tutorial system for new players"""
    
    def __init__(self, game):
        self.game = game
        self.active = False
        self.current_step = TutorialStep.WELCOME
        self.step_timer = 0
        self.step_completed = False
        self.overlay_alpha = 0
        self.target_alpha = 200
        
        # Tutorial progress tracking
        self.has_moved_left = False
        self.has_moved_right = False
        self.has_jumped = False
        self.has_collected_powerup = False
        self.score_reached = False
        
        # Tutorial text and instructions
        self.tutorial_steps = {
            TutorialStep.WELCOME: {
                "title": "Welcome to Doodle Jump!",
                "text": "Let's learn the basics. Press SPACE to continue.",
                "instruction": "Press SPACE to start the tutorial",
                "condition": lambda: False  # Manual progression
            },
            TutorialStep.BASIC_MOVEMENT: {
                "title": "Movement Controls",
                "text": "Use LEFT/RIGHT arrows or A/D keys to move horizontally.\nTry moving both directions!",
                "instruction": "Move left and right to continue",
                "condition": lambda: self.has_moved_left and self.has_moved_right
            },
            TutorialStep.JUMPING: {
                "title": "Jumping & Physics",
                "text": "Your doodler jumps automatically when landing on platforms.\nHigher jumps let you reach higher platforms!",
                "instruction": "Land on a few platforms to continue",
                "condition": lambda: self.has_jumped
            },
            TutorialStep.PLATFORMS: {
                "title": "Platform Types",
                "text": "Brown = Normal, Blue = Moving, Red springs = Super jump!\nAvoid broken platforms - they disappear!",
                "instruction": "Try different platform types",
                "condition": lambda: self.step_timer > 300  # Time-based
            },
            TutorialStep.POWERUPS: {
                "title": "Powerups",
                "text": "Collect powerups for special abilities:\n🛡️ Shield, 🧲 Magnet, ⏰ Time Slow, 🚀 Jetpack",
                "instruction": "Collect a powerup or wait to continue",
                "condition": lambda: self.has_collected_powerup or self.step_timer > 600
            },
            TutorialStep.SCORING: {
                "title": "Scoring System",
                "text": "Score points by reaching higher altitudes!\nTry to reach score 100 to complete the tutorial.",
                "instruction": "Reach score 100 to finish",
                "condition": lambda: self.game.score >= 100
            },
            TutorialStep.COMPLETED: {
                "title": "Tutorial Complete!",
                "text": "Great job! You're ready to play Doodle Jump.\nPress ESC to return to menu or keep playing!",
                "instruction": "Tutorial finished - enjoy the game!",
                "condition": lambda: True
            }
        }
    
    def start(self):
        """Start the tutorial"""
        self.active = True
        self.current_step = TutorialStep.WELCOME
        self.step_timer = 0
        self.step_completed = False
        self.reset_progress()
        
    def stop(self):
        """Stop the tutorial"""
        self.active = False
        # Mark tutorial as completed if we reached the end
        if self.current_step == TutorialStep.COMPLETED or self.current_step == TutorialStep.SCORING:
            self.game.settings["tutorial_completed"] = True
            self.game.save_settings()
        
    def reset_progress(self):
        """Reset tutorial progress tracking"""
        self.has_moved_left = False
        self.has_moved_right = False
        self.has_jumped = False
        self.has_collected_powerup = False
        self.score_reached = False
        
    def update(self):
        """Update tutorial state"""
        if not self.active:
            return
            
        self.step_timer += 1
        
        # Fade in overlay
        if self.overlay_alpha < self.target_alpha:
            self.overlay_alpha = min(self.target_alpha, self.overlay_alpha + 5)
        
        # Track player actions for tutorial progression
        if self.game.is_key_pressed("move_left"):
            self.has_moved_left = True
        if self.game.is_key_pressed("move_right"):
            self.has_moved_right = True
            
        # Check if current step is completed
        if not self.step_completed and self.current_step != TutorialStep.WELCOME:
            step_info = self.tutorial_steps[self.current_step]
            if step_info["condition"]():
                self.step_completed = True
                # Auto-advance after a brief delay
                if self.step_timer % 120 == 0:  # 2 seconds delay
                    self.advance_step()
                
    def handle_key(self, key):
        """Handle key presses during tutorial"""
        if not self.active:
            return False
            
        # Manual progression for welcome step
        if (self.current_step == TutorialStep.WELCOME and 
            self.game.is_key_for_action(key, "menu_select")):
            self.advance_step()
            return True
            
        # ESC to exit tutorial
        if self.game.is_key_for_action(key, "menu_back"):
            self.stop()
            self.game.game_state = GameState.MENU
            return True
            
        return False
    
    def advance_step(self):
        """Advance to next tutorial step"""
        if not self.step_completed and self.current_step != TutorialStep.WELCOME:
            return
            
        # Move to next step
        steps = list(TutorialStep)
        current_index = steps.index(self.current_step)
        
        if current_index < len(steps) - 1:
            self.current_step = steps[current_index + 1]
            self.step_timer = 0
            self.step_completed = False
        else:
            # Tutorial completed
            self.stop()
            
    def on_platform_landed(self):
        """Called when player lands on a platform"""
        self.has_jumped = True
        
    def on_powerup_collected(self):
        """Called when player collects a powerup"""
        self.has_collected_powerup = True
        
    def draw(self, screen):
        """Draw tutorial overlay"""
        if not self.active:
            return
            
        # No full-screen overlay - keep game visible
        
        # Tutorial box with semi-transparent background
        box_width = 600
        box_height = 200
        box_x = (SCREEN_WIDTH - box_width) // 2
        box_y = 50  # Position at top of screen with some padding
        
        # Create semi-transparent box background
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        box_surface = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
        box_surface.fill((255, 255, 255, 220))  # White with 220/255 opacity
        screen.blit(box_surface, (box_x, box_y))
        
        # Draw border
        pygame.draw.rect(screen, (0, 0, 0), box_rect, 3, border_radius=15)
        
        # Get current step info
        step_info = self.tutorial_steps[self.current_step]
        
        # Title
        title_font = pygame.font.Font(None, 36)
        title_text = title_font.render(step_info["title"], True, (0, 100, 200))
        title_rect = title_text.get_rect()
        title_rect.centerx = box_x + box_width // 2
        title_rect.y = box_y + 15
        screen.blit(title_text, title_rect)
        
        # Main text
        text_font = pygame.font.Font(None, 24)
        text_lines = step_info["text"].split('\n')
        y_offset = 60
        
        for line in text_lines:
            text_surface = text_font.render(line, True, (0, 0, 0))
            text_rect = text_surface.get_rect()
            text_rect.centerx = box_x + box_width // 2
            text_rect.y = box_y + y_offset
            screen.blit(text_surface, text_rect)
            y_offset += 25
        
        # Instruction
        instruction_font = pygame.font.Font(None, 20)
        instruction_text = instruction_font.render(step_info["instruction"], True, (100, 100, 100))
        instruction_rect = instruction_text.get_rect()
        instruction_rect.centerx = box_x + box_width // 2
        instruction_rect.y = box_y + box_height - 35
        screen.blit(instruction_text, instruction_rect)
        
        # Progress indicator
        if self.step_completed or step_info["condition"]():
            checkmark = "✓ Step Complete - Moving to next..."
            check_text = instruction_font.render(checkmark, True, self.game.get_color('WARNING_TEXT'))
            check_rect = check_text.get_rect()
            check_rect.centerx = box_x + box_width // 2
            check_rect.y = box_y + box_height - 15
            screen.blit(check_text, check_rect)
            
            # Auto-advance after a brief delay
            if self.step_completed and self.step_timer % 120 == 0:  # 2 seconds delay
                self.advance_step()

# ============================================================================
# PERFORMANCE AND OPTIMIZATION CLASSES
# ============================================================================

class SpatialGrid:
    """Spatial partitioning system for efficient collision detection"""
    
    def __init__(self, width, height, cell_size):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = (width + cell_size - 1) // cell_size
        self.rows = (height + cell_size - 1) // cell_size
        self.grid = {}
        
    def clear(self):
        """Clear all objects from the grid"""
        self.grid.clear()
    
    def _get_cell_coords(self, x, y):
        """Get grid cell coordinates for a position"""
        col = max(0, min(self.cols - 1, int(x // self.cell_size)))
        row = max(0, min(self.rows - 1, int(y // self.cell_size)))
        return col, row
    
    def insert(self, obj, rect):
        """Insert an object into the grid based on its rectangle"""
        # Get all cells the rectangle overlaps
        left_col, top_row = self._get_cell_coords(rect.left, rect.top)
        right_col, bottom_row = self._get_cell_coords(rect.right, rect.bottom)
        
        for row in range(top_row, bottom_row + 1):
            for col in range(left_col, right_col + 1):
                cell_key = (col, row)
                if cell_key not in self.grid:
                    self.grid[cell_key] = []
                self.grid[cell_key].append(obj)
    
    def query_rect(self, rect):
        """Get all objects that might collide with the given rectangle"""
        objects = set()
        left_col, top_row = self._get_cell_coords(rect.left, rect.top)
        right_col, bottom_row = self._get_cell_coords(rect.right, rect.bottom)
        
        for row in range(top_row, bottom_row + 1):
            for col in range(left_col, right_col + 1):
                cell_key = (col, row)
                if cell_key in self.grid:
                    objects.update(self.grid[cell_key])
        
        return list(objects)
    
    def query_circle(self, center_x, center_y, radius):
        """Get all objects within a circular area"""
        objects = set()
        # Create a bounding rectangle for the circle
        left = center_x - radius
        top = center_y - radius
        right = center_x + radius
        bottom = center_y + radius
        
        left_col, top_row = self._get_cell_coords(left, top)
        right_col, bottom_row = self._get_cell_coords(right, bottom)
        
        for row in range(top_row, bottom_row + 1):
            for col in range(left_col, right_col + 1):
                cell_key = (col, row)
                if cell_key in self.grid:
                    objects.update(self.grid[cell_key])
                    
        return list(objects)
    
    def query_point(self, x, y):
        """Get all objects in the cell containing the given point"""
        col, row = self._get_cell_coords(x, y)
        cell_key = (col, row)
        return self.grid.get(cell_key, [])
    
    def remove_object(self, obj):
        """Remove an object from all cells it might be in"""
        cells_to_remove = []
        for cell_key, objects in self.grid.items():
            if obj in objects:
                objects.remove(obj)
                if not objects:  # If cell is empty, mark for removal
                    cells_to_remove.append(cell_key)
        
        # Remove empty cells
        for cell_key in cells_to_remove:
            del self.grid[cell_key]
    
    def get_stats(self):
        """Get spatial grid statistics for monitoring"""
        total_objects = sum(len(objects) for objects in self.grid.values())
        return {
            'active_cells': len(self.grid),
            'total_objects': total_objects,
            'average_objects_per_cell': total_objects / len(self.grid) if self.grid else 0,
            'max_objects_in_cell': max((len(objects) for objects in self.grid.values()), default=0)
        }

class QuadTree:
    """QuadTree implementation for hierarchical spatial partitioning"""
    
    def __init__(self, bounds, max_objects=10, max_depth=5, depth=0):
        """
        Initialize QuadTree
        bounds: pygame.Rect defining the boundary
        max_objects: Maximum objects per node before splitting
        max_depth: Maximum tree depth
        depth: Current depth in tree
        """
        self.bounds = bounds
        self.max_objects = max_objects
        self.max_depth = max_depth
        self.depth = depth
        self.objects = []
        self.children = []
        self.divided = False
    
    def subdivide(self):
        """Subdivide this node into 4 quadrants"""
        if self.divided:
            return
        
        x, y, w, h = self.bounds.x, self.bounds.y, self.bounds.width, self.bounds.height
        half_w, half_h = w // 2, h // 2
        
        # Create 4 child quadrants
        nw = pygame.Rect(x, y, half_w, half_h)
        ne = pygame.Rect(x + half_w, y, half_w, half_h)  
        sw = pygame.Rect(x, y + half_h, half_w, half_h)
        se = pygame.Rect(x + half_w, y + half_h, half_w, half_h)
        
        self.children = [
            QuadTree(nw, self.max_objects, self.max_depth, self.depth + 1),
            QuadTree(ne, self.max_objects, self.max_depth, self.depth + 1),
            QuadTree(sw, self.max_objects, self.max_depth, self.depth + 1),
            QuadTree(se, self.max_objects, self.max_depth, self.depth + 1)
        ]
        self.divided = True
    
    def insert(self, obj, rect):
        """Insert an object with its bounding rectangle"""
        if not self.bounds.colliderect(rect):
            return False
        
        if len(self.objects) < self.max_objects and not self.divided:
            self.objects.append((obj, rect))
            return True
        
        if not self.divided and self.depth < self.max_depth:
            self.subdivide()
            
            # Redistribute existing objects to children
            for existing_obj, existing_rect in self.objects:
                for child in self.children:
                    if child.insert(existing_obj, existing_rect):
                        break
            self.objects.clear()
        
        if self.divided:
            for child in self.children:
                if child.insert(obj, rect):
                    return True
        else:
            # Max depth reached, add to current node
            self.objects.append((obj, rect))
            return True
        
        return False
    
    def query_rect(self, rect):
        """Query objects that might intersect with the given rectangle"""
        objects = []
        
        if not self.bounds.colliderect(rect):
            return objects
        
        # Add objects from current node
        for obj, obj_rect in self.objects:
            if rect.colliderect(obj_rect):
                objects.append(obj)
        
        # Recursively query children
        if self.divided:
            for child in self.children:
                objects.extend(child.query_rect(rect))
        
        return objects
    
    def query_circle(self, center_x, center_y, radius):
        """Query objects within a circular area"""
        # Create bounding rectangle for circle
        rect = pygame.Rect(center_x - radius, center_y - radius, radius * 2, radius * 2)
        
        objects = []
        if not self.bounds.colliderect(rect):
            return objects
        
        # Check objects in current node
        for obj, obj_rect in self.objects:
            # Simple circle-rectangle intersection test
            closest_x = max(obj_rect.left, min(center_x, obj_rect.right))
            closest_y = max(obj_rect.top, min(center_y, obj_rect.bottom))
            
            distance_sq = (center_x - closest_x) ** 2 + (center_y - closest_y) ** 2
            if distance_sq <= radius ** 2:
                objects.append(obj)
        
        # Recursively query children
        if self.divided:
            for child in self.children:
                objects.extend(child.query_circle(center_x, center_y, radius))
        
        return objects
    
    def clear(self):
        """Clear all objects from the tree"""
        self.objects.clear()
        self.children.clear()
        self.divided = False
    
    def get_stats(self):
        """Get statistics about the tree structure"""
        stats = {
            'depth': self.depth,
            'objects_at_level': len(self.objects),
            'is_divided': self.divided,
            'total_objects': len(self.objects),
            'total_nodes': 1
        }
        
        if self.divided:
            for child in self.children:
                child_stats = child.get_stats()
                stats['total_objects'] += child_stats['total_objects']
                stats['total_nodes'] += child_stats['total_nodes']
        
        return stats

class SpatialHash:
    """Spatial hashing system for fast collision detection"""
    
    def __init__(self, cell_size=100):
        """
        Initialize spatial hash
        cell_size: Size of hash grid cells
        """
        self.cell_size = cell_size
        self.hash_table = {}
    
    def _hash_position(self, x, y):
        """Generate hash key for position"""
        return (int(x // self.cell_size), int(y // self.cell_size))
    
    def _get_cell_keys(self, rect):
        """Get all hash keys that a rectangle spans"""
        min_x = rect.left // self.cell_size
        max_x = rect.right // self.cell_size
        min_y = rect.top // self.cell_size  
        max_y = rect.bottom // self.cell_size
        
        keys = []
        for x in range(int(min_x), int(max_x) + 1):
            for y in range(int(min_y), int(max_y) + 1):
                keys.append((x, y))
        return keys
    
    def insert(self, obj, rect):
        """Insert object into spatial hash"""
        for key in self._get_cell_keys(rect):
            if key not in self.hash_table:
                self.hash_table[key] = []
            self.hash_table[key].append((obj, rect))
    
    def query_rect(self, rect):
        """Query objects that might intersect with rectangle"""
        objects = set()
        for key in self._get_cell_keys(rect):
            if key in self.hash_table:
                for obj, obj_rect in self.hash_table[key]:
                    if rect.colliderect(obj_rect):
                        objects.add(obj)
        return list(objects)
    
    def query_circle(self, center_x, center_y, radius):
        """Query objects within circular area"""
        # Get all cells the circle might touch
        min_x = (center_x - radius) // self.cell_size
        max_x = (center_x + radius) // self.cell_size
        min_y = (center_y - radius) // self.cell_size
        max_y = (center_y + radius) // self.cell_size
        
        objects = set()
        for x in range(int(min_x), int(max_x) + 1):
            for y in range(int(min_y), int(max_y) + 1):
                key = (x, y)
                if key in self.hash_table:
                    for obj, obj_rect in self.hash_table[key]:
                        # Check if object is within circle
                        closest_x = max(obj_rect.left, min(center_x, obj_rect.right))
                        closest_y = max(obj_rect.top, min(center_y, obj_rect.bottom))
                        
                        distance_sq = (center_x - closest_x) ** 2 + (center_y - closest_y) ** 2
                        if distance_sq <= radius ** 2:
                            objects.add(obj)
        
        return list(objects)
    
    def clear(self):
        """Clear all objects from hash table"""
        self.hash_table.clear()
    
    def remove_object(self, obj):
        """Remove specific object from hash table"""
        keys_to_clean = []
        for key, objects in self.hash_table.items():
            # Remove object from this cell
            objects[:] = [(o, r) for o, r in objects if o != obj]
            if not objects:  # Mark empty cells for cleanup
                keys_to_clean.append(key)
        
        # Remove empty cells
        for key in keys_to_clean:
            del self.hash_table[key]
    
    def get_stats(self):
        """Get statistics about the hash table"""
        total_objects = sum(len(objects) for objects in self.hash_table.values())
        return {
            'active_cells': len(self.hash_table),
            'total_objects': total_objects,
            'average_objects_per_cell': total_objects / len(self.hash_table) if self.hash_table else 0,
            'max_objects_in_cell': max((len(objects) for objects in self.hash_table.values()), default=0)
        }
        
        return list(objects)

class PlatformPool:
    """Object pool for platform reuse to reduce garbage collection"""
    
    def __init__(self):
        self.available_platforms = []
        self.active_platforms = []
        
    def get_platform(self, x, y, platform_type, game):
        """Get a platform from the pool or create a new one"""
        if self.available_platforms:
            platform = self.available_platforms.pop()
            # Reset platform properties
            platform.platform_type = platform_type
            platform.game = game
            platform.broken = getattr(platform, 'broken', False)
            # Ensure special flags are cleared unless explicitly set by caller after retrieval
            platform.is_starting_platform = False
            platform.starting_position_y = None
            platform.removal_safety_check = False
            
            # Recreate the platform's appearance for the new type
            platform._recreate_image(platform_type, game)
            
            # Set position AFTER recreating image to ensure it sticks
            platform.rect.x = x
            platform.rect.y = y
        else:
            platform = Platform(x, y, platform_type, game)
        
        self.active_platforms.append(platform)
        return platform
    
    def return_platform(self, platform):
        """Return a platform to the pool for reuse"""
        if platform in self.active_platforms:
            self.active_platforms.remove(platform)
            # Clean up any platform-specific state
            platform.broken = False
            platform.path_data_index = None  # Clear path data reference
            # Ensure starting-platform-specific flags don't leak into reused platforms
            if hasattr(platform, 'is_starting_platform'):
                platform.is_starting_platform = False
            if hasattr(platform, 'starting_position_y'):
                platform.starting_position_y = None
            if hasattr(platform, 'removal_safety_check'):
                platform.removal_safety_check = False
            if hasattr(platform, 'portal_partner'):
                platform.portal_partner = None
            if hasattr(platform, 'disappear_timer'):
                platform.disappear_timer = 0
                
            self.available_platforms.append(platform)
    
    def clear(self):
        """Clear all platforms from the pool"""
        self.available_platforms.clear()
        self.active_platforms.clear()
    
    def get_pool_stats(self):
        """Get platform pool statistics"""
        return {
            'available_platforms': len(self.available_platforms),
            'active_platforms': len(self.active_platforms),
            'total_pooled': len(self.available_platforms) + len(self.active_platforms)
        }

class PowerupPool:
    """Object pool for powerup reuse to reduce garbage collection"""
    
    def __init__(self):
        self.available_powerups = []
        self.active_powerups = []
        
    def get_powerup(self, x, y, powerup_type):
        """Get a powerup from the pool or create a new one"""
        if self.available_powerups:
            powerup = self.available_powerups.pop()
            # Reset powerup properties
            powerup.rect.centerx = x
            powerup.rect.centery = y
            powerup.powerup_type = powerup_type
            powerup.original_y = y
            powerup.float_offset = 0
            
            # Recreate the powerup's appearance for the new type
            powerup._create_image(powerup_type)
        else:
            # Create new powerup
            powerup = Powerup(x, y, powerup_type)
        
        self.active_powerups.append(powerup)
        return powerup
    
    def return_powerup(self, powerup):
        """Return a powerup to the pool for reuse"""
        if powerup in self.active_powerups:
            self.active_powerups.remove(powerup)
            self.available_powerups.append(powerup)
    
    def clear(self):
        """Clear all powerups from the pool"""
        self.available_powerups.clear()
        self.active_powerups.clear()
    
    def get_pool_stats(self):
        """Get powerup pool statistics"""
        return {
            'available_powerups': len(self.available_powerups),
            'active_powerups': len(self.active_powerups),
            'total_pooled': len(self.available_powerups) + len(self.active_powerups)
        }

class ParticlePool:
    """Object pool for particle reuse to reduce garbage collection"""
    
    def __init__(self, initial_size=100):
        self.available_particles = []
        self.active_particles = []
        
        # Pre-allocate particles
        for _ in range(initial_size):
            particle = Particle(0, 0, 0, 0, (255, 255, 255), 1, 1)
            self.available_particles.append(particle)
    
    def get_particle(self, x, y, vel_x, vel_y, color, size, lifetime, gravity=0.2):
        """Get a particle from the pool or create a new one"""
        if self.available_particles:
            particle = self.available_particles.pop()
            # Reset particle properties
            particle.x = x
            particle.y = y
            particle.vel_x = vel_x
            particle.vel_y = vel_y
            particle.color = color
            particle.size = size
            particle.lifetime = lifetime
            particle.max_lifetime = lifetime
            particle.gravity = gravity
        else:
            particle = Particle(x, y, vel_x, vel_y, color, size, lifetime, gravity)
        
        self.active_particles.append(particle)
        return particle
    
    def return_particle(self, particle):
        """Return a particle to the pool for reuse"""
        if particle in self.active_particles:
            self.active_particles.remove(particle)
            self.available_particles.append(particle)
    
    def return_particles(self, particles):
        """Return multiple particles to the pool efficiently"""
        for particle in particles:
            if particle in self.active_particles:
                self.active_particles.remove(particle)
                self.available_particles.append(particle)
    
    def clear(self):
        """Clear all particles from the pool"""
        self.available_particles.clear()
        self.active_particles.clear()
    
    def get_pool_stats(self):
        """Get particle pool statistics"""
        return {
            'available_particles': len(self.available_particles),
            'active_particles': len(self.active_particles),
            'total_pooled': len(self.available_particles) + len(self.active_particles)
        }

class ObjectPool:
    """Generic object pooling system for frequently used objects"""
    
    def __init__(self, object_factory, reset_func=None, initial_size=50):
        """
        Initialize object pool
        object_factory: Function to create new objects
        reset_func: Function to reset object state (optional)
        initial_size: Initial pool size
        """
        self.object_factory = object_factory
        self.reset_func = reset_func
        self.available_objects = []
        self.active_objects = {}  # Use dict with id as key for non-hashable objects
        self.total_created = 0
        self.total_reused = 0
        
        # Pre-allocate initial objects
        for _ in range(initial_size):
            obj = self.object_factory()
            self.available_objects.append(obj)
            self.total_created += 1
    
    def get_object(self):
        """Get an object from the pool"""
        if self.available_objects:
            obj = self.available_objects.pop()
            self.active_objects[id(obj)] = obj
            self.total_reused += 1
            return obj
        else:
            # Pool exhausted, create new object
            obj = self.object_factory()
            self.active_objects[id(obj)] = obj
            self.total_created += 1
            return obj
    
    def return_object(self, obj):
        """Return an object to the pool"""
        obj_id = id(obj)
        if obj_id in self.active_objects:
            del self.active_objects[obj_id]
            
            # Reset object state if reset function provided
            if self.reset_func:
                self.reset_func(obj)
            
            self.available_objects.append(obj)
            return True
        return False
    
    def return_multiple_objects(self, objects):
        """Return multiple objects to the pool efficiently"""
        for obj in objects:
            self.return_object(obj)
    
    def clear_pool(self):
        """Clear the entire pool"""
        self.available_objects.clear()
        self.active_objects.clear()
    
    def get_stats(self):
        """Get pool statistics"""
        return {
            'available_objects': len(self.available_objects),
            'active_objects': len(self.active_objects),
            'total_created': self.total_created,
            'total_reused': self.total_reused,
            'reuse_ratio': self.total_reused / max(self.total_created, 1),
            'pool_efficiency': len(self.available_objects) / (len(self.available_objects) + len(self.active_objects)) if (len(self.available_objects) + len(self.active_objects)) > 0 else 0
        }

class RectPool:
    """Specialized pool for pygame.Rect objects"""
    
    def __init__(self, initial_size=100):
        """Initialize rect pool with pre-allocated rectangles"""
        self.available_rects = []
        self.active_rects = {}  # Use dict with id as key since Rect is unhashable
        self.total_created = 0
        self.total_reused = 0
        
        # Pre-allocate rect objects
        for _ in range(initial_size):
            rect = pygame.Rect(0, 0, 0, 0)
            self.available_rects.append(rect)
            self.total_created += 1
    
    def get_rect(self, x=0, y=0, width=0, height=0):
        """Get a rect from the pool with specified dimensions"""
        if self.available_rects:
            rect = self.available_rects.pop()
            rect.x = x
            rect.y = y
            rect.width = width
            rect.height = height
            self.active_rects[id(rect)] = rect
            self.total_reused += 1
            return rect
        else:
            # Pool exhausted, create new rect
            rect = pygame.Rect(x, y, width, height)
            self.active_rects[id(rect)] = rect
            self.total_created += 1
            return rect
    
    def get_rect_from_rect(self, source_rect):
        """Get a rect from pool and copy dimensions from another rect"""
        rect = self.get_rect()
        rect.x = source_rect.x
        rect.y = source_rect.y
        rect.width = source_rect.width
        rect.height = source_rect.height
        return rect
    
    def return_rect(self, rect):
        """Return a rect to the pool"""
        rect_id = id(rect)
        if rect_id in self.active_rects:
            del self.active_rects[rect_id]
            # Reset rect to zero state
            rect.x = rect.y = rect.width = rect.height = 0
            self.available_rects.append(rect)
            return True
        return False
    
    def return_multiple_rects(self, rects):
        """Return multiple rects to the pool efficiently"""
        for rect in rects:
            self.return_rect(rect)
    
    def get_temp_rect(self, x=0, y=0, width=0, height=0):
        """Get a temporary rect for short-term use (auto-returned)"""
        return TempRect(self, x, y, width, height)
    
    def clear_pool(self):
        """Clear the entire rect pool"""
        self.available_rects.clear()
        self.active_rects.clear()
    
    def get_stats(self):
        """Get rect pool statistics"""
        return {
            'available_rects': len(self.available_rects),
            'active_rects': len(self.active_rects),
            'total_created': self.total_created,
            'total_reused': self.total_reused,
            'reuse_ratio': self.total_reused / max(self.total_created, 1),
            'memory_saved_mb': (self.total_reused * 32) / (1024 * 1024)  # Estimate memory saved
        }

class TempRect:
    """Temporary rect wrapper that auto-returns to pool when done"""
    
    def __init__(self, pool, x, y, width, height):
        self.pool = pool
        self.rect = pool.get_rect(x, y, width, height)
        self._returned = False
    
    def __getattr__(self, name):
        """Delegate all attribute access to the wrapped rect"""
        return getattr(self.rect, name)
    
    def __setattr__(self, name, value):
        """Delegate attribute setting to wrapped rect (except pool attributes)"""
        if name in ('pool', 'rect', '_returned'):
            super().__setattr__(name, value)
        else:
            setattr(self.rect, name, value)
    
    def __del__(self):
        """Auto-return rect to pool when object is destroyed"""
        self.return_to_pool()
    
    def return_to_pool(self):
        """Manually return rect to pool"""
        if not self._returned and hasattr(self, 'pool') and hasattr(self, 'rect'):
            self.pool.return_rect(self.rect)
            self._returned = True

class Vector2Pool:
    """Pool for 2D vector objects (as tuples for performance)"""
    
    def __init__(self, initial_size=50):
        """Initialize vector pool"""
        self.available_vectors = []
        self.active_vectors = set()
        self.total_created = 0
        self.total_reused = 0
        
        # Pre-allocate vector objects (as mutable lists for reuse)
        for _ in range(initial_size):
            vector = [0.0, 0.0]  # Mutable vector [x, y]
            self.available_vectors.append(vector)
            self.total_created += 1
    
    def get_vector(self, x=0.0, y=0.0):
        """Get a vector from the pool"""
        if self.available_vectors:
            vector = self.available_vectors.pop()
            vector[0] = x
            vector[1] = y
            self.active_vectors.add(id(vector))  # Track by id since lists aren't hashable
            self.total_reused += 1
            return vector
        else:
            # Pool exhausted, create new vector
            vector = [x, y]
            self.active_vectors.add(id(vector))
            self.total_created += 1
            return vector
    
    def return_vector(self, vector):
        """Return a vector to the pool"""
        vector_id = id(vector)
        if vector_id in self.active_vectors:
            self.active_vectors.remove(vector_id)
            # Reset vector to zero
            vector[0] = 0.0
            vector[1] = 0.0
            self.available_vectors.append(vector)
            return True
        return False
    
    def get_stats(self):
        """Get vector pool statistics"""
        return {
            'available_vectors': len(self.available_vectors),
            'active_vectors': len(self.active_vectors),
            'total_created': self.total_created,
            'total_reused': self.total_reused,
            'reuse_ratio': self.total_reused / max(self.total_created, 1)
        }

class SurfacePool:
    """Pool for pygame.Surface objects"""
    
    def __init__(self):
        """Initialize surface pool with size-based pools"""
        self.surface_pools = {}  # Dict of size -> ObjectPool
        self.common_sizes = [
            (32, 32), (64, 64), (100, 100), (200, 200),  # Common square sizes
            (60, 10), (30, 30), (20, 20), (40, 40),      # Platform and powerup sizes
            (SCREEN_WIDTH, SCREEN_HEIGHT)                  # Screen-sized surfaces
        ]
        
        # Initialize pools for common sizes
        for size in self.common_sizes:
            width, height = size
            factory = lambda w=width, h=height: pygame.Surface((w, h))
            reset_func = lambda surf: surf.fill((0, 0, 0, 0))
            self.surface_pools[size] = ObjectPool(factory, reset_func, initial_size=10)
    
    def get_surface(self, width, height, alpha=False):
        """Get a surface from the appropriate pool"""
        size = (width, height)
        
        if size in self.surface_pools:
            surface = self.surface_pools[size].get_object()
            if alpha and not (surface.get_flags() & pygame.SRCALPHA):
                surface = surface.convert_alpha()
            return surface
        else:
            # Size not pooled, create new surface
            if alpha:
                return pygame.Surface((width, height), pygame.SRCALPHA).convert_alpha()
            else:
                return pygame.Surface((width, height)).convert()
    
    def return_surface(self, surface):
        """Return a surface to the appropriate pool"""
        size = (surface.get_width(), surface.get_height())
        
        if size in self.surface_pools:
            return self.surface_pools[size].return_object(surface)
        # Non-pooled surfaces are just discarded (garbage collected)
        return False
    
    def get_stats(self):
        """Get surface pool statistics"""
        stats = {}
        total_surfaces = 0
        total_reused = 0
        
        for size, pool in self.surface_pools.items():
            pool_stats = pool.get_stats()
            stats[f'size_{size[0]}x{size[1]}'] = pool_stats
            total_surfaces += pool_stats['available_objects'] + pool_stats['active_objects']
            total_reused += pool_stats['total_reused']
        
        stats['total_surfaces_pooled'] = total_surfaces
        stats['total_reused'] = total_reused
        return stats

class ColorPool:
    """Pool for commonly used color tuples"""
    
    def __init__(self):
        """Initialize with common colors pre-allocated"""
        self.color_cache = {}
        self.access_count = {}
        
        # Pre-cache common colors
        common_colors = [
            ('WHITE', (255, 255, 255)),
            ('BLACK', (0, 0, 0)),
            ('RED', (255, 0, 0)),
            ('GREEN', (0, 255, 0)),
            ('BLUE', (0, 0, 255)),
            ('YELLOW', (255, 255, 0)),
            ('ORANGE', (255, 165, 0)),
            ('PURPLE', (128, 0, 128)),
            ('GRAY', (128, 128, 128)),
            ('LIGHT_BLUE', (173, 216, 230)),
            ('DARK_GREEN', (0, 100, 0))
        ]
        
        for name, color in common_colors:
            self.color_cache[color] = color
            self.access_count[color] = 0
    
    def get_color(self, r, g, b, a=255):
        """Get a color tuple, using cached version if available"""
        if a == 255:
            color = (r, g, b)
        else:
            color = (r, g, b, a)
        
        if color in self.color_cache:
            self.access_count[color] += 1
            return self.color_cache[color]
        else:
            # Cache new color for future use
            self.color_cache[color] = color
            self.access_count[color] = 1
            return color
    
    def get_color_from_tuple(self, color_tuple):
        """Get color from existing tuple (enables caching)"""
        if color_tuple in self.color_cache:
            self.access_count[color_tuple] += 1
            return self.color_cache[color_tuple]
        else:
            self.color_cache[color_tuple] = color_tuple
            self.access_count[color_tuple] = 1
            return color_tuple
    
    def get_stats(self):
        """Get color pool statistics"""
        return {
            'cached_colors': len(self.color_cache),
            'total_accesses': sum(self.access_count.values()),
            'most_used_colors': sorted(self.access_count.items(), key=lambda x: x[1], reverse=True)[:5]
        }

class BoundingBoxCuller:
    """Bounding box culling system for collision optimization"""
    
    @staticmethod
    def fast_aabb_check(rect1, rect2):
        """Fast axis-aligned bounding box collision check"""
        return (rect1.right > rect2.left and
                rect1.left < rect2.right and
                rect1.bottom > rect2.top and
                rect1.top < rect2.bottom)
    
    @staticmethod
    def expand_rect(rect, margin=5, rect_pool=None):
        """Expand rectangle by margin for loose collision detection"""
        if rect_pool:
            return rect_pool.get_rect(rect.x - margin, rect.y - margin,
                                    rect.width + 2 * margin, rect.height + 2 * margin)
        else:
            return pygame.Rect(rect.x - margin, rect.y - margin,
                              rect.width + 2 * margin, rect.height + 2 * margin)
    
    @staticmethod
    def cull_objects(query_rect, objects, get_rect_func):
        """
        Cull objects using bounding box tests
        query_rect: Rectangle to test against
        objects: List of objects to test
        get_rect_func: Function to get rectangle from object
        """
        culled = []
        for obj in objects:
            obj_rect = get_rect_func(obj)
            if BoundingBoxCuller.fast_aabb_check(query_rect, obj_rect):
                culled.append(obj)
        return culled

class BatchCollisionProcessor:
    """Batch collision detection system for similar object types"""
    
    def __init__(self):
        self.collision_batches = {
            'platform_collisions': [],
            'powerup_collisions': [],
            'particle_collisions': [],
            'projectile_collisions': []
        }
        self.batch_size = 20  # Process objects in batches
    
    def add_collision_pair(self, obj1, obj2, collision_type):
        """Add a collision pair to appropriate batch"""
        if collision_type in self.collision_batches:
            self.collision_batches[collision_type].append((obj1, obj2))
    
    def process_platform_batch(self, player, platforms, rect_pool=None):
        """Process platform collisions in batches"""
        results = []
        
        for i in range(0, len(platforms), self.batch_size):
            batch = platforms[i:i + self.batch_size]
            
            # Pre-filter with bounding box (use rect pool if available)
            if rect_pool:
                player_rect = rect_pool.get_rect(player['x'] - 15, player['y'] - 15, 30, 30)
                expanded_rect = rect_pool.get_rect(
                    player_rect.x - 10, player_rect.y - 10, 
                    player_rect.width + 20, player_rect.height + 20
                )
            else:
                player_rect = pygame.Rect(player['x'] - 15, player['y'] - 15, 30, 30)
                expanded_rect = BoundingBoxCuller.expand_rect(player_rect, 10)
            
            # Batch collision check
            for platform in batch:
                if rect_pool:
                    platform_rect = rect_pool.get_rect(platform['x'] - 30, platform['y'] - 5, 60, 10)
                else:
                    platform_rect = pygame.Rect(platform['x'] - 30, platform['y'] - 5, 60, 10)
                
                if BoundingBoxCuller.fast_aabb_check(expanded_rect, platform_rect):
                    # Detailed collision check
                    if (player_rect.colliderect(platform_rect) and 
                        player['vy'] > 0 and 
                        player['y'] < platform['y']):
                        results.append(platform)
                
                # Return platform rect to pool
                if rect_pool:
                    rect_pool.return_rect(platform_rect)
            
            # Return batch rects to pool
            if rect_pool:
                rect_pool.return_rect(player_rect)
                rect_pool.return_rect(expanded_rect)
        
        return results
    
    def process_powerup_batch(self, player, powerups, rect_pool=None):
        """Process powerup collisions in batches"""
        results = []
        
        for i in range(0, len(powerups), self.batch_size):
            batch = powerups[i:i + self.batch_size]
            
            # Pre-filter with bounding box (use rect pool if available)
            if rect_pool:
                player_rect = rect_pool.get_rect(player['x'] - 15, player['y'] - 15, 30, 30)
            else:
                player_rect = pygame.Rect(player['x'] - 15, player['y'] - 15, 30, 30)
            
            # Batch collision check
            for powerup in batch:
                if rect_pool:
                    powerup_rect = rect_pool.get_rect(powerup['x'] - 10, powerup['y'] - 10, 20, 20)
                else:
                    powerup_rect = pygame.Rect(powerup['x'] - 10, powerup['y'] - 10, 20, 20)
                
                if BoundingBoxCuller.fast_aabb_check(player_rect, powerup_rect):
                    # Detailed collision check
                    if player_rect.colliderect(powerup_rect):
                        results.append(powerup)
                
                # Return powerup rect to pool
                if rect_pool:
                    rect_pool.return_rect(powerup_rect)
            
            # Return batch rects to pool
            if rect_pool:
                rect_pool.return_rect(player_rect)
        
        return results
    
    def process_circle_batch(self, center_x, center_y, radius, objects, get_pos_func):
        """Process circular area collisions in batches"""
        results = []
        radius_sq = radius * radius
        
        for i in range(0, len(objects), self.batch_size):
            batch = objects[i:i + self.batch_size]
            
            for obj in batch:
                obj_x, obj_y = get_pos_func(obj)
                
                # Fast distance squared check
                dx = center_x - obj_x
                dy = center_y - obj_y
                distance_sq = dx * dx + dy * dy
                
                if distance_sq <= radius_sq:
                    results.append(obj)
        
        return results
    
    def clear_batches(self):
        """Clear all collision batches"""
        for batch in self.collision_batches.values():
            batch.clear()
    
    def get_stats(self):
        """Get batch processing statistics"""
        total_pairs = sum(len(batch) for batch in self.collision_batches.values())
        return {
            'total_collision_pairs': total_pairs,
            'batch_size': self.batch_size,
            'active_batches': len([b for b in self.collision_batches.values() if b])
        }

class DirtyRectManager:
    """Dirty rectangle rendering system for optimized screen updates"""
    
    def __init__(self, screen_width, screen_height):
        """
        Initialize dirty rectangle manager
        screen_width, screen_height: Screen dimensions
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.dirty_rects = []
        self.previous_frame_objects = {}  # Store previous positions for dirty tracking
        self.full_screen_rect = pygame.Rect(0, 0, screen_width, screen_height)
        self.force_full_redraw = True  # Force full redraw on first frame
        self.max_dirty_rects = 50  # Limit number of dirty rects to prevent overhead
        
    def add_dirty_rect(self, rect):
        """Add a rectangle that needs to be redrawn"""
        if rect and rect.width > 0 and rect.height > 0:
            # Clamp rect to screen bounds
            clipped_rect = rect.clip(self.full_screen_rect)
            if clipped_rect.width > 0 and clipped_rect.height > 0:
                self.dirty_rects.append(clipped_rect)
    
    def add_dirty_area(self, x, y, width, height):
        """Add a dirty area by coordinates"""
        rect = pygame.Rect(x, y, width, height)
        self.add_dirty_rect(rect)
    
    def track_sprite_movement(self, sprite, sprite_id):
        """Track sprite movement to generate dirty rectangles"""
        current_rect = sprite.rect if hasattr(sprite, 'rect') else None
        
        if current_rect:
            # Add current position as dirty
            self.add_dirty_rect(current_rect)
            
            # If we have a previous position, mark it dirty too
            if sprite_id in self.previous_frame_objects:
                prev_rect = self.previous_frame_objects[sprite_id]
                if prev_rect != current_rect:
                    self.add_dirty_rect(prev_rect)
            
            # Store current position for next frame
            self.previous_frame_objects[sprite_id] = current_rect.copy()
    
    def track_object_removal(self, sprite_id):
        """Track when an object is removed"""
        if sprite_id in self.previous_frame_objects:
            # Mark previous position as dirty
            self.add_dirty_rect(self.previous_frame_objects[sprite_id])
            del self.previous_frame_objects[sprite_id]
    
    def optimize_dirty_rects(self):
        """Optimize dirty rectangles by merging overlapping areas"""
        if not self.dirty_rects:
            return []
        
        # If we have too many dirty rects, just redraw everything
        if len(self.dirty_rects) > self.max_dirty_rects:
            self.force_full_redraw = True
            return [self.full_screen_rect]
        
        # Sort rects by position for better merging
        self.dirty_rects.sort(key=lambda r: (r.y, r.x))
        
        optimized_rects = []
        current_rect = self.dirty_rects[0]
        
        for rect in self.dirty_rects[1:]:
            # Try to merge with current rect
            if self._should_merge_rects(current_rect, rect):
                current_rect = current_rect.union(rect)
            else:
                optimized_rects.append(current_rect)
                current_rect = rect
        
        optimized_rects.append(current_rect)
        return optimized_rects
    
    def _should_merge_rects(self, rect1, rect2):
        """Determine if two rectangles should be merged"""
        # Merge if they overlap or are very close
        expanded_rect1 = pygame.Rect(rect1.x - 10, rect1.y - 10, 
                                   rect1.width + 20, rect1.height + 20)
        return expanded_rect1.colliderect(rect2)
    
    def get_dirty_rects(self):
        """Get optimized list of dirty rectangles for this frame"""
        if self.force_full_redraw:
            self.force_full_redraw = False
            self.dirty_rects.clear()
            return [self.full_screen_rect]
        
        if not self.dirty_rects:
            return []
        
        optimized = self.optimize_dirty_rects()
        self.dirty_rects.clear()
        return optimized
    
    def clear_dirty_rects(self):
        """Clear all dirty rectangles"""
        self.dirty_rects.clear()
    
    def force_full_screen_update(self):
        """Force a full screen redraw on next frame"""
        self.force_full_redraw = True
    
    def get_stats(self):
        """Get dirty rectangle statistics"""
        return {
            'dirty_rects_count': len(self.dirty_rects),
            'tracked_objects': len(self.previous_frame_objects),
            'max_dirty_rects': self.max_dirty_rects,
            'force_full_redraw': self.force_full_redraw
        }

class HardwareAccelerationManager:
    """Hardware acceleration optimization system"""
    
    def __init__(self):
        """Initialize hardware acceleration settings"""
        self.hardware_available = False
        self.converted_surfaces = {}  # Cache for converted surfaces
        self.acceleration_flags = 0
        self.setup_hardware_acceleration()
    
    def setup_hardware_acceleration(self):
        """Configure hardware acceleration flags"""
        # Check for hardware acceleration availability
        info = pygame.display.get_driver()
        
        # Set up acceleration flags
        self.acceleration_flags = pygame.HWSURFACE | pygame.DOUBLEBUF
        
        # Check if hardware acceleration is available
        try:
            test_surface = pygame.Surface((1, 1), self.acceleration_flags)
            if test_surface.get_flags() & pygame.HWSURFACE:
                self.hardware_available = True
        except pygame.error:
            self.hardware_available = False
            self.acceleration_flags = 0
        
    def convert_surface_optimal(self, surface):
        """Convert surface to optimal format for hardware acceleration"""
        surface_id = id(surface)
        
        # Check cache first
        if surface_id in self.converted_surfaces:
            return self.converted_surfaces[surface_id]
        
        # Convert surface to optimal format
        if surface.get_alpha() is not None or surface.get_colorkey() is not None:
            converted = surface.convert_alpha()
        else:
            converted = surface.convert()
        
        # Cache the converted surface
        self.converted_surfaces[surface_id] = converted
        return converted
    
    def create_optimized_surface(self, width, height, alpha=False):
        """Create an optimized surface for rendering"""
        flags = self.acceleration_flags
        
        if alpha:
            if self.hardware_available:
                surface = pygame.Surface((width, height), flags | pygame.SRCALPHA)
            else:
                surface = pygame.Surface((width, height), pygame.SRCALPHA)
            return surface.convert_alpha()
        else:
            if self.hardware_available:
                surface = pygame.Surface((width, height), flags)
            else:
                surface = pygame.Surface((width, height))
            return surface.convert()
    
    def optimized_blit(self, dest_surface, source_surface, dest_rect, source_rect=None):
        """Perform optimized blitting operation"""
        # Convert source surface if needed
        optimized_source = self.convert_surface_optimal(source_surface)
        
        # Use special flags for blitting if available
        if source_rect:
            dest_surface.blit(optimized_source, dest_rect, source_rect)
        else:
            dest_surface.blit(optimized_source, dest_rect)
    
    def clear_cache(self):
        """Clear the surface conversion cache"""
        self.converted_surfaces.clear()
    
    def get_stats(self):
        """Get hardware acceleration statistics"""
        return {
            'hardware_available': self.hardware_available,
            'acceleration_flags': self.acceleration_flags,
            'cached_surfaces': len(self.converted_surfaces),
            'driver': pygame.display.get_driver()
        }

class SpriteBatcher:
    """Sprite batching system for efficient rendering"""
    
    def __init__(self):
        """Initialize sprite batcher"""
        self.sprite_batches = {
            'platforms': [],
            'powerups': [],
            'particles': [],
            'ui_elements': [],
            'effects': []
        }
        self.batch_size_limit = 100  # Maximum sprites per batch
        
    def add_sprite_to_batch(self, sprite, batch_type, layer=0):
        """Add sprite to appropriate batch"""
        if batch_type not in self.sprite_batches:
            self.sprite_batches[batch_type] = []
        
        sprite_data = {
            'sprite': sprite,
            'rect': sprite.rect if hasattr(sprite, 'rect') else None,
            'image': sprite.image if hasattr(sprite, 'image') else None,
            'layer': layer,
            'visible': True
        }
        
        self.sprite_batches[batch_type].append(sprite_data)
    
    def batch_render_sprites(self, surface, batch_type, camera_offset=None):
        """Render all sprites in a batch efficiently"""
        if batch_type not in self.sprite_batches:
            return 0
        
        batch = self.sprite_batches[batch_type]
        rendered_count = 0
        
        # Sort by layer for proper rendering order
        batch.sort(key=lambda x: x['layer'])
        
        # Group sprites by image for potential optimization
        image_groups = {}
        for sprite_data in batch:
            if not sprite_data['visible'] or not sprite_data['image']:
                continue
            
            image_id = id(sprite_data['image'])
            if image_id not in image_groups:
                image_groups[image_id] = []
            image_groups[image_id].append(sprite_data)
        
        # Render each image group
        for image_id, sprite_group in image_groups.items():
            for sprite_data in sprite_group:
                if sprite_data['rect']:
                    dest_rect = sprite_data['rect']
                    if camera_offset:
                        dest_rect = dest_rect.move(camera_offset)
                    
                    surface.blit(sprite_data['image'], dest_rect)
                    rendered_count += 1
        
        return rendered_count
    
    def batch_render_similar_sprites(self, surface, sprites, camera_offset=None):
        """Render similar sprites in batches for optimization"""
        if not sprites:
            return 0
        
        rendered_count = 0
        
        # Group sprites by image
        image_groups = {}
        for sprite in sprites:
            if hasattr(sprite, 'image') and hasattr(sprite, 'rect'):
                image_id = id(sprite.image)
                if image_id not in image_groups:
                    image_groups[image_id] = []
                image_groups[image_id].append(sprite)
        
        # Render each group
        for image_id, sprite_group in image_groups.items():
            # Sort by position for better cache locality
            sprite_group.sort(key=lambda s: (s.rect.y, s.rect.x))
            
            for sprite in sprite_group:
                dest_rect = sprite.rect
                if camera_offset:
                    dest_rect = dest_rect.move(camera_offset)
                
                surface.blit(sprite.image, dest_rect)
                rendered_count += 1
        
        return rendered_count
    
    def clear_batch(self, batch_type):
        """Clear specific batch"""
        if batch_type in self.sprite_batches:
            self.sprite_batches[batch_type].clear()
    
    def clear_all_batches(self):
        """Clear all sprite batches"""
        for batch in self.sprite_batches.values():
            batch.clear()
    
    def get_batch_stats(self):
        """Get sprite batching statistics"""
        stats = {}
        total_sprites = 0
        
        for batch_type, batch in self.sprite_batches.items():
            count = len(batch)
            stats[batch_type] = count
            total_sprites += count
        
        stats['total_sprites'] = total_sprites
        stats['batch_count'] = len(self.sprite_batches)
        
        return stats

# ============================================================================
# GAME STATISTICS AND DATA MANAGEMENT
# ============================================================================

class GameStatistics:
    """Statistics tracking system for game metrics"""
    
    def __init__(self):
        # Game statistics
        self.total_games_played = 0
        self.total_normal_games = 0
        self.total_hard_games = 0
        self.total_typing_games = 0
        self.highest_score = 0
        self.total_jumps = 0
        self.total_platforms_landed = 0
        self.total_powerups_collected = 0
        self.powerups_collected = {"rocket": 0, "magnet": 0, "shield": 0, "time_slow": 0}
        self.total_playtime_seconds = 0
        
        # Streak statistics
        self.best_score_streak = 0  # Best consecutive games improving score
        self.current_score_streak = 0
        self.best_survival_streak = 0  # Best consecutive games reaching certain height
        self.current_survival_streak = 0
        self.survival_threshold = 1000  # Score threshold for survival streak
        
        # Session statistics (current game session)
        self.session_games = 0
        self.session_start_time = None
        
        # Typing statistics
        self.typing_stats = {
            "total_words_typed": 0,
            "total_characters_typed": 0,
            "total_typing_time_seconds": 0,
            "best_wpm": 0.0,
            "average_wpm": 0.0,
            "total_typing_challenges": 0,
            "successful_typing_challenges": 0,
            "typing_accuracy_percent": 100.0,
            "best_typing_streak": 0,  # Consecutive successful typing challenges
            "current_typing_streak": 0,
            "fastest_word_time": float('inf'),
            "total_typing_errors": 0
        }
        
        # Achievement tracking
        self.achievements = {
            "first_game": False,
            "reach_1000": False,
            "reach_5000": False,
            "reach_10000": False,
            "collect_100_powerups": False,
            "play_100_games": False,
            "typing_master": False,  # 50+ WPM
            "accuracy_master": False,  # 95%+ accuracy over 100 challenges
            "streak_master": False  # 10+ game streak
        }
    
    def start_game_session(self):
        """Start a new game session"""
        if self.session_start_time is None:
            self.session_start_time = time.time()
    
    def record_game_start(self, game_mode):
        """Record the start of a new game"""
        self.total_games_played += 1
        self.session_games += 1
        
        if game_mode == "normal":
            self.total_normal_games += 1
        elif game_mode == "hard":
            self.total_hard_games += 1
        elif game_mode == "typing":
            self.total_typing_games += 1
            
        self.start_game_session()
        
        # Check achievements
        if self.total_games_played == 1:
            self.achievements["first_game"] = True
        elif self.total_games_played == 100:
            self.achievements["play_100_games"] = True
    
    def record_game_end(self, score, game_duration_seconds, game_mode):
        """Record game completion"""
        self.total_playtime_seconds += game_duration_seconds
        
        # Track game mode
        if game_mode.value == "normal":
            self.total_normal_games += 1
        elif game_mode.value == "hard":
            self.total_hard_games += 1
        elif game_mode.value == "typing":
            self.total_typing_games += 1
        
        # Check if new high score
        if score > self.highest_score:
            self.highest_score = score
            self.current_score_streak += 1
            self.best_score_streak = max(self.best_score_streak, self.current_score_streak)
        else:
            self.current_score_streak = 0
        
        # Check survival streak
        if score >= self.survival_threshold:
            self.current_survival_streak += 1
            self.best_survival_streak = max(self.best_survival_streak, self.current_survival_streak)
        else:
            self.current_survival_streak = 0
        
        # Check score achievements
        if score >= 1000 and not self.achievements["reach_1000"]:
            self.achievements["reach_1000"] = True
        if score >= 5000 and not self.achievements["reach_5000"]:
            self.achievements["reach_5000"] = True
        if score >= 10000 and not self.achievements["reach_10000"]:
            self.achievements["reach_10000"] = True
        
        # Check streak achievements
        if self.current_survival_streak >= 10:
            self.achievements["streak_master"] = True
    
    def record_jump(self):
        """Record a jump/platform landing"""
        self.total_jumps += 1
        self.total_platforms_landed += 1
    
    def record_powerup_collected(self, powerup_type="unknown"):
        """Record powerup collection"""
        self.total_powerups_collected += 1
        if powerup_type in self.powerups_collected:
            self.powerups_collected[powerup_type] += 1
        
        if self.total_powerups_collected >= 100:
            self.achievements["collect_100_powerups"] = True
    
    def record_typing_challenge_start(self):
        """Record start of typing challenge"""
        self.typing_stats["total_typing_challenges"] += 1
    
    def record_typing_challenge_complete(self, words_typed, characters_typed, 
                                       time_taken_seconds, errors_made):
        """Record completion of typing challenge"""
        if time_taken_seconds > 0:
            # Calculate WPM (Words Per Minute)
            wpm = (words_typed / time_taken_seconds) * 60
            
            # Update typing statistics
            self.typing_stats["total_words_typed"] += words_typed
            self.typing_stats["total_characters_typed"] += characters_typed
            self.typing_stats["total_typing_time_seconds"] += time_taken_seconds
            self.typing_stats["total_typing_errors"] += errors_made
            
            # Update best WPM
            if wpm > self.typing_stats["best_wpm"]:
                self.typing_stats["best_wpm"] = wpm
            
            # Calculate average WPM
            if self.typing_stats["total_typing_time_seconds"] > 0:
                total_minutes = self.typing_stats["total_typing_time_seconds"] / 60
                self.typing_stats["average_wpm"] = self.typing_stats["total_words_typed"] / total_minutes
            
            # Update accuracy
            total_attempts = self.typing_stats["total_characters_typed"] + self.typing_stats["total_typing_errors"]
            if total_attempts > 0:
                self.typing_stats["typing_accuracy_percent"] = (
                    (self.typing_stats["total_characters_typed"] / total_attempts) * 100
                )
            
            # Update successful challenges and streaks
            if errors_made == 0:  # Perfect typing
                self.typing_stats["successful_typing_challenges"] += 1
                self.typing_stats["current_typing_streak"] += 1
                self.typing_stats["best_typing_streak"] = max(
                    self.typing_stats["best_typing_streak"], 
                    self.typing_stats["current_typing_streak"]
                )
            else:
                self.typing_stats["current_typing_streak"] = 0
            
            # Update fastest word time
            if words_typed > 0:
                time_per_word = time_taken_seconds / words_typed
                if time_per_word < self.typing_stats["fastest_word_time"]:
                    self.typing_stats["fastest_word_time"] = time_per_word
            
            # Check typing achievements
            if wpm >= 50:
                self.achievements["typing_master"] = True
            
            if (self.typing_stats["typing_accuracy_percent"] >= 95.0 and 
                self.typing_stats["total_typing_challenges"] >= 100):
                self.achievements["accuracy_master"] = True
    
    def record_achievement(self, achievement_name, value=None):
        """Record an achievement"""
        if achievement_name in self.achievements:
            self.achievements[achievement_name] = True
            # Could add timestamp or value if needed in the future
    
    def get_session_playtime(self):
        """Get current session playtime in seconds"""
        if self.session_start_time:
            return time.time() - self.session_start_time
        return 0
    
    def get_formatted_playtime(self, seconds):
        """Format playtime in human-readable format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    def get_statistics_summary(self):
        """Get formatted statistics summary"""
        return {
            "games": {
                "total_played": self.total_games_played,
                "normal_games": self.total_normal_games,
                "hard_games": self.total_hard_games,
                "typing_games": self.total_typing_games,
                "session_games": self.session_games
            },
            "scores": {
                "highest_score": self.highest_score,
                "best_score_streak": self.best_score_streak,
                "current_score_streak": self.current_score_streak,
                "best_survival_streak": self.best_survival_streak,
                "current_survival_streak": self.current_survival_streak
            },
            "gameplay": {
                "total_jumps": self.total_jumps,
                "total_platforms": self.total_platforms_landed,
                "total_powerups": self.total_powerups_collected,
                "total_playtime": self.get_formatted_playtime(self.total_playtime_seconds),
                "session_playtime": self.get_formatted_playtime(self.get_session_playtime())
            },
            "typing": self.typing_stats.copy(),
            "achievements": self.achievements.copy()
        }
    
    def format_summary(self):
        """Return a formatted summary of all statistics"""
        # Calculate derived statistics
        typing_accuracy = 0
        if self.typing_stats["total_typing_challenges"] > 0:
            typing_accuracy = (self.typing_stats["successful_typing_challenges"] / 
                             self.typing_stats["total_typing_challenges"]) * 100
        
        # Format the summary
        lines = []
        lines.append("GAME STATISTICS")
        lines.append("=" * 40)
        lines.append("")
        
        lines.append("Overall Stats:")
        lines.append(f"  Total Games Played: {self.total_games_played}")
        lines.append(f"  Normal Mode Games: {self.total_normal_games}")
        lines.append(f"  Hard Mode Games: {self.total_hard_games}")
        lines.append(f"  Typing Mode Games: {self.total_typing_games}")
        lines.append(f"  Highest Score: {self.highest_score}")
        lines.append(f"  Best Score Streak: {self.best_score_streak}")
        lines.append(f"  Total Jumps: {self.total_jumps}")
        lines.append(f"  Total Powerups: {self.total_powerups_collected}")
        lines.append("")
        
        lines.append("Powerups Collected:")
        for powerup_type, count in self.powerups_collected.items():
            lines.append(f"  {powerup_type.title()}: {count}")
        lines.append("")
        
        lines.append("Typing Stats:")
        lines.append(f"  Total Challenges: {self.typing_stats['total_typing_challenges']}")
        lines.append(f"  Successful: {self.typing_stats['successful_typing_challenges']}")
        lines.append(f"  Accuracy: {typing_accuracy:.1f}%")
        lines.append(f"  Best WPM: {self.typing_stats['best_wpm']:.1f}")
        lines.append(f"  Average WPM: {self.typing_stats['average_wpm']:.1f}")
        lines.append(f"  Best Streak: {self.typing_stats['best_typing_streak']}")
        lines.append("")
        
        lines.append("Session Stats:")
        lines.append(f"  Games This Session: {self.session_games}")
        
        # Calculate session duration
        session_duration = 0
        if self.session_start_time:
            session_duration = (time.time() - self.session_start_time)
        
        lines.append(f"  Session Duration: {session_duration:.1f}s")
        lines.append("")
        
        # Show unlocked achievements
        unlocked_achievements = [name for name, unlocked in self.achievements.items() if unlocked]
        if unlocked_achievements:
            lines.append("Achievements Unlocked:")
            for achievement in unlocked_achievements:
                lines.append(f"  {achievement.replace('_', ' ').title()}")
        else:
            lines.append("Achievements: None unlocked yet")
        
        return '\n'.join(lines)
    
    def to_dict(self):
        """Convert statistics to dictionary for JSON serialization"""
        return {
            "total_games_played": self.total_games_played,
            "total_normal_games": self.total_normal_games,
            "total_hard_games": self.total_hard_games,
            "total_typing_games": self.total_typing_games,
            "highest_score": self.highest_score,
            "total_jumps": self.total_jumps,
            "total_platforms_landed": self.total_platforms_landed,
            "total_powerups_collected": self.total_powerups_collected,
            "powerups_collected": self.powerups_collected.copy(),
            "total_playtime_seconds": self.total_playtime_seconds,
            "best_score_streak": self.best_score_streak,
            "current_score_streak": self.current_score_streak,
            "best_survival_streak": self.best_survival_streak,
            "current_survival_streak": self.current_survival_streak,
            "survival_threshold": self.survival_threshold,
            "session_games": self.session_games,
            "session_start_time": self.session_start_time,
            "typing_stats": self.typing_stats.copy(),
            "achievements": self.achievements.copy()
        }
    
    def load_from_dict(self, data):
        """Load statistics from dictionary"""
        self.total_games_played = data.get("total_games_played", 0)
        self.total_normal_games = data.get("total_normal_games", 0)
        self.total_hard_games = data.get("total_hard_games", 0)
        self.total_typing_games = data.get("total_typing_games", 0)
        self.highest_score = data.get("highest_score", 0)
        self.total_jumps = data.get("total_jumps", 0)
        self.total_platforms_landed = data.get("total_platforms_landed", 0)
        self.total_powerups_collected = data.get("total_powerups_collected", 0)
        self.powerups_collected = data.get("powerups_collected", {"rocket": 0, "magnet": 0, "shield": 0, "time_slow": 0})
        self.total_playtime_seconds = data.get("total_playtime_seconds", 0)
        self.best_score_streak = data.get("best_score_streak", 0)
        self.current_score_streak = data.get("current_score_streak", 0)
        self.best_survival_streak = data.get("best_survival_streak", 0)
        self.current_survival_streak = data.get("current_survival_streak", 0)
        self.survival_threshold = data.get("survival_threshold", 1000)
        self.session_games = data.get("session_games", 0)
        self.session_start_time = data.get("session_start_time", None)
        self.typing_stats = data.get("typing_stats", self.typing_stats.copy())
        self.achievements = data.get("achievements", self.achievements.copy())

# ============================================================================
# GAME ENTITY CLASSES (Player, Platforms, Items)
# ============================================================================

class Doodler(pygame.sprite.Sprite):
    """The main player character - The Doodler"""
    
    def __init__(self, x, y, game=None):
        super().__init__()
        
        # Animation properties
        self.animation_frames = {}
        self.current_animation = "idle"
        self.frame_index = 0
        self.animation_timer = 0
        self.animation_speed = 8  # Frames per animation frame
        self.game = game  # Reference to game for color scheme
        
        # Create animation frames
        self.create_animation_frames()
        
        # Set initial image
        self.image = self.animation_frames[self.current_animation][0]
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        # Physics properties
        self.vel_x = 0
        self.vel_y = 0
        self.on_platform = False
        self.facing_left = False
        self.frozen = False  # For typing challenges
        self.on_ice = False  # For ice platform physics
        
        # Powerup properties
        self.has_shield = False
        self.magnet_active = False
        self.magnet_timer = 0
        self.rocket_trail = []  # For rocket boost trail effect
        
        # Animation enhancement properties
        self.super_jump_timer = 0  # For enhanced jump animations
        
    def create_animation_frames(self):
        """Create all animation frames for the doodler"""
        self.animation_frames = {
            "idle": [],
            "walking": [],
            "jumping": [],
            "falling": []
        }
        
        # Get appropriate colors
        doodler_color = self.game.get_color('CUSTOM_DOODLER') if self.game else GREEN
        
        # Create idle animation (2 frames - slight bounce) - 33% larger (53x53)
        for i in range(2):
            frame = pygame.Surface((53, 53), pygame.SRCALPHA)
            body_y = 20 + i  # Slight vertical bounce
            
            # Body (33% larger)
            pygame.draw.circle(frame, doodler_color, (27, body_y), 16)
            pygame.draw.circle(frame, BLACK, (27, body_y), 16, 2)
            
            # Eyes
            pygame.draw.circle(frame, BLACK, (21, body_y - 4), 3)
            pygame.draw.circle(frame, BLACK, (32, body_y - 4), 3)
            
            # Legs (standing still)
            pygame.draw.rect(frame, doodler_color, (11, 33 + i, 11, 16))
            pygame.draw.rect(frame, BLACK, (11, 33 + i, 11, 16), 2)
            pygame.draw.rect(frame, doodler_color, (32, 33 + i, 11, 16))
            pygame.draw.rect(frame, BLACK, (32, 33 + i, 11, 16), 2)
            
            self.animation_frames["idle"].append(frame)
        
        # Create walking animation (4 frames - alternating legs) - 33% larger (53x53)
        for i in range(4):
            frame = pygame.Surface((53, 53), pygame.SRCALPHA)
            
            # Body (slight bob)
            body_y = 20 + (i % 2)
            pygame.draw.circle(frame, doodler_color, (27, body_y), 16)
            pygame.draw.circle(frame, BLACK, (27, body_y), 16, 2)
            
            # Eyes
            pygame.draw.circle(frame, BLACK, (21, body_y - 4), 3)
            pygame.draw.circle(frame, BLACK, (32, body_y - 4), 3)
            
            # Animated legs
            if i == 0 or i == 2:  # Left leg forward
                pygame.draw.rect(frame, doodler_color, (8, 33, 11, 16))  # Left leg forward
                pygame.draw.rect(frame, BLACK, (8, 33, 11, 16), 2)
                pygame.draw.rect(frame, doodler_color, (35, 36, 11, 13))  # Right leg back
                pygame.draw.rect(frame, BLACK, (35, 36, 11, 13), 2)
            else:  # Right leg forward
                pygame.draw.rect(frame, doodler_color, (13, 36, 11, 13))  # Left leg back
                pygame.draw.rect(frame, BLACK, (13, 36, 11, 13), 2)
                pygame.draw.rect(frame, doodler_color, (29, 33, 11, 16))  # Right leg forward
                pygame.draw.rect(frame, BLACK, (29, 33, 11, 16), 2)
            
            self.animation_frames["walking"].append(frame)
        
        # Create jumping animation (extended legs) - 33% larger (53x53)
        frame = pygame.Surface((53, 53), pygame.SRCALPHA)
        
        # Body (stretched up)
        pygame.draw.circle(frame, doodler_color, (27, 17), 16)
        pygame.draw.circle(frame, BLACK, (27, 17), 16, 2)
        
        # Eyes (excited)
        pygame.draw.circle(frame, BLACK, (21, 13), 3)
        pygame.draw.circle(frame, BLACK, (32, 13), 3)
        
        # Legs extended downward
        pygame.draw.rect(frame, doodler_color, (9, 33, 11, 19))  # Left leg extended
        pygame.draw.rect(frame, BLACK, (9, 33, 11, 19), 2)
        pygame.draw.rect(frame, doodler_color, (33, 33, 11, 19))  # Right leg extended
        pygame.draw.rect(frame, BLACK, (33, 33, 11, 19), 2)
        
        self.animation_frames["jumping"].append(frame)
        
        # Create falling animation (legs tucked up) - 33% larger (53x53)
        frame = pygame.Surface((53, 53), pygame.SRCALPHA)
        
        # Body
        pygame.draw.circle(frame, doodler_color, (27, 20), 16)
        pygame.draw.circle(frame, BLACK, (27, 20), 16, 2)
        
        # Eyes (worried)
        pygame.draw.circle(frame, BLACK, (21, 16), 3)
        pygame.draw.circle(frame, BLACK, (32, 16), 3)
        
        # Legs tucked up
        pygame.draw.rect(frame, doodler_color, (13, 27, 11, 13))  # Left leg tucked
        pygame.draw.rect(frame, BLACK, (13, 27, 11, 13), 2)
        pygame.draw.rect(frame, doodler_color, (29, 27, 11, 13))  # Right leg tucked
        pygame.draw.rect(frame, BLACK, (29, 27, 11, 13), 2)
        
        self.animation_frames["falling"].append(frame)
        
    def update(self):
        """Update doodler physics and movement"""
        # If frozen (during typing challenge), don't apply physics
        if self.frozen:
            return
            
        # Apply gravity
        self.vel_y += GRAVITY
        
        # Handle horizontal movement
        keys = pygame.key.get_pressed()
        if self.game.is_key_pressed("move_left"):
            self.vel_x = -DOODLER_SPEED
            self.facing_left = True
        elif self.game.is_key_pressed("move_right"):
            self.vel_x = DOODLER_SPEED
            self.facing_left = False
        else:
            # Apply different friction based on surface
            if self.on_ice:
                self.vel_x *= 0.98  # Reduced friction on ice
                self.on_ice = False  # Reset ice state each frame
            else:
                self.vel_x *= 0.8  # Normal friction
            
        # Screen wrap-around
        self.rect.x += self.vel_x
        if self.rect.right < 0:
            self.rect.left = SCREEN_WIDTH
        elif self.rect.left > SCREEN_WIDTH:
            self.rect.right = 0
            
        # Vertical movement
        self.rect.y += self.vel_y
        
        # Update animation
        self.update_animation()
        
        # Update powerups
        self.update_powerups()
        
    def jump(self):
        """Make the doodler jump"""
        # Mode-aware jump height
        if hasattr(self, 'game') and hasattr(self.game, 'get_jump_power'):
            self.vel_y = self.game.get_jump_power()
        else:
            self.vel_y = JUMP_POWER
        self.on_platform = False
        # Record jump in statistics
        if hasattr(self, 'game') and hasattr(self.game, 'statistics'):
            self.game.statistics.record_jump()
        
    def super_jump(self, power_multiplier=2):
        """Super jump for power-ups"""
        if hasattr(self, 'game') and hasattr(self.game, 'get_jump_power'):
            self.vel_y = self.game.get_jump_power() * power_multiplier
        else:
            self.vel_y = JUMP_POWER * power_multiplier
        self.on_platform = False
        self.super_jump_timer = 30  # Enhanced animation for 30 frames
        # Record jump in statistics
        if hasattr(self, 'game') and hasattr(self.game, 'statistics'):
            self.game.statistics.record_jump()
        
    def rocket_boost(self):
        """Rocket boost powerup - shoots very high with trail"""
        if hasattr(self, 'game') and hasattr(self.game, 'get_jump_power'):
            self.vel_y = self.game.get_jump_power() * 2.0
        else:
            self.vel_y = JUMP_POWER * 2.0  # Fallback
        self.rocket_trail = []  # Reset trail
        # Record jump in statistics
        if hasattr(self, 'game') and hasattr(self.game, 'statistics'):
            self.game.statistics.record_jump()
        self.on_platform = False
        self.super_jump_timer = 60  # Enhanced animation for 60 frames
        
    def activate_magnet(self, duration=300):  # 5 seconds at 60 FPS
        """Activate magnet powerup"""
        self.magnet_active = True
        self.magnet_timer = duration
        
    def activate_shield(self):
        """Activate shield powerup"""
        self.has_shield = True
        
    def update_powerups(self):
        """Update powerup timers and effects"""
        # Update magnet timer
        if self.magnet_active:
            self.magnet_timer -= 1
            if self.magnet_timer <= 0:
                self.magnet_active = False
        
        # Update rocket trail
        if self.vel_y < 0:  # Only when moving up
            self.rocket_trail.append((self.rect.centerx, self.rect.centery))
            # Keep only recent trail points
            if len(self.rocket_trail) > 15:
                self.rocket_trail.pop(0)
                
    def update_animation(self):
        """Update doodler animation based on movement state"""
        # Update super jump timer
        if self.super_jump_timer > 0:
            self.super_jump_timer -= 1
        
        # Determine animation state based on movement
        keys = pygame.key.get_pressed()
        moving_horizontally = self.game.is_key_pressed("move_left") or self.game.is_key_pressed("move_right")
        
        new_animation = None
        
        # Determine which animation to play
        if self.super_jump_timer > 0 and self.vel_y < 0:  # Super jump active
            new_animation = "jumping"
            # Increase animation speed during super jump
            self.animation_speed = 4
        elif self.vel_y < -5:  # Jumping up fast
            new_animation = "jumping"
            self.animation_speed = 6
        elif self.vel_y > 5:  # Falling down fast
            new_animation = "falling"
            self.animation_speed = 8
        elif moving_horizontally and abs(self.vel_x) > 1:  # Moving horizontally
            new_animation = "walking"
            self.animation_speed = 6
        else:  # Idle or minimal movement
            new_animation = "idle"
            self.animation_speed = 15  # Slower idle animation
        
        # Change animation if needed
        if new_animation != self.current_animation:
            self.current_animation = new_animation
            self.frame_index = 0
            self.animation_timer = 0
        
        # Update animation timer and frame
        self.animation_timer += 1
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            frames = self.animation_frames[self.current_animation]
            if len(frames) > 1:  # Only animate if multiple frames
                self.frame_index = (self.frame_index + 1) % len(frames)
        
        # Update image
        current_frames = self.animation_frames[self.current_animation]
        self.image = current_frames[self.frame_index % len(current_frames)]
        
        # Apply special effects for powerups
        if self.super_jump_timer > 0:
            self.add_super_jump_effect()
        if self.has_shield:
            self.add_shield_glow()
        if self.magnet_active:
            self.add_magnet_effect()
        
        # Flip image if facing left
        if self.facing_left:
            self.image = pygame.transform.flip(self.image, True, False)
            
    def add_super_jump_effect(self):
        """Add visual effect during super jump"""
        # Scale effect based on timer
        scale_factor = 1.0 + (self.super_jump_timer / 60.0) * 0.3  # Up to 30% larger
        if scale_factor > 1.0:
            original_size = self.image.get_size()
            new_size = (int(original_size[0] * scale_factor), int(original_size[1] * scale_factor))
            self.image = pygame.transform.scale(self.image, new_size)
            
    def add_shield_glow(self):
        """Add a blue glow effect when shield is active"""
        # Create a slightly larger surface for the glow
        glow_surface = pygame.Surface((self.image.get_width() + 8, self.image.get_height() + 8), pygame.SRCALPHA)
        
        # Draw blue glow circles
        center_x, center_y = glow_surface.get_width() // 2, glow_surface.get_height() // 2
        for radius in range(20, 25, 2):
            alpha = max(30, 60 - (radius - 20) * 10)
            glow_color = (0, 191, 255, alpha)
            pygame.draw.circle(glow_surface, glow_color, (center_x, center_y), radius, 2)
        
        # Blit the original doodler on top
        glow_surface.blit(self.image, (4, 4))
        self.image = glow_surface
        
    def add_magnet_effect(self):
        """Add magnetic field lines when magnet is active"""
        # Create surface with extra space for magnetic field
        effect_surface = pygame.Surface((self.image.get_width() + 16, self.image.get_height() + 16), pygame.SRCALPHA)
        
        # Draw magnetic field lines
        center_x, center_y = effect_surface.get_width() // 2, effect_surface.get_height() // 2
        for i in range(3):
            radius = 25 + i * 5
            alpha = max(40, 80 - i * 20)
            # Draw partial circles as magnetic field lines
            for angle in range(0, 360, 30):
                start_angle = math.radians(angle)
                end_angle = math.radians(angle + 15)
                points = []
                for a in [start_angle, end_angle]:
                    x = center_x + radius * math.cos(a)
                    y = center_y + radius * math.sin(a)
                    points.append((x, y))
                if len(points) == 2:
                    pygame.draw.line(effect_surface, (255, 0, 255, alpha), points[0], points[1], 2)
        
        # Blit the original doodler on top
        effect_surface.blit(self.image, (8, 8))
        self.image = effect_surface

class Platform(pygame.sprite.Sprite):
    """Game platforms with different types and behaviors"""
    
    def __init__(self, x, y, platform_type=PlatformType.STATIC, game=None):
        super().__init__()
        self.platform_type = platform_type
        # Standard platform width; Hard Mode uses smaller platforms for added difficulty
        if game and getattr(game, 'game_mode', None) == GameMode.HARD:
            self.width = 80  # Small platform width in Hard Mode
        else:
            self.width = 160  # Normal/Typing width (halved from original long width 320)
        self.height = 20
        self.game = game
        
        # Get appropriate colors
        brown_color = game.get_color('BROWN') if game else BROWN
        blue_color = game.get_color('BLUE') if game else BLUE
        red_color = game.get_color('RED') if game else RED
        orange_color = game.get_color('ORANGE') if game else ORANGE
        light_blue_color = game.get_color('LIGHT_BLUE') if game else LIGHT_BLUE
        purple_color = game.get_color('PURPLE') if game else PURPLE
        white_color = game.get_color('WHITE') if game else WHITE
        pink_color = game.get_color('PINK') if game else PINK
        black_color = game.get_color('BLACK') if game else BLACK
        
        # Set platform appearance based on type
        if platform_type == PlatformType.STATIC:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(brown_color)
        elif platform_type == PlatformType.MOVING:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(blue_color)
            self.move_speed = 2
            self.move_direction = random.choice([-1, 1])
        elif platform_type == PlatformType.BREAKABLE:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(white_color)  # Fill with white background
            # Draw thick black outline
            pygame.draw.rect(self.image, black_color, (0, 0, self.width, self.height), 4)
            self.broken = False
        elif platform_type == PlatformType.SPRING:
            self.image = pygame.Surface((self.width, self.height + 10))
            self.image.fill(brown_color)
            pygame.draw.rect(self.image, red_color, (30, -10, 20, 10))  # Spring visual
            self.height += 10
        elif platform_type == PlatformType.JETPACK:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(brown_color)
            pygame.draw.rect(self.image, orange_color, (25, -15, 30, 15))  # Jetpack visual
        elif platform_type == PlatformType.ICE:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(light_blue_color)  # Light blue ice color
            # Add ice texture with white highlights
            for i in range(0, self.width, 10):
                pygame.draw.line(self.image, white_color, (i, 2), (i + 5, 2), 2)
                pygame.draw.line(self.image, white_color, (i + 2, self.height - 3), (i + 7, self.height - 3), 2)
        elif platform_type == PlatformType.CONVEYOR:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(brown_color)  # Darker brown for conveyor
            self.conveyor_direction = random.choice([-1, 1])
            self.conveyor_speed = 1.5
            self.move_speed = 1  # For platform movement
            self.move_direction = random.choice([-1, 1])
            # Draw conveyor arrows
            arrow_color = (255, 255, 0)  # Yellow arrows
            for i in range(10, self.width - 10, 15):
                if self.conveyor_direction == 1:  # Right arrows
                    pygame.draw.polygon(self.image, arrow_color, [(i, 8), (i + 8, 10), (i, 12)])
                else:  # Left arrows
                    pygame.draw.polygon(self.image, arrow_color, [(i + 8, 8), (i, 10), (i + 8, 12)])
        elif platform_type == PlatformType.PORTAL:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(purple_color)  # Deep purple
            # Draw portal swirl effect
            center_x, center_y = self.width // 2, self.height // 2
            for radius in range(5, 15, 3):
                color_intensity = 255 - (radius * 10)
                color = (color_intensity, 0, color_intensity)
                pygame.draw.circle(self.image, color, (center_x, center_y), radius, 2)
            self.portal_partner = None  # Will be set when paired
        elif platform_type == PlatformType.DISAPPEARING:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(pink_color)  # Light pink
            # Add dashed border to indicate temporary nature
            pygame.draw.rect(self.image, pink_color, (0, 0, self.width, self.height), 3)
            # Add dots pattern
            for x in range(10, self.width, 15):
                for y in range(5, self.height, 10):
                    pygame.draw.circle(self.image, pink_color, (x, y), 2)
            self.disappear_timer = random.randint(120, 180)  # 2-3 seconds at 60 FPS
            self.warning_started = False
            
        # Apply colorblind pattern overlays for better differentiation
        self._apply_colorblind_pattern()

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.used = False  # For breakable platforms and power-ups
        self.path_data_index = None  # Index in path_platforms array (for tracking)
        
    def update(self):
        """Update platform behavior"""
        if self.platform_type == PlatformType.MOVING:
            self.rect.x += self.move_speed * self.move_direction
            # Bounce off screen edges
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.move_direction *= -1
                
        elif self.platform_type == PlatformType.BREAKABLE and self.used:
            # Make breakable platforms disappear after use
            self.broken = True
            
        elif self.platform_type == PlatformType.CONVEYOR:
            # Conveyor platforms also move like regular moving platforms
            self.rect.x += self.move_speed * self.move_direction
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.move_direction *= -1
                
        elif self.platform_type == PlatformType.DISAPPEARING:
            # Handle disappearing platform timer
            self.disappear_timer -= 1
            
            # Start warning effect when 1 second left
            if self.disappear_timer <= 60 and not self.warning_started:
                self.warning_started = True
                
            # Flash warning when about to disappear
            if self.warning_started and self.disappear_timer > 0:
                if (self.disappear_timer // 5) % 2:  # Flash every 5 frames
                    # Create flashing red version
                    self.image = pygame.Surface((self.width, self.height))
                    self.image.fill((255, 100, 100))  # Red warning
                    pygame.draw.rect(self.image, RED, (0, 0, self.width, self.height), 3)
                else:
                    # Return to normal appearance
                    self.image = pygame.Surface((self.width, self.height))
                    self.image.fill((255, 192, 203))  # Light pink
                    pygame.draw.rect(self.image, (255, 20, 147), (0, 0, self.width, self.height), 3)
                    for x in range(10, self.width, 15):
                        for y in range(5, self.height, 10):
                            pygame.draw.circle(self.image, (255, 20, 147), (x, y), 2)
            
            # Mark as broken when timer expires
            if self.disappear_timer <= 0:
                self.broken = True

    def is_below_camera(self, camera_scroll, buffer_pixels):
        """Return True if platform bottom is below visible screen plus buffer.
        world_y uses rect.y; screen_y = world_y - camera_scroll.
        Condition matches: (world_y - camera_scroll) > SCREEN_HEIGHT + BUFFER
        We include platform height so full platform is off screen.
        """
        return (self.rect.y - camera_scroll) > (SCREEN_HEIGHT + buffer_pixels)
            
    def activate_power_up(self, doodler):
        """Activate power-up effects"""
        if self.platform_type == PlatformType.SPRING and not self.used:
            doodler.super_jump(1.5)
            self.used = True
            return "spring"
        elif self.platform_type == PlatformType.JETPACK and not self.used:
            doodler.super_jump(1.25)  # Reduced jetpack power (was 2.5)
            self.used = True
            return "jetpack"
        return None
    
    def apply_ice_physics(self, doodler):
        """Apply ice platform physics - reduced friction"""
        if self.platform_type == PlatformType.ICE:
            # Reduce friction significantly on ice platforms
            doodler.vel_x *= 0.98  # Much less friction than normal (normally 0.8)
            return True
        return False
    
    def apply_conveyor_effect(self, doodler):
        """Apply conveyor belt effect to doodler"""
        if self.platform_type == PlatformType.CONVEYOR:
            # Push the doodler in the conveyor direction
            doodler.vel_x += self.conveyor_direction * self.conveyor_speed * 0.3
            return True
        return False
    
    def get_portal_partner(self, all_platforms):
        """Find and set portal partner"""
        if self.platform_type == PlatformType.PORTAL and self.portal_partner is None:
            # Find another portal platform to pair with
            for platform in all_platforms:
                if (platform != self and 
                    platform.platform_type == PlatformType.PORTAL and 
                    platform.portal_partner is None):
                    self.portal_partner = platform
                    platform.portal_partner = self
                    return platform
        return None
    
    def _recreate_image(self, platform_type, game):
        """Recreate platform image for object pool reuse"""
        self.platform_type = platform_type
        self.width = 80
        self.height = 20
        
        # Get appropriate colors
        brown_color = game.get_color('BROWN') if game else BROWN
        blue_color = game.get_color('BLUE') if game else BLUE
        red_color = game.get_color('RED') if game else RED
        orange_color = game.get_color('ORANGE') if game else ORANGE
        light_blue_color = game.get_color('LIGHT_BLUE') if game else LIGHT_BLUE
        purple_color = game.get_color('PURPLE') if game else PURPLE
        white_color = game.get_color('WHITE') if game else WHITE
        pink_color = game.get_color('PINK') if game else PINK
        black_color = game.get_color('BLACK') if game else BLACK
        
        # Reset platform-specific attributes
        if hasattr(self, 'move_speed'):
            delattr(self, 'move_speed')
        if hasattr(self, 'move_direction'):
            delattr(self, 'move_direction')
        if hasattr(self, 'conveyor_direction'):
            delattr(self, 'conveyor_direction')
        if hasattr(self, 'conveyor_speed'):
            delattr(self, 'conveyor_speed')
        if hasattr(self, 'disappear_timer'):
            delattr(self, 'disappear_timer')
        if hasattr(self, 'warning_started'):
            delattr(self, 'warning_started')
        
        # Set platform appearance based on type (same logic as __init__)
        if platform_type == PlatformType.STATIC:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(brown_color)
        elif platform_type == PlatformType.MOVING:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(blue_color)
            self.move_speed = 2
            self.move_direction = random.choice([-1, 1])
        elif platform_type == PlatformType.BREAKABLE:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(white_color)
            pygame.draw.rect(self.image, black_color, (0, 0, self.width, self.height), 4)
            self.broken = False
        elif platform_type == PlatformType.SPRING:
            self.image = pygame.Surface((self.width, self.height + 10))
            self.image.fill(brown_color)
            pygame.draw.rect(self.image, red_color, (30, -10, 20, 10))
            self.height += 10
        elif platform_type == PlatformType.JETPACK:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(brown_color)
            pygame.draw.rect(self.image, orange_color, (25, -15, 30, 15))
        elif platform_type == PlatformType.ICE:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(light_blue_color)
            for i in range(0, self.width, 10):
                pygame.draw.line(self.image, white_color, (i, 2), (i + 5, 2), 2)
                pygame.draw.line(self.image, white_color, (i + 2, self.height - 3), (i + 7, self.height - 3), 2)
        elif platform_type == PlatformType.CONVEYOR:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(brown_color)
            self.conveyor_direction = random.choice([-1, 1])
            self.conveyor_speed = 1.5
            self.move_speed = 1
            self.move_direction = random.choice([-1, 1])
            arrow_color = (255, 255, 0)
            for i in range(10, self.width - 10, 15):
                if self.conveyor_direction == 1:
                    pygame.draw.polygon(self.image, arrow_color, [(i, 8), (i + 8, 10), (i, 12)])
                else:
                    pygame.draw.polygon(self.image, arrow_color, [(i + 8, 8), (i, 10), (i + 8, 12)])
        elif platform_type == PlatformType.PORTAL:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(purple_color)
            center_x, center_y = self.width // 2, self.height // 2
            for radius in range(5, 15, 3):
                color_intensity = 255 - (radius * 10)
                color = (color_intensity, 0, color_intensity)
                pygame.draw.circle(self.image, color, (center_x, center_y), radius, 2)
            self.portal_partner = None
        elif platform_type == PlatformType.DISAPPEARING:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(pink_color)
            pygame.draw.rect(self.image, pink_color, (0, 0, self.width, self.height), 3)
            for x in range(10, self.width, 15):
                for y in range(5, self.height, 10):
                    pygame.draw.circle(self.image, pink_color, (x, y), 2)
            self.disappear_timer = random.randint(120, 180)
            self.warning_started = False
        
        # Update rect size in case height changed
        self.rect = self.image.get_rect()
        self.rect.x = self.rect.x  # Keep current position
        self.rect.y = self.rect.y
        self.used = False

        # Apply colorblind pattern overlays for reused platforms
        self._apply_colorblind_pattern()

    def _apply_colorblind_pattern(self):
        """Overlay simple patterns when colorblind mode is active to distinguish types."""
        if not (self.game and self.game.settings.get("colorblind_mode")):
            return
        # Create a transparent overlay surface
        overlay = pygame.Surface((self.image.get_width(), self.image.get_height()), pygame.SRCALPHA)
        pattern_color = (0, 0, 0, 80)  # Semi-transparent dark pattern
        if self.platform_type == PlatformType.MOVING:
            # Diagonal stripes
            for x in range(-self.height, self.width, 10):
                pygame.draw.line(overlay, pattern_color, (x, 0), (x + self.height, self.height), 3)
        elif self.platform_type == PlatformType.SPRING:
            # Vertical stripes
            for x in range(0, self.width, 8):
                pygame.draw.line(overlay, pattern_color, (x, 0), (x, self.height), 2)
        elif self.platform_type == PlatformType.BREAKABLE:
            # Dots grid
            for x in range(6, self.width, 12):
                for y in range(6, self.height, 12):
                    pygame.draw.circle(overlay, pattern_color, (x, y), 3)
        elif self.platform_type == PlatformType.ICE:
            # Crosshatch
            for x in range(-self.height, self.width, 12):
                pygame.draw.line(overlay, pattern_color, (x, 0), (x + self.height, self.height), 2)
            for x in range(0, self.width + self.height, 12):
                pygame.draw.line(overlay, pattern_color, (x, 0), (x - self.height, self.height), 2)
        elif self.platform_type == PlatformType.CONVEYOR:
            # Double arrows emphasize direction
            for i in range(5, self.width - 5, 20):
                pygame.draw.polygon(overlay, pattern_color, [(i, 5), (i + 10, self.height // 2), (i, self.height - 5)])
        elif self.platform_type == PlatformType.PORTAL:
            # Concentric dots
            cx, cy = self.width // 2, self.height // 2
            for r in range(4, min(cx, cy), 6):
                pygame.draw.circle(overlay, pattern_color, (cx, cy), r, 1)
        elif self.platform_type == PlatformType.DISAPPEARING:
            # Large X
            pygame.draw.line(overlay, pattern_color, (0, 0), (self.width, self.height), 3)
            pygame.draw.line(overlay, pattern_color, (self.width, 0), (0, self.height), 3)

        # Blend overlay
        self.image.blit(overlay, (0, 0))

class Powerup(pygame.sprite.Sprite):
    """Collectible powerup items"""
    
    def __init__(self, x, y, powerup_type, game=None):
        super().__init__()
        self.powerup_type = powerup_type
        self.width = 30
        self.height = 30
        
        # Get appropriate colors
        red_color = game.get_color('RED') if game else RED
        orange_color = game.get_color('ORANGE') if game else ORANGE
        blue_color = game.get_color('BLUE') if game else BLUE
        white_color = game.get_color('WHITE') if game else WHITE
        black_color = game.get_color('BLACK') if game else BLACK
        gray_color = game.get_color('GRAY') if game else GRAY
        yellow_color = game.get_color('YELLOW') if game else YELLOW
        light_blue_color = game.get_color('LIGHT_BLUE') if game else LIGHT_BLUE
        
        # Create powerup appearance based on type
        if powerup_type == PowerupType.ROCKET:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Rocket shape
            pygame.draw.polygon(self.image, red_color, [(15, 0), (5, 25), (25, 25)])
            pygame.draw.polygon(self.image, orange_color, [(15, 5), (10, 20), (20, 20)])
            # Flame effect
            pygame.draw.polygon(self.image, yellow_color, [(10, 25), (15, 30), (20, 25)])
            
        elif powerup_type == PowerupType.MAGNET:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Magnet shape (horseshoe)
            pygame.draw.rect(self.image, red_color, (5, 5, 8, 20))
            pygame.draw.rect(self.image, blue_color, (17, 5, 8, 20))
            pygame.draw.rect(self.image, gray_color, (5, 5, 20, 8))
            # Magnetic field lines
            for i in range(3):
                pygame.draw.arc(self.image, black_color, (2 + i*2, 8, 26 - i*4, 15), 0, 3.14, 1)
                
        elif powerup_type == PowerupType.SHIELD:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Shield shape
            points = [(15, 2), (25, 8), (25, 18), (20, 28), (10, 28), (5, 18), (5, 8)]
            pygame.draw.polygon(self.image, light_blue_color, points)
            # Cross pattern
            pygame.draw.line(self.image, white_color, (15, 8), (15, 22), 2)
            pygame.draw.line(self.image, white_color, (10, 15), (20, 15), 2)
            
        elif powerup_type == PowerupType.TIME_SLOW:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Clock face
            pygame.draw.circle(self.image, white_color, (15, 15), 12)
            # Clock hands
            pygame.draw.line(self.image, black_color, (15, 15), (15, 8), 2)  # Hour hand
            pygame.draw.line(self.image, black_color, (15, 15), (20, 15), 2)  # Minute hand
            pygame.draw.circle(self.image, black_color, (15, 15), 2)  # Center
            
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        # Float animation
        self.float_offset = 0
        self.float_speed = 0.1
        self.original_y = y
        
    def update(self):
        """Update powerup animation"""
        self.float_offset += self.float_speed
        self.rect.centery = self.original_y + math.sin(self.float_offset) * 3
    
    def _create_image(self, powerup_type):
        """Recreate powerup image for object pool reuse"""
        self.powerup_type = powerup_type
        
        # Default colors (will be overridden by game colors when available)
        red_color = RED
        orange_color = ORANGE
        blue_color = BLUE
        white_color = WHITE
        black_color = BLACK
        gray_color = GRAY
        yellow_color = YELLOW
        light_blue_color = LIGHT_BLUE
        
        # Create powerup appearance based on type
        if powerup_type == PowerupType.ROCKET:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Rocket shape
            pygame.draw.polygon(self.image, red_color, [(15, 0), (5, 25), (25, 25)])
            pygame.draw.polygon(self.image, orange_color, [(15, 5), (10, 20), (20, 20)])
            # Flame effect
            pygame.draw.polygon(self.image, yellow_color, [(10, 25), (15, 30), (20, 25)])
            
        elif powerup_type == PowerupType.MAGNET:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Magnet shape (horseshoe)
            pygame.draw.rect(self.image, red_color, (5, 5, 8, 20))
            pygame.draw.rect(self.image, blue_color, (17, 5, 8, 20))
            pygame.draw.rect(self.image, gray_color, (5, 5, 20, 8))
            # Magnetic field lines
            for i in range(3):
                pygame.draw.arc(self.image, black_color, (2 + i*2, 8, 26 - i*4, 15), 0, 3.14, 1)
                
        elif powerup_type == PowerupType.SHIELD:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Shield shape
            points = [(15, 2), (25, 8), (25, 18), (20, 28), (10, 28), (5, 18), (5, 8)]
            pygame.draw.polygon(self.image, light_blue_color, points)
            # Cross pattern
            pygame.draw.line(self.image, white_color, (15, 8), (15, 22), 2)
            pygame.draw.line(self.image, white_color, (10, 15), (20, 15), 2)
            
        elif powerup_type == PowerupType.TIME_SLOW:
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            # Clock face
            pygame.draw.circle(self.image, white_color, (15, 15), 12)
            # Clock hands
            pygame.draw.line(self.image, black_color, (15, 15), (15, 8), 2)  # Hour hand
            pygame.draw.line(self.image, black_color, (15, 15), (20, 15), 2)  # Minute hand
            pygame.draw.circle(self.image, black_color, (15, 15), 2)  # Center

class TypingChallenge:
    """Typing challenge system for typing mode"""
    
    def __init__(self):
        self.words = [
            # Game & Action Words
            "jump", "high", "leap", "bounce", "fly", "soar", "climb", "rise",
            "spring", "bound", "vault", "hop", "skip", "launch", "ascend",
            "platform", "green", "doodle", "game", "pygame", "python", "code",
            "score", "level", "power", "boost", "rocket", "trampoline", "monster",
            "falling", "gravity", "physics", "velocity", "acceleration", "momentum",
            
            # Animals & Nature
            "quick", "brown", "fox", "jumps", "over", "lazy", "dog", "typing",
            "cat", "bird", "fish", "bear", "wolf", "eagle", "shark", "dolphin",
            "butterfly", "dragonfly", "spider", "ant", "bee", "ladybug", "grasshopper",
            "tree", "flower", "grass", "ocean", "mountain", "river", "forest",
            "cloud", "rain", "snow", "thunder", "lightning", "rainbow", "sunset",
            
            # Colors & Appearance
            "red", "blue", "yellow", "orange", "purple", "pink", "black", "white",
            "gray", "silver", "gold", "bronze", "crimson", "azure", "emerald",
            "bright", "dark", "light", "shadow", "glow", "sparkle", "shine",
            
            # Technology & Science
            "computer", "keyboard", "mouse", "screen", "digital", "internet",
            "algorithm", "function", "variable", "array", "object", "method",
            "physics", "chemistry", "biology", "mathematics", "geometry", "algebra",
            "atom", "molecule", "electron", "proton", "neutron", "energy",
            
            # Food & Kitchen
            "pizza", "burger", "pasta", "salad", "soup", "bread", "cheese",
            "apple", "banana", "orange", "grape", "berry", "melon", "peach",
            "coffee", "tea", "juice", "water", "milk", "soda", "smoothie",
            "chocolate", "vanilla", "strawberry", "caramel", "coconut",
            
            # Sports & Activities
            "soccer", "basketball", "tennis", "baseball", "football", "hockey",
            "swimming", "running", "cycling", "hiking", "dancing", "singing",
            "reading", "writing", "drawing", "painting", "cooking", "gardening",
            
            # Places & Buildings
            "house", "school", "library", "park", "beach", "city", "town",
            "museum", "theater", "hospital", "store", "restaurant", "cafe",
            "airport", "station", "bridge", "tower", "castle", "palace",
            
            # Time & Weather
            "morning", "afternoon", "evening", "night", "today", "tomorrow",
            "monday", "tuesday", "wednesday", "thursday", "friday", "saturday",
            "january", "february", "march", "april", "summer", "winter",
            "sunny", "cloudy", "windy", "stormy", "foggy", "humid", "freezing",
            
            # Emotions & Feelings
            "happy", "sad", "angry", "excited", "nervous", "calm", "peaceful",
            "surprised", "confused", "curious", "brave", "scared", "confident",
            "proud", "grateful", "hopeful", "creative", "inspired", "motivated",
            
            # Objects & Tools
            "hammer", "screwdriver", "wrench", "scissors", "knife", "spoon",
            "pencil", "pen", "paper", "book", "magazine", "newspaper", "letter",
            "phone", "camera", "watch", "glasses", "bottle", "cup", "plate",
            
            # Abstract Concepts
            "freedom", "justice", "peace", "love", "friendship", "courage",
            "wisdom", "knowledge", "truth", "beauty", "harmony", "balance",
            "progress", "success", "failure", "challenge", "opportunity", "adventure",
            
            # Action Words
            "running", "walking", "swimming", "flying", "driving", "sailing",
            "thinking", "learning", "teaching", "helping", "building", "creating",
            "exploring", "discovering", "traveling", "camping", "fishing", "hunting"
        ]
        self.current_word = ""
        self.typed_word = ""
        self.active = False
        self.font = pygame.font.Font(None, 36)
        
        # Timer system
        self.timer_duration = 5.0  # Default 5 seconds
        self.timer_start = 0
        self.timer_active = False
        
        # Difficulty settings
        self.difficulty = TypingDifficulty.MEDIUM
        self.difficulty_settings = {
            TypingDifficulty.EASY: {"time": 8.0, "lives": 3},
            TypingDifficulty.MEDIUM: {"time": 5.0, "lives": 2},
            TypingDifficulty.HARD: {"time": 3.0, "lives": 1},
            TypingDifficulty.EXTREME: {"time": 2.0, "lives": 0}
        }
        
    def set_difficulty(self, difficulty):
        """Set the typing challenge difficulty"""
        self.difficulty = difficulty
        self.timer_duration = self.difficulty_settings[difficulty]["time"]
        
    def get_max_lives(self):
        """Get maximum lives for current difficulty"""
        return self.difficulty_settings[self.difficulty]["lives"]
        
    def start_challenge(self, game=None):
        """Start a new typing challenge"""
        self.current_word = random.choice(self.words)
        self.typed_word = ""
        self.active = True
        self.timer_start = pygame.time.get_ticks()
        self.timer_active = True
        if game:
            game.play_sound('typing_start')
        
    def update(self, time_multiplier=1.0):
        """Update the typing challenge timer"""
        if not self.active or not self.timer_active:
            return False
            
        # Check if timer has expired (adjusted for time slow)
        current_time = pygame.time.get_ticks()
        elapsed_time = ((current_time - self.timer_start) / 1000.0) * time_multiplier
        
        if elapsed_time >= self.timer_duration:
            # Timer expired - player fails the challenge
            self.active = False
            self.timer_active = False
            return "timeout"
        
        return False
        
    def get_time_remaining(self):
        """Get remaining time as a percentage (0.0 to 1.0)"""
        if not self.timer_active:
            return 0.0
            
        current_time = pygame.time.get_ticks()
        elapsed_time = (current_time - self.timer_start) / 1000.0
        remaining_ratio = max(0.0, 1.0 - (elapsed_time / self.timer_duration))
        return remaining_ratio
        
    def handle_key(self, key, game=None):
        """Handle typing input"""
        if not self.active:
            return False
            
        if key == pygame.K_BACKSPACE:
            self.typed_word = self.typed_word[:-1]
            if game:
                game.play_sound('typing_wrong')
        else:
            char = pygame.key.name(key)
            if len(char) == 1 and char.isalpha():
                # Check if the character is correct for current position
                current_pos = len(self.typed_word)
                if current_pos < len(self.current_word) and char.lower() == self.current_word[current_pos]:
                    # Correct character
                    if game:
                        game.play_sound('typing_correct')
                else:
                    # Wrong character
                    if game:
                        game.play_sound('typing_wrong')
                
                self.typed_word += char.lower()
                
        # Check if word is complete
        if self.typed_word == self.current_word:
            self.active = False
            self.timer_active = False
            if game:
                game.play_sound('typing_complete')
            return True
        return False
        
    def draw(self, screen):
        """Draw typing challenge interface"""
        if not self.active:
            return
            
        # Draw background
        overlay = pygame.Surface((SCREEN_WIDTH, 160))
        overlay.fill(BLACK)
        overlay.set_alpha(128)
        screen.blit(overlay, (0, SCREEN_HEIGHT // 2 - 80))
        
        # (Difficulty text removed per requirement)
        
        # Draw target word (removed 'Type:' prefix per requirement)
        target_text = self.font.render(self.current_word, True, WHITE)
        screen.blit(target_text, (SCREEN_WIDTH // 2 - target_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        
        # Draw input box with typed text and blinking cursor (replacing 'You:' label)
        input_font = self.font
        # Render typed text in white for high contrast
        typed_surface = input_font.render(self.typed_word, True, WHITE)
        box_padding_x = 10
        box_padding_y = 6
        box_width = max(300, typed_surface.get_width() + box_padding_x * 2 + 8)  # Ensure minimum width
        box_height = typed_surface.get_height() + box_padding_y * 2
        box_x = SCREEN_WIDTH // 2 - box_width // 2
        box_y = SCREEN_HEIGHT // 2 - box_height // 2
        input_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        # Dark input box background with white border for visibility
        pygame.draw.rect(screen, (30,30,30), input_rect, border_radius=4)
        pygame.draw.rect(screen, WHITE, input_rect, 2, border_radius=4)
        # Center-align typed text inside the input box
        text_start_x = box_x + (box_width - typed_surface.get_width()) // 2
        text_start_y = box_y + box_padding_y
        screen.blit(typed_surface, (text_start_x, text_start_y))
        # Blinking cursor positioned after the centered text
        cursor_tick = pygame.time.get_ticks()
        if (cursor_tick // 500) % 2 == 0:
            cursor_x = text_start_x + typed_surface.get_width() + 2
            cursor_y = text_start_y
            cursor_h = typed_surface.get_height()
            pygame.draw.line(screen, WHITE, (cursor_x, cursor_y), (cursor_x, cursor_y + cursor_h), 2)
        
        # Draw timer bar
        if self.timer_active:
            bar_width = 300
            bar_height = 20
            bar_x = SCREEN_WIDTH // 2 - bar_width // 2
            bar_y = SCREEN_HEIGHT // 2 + 50
            
            # Background bar (gray)
            pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
            
            # Timer progress bar
            time_remaining = self.get_time_remaining()
            progress_width = int(bar_width * time_remaining)
            
            # Color changes as time runs out
            if time_remaining > 0.5:
                color = GREEN
            elif time_remaining > 0.25:
                color = YELLOW
            else:
                color = RED
                
            if progress_width > 0:
                pygame.draw.rect(screen, color, (bar_x, bar_y, progress_width, bar_height))
            
            # Timer text
            remaining_time = time_remaining * self.timer_duration
            timer_text = pygame.font.Font(None, 24).render(f"Time: {remaining_time:.1f}s", True, WHITE)
            screen.blit(timer_text, (bar_x, bar_y + bar_height + 5))

class TeleportEffect:
    """Visual effect for teleportation in typing mode"""
    
    def __init__(self, start_pos, end_pos):
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.active = True
        self.duration = 500  # milliseconds
        self.start_time = pygame.time.get_ticks()
        
    def update(self):
        """Update the teleport effect"""
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        
        if elapsed >= self.duration:
            self.active = False
            return False
        return True
        
    def draw(self, screen, camera_y=0):
        """Draw the teleport effect with camera transformation"""
        if not self.active:
            return
            
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        progress = min(elapsed / self.duration, 1.0)
        
        # Create particles along the teleport path
        num_particles = 8
        for i in range(num_particles):
            t = (i / num_particles + progress) % 1.0
            # World coordinates
            world_x = self.start_pos[0] + (self.end_pos[0] - self.start_pos[0]) * t
            world_y = self.start_pos[1] + (self.end_pos[1] - self.start_pos[1]) * t
            
            # Apply camera transformation (convert world to screen coordinates)
            screen_x = world_x
            screen_y = world_y - camera_y
            
            # Only draw if visible on screen
            if -50 <= screen_y <= SCREEN_HEIGHT + 50:
                # Particle properties
                alpha = int(255 * (1.0 - progress))
                size = int(8 * (1.0 - progress))
                
                if size > 0:
                    # Create surface with per-pixel alpha
                    particle_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    color_with_alpha = (*PURPLE, alpha)
                    pygame.draw.circle(particle_surf, color_with_alpha, (size, size), size)
                    screen.blit(particle_surf, (screen_x - size, screen_y - size))

class Particle:
    """Individual particle for various effects"""
    
    def __init__(self, x, y, vel_x, vel_y, color, size, lifetime, gravity=0.2):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
        self.initial_size = size
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.gravity = gravity
        
    def update(self):
        """Update particle physics"""
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += self.gravity
        self.vel_x *= 0.98  # Air resistance
        
        self.lifetime -= 1
        # Fade and shrink over time
        life_ratio = self.lifetime / self.max_lifetime
        self.size = max(1, int(self.initial_size * life_ratio))
        
        return self.lifetime > 0
    
    def draw(self, screen, camera_y=0):
        """Draw the particle"""
        if self.size > 0:
            screen_y = self.y - camera_y
            if -50 < screen_y < SCREEN_HEIGHT + 50:  # Only draw if on screen
                life_ratio = self.lifetime / self.max_lifetime
                # Create fading color
                if len(self.color) == 3:  # RGB
                    alpha = int(255 * life_ratio)
                    color_with_alpha = (*self.color, alpha)
                else:  # Already has alpha
                    color_with_alpha = self.color
                
                # Create surface with per-pixel alpha for smooth fading
                particle_surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
                pygame.draw.circle(particle_surf, color_with_alpha, (self.size, self.size), self.size)
                screen.blit(particle_surf, (self.x - self.size, screen_y - self.size))

class ParticleSystem:
    """Manages multiple particles for effects with performance optimizations"""
    
    def __init__(self, max_particles=500, pool_size=200):
        self.particles = []
        self.max_particles = max_particles
        self.cleanup_counter = 0
        self.cleanup_frequency = 60  # More frequent cleanup - every 1 second at 60 FPS
        self.particles_disabled = False
        self.disable_threshold = int(max_particles * 0.9)  # Disable at 90% capacity
        
        # Particle pool for reuse
        self.particle_pool = []
        self.pool_size = pool_size
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize particle pool for reuse"""
        for _ in range(self.pool_size):
            particle = Particle(0, 0, 0, 0, (255, 255, 255), 1, 1)
            self.particle_pool.append(particle)
    
    def _get_particle_from_pool(self, x, y, vel_x, vel_y, color, size, lifetime, gravity=0.2):
        """Get a particle from the pool or create new one"""
        if self.particle_pool:
            particle = self.particle_pool.pop()
            # Reset particle properties
            particle.x = x
            particle.y = y
            particle.vel_x = vel_x
            particle.vel_y = vel_y
            particle.color = color
            particle.initial_size = size
            particle.size = size
            particle.lifetime = lifetime
            particle.max_lifetime = lifetime
            particle.gravity = gravity
            return particle
        else:
            # Pool is empty, create new particle
            return Particle(x, y, vel_x, vel_y, color, size, lifetime, gravity)
    
    def _return_particle_to_pool(self, particle):
        """Return a particle to the pool for reuse"""
        if len(self.particle_pool) < self.pool_size:
            self.particle_pool.append(particle)
    
    def add_particles(self, x, y, count, colors, vel_range, size_range, lifetime_range, effect_type="default"):
        """Add multiple particles for an effect with limits"""
        # Check if particles are disabled due to high count
        if self.particles_disabled:
            return
        
        # Limit particle creation if approaching max capacity
        current_count = len(self.particles)
        if current_count > self.disable_threshold:
            self.particles_disabled = True
            return
        
        # Reduce count if it would exceed max particles
        available_slots = self.max_particles - current_count
        actual_count = min(count, available_slots)
        
        if actual_count <= 0:
            return
        
        for _ in range(actual_count):
            vel_x = random.uniform(-vel_range[0], vel_range[0])
            vel_y = random.uniform(-vel_range[1], vel_range[1])
            color = random.choice(colors)
            size = random.randint(size_range[0], size_range[1])
            lifetime = random.randint(lifetime_range[0], lifetime_range[1])
            
            # Adjust gravity based on effect type
            gravity = 0.1 if effect_type == "powerup" else 0.2
            
            particle = self._get_particle_from_pool(x, y, vel_x, vel_y, color, size, lifetime, gravity)
            self.particles.append(particle)
    
    def create_jump_effect(self, x, y):
        """Create particles for jumping"""
        if self.particles_disabled:
            return
        colors = [(255, 255, 255), (200, 200, 255), (150, 150, 255)]
        count = 4 if len(self.particles) > self.max_particles * 0.7 else 8  # Reduce when at 70% capacity
        self.add_particles(x, y, count, colors, (3, 2), (2, 4), (30, 50))
    
    def create_break_effect(self, x, y):
        """Create particles for breaking platforms"""
        if self.particles_disabled:
            return
        colors = [(139, 69, 19), (160, 82, 45), (210, 180, 140)]  # Brown shades
        count = 6 if len(self.particles) > self.max_particles * 0.7 else 12  # Reduce when at 70% capacity
        self.add_particles(x, y, count, colors, (4, 3), (2, 6), (40, 70))
    
    def create_powerup_effect(self, x, y, powerup_type):
        """Create particles for powerup collection"""
        if self.particles_disabled:
            return
        if powerup_type == PowerupType.ROCKET:
            colors = [(255, 0, 0), (255, 165, 0), (255, 255, 0)]  # Red to yellow
        elif powerup_type == PowerupType.MAGNET:
            colors = [(255, 0, 255), (128, 0, 128), (75, 0, 130)]  # Purple/magenta
        elif powerup_type == PowerupType.SHIELD:
            colors = [(0, 191, 255), (135, 206, 235), (255, 255, 255)]  # Blue to white
        elif powerup_type == PowerupType.TIME_SLOW:
            colors = [(255, 215, 0), (255, 255, 224), (255, 250, 205)]  # Golden
        else:
            colors = [(255, 255, 255)]
        
        count = 8 if len(self.particles) > self.max_particles * 0.7 else 15  # Reduce when at 70% capacity
        self.add_particles(x, y, count, colors, (5, 4), (3, 7), (60, 90), "powerup")
    
    def create_spring_effect(self, x, y):
        """Create particles for spring bounce"""
        if self.particles_disabled:
            return
        colors = [(255, 0, 0), (255, 100, 100), (255, 200, 200)]  # Red shades
        count = 5 if len(self.particles) > self.max_particles * 0.7 else 10  # Reduce when at 70% capacity
        self.add_particles(x, y, count, colors, (4, 6), (3, 5), (50, 80))
    
    def create_jetpack_effect(self, x, y):
        """Create particles for jetpack boost"""
        if self.particles_disabled:
            return
        colors = [(255, 165, 0), (255, 69, 0), (255, 140, 0)]  # Orange shades
        count = 8 if len(self.particles) > self.max_particles * 0.7 else 15  # Reduce when at 70% capacity
        self.add_particles(x, y, count, colors, (5, 8), (4, 8), (70, 100))
    
    def update(self):
        """Update all particles with batching and periodic cleanup"""
        self.cleanup_counter += 1
        
        # Batch update particles and return dead ones to pool
        active_particles = []
        dead_particles = []
        
        for particle in self.particles:
            if particle.update():
                active_particles.append(particle)
            else:
                dead_particles.append(particle)
        
        # Return dead particles to pool
        for particle in dead_particles:
            self._return_particle_to_pool(particle)
        
        self.particles = active_particles
        
        # Periodic cleanup regardless of lifetime (every 2 seconds)
        if self.cleanup_counter >= self.cleanup_frequency:
            self._periodic_cleanup()
            self.cleanup_counter = 0
        
        # Re-enable particles if count drops sufficiently
        if self.particles_disabled and len(self.particles) < self.max_particles * 0.5:
            self.particles_disabled = False
    
    def _periodic_cleanup(self):
        """Perform periodic cleanup of old particles regardless of lifetime"""
        if len(self.particles) > self.max_particles * 0.8:  # Clean up if over 80% capacity
            # Sort by lifetime and remove oldest 20%
            self.particles.sort(key=lambda p: p.lifetime)
            cleanup_count = int(len(self.particles) * 0.2)
            
            # Return removed particles to pool
            for particle in self.particles[:cleanup_count]:
                self._return_particle_to_pool(particle)
            
            self.particles = self.particles[cleanup_count:]
    
    def force_cleanup(self, target_count=None):
        """Force cleanup to reduce particle count"""
        if target_count is None:
            target_count = self.max_particles // 2
        
        if len(self.particles) > target_count:
            # Sort by lifetime and keep only the youngest particles
            self.particles.sort(key=lambda p: p.lifetime, reverse=True)
            
            # Return excess particles to pool
            excess_particles = self.particles[target_count:]
            for particle in excess_particles:
                self._return_particle_to_pool(particle)
            
            self.particles = self.particles[:target_count]
            self.particles_disabled = False
    
    def get_particle_count(self):
        """Get current particle count for debugging"""
        return len(self.particles)
    
    def is_disabled(self):
        """Check if particle system is currently disabled"""
        return self.particles_disabled
    
    def update_settings(self, max_particles=None, pool_size=None, performance_mode=False):
        """Update particle system settings"""
        if max_particles is not None and max_particles != self.max_particles:
            self.max_particles = max_particles
            self.disable_threshold = int(max_particles * 0.9)
            
            # Force cleanup if current count exceeds new limit
            if len(self.particles) > max_particles:
                self.force_cleanup(max_particles)
        
        if performance_mode:
            # In performance mode, use more aggressive limits
            self.max_particles = min(self.max_particles, 200)
            self.disable_threshold = int(self.max_particles * 0.7)
            self.cleanup_frequency = 60  # Cleanup more frequently
            
            if len(self.particles) > self.max_particles:
                self.force_cleanup()
    
    def get_performance_stats(self):
        """Get performance statistics for debugging"""
        return {
            "particle_count": len(self.particles),
            "max_particles": self.max_particles,
            "pool_size": len(self.particle_pool),
            "particles_disabled": self.particles_disabled,
            "cleanup_counter": self.cleanup_counter
        }
    
    def draw(self, screen, camera_y=0):
        """Draw all particles with batching"""
        if not self.particles:
            return
        
        # Batch particles by similar properties for more efficient drawing
        for particle in self.particles:
            particle.draw(screen, camera_y)

# ============================================================================
# MAIN GAME CLASS
# ============================================================================

class Game:
    """Main game class"""
    
    def __init__(self):
        # Ensure pygame (and font subsystem) are initialized before any font usage in composed objects
        if not pygame.get_init():
            pygame.init()
        if not pygame.font.get_init():
            pygame.font.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Doodle Jump")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.running = True
        self.game_state = GameState.MENU
        self.game_mode = GameMode.NORMAL
        self.score = 0
        self.camera_y = 0
        self.target_camera_y = 0  # For smooth scrolling
        self.game_over = False
        
        # Track initial doodler position for absolute death limits
        self.initial_doodler_y = 0
        self.max_fall_distance = 800  # Maximum distance doodler can fall from initial position (reduced safety net)
        
        # High score system
        self.high_scores_file = "high_scores.json"
        self.high_scores = self.load_high_scores()
        self.new_high_score = False
        self.celebration_timer = 0
        
        # Display settings
        self.fullscreen = False
        self.windowed_size = (SCREEN_WIDTH, SCREEN_HEIGHT)
        
        # Menu state
        self.menu_selection = 0
        self.menu_options = ["Play Game", "Start Typing Mode", "Instructions", "Statistics", "Settings", "Quit"]
        
        # Play Game submenu state
        self.play_game_selection = 0
        self.play_game_options = ["Normal Mode", "Hard Mode", "Back to Menu"]
        
        # Difficulty selection state
        self.difficulty_selection = 0
        self.difficulty_options = ["Easy (8s, 3 lives)", "Medium (5s, 2 lives)", "Hard (3s, 1 life)", "Extreme (2s, 0 lives)"]
        self.selected_difficulty = TypingDifficulty.MEDIUM
        
        # Lives system
        self.typing_lives = 2  # Default medium difficulty
        self.max_typing_lives = 2
        
        # Enhanced sprite groups with layered rendering
        self.all_sprites = pygame.sprite.LayeredUpdates()
        self.platforms = pygame.sprite.LayeredUpdates()
        self.powerups = pygame.sprite.LayeredUpdates()
        
        # Performance optimizations
        self.visible_platforms = pygame.sprite.LayeredUpdates()  # Culled platforms for drawing
        self.platform_pool = PlatformPool()  # Object pooling for platforms
        self.powerup_pool = PowerupPool()  # Object pooling for powerups
        self.particle_pool = ParticlePool(200)  # Object pooling for particles
        
        # Comprehensive object pooling system
        self.rect_pool = RectPool(200)  # Pool for pygame.Rect objects
        self.vector_pool = Vector2Pool(100)  # Pool for 2D vector objects
        self.surface_pool = SurfacePool()  # Pool for pygame.Surface objects
        self.color_pool = ColorPool()  # Pool for color tuples
        
        self.spatial_grid = SpatialGrid(SCREEN_WIDTH, SCREEN_HEIGHT + 2000, 100)  # Spatial partitioning
        
        # Advanced collision detection systems
        self.quadtree = QuadTree(pygame.Rect(0, -2000, SCREEN_WIDTH, SCREEN_HEIGHT + 4000))
        self.spatial_hash = SpatialHash(75)  # Smaller cell size for better precision
        self.batch_processor = BatchCollisionProcessor()
        self.collision_system_type = "spatial_grid"  # Can switch between: spatial_grid, quadtree, spatial_hash
        
        # Advanced rendering optimization systems
        self.dirty_rect_manager = DirtyRectManager(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.hardware_accel_manager = HardwareAccelerationManager()
        self.sprite_batcher = SpriteBatcher()
        
        # Rendering settings
        self.use_dirty_rects = False  # Disable dirty rectangle rendering (fixes visual glitches)
        self.use_hardware_accel = True  # Enable hardware acceleration
        self.use_sprite_batching = False  # Disable sprite batching (may cause issues)
        
        # Platform management settings (adjusted based on game mode)
        self.set_platform_limits_for_mode()  # Set limits based on current game mode
        self.platform_cleanup_distance = SCREEN_HEIGHT * 5.0  # Much larger cleanup distance
        self.platform_cleanup_counter = 0
        self.platform_cleanup_frequency = 10  # Aggressive cleanup - every 10 frames for low platform limit
        self.platform_load_distance = SCREEN_HEIGHT * 6.0  # Much larger load distance to prevent gaps
        
        # Spatial structure optimization settings
        self.spatial_update_counter = 0
        self.spatial_update_frequency = 120  # Update spatial structures every 2 seconds at 60 FPS
        self.spatial_structures_dirty = True  # Track if structures need updating
        
        # Teleport effects optimization settings
        self.max_teleport_effects = 50  # Maximum teleport effects limit
        self.teleport_cleanup_counter = 0
        self.teleport_cleanup_frequency = 180  # Cleanup every 3 seconds at 60 FPS
        
        # Aggressive sprite cleanup settings
        self.sprite_cleanup_counter = 0
        self.sprite_cleanup_frequency = 180  # Cleanup every 3 seconds at 60 FPS
        self.max_powerups = 20  # Maximum powerups on screen
        self.powerup_cleanup_distance = SCREEN_HEIGHT * 4  # Remove powerups this far below camera
        
        # Powerup spacing and frequency control
        self.last_powerup_y = None  # Track last powerup Y position for spacing
        self.min_powerup_spacing = 300  # Minimum vertical distance between powerups
        
        # Path generation system (replaces dynamic generation)
        self.path_platforms = []  # Pre-generated path of platforms
        self.path_height = 50000  # Total height of the pre-generated path
        self.path_generated = False  # Track if path has been generated
        self.current_path_index = 0  # Track which platforms are currently active
        
        # Platform placement variation and anti-clustering system
        self.recent_platform_positions = []  # Track recent platform positions to avoid clustering
        self.max_position_history = 10  # Keep track of last 10 platforms
        self.placement_direction = 0  # Current placement direction: -1=left, 0=center, 1=right
        self.direction_change_counter = 0  # Counter for changing direction
        self.min_horizontal_separation = 120  # Minimum horizontal distance between consecutive platforms
        self.screen_thirds = [SCREEN_WIDTH // 3, 2 * SCREEN_WIDTH // 3]  # Divide screen into thirds for distribution
        
        # Adaptive performance monitoring
        self.frame_times = []
        self.performance_mode = False
        self.fps_check_interval = 600  # Check FPS every 10 seconds
        self.fps_check_counter = 0
        self.target_fps = 60
        self.min_acceptable_fps = 45

        # On-screen platform recycling mode (spawn within visible area, recycle at top)
        # Enables simple, stable platform lifecycle without safety nets
        self.on_screen_platform_loop = True
        
        # Typing system
        self.typing_challenge = TypingChallenge()
        
        # Tutorial system
        self.tutorial = Tutorial(self)
        
        # Statistics system
        self.statistics = GameStatistics()
        self.load_statistics()
        self.game_start_time = None
        
        # Time slow powerup
        self.time_slow_active = False
        self.time_slow_timer = 0
        self.time_slow_multiplier = 0.5  # Slow down to 50%
        
        # Game objects (will be created when starting game)
        self.doodler = None
        
        # Fonts
        self.font = pygame.font.Font(None, 36)
        self.large_font = pygame.font.Font(None, 72)
        
        # Visual effects (optimized with deque and maximum limit)
        self.teleport_effects = deque(maxlen=self.max_teleport_effects)
        
        # Pause functionality
        self.paused = False
        self.saved_game_state = None
        
        # Screenshot functionality
        self.screenshot_message = ""
        self.screenshot_timer = 0
        
        # Mouse support
        self.menu_button_rects = []
        self.difficulty_button_rects = []
        self.game_over_button_rects = []
        self.pause_button_rects = []
        
        # Sound effects (optional - will handle missing files gracefully)
        self.sounds = {}
        self.load_sounds()
        
        # Settings system
        self.settings_file = "settings.json"
        self.settings = self.load_settings()
        self.apply_audio_settings()
        
        # Initialize particle system after settings are loaded
        max_particles = self.settings.get("max_particles", 500)
        pool_size = self.settings.get("particle_pool_size", 200)
        self.particle_system = ParticleSystem(max_particles, pool_size)
        
        # Apply color scheme based on settings
        self.update_color_scheme()
        
        # Settings menu state with tabs and collapsible sections
        self.settings_selection = 0
        self.current_settings_tab = 0
        self.settings_tab_names = ["Audio", "Visual", "Text", "Controls", "Game"]
        
        # Organized settings structure with collapsible sections
        self.settings_structure = {
            "Audio": {
                "Volume Control": {
                    "expanded": True,
                    "options": ["Master Volume", "SFX Volume", "Music Volume"]
                },
                "Audio Options": {
                    "expanded": True, 
                    "options": ["Music Toggle"]
                }
            },
            "Visual": {
                "Display Effects": {
                    "expanded": True,
                    "options": ["Particle Effects", "Colorblind Mode", "Smooth Scrolling"]
                },
                "Background Colors": {
                    "expanded": True,
                    "options": ["Background R", "Background G", "Background B"]
                },
                "Doodler Colors": {
                    "expanded": True,
                    "options": ["Doodler R", "Doodler G", "Doodler B"]
                },
                "Palette Preview": {
                    "expanded": False,
                    "options": []
                },
                "Performance": {
                    "expanded": False,
                    "options": ["Scroll Speed"]
                }
            },
            "Text": {
                "Text Colors": {
                    "expanded": True,
                    "options": ["Menu Text Color", "UI Text Color", "Score Text Color"]
                }
            },
            "Controls": {
                "Key Bindings": {
                    "expanded": True,
                    "options": ["Key Bindings"]
                }
            },
            "Game": {
                "Gameplay": {
                    "expanded": True,
                    "options": ["Immediate Death", "Safety Net", "Reset High Scores"]
                },
                "Tutorial": {
                    "expanded": True,
                    "options": ["Tutorial"]
                }
            }
        }
        
        # Current navigation state
        self.current_section = None
        self.current_option = 0
        self.settings_button_rects = []
        self.tab_button_rects = []
        self.section_button_rects = []
        self.slider_rects = []  # Track slider rectangles for mouse interaction
        
        # Mouse slider interaction state
        self.dragging_slider = False
        self.dragging_slider_index = None
        self.mouse_down_on_slider = False
        
        # Text input state for RGB fields
        self.text_input_active = False
        self.text_input_field = None  # Which RGB field is being edited (8-13 for settings indices)
        self.text_input_text = ""
        self.text_input_rects = []  # Track input field rectangles for mouse interaction
        
        # High scores reset confirmation state
        self.reset_confirmation_active = False
        self.reset_confirmation_timer = 0
        
        # Validate settings structure
        self.validate_settings_structure()
        
        # Key binding state
        self.in_key_binding_menu = False
        self.key_binding_selection = 0
        self.key_binding_options = ["Move Left", "Move Right", "Pause", "Restart", "Menu Up", "Menu Down", "Menu Select", "Menu Back", "Fullscreen", "Back to Settings"]
        self.key_binding_keys = ["move_left", "move_right", "pause", "restart", "menu_up", "menu_down", "menu_select", "menu_back", "fullscreen"]
        self.key_binding_button_rects = []
        self.waiting_for_key = False
        self.remapping_key_index = 0  # Which key in the action we're remapping (0 or 1)
        self.remapping_action = None
        self.adjusting_setting = None  # Which setting is being adjusted
        
        # Background music
        self.background_music = None
        self.music_loaded = False
        self.load_background_music()

    # =========================================================================
    # SETTINGS AND DATA MANAGEMENT
    # =========================================================================
        
    def load_settings(self):
        """Load settings from JSON file"""
        default_settings = {
            "master_volume": 0.7,
            "sfx_volume": 0.8,
            "music_volume": 0.6,
            "music_enabled": True,
            "particles_enabled": True,
            "colorblind_mode": False,
            "tutorial_enabled": True,
            "tutorial_completed": False,
            "scroll_smooth": True,
            "scroll_speed": 0.25,
            "scroll_threshold": 200,
            "max_particles": 500,
            "particle_pool_size": 200,
            "performance_mode": False,
            # Custom color settings (RGB values 0-255)
            "background_color_r": 173,  # Default LIGHT_BLUE
            "background_color_g": 216,
            "background_color_b": 230,
            "doodler_color_r": 0,       # Default GREEN
            "doodler_color_g": 255,
            "doodler_color_b": 0,
            # Text color settings (simple presets: white, gray, black)
            "menu_text_color": "black",     # Default BLACK for menu text
            "ui_text_color": "black",       # Default BLACK for UI text
            "score_text_color": "white",    # Default WHITE for score text
            # Death settings
            "immediate_death": True,    # Die immediately when falling off screen bottom
            "safety_net_enabled": False,  # Generate safety platforms to prevent death
            "key_bindings": {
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
            }
        }
        
        try:
            with open(self.settings_file, 'r') as f:
                settings = json.load(f)
                # Ensure all default keys exist
                for key, value in default_settings.items():
                    if key not in settings:
                        settings[key] = value
                return settings
        except (FileNotFoundError, json.JSONDecodeError):
            return default_settings
    
    def save_settings(self):
        """Save settings to JSON file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except IOError:
            pass  # Fail silently if can't save

    def load_statistics(self):
        """Load statistics from file"""
        statistics_file = 'statistics.json'
        try:
            if os.path.exists(statistics_file):
                with open(statistics_file, 'r') as f:
                    stats_data = json.load(f)
                    self.statistics.load_from_dict(stats_data)
        except Exception as e:
            print(f"Error loading statistics: {e}")
            # Create default statistics file
            self.save_statistics()

    def save_statistics(self):
        """Save statistics to file"""
        statistics_file = 'statistics.json'
        try:
            with open(statistics_file, 'w') as f:
                json.dump(self.statistics.to_dict(), f, indent=4)
        except Exception as e:
            print(f"Error saving statistics: {e}")
    
    def take_screenshot(self):
        """Take and save a screenshot of the current game screen"""
        try:
            # Create screenshots directory if it doesn't exist
            screenshots_dir = "screenshots"
            if not os.path.exists(screenshots_dir):
                os.makedirs(screenshots_dir)
            
            # Generate filename with timestamp
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"doodle_jump_{timestamp}.png"
            filepath = os.path.join(screenshots_dir, filename)
            
            # Save the current screen
            pygame.image.save(self.screen, filepath)
            
            # Show confirmation message
            self.screenshot_message = f"Screenshot saved: {filename}"
            self.screenshot_timer = 180  # Show for 3 seconds at 60 FPS
            
            print(f"Screenshot saved: {filepath}")
            
        except Exception as e:
            print(f"Error taking screenshot: {e}")
            self.screenshot_message = "Screenshot failed!"
            self.screenshot_timer = 120
    
    def toggle_pause(self):
        """Toggle between playing and paused state"""
        if self.game_state == GameState.PLAYING:
            # Save current state and pause
            self.play_sound('pause')
            self.paused = True
            self.saved_game_state = GameState.PLAYING
            self.game_state = GameState.PAUSED
        elif self.game_state == GameState.PAUSED:
            # Resume game
            self.play_sound('unpause')
            self.paused = False
            self.game_state = self.saved_game_state or GameState.PLAYING
    
    # (deprecated duplicate restart_game removed; consolidated into the later definition)
            
    def get_key_name(self, key):
        """Get display name for pygame key constant"""
        key_names = {
            pygame.K_LEFT: "Left Arrow",
            pygame.K_RIGHT: "Right Arrow", 
            pygame.K_UP: "Up Arrow",
            pygame.K_DOWN: "Down Arrow",
            pygame.K_a: "A",
            pygame.K_d: "D",
            pygame.K_w: "W",
            pygame.K_s: "S",
            pygame.K_SPACE: "Space",
            pygame.K_RETURN: "Enter",
            pygame.K_ESCAPE: "Escape",
            pygame.K_F11: "F11",
            pygame.K_LSHIFT: "Left Shift",
            pygame.K_RSHIFT: "Right Shift",
            pygame.K_LCTRL: "Left Ctrl",
            pygame.K_RCTRL: "Right Ctrl",
            pygame.K_LALT: "Left Alt",
            pygame.K_RALT: "Right Alt",
            pygame.K_TAB: "Tab"
        }
        
        # Add number keys
        for i in range(10):
            key_names[pygame.K_0 + i] = str(i)
            
        # Add letter keys
        for i in range(26):
            if pygame.K_a + i not in key_names:
                key_names[pygame.K_a + i] = chr(ord('A') + i)
        
        return key_names.get(key, f"Key {key}")
        
    def is_key_pressed(self, action):
        """Check if any key bound to action is pressed"""
        keys = pygame.key.get_pressed()
        for key in self.settings["key_bindings"].get(action, []):
            if keys[key]:
                return True
        return False
        
    def is_key_for_action(self, key, action):
        """Check if a specific key is bound to an action"""
        return key in self.settings["key_bindings"].get(action, [])
    
    def apply_audio_settings(self):
        """Apply audio settings to pygame mixer"""
        # Set overall mixer volume based on master volume
        master_vol = self.settings["master_volume"]
        
        # Apply to sound effects
        for sound in self.sounds.values():
            if sound:
                sound.set_volume(self.settings["sfx_volume"] * master_vol)
        
        # Apply to background music
        self.update_music_playback()
    
    def load_background_music(self):
        """Load background music if available"""
        try:
            sounds_dir = os.path.join(os.path.dirname(__file__), "sounds")
            # Look for bgm files first, then fallback to background files
            music_files = ["bgm.mp3", "bgm.ogg", "bgm.wav", "background.mp3", "background.ogg", "background.wav"]
            
            for music_file in music_files:
                music_path = os.path.join(sounds_dir, music_file)
                if os.path.exists(music_path):
                    pygame.mixer.music.load(music_path)
                    self.music_loaded = True
                    # Start playing background music on loop if enabled
                    self.update_music_playback()
                    break
        except (pygame.error, FileNotFoundError):
            self.music_loaded = False
    
    def update_music_playback(self):
        """Update music playback based on current settings"""
        if not hasattr(self, 'music_loaded') or not self.music_loaded:
            return
            
        if self.settings["music_enabled"]:
            # Check if music is already playing
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(-1)  # Loop indefinitely
            # Update volume
            music_vol = self.settings["music_volume"] * self.settings["master_volume"]
            pygame.mixer.music.set_volume(music_vol)
        else:
            # Stop the music if it's playing
            pygame.mixer.music.stop()
    
    def check_music_playback(self):
        """Ensure background music keeps playing if it should be"""
        # Only check every 3 seconds to avoid performance impact
        if not hasattr(self, '_music_check_counter'):
            self._music_check_counter = 0
        
        self._music_check_counter += 1
        if self._music_check_counter >= 180:  # 3 seconds at 60 FPS
            self._music_check_counter = 0
            
            # If music should be playing but isn't, restart it
            if (self.settings["music_enabled"] and 
                hasattr(self, 'music_loaded') and 
                self.music_loaded and 
                not pygame.mixer.music.get_busy()):
                pygame.mixer.music.play(-1)  # Loop indefinitely
        
    def load_sounds(self):
        """Load sound effects if available"""
        sound_files = {
            # Movement and jumping sounds
            'jump': 'jump.wav',
            'bounce': 'bounce.wav',
            'land': 'land.wav',
            'fall': 'fall.wav',
            
            # Platform sounds
            'break': 'break.wav',
            'spring': 'spring.wav',
            'moving_platform': 'moving.wav',
            'ice_slide': 'ice.wav',
            'conveyor': 'conveyor.wav',
            'disappear': 'disappear.wav',
            
            # Powerup sounds
            'powerup_collect': 'powerup.wav',
            'jetpack': 'jetpack.wav',
            'rocket': 'rocket.wav',
            'magnet': 'magnet.wav',
            'shield': 'shield.wav',
            'time_slow': 'time_slow.wav',
            
            # Special effects
            'teleport': 'teleport.wav',
            'portal': 'portal.wav',
            'explosion': 'explosion.wav',
            
            # UI and menu sounds
            'menu_select': 'menu_select.wav',
            'menu_hover': 'menu_hover.wav',
            'menu_back': 'menu_back.wav',
            'button_click': 'button_click.wav',
            
            # Typing mode sounds
            'typing_correct': 'type_correct.wav',
            'typing_wrong': 'type_wrong.wav',
            'typing_complete': 'type_complete.wav',
            'typing_timeout': 'type_timeout.wav',
            'typing_start': 'type_start.wav',
            
            # Game state sounds
            'game_over': 'game_over.wav',
            'high_score': 'high_score.wav',
            'level_up': 'level_up.wav',
            'achievement': 'achievement.wav',
            'pause': 'pause.wav',
            'unpause': 'unpause.wav'
        }
        
        for sound_name, filename in sound_files.items():
            try:
                # Check if sounds directory exists
                sounds_dir = os.path.join(os.path.dirname(__file__), "sounds")
                if os.path.exists(sounds_dir):
                    sound_path = os.path.join(sounds_dir, filename)
                    if os.path.exists(sound_path):
                        self.sounds[sound_name] = pygame.mixer.Sound(sound_path)
                    else:
                        self.sounds[sound_name] = None
                else:
                    self.sounds[sound_name] = None
            except (pygame.error, FileNotFoundError):
                self.sounds[sound_name] = None  # Handle missing sound files

    # =========================================================================
    # UTILITY METHODS AND HELPERS
    # =========================================================================
                
    def play_sound(self, sound_name):
        """Play sound effect if available"""
        if sound_name in self.sounds and self.sounds[sound_name]:
            # Apply current volume settings
            volume = self.settings["sfx_volume"] * self.settings["master_volume"]
            sound_copy = self.sounds[sound_name]
            sound_copy.set_volume(volume)
            sound_copy.play()

    def get_jump_power(self):
        """Return mode-aware jump power.
        Align Hard mode with Normal so both share the same jump physics.
        """
        base = JUMP_POWER
        if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
            return base * 0.5  # Use same reduced jump as Normal for Hard
        return base

    def clear_collection(self, collection):
        """Safely clear a sprite Group or generic container.
        - For pygame.sprite.Group / LayeredUpdates: use empty()
        - For list/set/dict: use clear()
        - Fallback: remove items individually.
        """
        if collection is None:
            return
        try:
            # Pygame Group API
            if hasattr(collection, 'empty') and callable(collection.empty):
                collection.empty()
                return
            # Generic containers
            if hasattr(collection, 'clear') and callable(collection.clear):
                collection.clear()
                return
            # Fallback iteration
            for item in list(collection):
                try:
                    collection.remove(item)
                except Exception:
                    pass
        except Exception:
            pass

    # =========================================================================
    # GAME INITIALIZATION AND SETUP
    # =========================================================================
            
    def init_game_objects(self):
        """Initialize game objects for a new game"""
        # Clear existing sprites
        self.all_sprites.empty()
        self.platforms.empty()
        # Reset frame counter for starting platform grace period
        self.frames_since_start = 0
        
        # Reset game state
        self.score = 0
        self.camera_y = 0
        self.target_camera_y = 0  # Reset smooth scrolling target
        self.game_over = False
        
        # Create doodler
        self.doodler = Doodler(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, self)
        self.initial_doodler_y = SCREEN_HEIGHT - 100  # Track starting position for absolute fall limit
        
        # Track doodler's highest position for hard mode starting platform management
        self.doodler_highest_y = SCREEN_HEIGHT - 100
        
        self.all_sprites.add(self.doodler)
        
        # Prevent infinite bounce loops
        self.last_bounce_platform = None
        self.bounce_cooldown = 0
        
        # Track invalid collision loops
        self.last_invalid_platform = None
        self.invalid_collision_count = 0
        
        # Reset powerup spacing tracking
        self.last_powerup_y = None
        
        # Reset platform placement tracking
        self.recent_platform_positions = []
        self.placement_direction = 0
        self.direction_change_counter = 0
        
        # Reset path generation
        self.path_generated = False
        self.path_platforms = []
        self.current_path_index = 0
        
        # Generate full upward path of platforms first (including special types & powerups)
        # This must be called BEFORE generate_initial_platforms so path data is available
        self.generate_platform_path()
        
        # Create initial platforms from the generated path (now that path exists)
        self.generate_initial_platforms()
        
        # Force update spatial structures with initial platforms
        self.update_spatial_structures(force_update=True)
        
        # Reset typing challenge
        self.typing_challenge.active = False
        
        # Reset lives for typing moden
        if self.game_mode == GameMode.TYPING:
            self.typing_lives = self.max_typing_lives
        
        # Clear visual effects
        self.teleport_effects = deque(maxlen=self.max_teleport_effects)

    # =========================================================================
    # PLATFORM GENERATION AND MANAGEMENT
    # =========================================================================
        
    def set_platform_limits_for_mode(self):
        """Set platform generation limits based on current game mode"""
        if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
            # Align Hard with Normal for identical feel
            self.max_platforms = 10
        else:
            # Typing mode gets more platforms for better stability
            self.max_platforms = 10
    
    def check_platform_overlap(self, x, y, width=320, height=15):
        """Check if a platform at the given position would overlap with existing platforms
        Default width adjusted to 160 to match new long platform width.
        """
        width = 160 if width == 320 else width
        # Create a temporary rect for the proposed platform
        proposed_rect = pygame.Rect(x, y, width, height)
        
        # Check against all existing platforms
        for platform in self.platforms:
            if proposed_rect.colliderect(platform.rect):
                return True
        return False
    
    def find_non_overlapping_position(self, initial_x, initial_y, max_attempts=20, width=320, height=15):
        """Find a position near the initial coordinates that doesn't overlap with existing platforms
        Default width adjusted to 160 to match new long platform width.
        """
        width = 160 if width == 320 else width
        # Try the initial position first
        if not self.check_platform_overlap(initial_x, initial_y, width, height):
            return initial_x, initial_y
        
        # Try systematic grid search first (more reliable than random)
        grid_size = 20
        for radius in range(1, max_attempts // 2):
            search_range = radius * grid_size
            
            # Try positions in a grid pattern around the initial position
            for x_offset in range(-search_range, search_range + 1, grid_size):
                for y_offset in range(-search_range // 2, search_range // 2 + 1, grid_size // 2):
                    new_x = initial_x + x_offset
                    new_y = initial_y + y_offset
                    
                    # Keep within screen bounds
                    new_x = max(40, min(SCREEN_WIDTH - width - 40, new_x))
                    new_y = max(0, new_y)
                    
                    if not self.check_platform_overlap(new_x, new_y, width, height):
                        return new_x, new_y
        
        # If grid search fails, try random positions as backup
        for attempt in range(max_attempts // 2):
            offset_range = (attempt + 1) * 25
            
            for _ in range(12):  # Try more angles
                angle = random.random() * 2 * 3.14159
                
                offset_x = int(offset_range * math.cos(angle))
                offset_y = int(offset_range * math.sin(angle) * 0.4)  # Slightly more vertical freedom
                
                new_x = initial_x + offset_x
                new_y = initial_y + offset_y
                
                # Keep within screen bounds
                new_x = max(40, min(SCREEN_WIDTH - width - 40, new_x))
                new_y = max(0, new_y)
                
                if not self.check_platform_overlap(new_x, new_y, width, height):
                    return new_x, new_y
        
        # Last resort: try random positions (mode-aware)
        for _ in range(50):
            if self.game_mode == GameMode.HARD:
                # Hard Mode: Stay within ultra-conservative range of initial position
                max_distance = 60  # Slightly larger than our 40px target for emergency cases
                random_x = initial_x + random.randint(-max_distance, max_distance)
                random_x = max(40, min(SCREEN_WIDTH - width - 40, random_x))  # Keep within screen bounds
            else:
                # Normal/Typing Mode: Use full screen width
                random_x = random.randint(40, SCREEN_WIDTH - width - 40)
            
            random_y = random.randint(0, max(initial_y + 200, 400))  # Search in reasonable area
            
            if not self.check_platform_overlap(random_x, random_y, width, height):
                return random_x, random_y
        
        # If absolutely no position found, return original position
        # This should rarely happen with improved search
        return initial_x, initial_y
        
    def add_platform_to_history(self, x, y):
        """Add a platform position to the recent history for anti-clustering"""
        self.recent_platform_positions.append((x, y))
        if len(self.recent_platform_positions) > self.max_position_history:
            self.recent_platform_positions.pop(0)
    
    def is_too_close_to_recent_platforms(self, x, y, min_distance=120):
        """Check if a position is too close to recent platforms"""
        for prev_x, prev_y in self.recent_platform_positions:
            horizontal_distance = abs(x - prev_x)
            vertical_distance = abs(y - prev_y)
            
            # Avoid platforms that are too close horizontally at similar heights
            if vertical_distance < 100 and horizontal_distance < min_distance:
                return True
                
        return False
    
    def get_smart_horizontal_position(self, reference_x, target_y, ensure_reachable=True):
        """Get a smart horizontal position that provides good distribution and avoids clustering"""
        # Constants for doodler reach (Hard aligned with Normal)
        if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
            max_horizontal_reach = 180
            challenge_distance = 140
            safe_distance = 100
        else:  # Typing Mode
            max_horizontal_reach = 160
            challenge_distance = 120
            safe_distance = 80
        
        # Update placement direction occasionally for variation
        self.direction_change_counter += 1
        if self.direction_change_counter >= random.randint(2, 4):
            self.placement_direction = random.choice([-1, 0, 1])  # -1=left, 0=center, 1=right
            self.direction_change_counter = 0
        
        # Generate candidate positions based on current direction
        candidates = []
        
        # Direction-based placement (primary strategy) with better reachability
        if self.placement_direction == -1:  # Left bias
            for _ in range(6):
                offset = random.randint(-challenge_distance, -safe_distance)
                candidate_x = reference_x + offset
                if 50 <= candidate_x <= SCREEN_WIDTH - 130:
                    candidates.append(candidate_x)
            # Add some safer options for reachability
            for _ in range(4):
                offset = random.randint(-safe_distance, -40)
                candidate_x = reference_x + offset
                if 50 <= candidate_x <= SCREEN_WIDTH - 370:
                    candidates.append(candidate_x)
        elif self.placement_direction == 1:  # Right bias  
            for _ in range(6):
                offset = random.randint(safe_distance, challenge_distance)
                candidate_x = reference_x + offset
                if 50 <= candidate_x <= SCREEN_WIDTH - 370:
                    candidates.append(candidate_x)
            # Add some safer options for reachability
            for _ in range(4):
                offset = random.randint(40, safe_distance)
                candidate_x = reference_x + offset
                if 50 <= candidate_x <= SCREEN_WIDTH - 370:
                    candidates.append(candidate_x)
        else:  # Center bias
            for _ in range(8):
                offset = random.randint(-safe_distance, safe_distance)
                candidate_x = reference_x + offset
                if 50 <= candidate_x <= SCREEN_WIDTH - 370:
                    candidates.append(candidate_x)
        
        # Screen distribution strategy (secondary)
        for third_start in [0, self.screen_thirds[0], self.screen_thirds[1]]:
            third_end = third_start + SCREEN_WIDTH // 3
            for _ in range(4):
                left_bound = max(50, third_start + 20)
                right_bound = min(SCREEN_WIDTH - 370, third_end - 20)
                # Only add if valid range
                if left_bound <= right_bound:
                    candidate_x = random.randint(left_bound, right_bound)
                    candidates.append(candidate_x)
        
        # Ensure we have at least one reachable option
        if ensure_reachable:
            # Add guaranteed reachable positions (more conservative)
            for offset in [-safe_distance, safe_distance, -safe_distance//2, safe_distance//2]:
                candidate_x = reference_x + offset
                if 50 <= candidate_x <= SCREEN_WIDTH - 370:
                    candidates.append(candidate_x)
        
        # Filter candidates to avoid clustering
        good_candidates = []
        for candidate_x in candidates:
            if not self.is_too_close_to_recent_platforms(candidate_x, target_y):
                good_candidates.append(candidate_x)
        
        # If no good candidates due to clustering, relax the constraint
        if not good_candidates:
            good_candidates = [x for x in candidates if 50 <= x <= SCREEN_WIDTH - 370]
        
        # If still no candidates, generate fallback positions (more conservative)
        if not good_candidates:
            for _ in range(10):
                candidate_x = random.randint(50, SCREEN_WIDTH - 370)
                horizontal_distance = abs(candidate_x - reference_x)
                if horizontal_distance <= safe_distance:  # Use safe distance for fallbacks
                    good_candidates.append(candidate_x)
        
        # Hard mode now follows Normal behavior (no extra constraint)
                    
        # If even safe fallbacks don't work, add emergency reachable positions
        if not good_candidates:
            for offset in range(-safe_distance, safe_distance + 1, 20):
                candidate_x = reference_x + offset
                if 50 <= candidate_x <= SCREEN_WIDTH - 370:
                    good_candidates.append(candidate_x)
        
        # Return best candidate
        if good_candidates:
            return random.choice(good_candidates)
        else:
            # Emergency fallback – unified for Normal/Hard
            offset = random.randint(-50, 50)
            return max(50, min(SCREEN_WIDTH - 370, reference_x + offset))
            
    def generate_platform_path(self):
        """Generate the complete upward path of platforms"""
        if self.path_generated:
            return
            
        self.path_platforms = []
        current_y = SCREEN_HEIGHT - 50  # Starting position
        
        # Start from doodler's position if available, otherwise center
        if self.doodler:
            current_x = self.doodler.rect.centerx
        else:
            current_x = SCREEN_WIDTH // 2  # Starting X position (center)
        
        # Generate platforms going up to the target height
        while current_y > -self.path_height:
            # Mode-specific spacing - significantly reduced for guaranteed reachability
            if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                vertical_spacing = random.randint(80, 100)
            else:  # TYPING
                vertical_spacing = random.randint(70, 90)    # Conservative spacing for typing mode
            
            # Move up
            current_y -= vertical_spacing
            
            # Calculate horizontal position with intelligent path planning
            if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                # Normal/Typing: reduced horizontal movement for better reachability
                max_horizontal_move = 80  # Reduced from 120
                horizontal_offset = random.randint(-max_horizontal_move, max_horizontal_move)
            else:
                max_horizontal_move = 80
                horizontal_offset = random.randint(-max_horizontal_move, max_horizontal_move)
            current_x += horizontal_offset
            # Keep within screen bounds with margins
            current_x = max(80, min(SCREEN_WIDTH - 240, current_x))
            
            # Choose platform type based on height and mode
            platform_type = self.choose_platform_type_for_height(current_y)
            
            # Validate platform reachability before storing
            if len(self.path_platforms) > 0:
                last_platform = self.path_platforms[-1]
                h_distance = abs(current_x - last_platform['x'])
                v_distance = abs(current_y - last_platform['y'])
                
                # Mode-specific reachability limits
                if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                    max_h_distance = 120
                else:  # Typing
                    max_h_distance = 140
                
                # If platform is too far horizontally, pull it closer
                if h_distance > max_h_distance:
                    direction = 1 if last_platform['x'] > current_x else -1
                    current_x = last_platform['x'] + direction * (max_h_distance - 10)
                    current_x = max(80, min(SCREEN_WIDTH - 240, current_x))
            
            # Store platform data (we'll create actual platforms as needed)
            platform_data = {
                'x': current_x,
                'y': current_y,
                'type': platform_type,
                'active': False  # Will be set to True when platform is created
            }
            
            self.path_platforms.append(platform_data)
            
            # Add powerups occasionally (not in hard mode)
            # Increased powerup frequency for Normal Mode (from 3% -> 7%).
            # Typing Mode remains at original 3%. Hard Mode still excluded.
            if self.game_mode != GameMode.HARD and len(self.path_platforms) > 10:
                # Triple Normal mode powerup frequency (0.07 -> 0.30). Typing unchanged.
                powerup_chance = 0.30 if self.game_mode == GameMode.NORMAL else 0.03
                if random.random() < powerup_chance:
                    powerup_data = {
                        'x': current_x + random.randint(-20, 20),
                        'y': current_y - 40,
                        'type': random.choice([PowerupType.ROCKET, PowerupType.MAGNET, PowerupType.SHIELD]),
                        'active': False
                    }
                    # Store powerup with platform for easy management
                    platform_data['powerup'] = powerup_data
        
        self.path_generated = True
        print(f"Generated path with {len(self.path_platforms)} platforms")
    
    def choose_platform_type_for_height(self, y):
        """Choose appropriate platform type based on height"""
        height = abs(y)  # Convert to positive height
        
        # Align Hard with Normal platform variety
        if self.game_mode == GameMode.HARD:
            height = abs(y)
            if height < 1000:
                # Removed ICE, BREAKABLE, CONVEYOR from generation (redistributed weights)
                return random.choices(
                    [PlatformType.STATIC, PlatformType.MOVING, PlatformType.SPRING,
                     PlatformType.PORTAL, PlatformType.DISAPPEARING],
                    weights=[25, 65, 35, 10, 10]
                )[0]
            elif height < 5000:
                return random.choices(
                    [PlatformType.STATIC, PlatformType.MOVING, PlatformType.SPRING,
                     PlatformType.PORTAL, PlatformType.DISAPPEARING],
                    weights=[20, 75, 40, 12, 12]
                )[0]
            else:
                return random.choices(
                    [PlatformType.STATIC, PlatformType.MOVING, PlatformType.SPRING,
                     PlatformType.PORTAL, PlatformType.DISAPPEARING],
                    weights=[15, 70, 45, 15, 15]
                )[0]
        
        if height < 1000:
            # Removed ICE, BREAKABLE, CONVEYOR globally
            return random.choices(
                [PlatformType.STATIC, PlatformType.MOVING, PlatformType.SPRING,
                 PlatformType.PORTAL, PlatformType.DISAPPEARING],
                weights=[25, 80, 45, 15, 15]
            )[0]
        elif height < 5000:
            return random.choices(
                [PlatformType.STATIC, PlatformType.MOVING, PlatformType.SPRING,
                 PlatformType.PORTAL, PlatformType.DISAPPEARING],
                weights=[20, 85, 50, 20, 20]
            )[0]
        else:
            return random.choices(
                [PlatformType.STATIC, PlatformType.MOVING, PlatformType.SPRING,
                 PlatformType.PORTAL, PlatformType.DISAPPEARING],
                weights=[15, 80, 55, 25, 25]
            )[0]
    
    def generate_initial_platforms(self):
        """Initial generation using platforms from the pre-generated path.
        Activates path platforms within the starting view to ensure variety from the beginning.
        """
        if not self.path_generated or not self.path_platforms:
            print("Warning: Path not generated, cannot create initial platforms from path")
            return
            
        camera_top = self.camera_y
        camera_bottom = self.camera_y + SCREEN_HEIGHT
        half_width = 40 if self.game_mode == GameMode.HARD else 80
        full_width = half_width * 2
        
        # Activate platforms from path that are within initial view
        platforms_added = 0
        for i, platform_data in enumerate(self.path_platforms):
            if platform_data['y'] >= camera_top - 200 and platform_data['y'] <= camera_bottom + 200:
                if platforms_added >= self.max_platforms:
                    break
                    
                # Create platform from path data
                left_x = max(40, min(SCREEN_WIDTH - full_width - 40, int(platform_data['x'] - half_width)))
                platform = self.platform_pool.get_platform(
                    left_x, platform_data['y'], 
                    platform_data['type'], self
                )
                if platform:
                    platform.path_data_index = i
                    # Mark first platform as starting platform
                    if platforms_added == 0:
                        platform.is_starting_platform = True
                    self.platforms.add(platform)
                    self.all_sprites.add(platform)
                    platform_data['active'] = True
                    platforms_added += 1
                    
                    # Add powerup if this platform has one
                    if 'powerup' in platform_data:
                        powerup_data = platform_data['powerup']
                        if not powerup_data['active']:
                            from doodle_jump import Powerup  # Local import to avoid circular dependency
                            powerup = Powerup(
                                powerup_data['x'], powerup_data['y'],
                                powerup_data['type'], self
                            )
                            self.powerups.add(powerup)
                            self.all_sprites.add(powerup)
                            powerup_data['active'] = True
        
        print(f"Generated {platforms_added} initial platforms from path")
        self.mark_spatial_structures_dirty()
            
    def update_active_platforms(self):
        """Update which platforms from the path should be active based on camera position"""
        if not self.path_generated:
            return
            
        # Define the range of platforms that should be active
        # Align Hard with Normal buffering
        camera_top = self.camera_y - 600
        camera_bottom = self.camera_y + SCREEN_HEIGHT + 800
        bottom_offscreen_buffer = 800
        
        # Throttle to smooth spikes and avoid stutter (tuned for performance)
        max_additions_per_tick = 10  # Ensure ahead-of-camera platforms are ready
        max_removals_per_tick = 5
        # Soft limit + headroom: allow temporary surplus to preload above-camera platforms
        soft_platform_limit = self.max_platforms + 4
        hard_ceiling = self.max_platforms + 4
        
        platforms_to_remove = []
        
        # Remove platforms that are too far below the camera
        # Hard mode grace period: extended to 3s with gradual cleanup
        grace_active = False
        
        below_candidates = []
        for platform in self.platforms:
            # Only remove platforms that are truly off the visible screen
            # Calculate platform's position relative to screen (not camera buffer)
            platform_screen_y = platform.rect.y - self.camera_y
            
            # Platform must be well below the visible screen before removal (respect extended buffer)
            if platform_screen_y > SCREEN_HEIGHT + bottom_offscreen_buffer:
                # During grace period, only enforce limit (allow gradual cleanup)
                if grace_active:
                    if len(self.platforms) > soft_platform_limit:
                        below_candidates.append(platform)
                else:
                    below_candidates.append(platform)
        # Prefer removing the farthest-below first, and throttle removals
        if below_candidates:
            below_candidates.sort(key=lambda p: p.rect.y, reverse=True)
            platforms_to_remove.extend(below_candidates[:max_removals_per_tick])
        
        for platform in platforms_to_remove:
            # Mark the platform as inactive in path data so it can be recreated if needed
            if platform.path_data_index is not None and platform.path_data_index < len(self.path_platforms):
                self.path_platforms[platform.path_data_index]['active'] = False
            
            self.platforms.remove(platform)
            self.all_sprites.remove(platform)
            self.platform_pool.return_platform(platform)
        
        # Add platforms from path that should be visible
        additions = 0
        # Attempt additions up to a controlled ceiling to ensure preloading
        if len(self.platforms) < hard_ceiling:
            for i, platform_data in enumerate(self.path_platforms):
                if additions >= max_additions_per_tick:
                    break
                if not platform_data['active'] and camera_top <= platform_data['y'] <= camera_bottom:
                    if len(self.platforms) >= hard_ceiling:
                        break
                    # Create the platform
                    half_width_dyn = 40 if self.game_mode == GameMode.HARD else 80
                    full_width_dyn = half_width_dyn * 2
                    left_x = max(40, min(SCREEN_WIDTH - full_width_dyn - 40, int(platform_data['x'] - half_width_dyn)))
                    platform = self.platform_pool.get_platform(
                        left_x, platform_data['y'], 
                        platform_data['type'], self
                    )
                    if platform:
                        platform.path_data_index = i  # Store reference to path data
                        self.platforms.add(platform)
                        self.all_sprites.add(platform)
                        platform_data['active'] = True
                        additions += 1
                        
                        # Add powerup if this platform has one
                        if 'powerup' in platform_data:
                            powerup_data = platform_data['powerup']
                            if not powerup_data['active']:
                                powerup = Powerup(
                                    powerup_data['x'], powerup_data['y'],
                                    powerup_data['type'], self
                                )
                                self.powerups.add(powerup)
                                self.all_sprites.add(powerup)
                                powerup_data['active'] = True
        
        # Final safeguard: if we still exceed the soft limit, trim from far below the screen
        if len(self.platforms) > soft_platform_limit:
            excess = len(self.platforms) - soft_platform_limit
            trim_candidates = [p for p in self.platforms if p.rect.y > (self.camera_y + SCREEN_HEIGHT + bottom_offscreen_buffer)]
            # Do not trim starting platform if flagged
            def _is_start(p):
                return getattr(p, 'is_starting_platform', False)
            trim_candidates = [p for p in trim_candidates if not _is_start(p)]
            trim_candidates.sort(key=lambda p: p.rect.y, reverse=True)
            for platform in trim_candidates[:excess]:
                if platform.path_data_index is not None and platform.path_data_index < len(self.path_platforms):
                    self.path_platforms[platform.path_data_index]['active'] = False
                self.platforms.remove(platform)
                self.all_sprites.remove(platform)
                self.platform_pool.return_platform(platform)
    
    def generate_platforms_above(self):
        """Use pre-generated path - activate platforms from path_platforms"""
        # Just activate platforms from the path - no random generation
        self.update_active_platforms()
        return  # Don't generate random platforms - use the path!
            
        # Prevent generation if we're already at or near the platform limit
        # Hard mode gets exception when doodler is near top to ensure continuous path
        if len(self.platforms) >= self.max_platforms - 1:  
            if self.game_mode != GameMode.HARD:
                return
            # Hard mode: allow generation if doodler is high up and needs platforms
            doodler_screen_y = self.doodler.rect.y - self.camera_y
            if doodler_screen_y > SCREEN_HEIGHT // 2:  # Doodler not in upper half
                return
            
        try:
            highest_platform = min([p.rect.y for p in self.platforms])
        except ValueError:
            # No platforms available, return early
            return
        
        # Find the highest platform's X position for better placement
        highest_platform_obj = None
        for platform in self.platforms:
            if platform.rect.y == highest_platform:
                highest_platform_obj = platform
                break
        
        # Align Hard with Normal positioning reference
        last_x = highest_platform_obj.rect.centerx if highest_platform_obj else SCREEN_WIDTH // 2
        
        # Adjust platform count based on game mode
        if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
            platform_count = 1
        else:
            platform_count = 3  # Typing: More platforms for consistent progress
            
        for i in range(platform_count):
            # Vertical spacing adjusted for each mode - reduced for reachability
            if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                vertical_spacing = random.randint(100, 120)
            else:
                vertical_spacing = random.randint(80, 100)   # Reduced from 110-140 for typing mode
            
            # FIXED: Ensure proper connection between existing and new platforms
            if i == 0:
                # First new platform should be reachable from existing highest platform
                y = highest_platform - vertical_spacing
            else:
                # Subsequent platforms use cumulative spacing
                y = highest_platform - vertical_spacing - (i * vertical_spacing)
            
            # Use mode-specific horizontal positioning
            if self.game_mode == GameMode.TYPING:
                # Typing mode uses simpler placement for consistency
                if i == 0:
                    max_horizontal_gap = 180
                    min_x = max(40, last_x - max_horizontal_gap)
                    max_x = min(SCREEN_WIDTH - 360, last_x + max_horizontal_gap)
                    x = random.randint(min_x, max_x)
                else:
                    max_horizontal_gap = 200
                    min_x = max(40, last_x - max_horizontal_gap)
                    max_x = min(SCREEN_WIDTH - 360, last_x + max_horizontal_gap)
                    x = random.randint(min_x, max_x)
            elif self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                # Normal Mode: use smart positioning
                x = self.get_smart_horizontal_position(last_x, y, ensure_reachable=True)
            
            last_x = x
            
            # Unified spacing validation is handled by spacing ranges above
            
            # Platform type selection (favor static platforms for better gameplay)
            rand = random.random()
            if rand < 0.50:
                platform_type = PlatformType.STATIC
            elif rand < 0.62:
                platform_type = PlatformType.MOVING
            elif rand < 0.72:
                platform_type = PlatformType.BREAKABLE
            elif rand < 0.78:
                platform_type = PlatformType.ICE
            elif rand < 0.84:
                platform_type = PlatformType.CONVEYOR
            elif rand < 0.88:
                platform_type = PlatformType.PORTAL
            elif rand < 0.92:
                platform_type = PlatformType.DISAPPEARING
            elif rand < 0.97:
                platform_type = PlatformType.SPRING
            else:
                platform_type = PlatformType.JETPACK
            
            # Check for overlap and find non-overlapping position
            final_x, final_y = self.find_non_overlapping_position(x, y)
            
            # Enforce reachability: ensure platform is within horizontal reach
            if highest_platform_obj:
                """Maintain minimum platform count using world-coordinate recycling.
                Rules:
                - Platforms recycle only when far below camera (screen_y > SCREEN_HEIGHT + BUFFER)
                - New/recycled platforms spawn strictly off-screen above camera (>=40px above camera top)
                - Maintain count each frame: if below self.max_platforms, create platforms ahead of camera
                - Use spacing new_world_y = highest_world_y - random(80,150)
                """
                if not self.doodler or not self.platforms:
                    return

                camera_scroll = self.camera_y  # world Y at top of screen
                recycle_buffer = 600
                min_count = self.max_platforms  # Treat max_platforms as required minimum

                # 1. Recycle platforms far below camera
                for p in list(self.platforms):
                    screen_y = p.rect.y - camera_scroll
                    if screen_y > SCREEN_HEIGHT + recycle_buffer:
                        # Compute highest existing world y (smallest rect.y)
                        highest_world_y = min(pl.rect.y for pl in self.platforms)
                        spacing = random.randint(80, 150)
                        new_world_y = highest_world_y - spacing
                        if new_world_y > camera_scroll - 40:
                            new_world_y = camera_scroll - 40 - spacing
                        p.rect.y = new_world_y
                        p.rect.x = random.randint(0, SCREEN_WIDTH - p.rect.width)

                # 2. Ensure minimum count by creating additional off-screen platforms
                while len(self.platforms) < min_count:
                    highest_world_y = min(pl.rect.y for pl in self.platforms)
                    spacing = random.randint(80, 150)
                    new_world_y = highest_world_y - spacing
                    if new_world_y > camera_scroll - 40:
                        new_world_y = camera_scroll - 40 - spacing
                    new_x = random.randint(0, SCREEN_WIDTH - 320)
                    platform_type = self.choose_platform_type_for_height(new_world_y)
                    plat = self.platform_pool.get_platform(new_x, new_world_y, platform_type, self)
                    plat.is_preloaded_platform = True
                    self.platforms.add(plat)
                    self.all_sprites.add(plat)

                # 3. Optional trimming if count drifts above limit (defensive)
                if len(self.platforms) > min_count:
                    # Remove only excess far-below platforms
                    excess = len(self.platforms) - min_count
                    far_below = [pl for pl in self.platforms if (pl.rect.y - camera_scroll) > SCREEN_HEIGHT + recycle_buffer]
                    for pl in far_below[:excess]:
                        self.platforms.remove(pl)
                        self.all_sprites.remove(pl)
                        self.platform_pool.return_platform(pl)
        # (Removed stray reachable-platform emergency logic; handled by ensure_reachable_platform)

    # =========================================================================
    # COLLISION DETECTION AND PHYSICS
    # =========================================================================
            
    def handle_collisions(self):
        """Handle collisions between doodler and platforms using simple reliable detection"""
        collision_platform = None
        
        # Simple collision detection - check if doodler overlaps with platforms when falling
        if self.doodler.vel_y > 0:
            colliding_platforms = pygame.sprite.spritecollide(self.doodler, self.platforms, False)
            if colliding_platforms:
                collision_platform = colliding_platforms[0]
        
        if collision_platform:
            platform = collision_platform
            
            # Simple collision check - must be falling AND landing on top of platform
            # Check if doodler is coming from above and landing on platform
            doodler_bottom = self.doodler.rect.bottom
            doodler_prev_bottom = doodler_bottom - self.doodler.vel_y  # Where doodler was last frame
            platform_top = platform.rect.top
            
            # More lenient condition1 to handle fast falling
            # If doodler bottom is within reasonable range of platform top, allow collision
            condition1 = doodler_prev_bottom <= platform_top + 20 or doodler_bottom >= platform_top - 5  # Very lenient
            condition2 = doodler_bottom >= platform_top - 15  # Is now at or below platform top (more lenient)
            condition3 = self.doodler.rect.centerx >= platform.rect.left - 20  # Horizontal overlap with generous margin
            condition4 = self.doodler.rect.centerx <= platform.rect.right + 20  # Horizontal overlap with generous margin
            condition5 = self.doodler.vel_y > 0  # Must be falling
            
            all_conditions = condition1 and condition2 and condition3 and condition4 and condition5
            
            # If collision is invalid, simply ignore it (don't push doodler away)
            if not all_conditions:
                return  # Exit early, let doodler continue falling naturally
            
            if all_conditions:
                    # Prevent infinite bounce loops - don't bounce on same platform repeatedly
                    if self.last_bounce_platform == platform and self.bounce_cooldown > 0:
                        return
                    
                    # Handle typing mode
                    if self.game_mode == GameMode.TYPING and not self.typing_challenge.active:
                        self.statistics.record_typing_challenge_start()
                        self.typing_challenge.start_challenge(self)
                        # In typing mode, freeze the doodler on the platform until typing is complete
                        self.doodler.frozen = True
                        self.doodler.vel_y = 0  # Stop falling
                        self.doodler.rect.bottom = platform.rect.top
                        return  # Don't jump until typing is complete
                    
                    # Regular jump - position doodler on top of platform first
                    if self.game_mode == GameMode.NORMAL or self.game_mode == GameMode.HARD or not self.typing_challenge.active:
                        # Position doodler on top of platform to prevent phasing through
                        self.doodler.rect.bottom = platform.rect.top
                        
                        self.doodler.jump()
                        self.play_sound('jump')
                        
                        # Track bounce to prevent loops
                        self.last_bounce_platform = platform
                        self.bounce_cooldown = 10  # Prevent bouncing on same platform for 10 frames
                        
                        # Notify tutorial of platform landing
                        if self.settings.get("tutorial_enabled", True):
                            self.tutorial.on_platform_landed()
                        
                        # Create jump particle effect
                        if self.settings["particles_enabled"]:
                            self.particle_system.create_jump_effect(
                                self.doodler.rect.centerx, 
                                self.doodler.rect.bottom
                            )
                        
                        # Handle power-ups
                        power_up = platform.activate_power_up(self.doodler)
                        if power_up:
                            self.play_sound(power_up)
                            # Create power-up specific particle effects
                            if self.settings["particles_enabled"]:
                                if power_up == "spring":
                                    self.particle_system.create_spring_effect(
                                        platform.rect.centerx, platform.rect.top
                                    )
                                elif power_up == "jetpack":
                                    self.particle_system.create_jetpack_effect(
                                        platform.rect.centerx, platform.rect.top
                                    )
                            
                        # Handle breakable platforms
                        if platform.platform_type == PlatformType.BREAKABLE:
                            if self.doodler.has_shield:
                                # Shield protects from breakable platform
                                self.doodler.has_shield = False
                                self.play_sound('jump')  # Shield sound
                            else:
                                platform.used = True
                                self.play_sound('break')
                                # Create break particle effect
                                if self.settings["particles_enabled"]:
                                    self.particle_system.create_break_effect(
                                        platform.rect.centerx, platform.rect.centery
                                    )
                            
                        # Handle special platform effects
                        if platform.platform_type == PlatformType.ICE:
                            # Ice platforms will affect friction in doodler's update method
                            self.doodler.on_ice = True
                        elif platform.platform_type == PlatformType.CONVEYOR:
                            platform.apply_conveyor_effect(self.doodler)
                        elif platform.platform_type == PlatformType.PORTAL:
                            self.handle_portal_teleport(platform)
        
        # Handle powerup collisions using optimized spatial partitioning
        collected_powerups = self.optimized_powerup_collision_detection()
        
        for powerup in collected_powerups:
            # Notify tutorial of powerup collection
            if self.settings.get("tutorial_enabled", True):
                self.tutorial.on_powerup_collected()
            self.handle_powerup_collection(powerup)
            
        # Handle magnet effect
        if self.doodler.magnet_active:
            self.apply_magnet_effect()
            
    def handle_portal_teleport(self, platform):
        """Handle portal teleportation"""
        if platform.platform_type == PlatformType.PORTAL and platform.portal_partner:
            # Teleport doodler to partner portal
            partner = platform.portal_partner
            self.doodler.rect.centerx = partner.rect.centerx
            self.doodler.rect.bottom = partner.rect.top
            # Add some visual flair - could add teleport effect here
            self.play_sound('teleport')
            
    def handle_powerup_collection(self, powerup):
        """Handle collecting a powerup"""
        # Record powerup collection in statistics
        self.statistics.record_powerup_collected(powerup.powerup_type.value)
        
        # Create powerup collection particle effect
        if self.settings["particles_enabled"]:
            self.particle_system.create_powerup_effect(
                powerup.rect.centerx, powerup.rect.centery, powerup.powerup_type
            )
        
        # Play general powerup collection sound first
        self.play_sound('powerup_collect')
        
        if powerup.powerup_type == PowerupType.ROCKET:
            self.doodler.rocket_boost()
            self.play_sound('rocket')
        elif powerup.powerup_type == PowerupType.MAGNET:
            self.doodler.activate_magnet()
            self.play_sound('magnet')
        elif powerup.powerup_type == PowerupType.SHIELD:
            self.doodler.activate_shield()
            self.play_sound('shield')
        elif powerup.powerup_type == PowerupType.TIME_SLOW and self.game_mode == GameMode.TYPING:
            self.activate_time_slow()
            self.play_sound('time_slow')
            
    def activate_time_slow(self):
        """Activate time slow powerup for typing mode"""
        self.time_slow_active = True
        self.time_slow_timer = 600  # 10 seconds at 60 FPS
        
    def apply_magnet_effect(self):
        """Apply magnet effect to attract doodler to nearby platforms"""
        if not self.doodler.magnet_active:
            return
            
        magnet_range = 150
        closest_platform = None
        min_distance = float('inf')
        
        for platform in self.platforms:
            # Only consider platforms above or at the same level
            if platform.rect.centery <= self.doodler.rect.centery + 50:
                dx = platform.rect.centerx - self.doodler.rect.centerx
                dy = platform.rect.centery - self.doodler.rect.centery
                distance = math.sqrt(dx*dx + dy*dy)
                
                if distance < magnet_range and distance < min_distance:
                    min_distance = distance
                    closest_platform = platform
        
        if closest_platform:
            # Apply magnetic force toward the platform
            dx = closest_platform.rect.centerx - self.doodler.rect.centerx
            dy = closest_platform.rect.centery - self.doodler.rect.centery
            distance = math.sqrt(dx*dx + dy*dy)
            
            if distance > 0:
                force = 0.3  # Magnetic force strength
                self.doodler.vel_x += (dx / distance) * force
                self.doodler.vel_y += (dy / distance) * force * 0.5  # Less vertical pull
        
    def handle_typing_challenge(self):
        """Handle typing challenge updates and timer"""
        # Update time slow effect
        if self.time_slow_active:
            self.time_slow_timer -= 1
            if self.time_slow_timer <= 0:
                self.time_slow_active = False
        
        if self.game_mode == GameMode.TYPING and self.typing_challenge.active:
            # Apply time slow multiplier if active
            time_multiplier = self.time_slow_multiplier if self.time_slow_active else 1.0
            result = self.typing_challenge.update(time_multiplier)
            
            if result == "timeout":
                # Timer expired - lose a life
                # Record failed typing challenge
                self.statistics.record_typing_challenge_complete(
                    0, len(self.typing_challenge.typed_word), 
                    self.typing_challenge.timer_duration, False
                )
                
                self.typing_lives -= 1
                self.doodler.frozen = False
                
                if self.typing_lives <= 0:
                    # No lives left - player falls
                    self.doodler.vel_y = GRAVITY * 2  # Start falling immediately with extra gravity
                    return "game_over"
                else:
                    # Still have lives - give another chance on same platform
                    self.statistics.record_typing_challenge_start()
                    self.typing_challenge.start_challenge(self)
                    self.doodler.frozen = True
                    self.doodler.vel_y = 0
                    return "retry"
                
        return False
        
    def find_next_platform_above(self):
        """Find the next platform above the doodler's current position"""
        current_y = self.doodler.rect.centery
        next_platform = None
        min_distance = float('inf')
        
        for platform in self.platforms:
            # Only consider platforms above the current position
            if platform.rect.centery < current_y:
                distance = current_y - platform.rect.centery
                if distance < min_distance:
                    min_distance = distance
                    next_platform = platform
                    
        return next_platform
        
    def teleport_to_next_platform(self):
        """Teleport the doodler to the next platform above"""
        next_platform = self.find_next_platform_above()
        
        # If no platform exists above, generate one to ensure progress
        if not next_platform:
            self.generate_platforms_above()  # Generate new platforms above
            next_platform = self.find_next_platform_above()  # Try again to find a platform
            
        # If still no platform (shouldn't happen), create an emergency platform
        if not next_platform:
            # Create an emergency platform directly above the doodler
            emergency_y = self.doodler.rect.centery - 150  # 150 pixels above
            emergency_x = self.doodler.rect.centerx
            # Ensure the platform is within screen bounds
            emergency_x = max(60, min(SCREEN_WIDTH - 360, emergency_x))
            
            # Create the emergency platform using the platform pool
            platform_type = self.choose_platform_type_for_height(emergency_y)
            emergency_platform = self.platform_pool.get_platform(emergency_x, emergency_y, platform_type, self)
            self.platforms.add(emergency_platform)
            self.all_sprites.add(emergency_platform)
            next_platform = emergency_platform
        
        if next_platform:
            # Create teleport effect using optimized method
            start_pos = (self.doodler.rect.centerx, self.doodler.rect.centery)
            end_pos = (next_platform.rect.centerx, next_platform.rect.top)
            self.add_teleport_effect(start_pos, end_pos)
            
            # Create particle effects for teleportation
            if self.settings["particles_enabled"]:
                teleport_colors = [(147, 0, 211), (138, 43, 226), (75, 0, 130)]  # Purple shades
                # Particles at start position
                self.particle_system.add_particles(
                    start_pos[0], start_pos[1], 10, teleport_colors, (4, 3), (3, 6), (50, 80), "powerup"
                )
                # Particles at end position  
                self.particle_system.add_particles(
                    end_pos[0], end_pos[1], 10, teleport_colors, (4, 3), (3, 6), (50, 80), "powerup"
                )
            
            # Position doodler on top of the next platform
            self.doodler.rect.centerx = next_platform.rect.centerx
            self.doodler.rect.bottom = next_platform.rect.top
            self.doodler.vel_y = 0  # Stop any vertical movement
            self.doodler.frozen = False  # Unfreeze the doodler
            
            # Add a brief upward momentum for smoother visual transition
            self.doodler.vel_y = JUMP_POWER * 0.3
            
            # Handle power-ups on the platform we landed on
            power_up = next_platform.activate_power_up(self.doodler)
            if power_up:
                self.play_sound(power_up)
                
            # Handle breakable platforms
            if next_platform.platform_type == PlatformType.BREAKABLE:
                next_platform.used = True
                self.play_sound('break')
                
            return True
        else:
            # No platform found above, do a regular jump
            self.doodler.frozen = False
            self.doodler.jump()
            return False
                            
    def update_camera(self):
        """Update camera position for vertical scrolling with configurable smoothing and bounds"""
        if not self.doodler:
            return
        
        # Track doodler's highest position (lower Y values = higher position)
        if self.doodler.rect.y < self.doodler_highest_y:
            self.doodler_highest_y = self.doodler.rect.y
            # Highest position updated; starting platform removal handled separately
            
        scroll_threshold = self.settings.get("scroll_threshold", 200)
        
        # Calculate doodler's current screen position
        doodler_screen_y = self.doodler.rect.y - self.camera_y
        
        # Camera follows doodler both upward and downward
        if doodler_screen_y < scroll_threshold:
            # Doodler is above scroll threshold - move camera up to keep doodler at threshold
            desired_camera_y = self.doodler.rect.y - scroll_threshold
            
            # Always update camera to keep doodler at the correct screen position
            self.target_camera_y = desired_camera_y
            
            # Trigger lookahead platform generation (throttled to prevent over-generation)
            if len(self.platforms) > 0:
                if not hasattr(self, '_last_generation_check'):
                    self._last_generation_check = 0
                if self._last_generation_check == 0:
                    self.check_platform_generation_needs()
                    self._last_generation_check = 60  # Wait 60 frames (1 second) before next check - 75% reduction
                else:
                    self._last_generation_check -= 1
                    
        elif doodler_screen_y > SCREEN_HEIGHT - scroll_threshold:
            # Doodler is below bottom scroll threshold - move camera down
            desired_camera_y = self.doodler.rect.y - (SCREEN_HEIGHT - scroll_threshold)
            
            # Always update camera to keep doodler at the correct screen position
            self.target_camera_y = desired_camera_y
            
            # Trigger platform generation when falling (throttled)
            if len(self.platforms) > 0:
                if not hasattr(self, '_last_generation_check'):
                    self._last_generation_check = 0
                if self._last_generation_check == 0:
                    self.check_platform_generation_needs()
                    self._last_generation_check = 60  # Wait 60 frames (1 second) before next check - 75% reduction
                else:
                    self._last_generation_check -= 1
                
        # Apply smooth scrolling or instant scrolling based on settings
        if self.settings.get("scroll_smooth", True):
            scroll_speed = self.settings.get("scroll_speed", 0.25)  # Increased from 0.15 for more responsive scrolling
            # Clamp scroll speed to reasonable bounds
            scroll_speed = max(0.05, min(1.0, scroll_speed))
            
            # More responsive threshold for snapping to target
            if abs(self.target_camera_y - self.camera_y) > 0.5:
                self.camera_y += (self.target_camera_y - self.camera_y) * scroll_speed
            else:
                self.camera_y = self.target_camera_y
        else:
            # Instant scrolling (legacy behavior)
            self.camera_y = self.target_camera_y
            
        # Note: Camera should follow doodler without arbitrary limits
        # The game over condition is handled separately in check_game_over()
        
        # Remove platforms that are actually off-camera or broken
        platforms_removed = False
        removed_count = 0
        # Hard mode grace period: extended to 3s with gradual cleanup
        grace_active = self.game_mode == GameMode.HARD and getattr(self, 'game_start_time', None) and (time.time() - self.game_start_time) < 3.0
        
        for platform in self.platforms.copy():
            # In on-screen loop mode, do not remove below-screen platforms here;
            # recycling is handled by manage_on_screen_platforms
            if not getattr(self, 'on_screen_platform_loop', False):
                # Only remove if platform is below the camera view (use camera-relative coordinates)
                visible_bottom = self.camera_y + SCREEN_HEIGHT
                bottom_offscreen_buffer = 1000 if self.game_mode == GameMode.HARD else 800
                if platform.rect.y > visible_bottom + bottom_offscreen_buffer:
                    # During grace period, only remove if over max_platforms limit
                    if grace_active and len(self.platforms) <= self.max_platforms:
                        continue
                    # NEVER remove starting platform here - it's managed separately above
                    if hasattr(platform, 'is_starting_platform') and platform.is_starting_platform:
                        continue  # Skip removal of starting platform
                    self.platforms.remove(platform)
                    self.all_sprites.remove(platform)
                    self.platform_pool.return_platform(platform)
                    platforms_removed = True
                    removed_count += 1
            elif hasattr(platform, 'broken') and platform.broken:
                # Create disappear particle effect for broken platforms
                if hasattr(platform, 'platform_type'):
                    if platform.platform_type == PlatformType.DISAPPEARING:
                        # Pink particles for disappearing platforms
                        if self.settings["particles_enabled"]:
                            colors = [(255, 192, 203), (255, 20, 147), (255, 105, 180)]
                            self.particle_system.add_particles(
                                platform.rect.centerx, platform.rect.centery,
                                8, colors, (3, 2), (2, 5), (40, 70)
                            )
                    elif platform.platform_type == PlatformType.BREAKABLE:
                        # Already handled in collision detection
                        pass
                # Remove broken platforms
                self.platforms.remove(platform)
                self.all_sprites.remove(platform)
                self.platform_pool.return_platform(platform)
                platforms_removed = True
                
        # Mark spatial structures as dirty if platforms were removed
        if platforms_removed:
            self.mark_spatial_structures_dirty()
                
        # Update platforms based on mode
        if getattr(self, 'on_screen_platform_loop', False):
            # Simple on-screen recycling: manage every frame
            self.manage_on_screen_platforms()
        elif self.path_generated:
            # Path-based update (legacy)
            if not hasattr(self, '_platform_update_counter'):
                self._platform_update_counter = 0
            self._platform_update_counter += 1
            if self._platform_update_counter >= 2:  # Update every 2 frames for earlier preloading
                self._platform_update_counter = 0
                self.update_active_platforms()
        
        # Ensure there's always a reachable platform (safety mechanism)
        if self.game_mode == GameMode.NORMAL:  # Only in normal mode, typing mode has different mechanics
            self.ensure_reachable_platform(self.doodler.rect.centerx, self.doodler.rect.centery)
            
        # Emergency platform generation if doodler has no reachable platforms
        self.emergency_platform_check()
        
        # Update score based on height climbed (camera_y is negative when going up)
        height_score = max(0, int(abs(self.camera_y) // 10))
        self.score = max(self.score, height_score)

        # Manage starting platform persistence/removal after camera and score updates
        self.manage_starting_platform()

    def get_starting_platform_ascent_threshold(self):
        """Return mode-specific ascent threshold before removing starting platform."""
        if self.game_mode == GameMode.TYPING:
            return 260  # Typing: slightly higher than normal for stability
        else:
            return 240  # Normal/Hard default

    def manage_starting_platform(self):
        """Persist starting platform until BOTH:
        1) Player (doodler) has ascended a minimum vertical distance above it
        2) Platform is no longer visible on camera (off bottom with buffer)
        This prevents early removal right after first jump."""
        if not self.doodler:
            return
        # Grace period after (re)start to guarantee availability (5 seconds = 300 frames)
        if getattr(self, 'frames_since_start', 0) < 300:  # Increased from 120 to 300 for safety
            return

        # Configuration (could move to settings later)
        ascent_threshold = self.get_starting_platform_ascent_threshold()
        camera_bottom = self.camera_y + SCREEN_HEIGHT

        for platform in list(self.platforms):
            if getattr(platform, 'is_starting_platform', False):
                # Check doodler ascent relative to starting platform
                doodler_ascent = platform.rect.y - self.doodler.rect.y
                has_ascended_enough = doodler_ascent > ascent_threshold
                off_camera = platform.rect.y > camera_bottom + 50

                # Only remove when both conditions satisfied
                if has_ascended_enough and off_camera:
                    self.platforms.remove(platform)
                    self.all_sprites.remove(platform)
                    self.platform_pool.return_platform(platform)
                break  # Single starting platform expected

    def manage_on_screen_platforms(self):
        """Maintain minimum platform count using world-coordinate recycling.
        Rules:
        - Recycle only when platform is far below camera (screen_y > SCREEN_HEIGHT + buffer)
        - Spawn/recycle strictly off-screen above camera (>=40px above top)
        - Maintain minimum count (self.max_platforms) each frame
        - Spacing formula: new_world_y = highest_world_y - random(80,150)
        """
        if not self.doodler or not self.platforms:
            return

        camera_scroll = self.camera_y
        recycle_buffer = 600
        min_count = self.max_platforms

        # 1. Recycle platforms far below camera bottom
        for p in list(self.platforms):
            screen_y = p.rect.y - camera_scroll
            if screen_y > SCREEN_HEIGHT + recycle_buffer:
                highest_world_y = min(pl.rect.y for pl in self.platforms)
                spacing = random.randint(80, 150)
                new_world_y = highest_world_y - spacing
                if new_world_y > camera_scroll - 40:
                    new_world_y = camera_scroll - 40 - spacing
                p.rect.y = new_world_y
                p.rect.x = random.randint(0, SCREEN_WIDTH - p.rect.width)

        # 2. Ensure minimum count by creating additional off-screen platforms above camera
        while len(self.platforms) < min_count:
            highest_world_y = min(pl.rect.y for pl in self.platforms)
            spacing = random.randint(80, 150)
            new_world_y = highest_world_y - spacing
            if new_world_y > camera_scroll - 40:
                new_world_y = camera_scroll - 40 - spacing
            new_x = random.randint(0, SCREEN_WIDTH - 320)
            platform_type = self.choose_platform_type_for_height(new_world_y)
            plat = self.platform_pool.get_platform(new_x, new_world_y, platform_type, self)
            plat.is_preloaded_platform = True
            self.platforms.add(plat)
            self.all_sprites.add(plat)

        # 3. Defensive trimming: remove excess far-below platforms if count drifts above min_count
        if len(self.platforms) > min_count:
            excess = len(self.platforms) - min_count
            far_below = [pl for pl in self.platforms if (pl.rect.y - camera_scroll) > SCREEN_HEIGHT + recycle_buffer]
            for pl in far_below[:excess]:
                self.platforms.remove(pl)
                self.all_sprites.remove(pl)
                self.platform_pool.return_platform(pl)

    def ensure_reachable_platform(self, doodler_x, doodler_y, max_jump_height=140):
        """Stub retained for legacy calls. In recycling mode we never spawn mid-screen.
        If recycling loop disabled, guarantee at least one platform above doodler by spawning
        OFF-SCREEN above camera (never visible immediately).
        """
        if getattr(self, 'on_screen_platform_loop', True):
            return
        camera_top = self.camera_y
        platforms_above = [p for p in self.platforms if p.rect.y < doodler_y]
        if platforms_above:
            nearest = min(platforms_above, key=lambda p: doodler_y - p.rect.y)
            if doodler_y - nearest.rect.y <= max_jump_height:
                return
        spacing = random.randint(80, 150)
        highest_world_y = min((p.rect.y for p in self.platforms), default=camera_top - 80)
        new_world_y = highest_world_y - spacing
        if new_world_y > camera_top - 40:
            new_world_y = camera_top - 40 - spacing
        new_x = random.randint(0, SCREEN_WIDTH - 320)
        platform_type = self.choose_platform_type_for_height(new_world_y)
        plat = self.platform_pool.get_platform(new_x, new_world_y, platform_type, self)
        plat.is_preloaded_platform = True
        self.platforms.add(plat)
        self.all_sprites.add(plat)
    
    def emergency_platform_check(self):
        """Emergency check to prevent doodler from falling into void"""
        # Disabled in on-screen platform loop mode (no safety net)
        if getattr(self, 'on_screen_platform_loop', False):
            return
        if not self.doodler:
            return
            
        doodler_x = self.doodler.rect.centerx
        doodler_y = self.doodler.rect.y
        
        # Check for reachable platforms (using mode-specific distances)
        reachable_count = 0
        # Align Hard with Normal
        max_horizontal_reach = 180
        max_vertical_reach = 150
        
        for platform in self.platforms:
            vertical_distance = abs(platform.rect.y - doodler_y)
            horizontal_distance = abs(platform.rect.centerx - doodler_x)
            
            # Platform is reachable if it's within jump height and horizontal reach
            if vertical_distance <= max_vertical_reach and horizontal_distance <= max_horizontal_reach:
                reachable_count += 1
        
        # If no or very few reachable platforms, create emergency platforms (more generous for Hard Mode)
        emergency_threshold = 1
        if reachable_count <= emergency_threshold:
            # Respect platform limit
            available_slots = max(0, self.max_platforms - len(self.platforms))
            emergency_platforms = min(available_slots, 3)  # Create up to 3 within limit
            
            for i in range(emergency_platforms):
                # Keep platforms well within horizontal reach
                platform_x = doodler_x + random.randint(-80, 80)
                platform_x = max(50, min(SCREEN_WIDTH - 100, platform_x))  # Keep in bounds
                platform_y = doodler_y + random.randint(50, 120)  # Below doodler
                
                # Check for overlap and find non-overlapping position
                final_x, final_y = self.find_non_overlapping_position(platform_x, platform_y)
                
                # Use variety from path generation logic
                platform_type = self.choose_platform_type_for_height(final_y)
                platform = self.platform_pool.get_platform(final_x, final_y, platform_type, self)
                if platform:
                    self.platforms.add(platform)
                    self.all_sprites.add(platform)
            
            # Also generate more platforms below if doodler is falling
            if hasattr(self.doodler, 'vel_y') and self.doodler.vel_y > 5:
                self.generate_platforms_below()
            
            # Update spatial structures immediately
            self.update_spatial_structures(force_update=True)
            
            # Enforce platform limit after emergency generation
            self.enforce_simple_platform_limit()
        
    def generate_platforms_below(self):
        """Generate new platforms below current view when doodler is falling"""
        if not self.platforms or len(self.platforms) == 0:
            return
            
        try:
            lowest_platform = max([p.rect.y for p in self.platforms])
        except ValueError:
            return
        
        # Find the lowest platform's X position for better placement
        lowest_platform_obj = None
        for platform in self.platforms:
            if platform.rect.y == lowest_platform:
                lowest_platform_obj = platform
                break
        
        last_x = lowest_platform_obj.rect.centerx if lowest_platform_obj else SCREEN_WIDTH // 2
        
        # Generate platforms below the lowest platform (75% reduction from original)
        platform_count = 1 if self.game_mode in (GameMode.NORMAL, GameMode.HARD) else 2
        for i in range(platform_count):  # 75% reduction for reduced platform frequency
            # Mode-specific vertical spacing - reduced for better reachability
            if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                vertical_spacing = random.randint(100, 120)
            else:  # TYPING
                vertical_spacing = random.randint(80, 100)   # Reduced from 110-140 for better reachability
            y = lowest_platform + 50 + (i * vertical_spacing)
            
            # Better horizontal positioning (within doodler's reach)
            if i == 0:
                # Keep within doodler's horizontal reach for all modes
                if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                    x = last_x + random.randint(-180, 180)  # Unified with Normal
                else:
                    x = last_x + random.randint(-80, 80)  # Keep typing mode easier
            else:
                if self.game_mode in (GameMode.NORMAL, GameMode.HARD):
                    x = random.randint(50, SCREEN_WIDTH - 100)
                else:
                    x = random.randint(50, SCREEN_WIDTH - 100)
            
            # Ensure platform stays within bounds
            x = max(50, min(x, SCREEN_WIDTH - 100))
            
            # Check for overlap and find non-overlapping position
            final_x, final_y = self.find_non_overlapping_position(x, y)
            
            # Create platform with variety
            platform_type = self.choose_platform_type_for_height(final_y)
            platform = self.platform_pool.get_platform(final_x, final_y, platform_type, self)
            if platform:
                self.platforms.add(platform)
                self.all_sprites.add(platform)

    def check_platform_generation_needs(self):
        """Legacy method - now handled by path system"""
        if not self.path_generated:
            self.generate_initial_platforms()
            return
        
        # Just update active platforms from path
        self.update_active_platforms()
    
    def generate_emergency_platforms_around_doodler(self):
        """Emergency platform generation directly around doodler to prevent falling through gaps"""
        if not self.doodler:
            return
            
        # Respect platform limit - only generate if we have room
        available_slots = max(0, self.max_platforms - len(self.platforms))
        if available_slots == 0:
            return
            
        print(f"EMERGENCY PLATFORM GENERATION at doodler pos: {self.doodler.rect.center}")
        
        doodler_y = self.doodler.rect.y
        doodler_x = self.doodler.rect.centerx
        
        # Generate only what we can within the limit (prioritize immediate safety)
        platforms_to_generate = min(available_slots, 3)  # Maximum 3 emergency platforms
        for i in range(platforms_to_generate):
            # Position platforms in a reachable chain below doodler
            if i < 5:
                # First 5 platforms directly below for immediate safety
                x = doodler_x + random.randint(-40, 40)
                y = doodler_y + 100 + (i * 80)
            else:
                # Additional platforms spread around
                x = random.randint(50, SCREEN_WIDTH - 100)
                y = doodler_y + 50 + (i * 70)
            
            # Ensure platform stays within bounds
            x = max(50, min(x, SCREEN_WIDTH - 100))
            
            # Check for overlap and find non-overlapping position
            final_x, final_y = self.find_non_overlapping_position(x, y)
            
            # Create platform with variety
            platform_type = self.choose_platform_type_for_height(final_y)
            platform = self.platform_pool.get_platform(final_x, final_y, platform_type, self)
            if platform:
                self.platforms.add(platform)
                self.all_sprites.add(platform)
                print(f"  Requested pos ({x}, {y}), actual platform at {platform.rect.center}")
        
        # Enforce platform limit after emergency generation
        self.enforce_simple_platform_limit()

    def generate_platforms_around_doodler(self):
        """Legacy method - now handled by path system"""
        # Path system should already have platforms available
        self.update_active_platforms()
                
    def generate_single_platform_above(self, target_y):
        """Legacy method - now handled by path system"""
        # Path system handles all platform creation
        self.update_active_platforms()

    # =========================================================================
    # INPUT AND EVENT HANDLING
    # =========================================================================
            
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self.handle_mouse_click(event.pos)
                    
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:  # Left click release
                    self.handle_mouse_release(event.pos)
                    
            elif event.type == pygame.MOUSEMOTION:
                self.handle_mouse_motion(event.pos)
                
            elif event.type == pygame.KEYDOWN:
                # Global fullscreen toggle (works in any state)
                if self.is_key_for_action(event.key, "fullscreen"):
                    self.toggle_fullscreen()
                
                elif self.game_state == GameState.MENU:
                    self.handle_menu_input(event.key)
                    
                elif self.game_state == GameState.PLAY_GAME_SELECT:
                    self.handle_play_game_input(event.key)
                    
                elif self.game_state == GameState.DIFFICULTY_SELECT:
                    self.handle_difficulty_input(event.key)
                    
                elif self.game_state == GameState.SETTINGS:
                    self.handle_settings_input(event.key)
                    
                elif self.game_state == GameState.INSTRUCTIONS:
                    if self.is_key_for_action(event.key, "menu_back") or self.is_key_for_action(event.key, "menu_select"):
                        self.game_state = GameState.MENU
                        
                elif self.game_state == GameState.STATISTICS:
                    if self.is_key_for_action(event.key, "menu_back") or self.is_key_for_action(event.key, "menu_select"):
                        self.game_state = GameState.MENU
                        
                elif self.game_state == GameState.GAME_OVER:
                    if self.is_key_for_action(event.key, "restart"):
                        self.restart_game()
                    elif self.is_key_for_action(event.key, "menu_back"):
                        self.game_state = GameState.MENU
                        
                elif self.game_state == GameState.PLAYING:
                    # Handle pause functionality - ESC key pauses in all modes
                    pause_triggered = False
                    if event.key == pygame.K_ESCAPE:
                        pause_triggered = True
                    elif self.is_key_for_action(event.key, "pause"):
                        # In typing mode with active challenge, don't allow P key to pause (for typing input)
                        if self.game_mode == GameMode.TYPING and self.typing_challenge.active:
                            pause_triggered = False  # Disable P key pause menu in typing mode
                        else:
                            # Allow P key for pause in normal and hard modes, or typing mode without active challenge
                            pause_triggered = True
                    
                    if pause_triggered:
                        self.toggle_pause()
                        continue
                        
                    # Handle quick restart
                    if self.is_key_for_action(event.key, "quick_restart"):
                        # In typing mode with active challenge, don't allow R key to restart (for typing input)
                        if self.game_mode == GameMode.TYPING and self.typing_challenge.active:
                            # Don't restart, but let the key continue to be processed for typing input
                            pass
                        else:
                            # Allow R key for restart in normal and hard modes, or typing mode without active challenge
                            self.restart_game()
                            continue  # Only skip further processing if we actually restarted
                        
                    # Handle screenshot
                    if self.is_key_for_action(event.key, "screenshot"):
                        self.take_screenshot()
                        continue
                    
                    # Handle tutorial first if active
                    if self.settings.get("tutorial_enabled", True) and self.tutorial.active:
                        if self.tutorial.handle_key(event.key):
                            continue  # Tutorial handled the key, skip other processing
                    
                    # Handle typing mode
                    if self.typing_challenge.active:
                        challenge_start_time = time.time()
                        if self.typing_challenge.handle_key(event.key, self):
                            # Typing complete - record statistics
                            completion_time = time.time() - (self.typing_challenge.timer_start / 1000.0)
                            words_typed = 1
                            characters_typed = len(self.typing_challenge.current_word)
                            self.statistics.record_typing_challenge_complete(
                                words_typed, characters_typed, completion_time, True
                            )
                            
                            # Typing complete - teleport to next platform
                            success = self.teleport_to_next_platform()
                            if success:
                                self.play_sound('teleport')  # Different sound for teleport
                            else:
                                # Fallback to regular jump if no platform found
                                self.play_sound('jump')
                    
                    # ESC goes to menu only in normal mode (typing mode uses ESC for pause)
                    if event.key == pygame.K_ESCAPE and self.game_mode != GameMode.TYPING:
                        self.game_state = GameState.MENU
                        
                elif self.game_state == GameState.PAUSED:
                    # Handle pause menu - ESC or pause key unpauses in all modes
                    if event.key == pygame.K_ESCAPE or self.is_key_for_action(event.key, "pause"):
                        self.toggle_pause()
                    elif self.is_key_for_action(event.key, "quick_restart"):
                        # In typing mode with active challenge, don't allow R key to restart from pause menu
                        if self.game_mode == GameMode.TYPING and self.typing_challenge.active:
                            # Don't restart from pause menu, but this shouldn't affect typing since we're paused
                            pass
                        else:
                            # Allow R key for restart in normal and hard modes, or typing mode without active challenge
                            self.restart_game()
                    elif self.is_key_for_action(event.key, "screenshot"):
                        self.take_screenshot()
                    elif event.key == pygame.K_m or event.key == pygame.K_RETURN:
                        # Return to menu
                        self.game_state = GameState.MENU
                        self.paused = False
                        
    def handle_menu_input(self, key):
        """Handle menu navigation input"""
        if self.is_key_for_action(key, "menu_up"):
            self.play_sound('menu_hover')
            self.menu_selection = (self.menu_selection - 1) % len(self.menu_options)
        elif self.is_key_for_action(key, "menu_down"):
            self.play_sound('menu_hover')
            self.menu_selection = (self.menu_selection + 1) % len(self.menu_options)
        elif self.is_key_for_action(key, "menu_select"):
            self.play_sound('menu_select')
            self.select_menu_option()
        elif self.is_key_for_action(key, "menu_back"):
            self.play_sound('menu_back')
            self.running = False
            
    def handle_mouse_click(self, pos):
        """Handle mouse click events"""
        if self.game_state == GameState.MENU:
            for i, rect in enumerate(self.menu_button_rects):
                if rect.collidepoint(pos):
                    self.play_sound('button_click')
                    self.menu_selection = i
                    self.select_menu_option()
                    break
                    
        elif self.game_state == GameState.PLAY_GAME_SELECT:
            if hasattr(self, 'play_game_button_rects'):
                for i, rect in enumerate(self.play_game_button_rects):
                    if rect.collidepoint(pos):
                        self.play_game_selection = i
                        self.select_play_game_option()
                        break
                    
        elif self.game_state == GameState.DIFFICULTY_SELECT:
            for i, rect in enumerate(self.difficulty_button_rects):
                if rect.collidepoint(pos):
                    self.difficulty_selection = i
                    self.select_difficulty()
                    break
                    
        elif self.game_state == GameState.SETTINGS:
            self.handle_settings_mouse_click(pos)
                    
        elif self.game_state == GameState.INSTRUCTIONS:
            # Click anywhere to return to menu
            self.game_state = GameState.MENU
            
        elif self.game_state == GameState.STATISTICS:
            # Click anywhere to return to menu
            self.game_state = GameState.MENU
            
        elif self.game_state == GameState.GAME_OVER:
            # Check for button clicks
            for i, rect in enumerate(self.game_over_button_rects):
                if rect.collidepoint(pos):
                    if i == 0:  # Restart Game button
                        self.restart_game()
                    elif i == 1:  # Back to Menu button
                        self.game_state = GameState.MENU
                    break
                    
        elif self.game_state == GameState.PAUSED:
            # Check for pause menu button clicks
            for i, rect in enumerate(self.pause_button_rects):
                if rect.collidepoint(pos):
                    if i == 0:  # Resume Game button
                        self.toggle_pause()
                    elif i == 1:  # Restart Game button
                        self.restart_game()
                    elif i == 2:  # Take Screenshot button
                        self.take_screenshot()
                    elif i == 3:  # Main Menu button
                        self.game_state = GameState.MENU
                        self.paused = False
                    break
                    
    def handle_mouse_motion(self, pos):
        """Handle mouse motion for hover effects"""
        cursor_over_button = False
        
        if self.game_state == GameState.MENU:
            for i, rect in enumerate(self.menu_button_rects):
                if rect.collidepoint(pos):
                    self.menu_selection = i
                    cursor_over_button = True
                    break
                    
        elif self.game_state == GameState.PLAY_GAME_SELECT:
            if hasattr(self, 'play_game_button_rects'):
                for i, rect in enumerate(self.play_game_button_rects):
                    if rect.collidepoint(pos):
                        self.play_game_selection = i
                        cursor_over_button = True
                        break
                    
        elif self.game_state == GameState.DIFFICULTY_SELECT:
            for i, rect in enumerate(self.difficulty_button_rects):
                if rect.collidepoint(pos):
                    self.difficulty_selection = i
                    cursor_over_button = True
                    break
                    
        elif self.game_state == GameState.SETTINGS:
            try:
                # Handle different rect formats in new tabbed settings
                for i, item in enumerate(self.settings_button_rects):
                    if isinstance(item, tuple):
                        rect, option_index = item
                        if rect.collidepoint(pos):
                            self.current_option = option_index
                            cursor_over_button = True
                            break
                    elif hasattr(item, 'collidepoint'):  # It's a pygame.Rect
                        if item.collidepoint(pos):
                            self.settings_selection = i  # Fallback to old method
                            cursor_over_button = True
                            break
            except Exception as e:
                # Prevent crashes from mouse handling issues
                print(f"Settings mouse motion error: {e}")
                pass
        
        elif self.game_state == GameState.PAUSED:
            # Handle pause menu hover effects
            for i, rect in enumerate(self.pause_button_rects):
                if rect.collidepoint(pos):
                    cursor_over_button = True
                    break
        
        # Handle slider dragging in settings
        if self.game_state == GameState.SETTINGS and self.dragging_slider:
            self.handle_slider_mouse_drag(pos)
        
        # Change cursor to hand when over buttons
        if cursor_over_button:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    
    def handle_mouse_release(self, pos):
        """Handle mouse button release events"""
        if self.game_state == GameState.SETTINGS:
            self.handle_slider_mouse_release()
            
    def select_menu_option(self):
        """Handle menu option selection"""
        if self.menu_selection == 0:  # Play Game
            self.game_state = GameState.PLAY_GAME_SELECT
        elif self.menu_selection == 1:  # Start Typing Mode
            self.game_mode = GameMode.TYPING
            self.set_platform_limits_for_mode()
            self.game_state = GameState.DIFFICULTY_SELECT
        elif self.menu_selection == 2:  # Instructions
            self.game_state = GameState.INSTRUCTIONS
        elif self.menu_selection == 3:  # Statistics
            self.game_state = GameState.STATISTICS
        elif self.menu_selection == 4:  # Settings
            self.game_state = GameState.SETTINGS
            self.adjusting_setting = None  # Reset adjustment state
            # Ensure settings UI core attributes exist (defensive re-init)
            if not hasattr(self, 'settings_tab_names') or not self.settings_tab_names:
                self.settings_tab_names = ["Audio", "Visual", "Text", "Controls", "Game"]
            if not hasattr(self, 'current_settings_tab'):
                self.current_settings_tab = 0
            if not hasattr(self, 'settings_structure') or not self.settings_structure:
                # Minimal fallback structure if original was somehow cleared
                self.settings_structure = {
                    "Audio": {"Volume Control": {"expanded": True, "options": ["Master Volume", "SFX Volume", "Music Volume"]}},
                    "Visual": {"Display Effects": {"expanded": True, "options": ["Particle Effects", "Colorblind Mode", "Smooth Scrolling"]}},
                    "Text": {"Text Colors": {"expanded": True, "options": ["Menu Text Color", "UI Text Color", "Score Text Color"]}},
                    "Controls": {"Key Bindings": {"expanded": True, "options": ["Key Bindings"]}},
                    "Game": {"Gameplay": {"expanded": True, "options": ["Immediate Death", "Reset High Scores"]}}
                }
        elif self.menu_selection == 5:  # Quit
            self.running = False
    
    def select_play_game_option(self):
        """Handle play game submenu selection"""
        if self.play_game_selection == 0:  # Normal Mode
            self.game_mode = GameMode.NORMAL
            self.set_platform_limits_for_mode()
            self.start_game()
        elif self.play_game_selection == 1:  # Hard Mode
            self.game_mode = GameMode.HARD
            self.set_platform_limits_for_mode()
            self.start_game()
        elif self.play_game_selection == 2:  # Back to Menu
            self.game_state = GameState.MENU
    
    def handle_play_game_input(self, key):
        """Handle play game submenu input"""
        if self.is_key_for_action(key, "menu_up"):
            self.play_game_selection = (self.play_game_selection - 1) % len(self.play_game_options)
        elif self.is_key_for_action(key, "menu_down"):
            self.play_game_selection = (self.play_game_selection + 1) % len(self.play_game_options)
        elif self.is_key_for_action(key, "menu_select"):
            self.select_play_game_option()
        elif self.is_key_for_action(key, "menu_back"):
            self.game_state = GameState.MENU
            
    def handle_difficulty_input(self, key):
        """Handle difficulty selection input"""
        if self.is_key_for_action(key, "menu_up"):
            self.difficulty_selection = (self.difficulty_selection - 1) % len(self.difficulty_options)
        elif self.is_key_for_action(key, "menu_down"):
            self.difficulty_selection = (self.difficulty_selection + 1) % len(self.difficulty_options)
        elif self.is_key_for_action(key, "menu_select"):
            self.select_difficulty()
        elif self.is_key_for_action(key, "menu_back"):
            self.game_state = GameState.MENU
            
    def handle_settings_input(self, key):
        """Handle settings menu input with tab and section navigation"""
        if self.text_input_active:
            # Handle text input for RGB fields
            self.handle_rgb_text_input(key)
        elif self.waiting_for_key:
            # Capture key for remapping
            if key != pygame.K_ESCAPE:  # Allow escape to cancel
                self.remap_key(key)
            self.waiting_for_key = False
        elif self.in_key_binding_menu:
            # Handle key binding menu navigation
            if self.is_key_for_action(key, "menu_up"):
                self.key_binding_selection = (self.key_binding_selection - 1) % len(self.key_binding_options)
            elif self.is_key_for_action(key, "menu_down"):
                self.key_binding_selection = (self.key_binding_selection + 1) % len(self.key_binding_options)
            elif self.is_key_for_action(key, "menu_select"):
                self.select_key_binding_option()
            elif self.is_key_for_action(key, "menu_back"):
                self.in_key_binding_menu = False
        elif self.adjusting_setting is not None:
            # Currently adjusting a setting value
            if key == pygame.K_LEFT:
                if self.adjusting_setting in [19, 20, 21]:  # Text color options
                    self.cycle_text_color_backward()
                else:
                    self.adjust_setting(-0.1)
            elif key == pygame.K_RIGHT:
                if self.adjusting_setting in [19, 20, 21]:  # Text color options
                    self.cycle_text_color_forward()
                else:
                    self.adjust_setting(0.1)
            elif key == pygame.K_RETURN or key == pygame.K_SPACE:
                if self.adjusting_setting == 3:  # Music Toggle
                    self.toggle_music()
                elif self.adjusting_setting == 4:  # Particle Effects Toggle
                    self.toggle_particles()
                elif self.adjusting_setting == 5:  # Colorblind Mode Toggle
                    self.toggle_colorblind_mode()
                elif self.adjusting_setting == 6:  # Smooth Scrolling Toggle
                    self.toggle_smooth_scrolling()
                elif self.adjusting_setting == 14:  # Tutorial Toggle
                    self.toggle_tutorial()
                elif self.adjusting_setting == 19:  # Menu Text Color
                    self.cycle_text_color("menu_text_color")
                    self.adjusting_setting = None
                elif self.adjusting_setting == 20:  # UI Text Color
                    self.cycle_text_color("ui_text_color")
                    self.adjusting_setting = None
                elif self.adjusting_setting == 21:  # Score Text Color
                    self.cycle_text_color("score_text_color")
                    self.adjusting_setting = None
                elif self.adjusting_setting == 22:  # Reset High Scores
                    self.reset_high_scores()
                    self.adjusting_setting = None
                else:
                    self.adjusting_setting = None  # Stop adjusting
            elif key == pygame.K_ESCAPE:
                self.adjusting_setting = None  # Cancel adjustment
        else:
            # Navigating tabbed settings menu
            if key == pygame.K_TAB:
                # Switch tabs (ensure we're working with integers)
                if not isinstance(self.current_settings_tab, int):
                    self.current_settings_tab = 0
                self.current_settings_tab = (self.current_settings_tab + 1) % len(self.settings_tab_names)
                self.current_option = 0  # Reset to first option in new tab
                self.current_section = None
            elif self.is_key_for_action(key, "menu_up"):
                self.navigate_settings_up()
            elif self.is_key_for_action(key, "menu_down"):
                self.navigate_settings_down()
            elif key == pygame.K_SPACE:
                # Toggle section expansion if on section header
                if self.current_section:
                    self.toggle_section(self.current_section)
            elif self.is_key_for_action(key, "menu_select"):
                self.select_tabbed_setting_option()
            elif self.is_key_for_action(key, "menu_back"):
                self.save_settings()
                self.game_state = GameState.MENU
    
    def navigate_settings_up(self):
        """Navigate up in the current settings tab"""
        visible_options, _ = self.get_visible_options()
        if visible_options:
            self.current_option = (self.current_option - 1) % len(visible_options)
            self.current_section = None  # Clear section selection when moving to options
    
    def navigate_settings_down(self):
        """Navigate down in the current settings tab"""
        visible_options, _ = self.get_visible_options()
        if visible_options:
            self.current_option = (self.current_option + 1) % len(visible_options)
            self.current_section = None  # Clear section selection when moving to options
    
    def select_tabbed_setting_option(self):
        """Handle setting option selection in tabbed interface"""
        visible_options, option_to_section = self.get_visible_options()
        
        if self.current_option < len(visible_options):
            selected_option = visible_options[self.current_option]
            original_index = self.get_option_index_from_name(selected_option)
            
            # Use original selection logic with mapped index
            if original_index == 15:  # Key Bindings
                self.in_key_binding_menu = True
                self.key_binding_selection = 0
            elif original_index == 14:  # Tutorial Toggle
                self.toggle_tutorial()
            elif original_index == 3:  # Music Toggle
                self.toggle_music()
            elif original_index == 4:  # Particle Effects Toggle
                self.toggle_particles()
            elif original_index == 5:  # Colorblind Mode Toggle
                self.toggle_colorblind_mode()
            elif original_index == 6:  # Smooth Scrolling Toggle
                self.toggle_smooth_scrolling()
            elif original_index == 17:  # Immediate Death Toggle
                self.toggle_immediate_death()
            elif original_index == 22:  # Reset High Scores
                self.reset_high_scores()
            elif original_index in [0, 1, 2, 7, 8, 9, 10, 11, 12, 13, 19, 20, 21, 23, 24, 25, 26, 27]:  # Adjustable settings
                self.adjusting_setting = original_index
            else:
                # Default case for other settings
                self.adjusting_setting = original_index
                
    def handle_settings_mouse_click(self, pos):
        """Handle mouse clicks in tabbed settings menu"""
        if self.in_key_binding_menu:
            # Handle key binding menu clicks
            for i, rect in enumerate(self.key_binding_button_rects):
                if rect.collidepoint(pos):
                    self.key_binding_selection = i
                    self.select_key_binding_option()
                    break
        else:
            # Check "Back to Menu" button click
            if hasattr(self, 'back_to_menu_button_rect') and self.back_to_menu_button_rect.collidepoint(pos):
                self.save_settings()
                self.game_state = GameState.MENU
                return
                
            # Check tab clicks
            for i, rect in enumerate(self.tab_button_rects):
                if rect.collidepoint(pos):
                    self.current_settings_tab = i
                    self.current_option = 0
                    self.current_section = None
                    return
            
            # Check section header clicks
            for rect, section_name in self.section_button_rects:
                if rect.collidepoint(pos):
                    self.current_section = section_name
                    self.toggle_section(section_name)
                    return
            
            # Check setting option clicks
            try:
                for item in self.settings_button_rects:
                    if isinstance(item, tuple):
                        rect, option_index = item
                        if rect.collidepoint(pos):
                            self.current_option = option_index
                            self.current_section = None
                            self.select_tabbed_setting_option()
                            break
                    elif hasattr(item, 'collidepoint'):  # It's a pygame.Rect
                        if item.collidepoint(pos):
                            # Fallback to old settings selection method
                            self.select_setting_option()
                            break
            except Exception as e:
                print(f"Settings mouse click error: {e}")
                pass
            
            # Check slider clicks
            self.handle_slider_mouse_click(pos)
            
            # Check text input field clicks
            self.handle_text_input_click(pos)
                
    def select_setting_option(self):
        """Handle settings option selection"""
        if self.settings_selection == 15:  # Key Bindings
            self.in_key_binding_menu = True
            self.key_binding_selection = 0
        elif self.settings_selection == 14:  # Tutorial Toggle
            self.toggle_tutorial()
        elif self.settings_selection == 3:  # Music Toggle
            self.toggle_music()
        elif self.settings_selection == 4:  # Particle Effects Toggle
            self.toggle_particles()
        elif self.settings_selection == 5:  # Colorblind Mode Toggle
            self.toggle_colorblind_mode()
        elif self.settings_selection == 6:  # Smooth Scrolling Toggle
            self.toggle_smooth_scrolling()
        elif self.settings_selection in [0, 1, 2, 7, 8, 9, 10, 11, 12, 13]:  # Adjustable settings
            self.adjusting_setting = self.settings_selection
        else:
            # Default case for other settings
            self.adjusting_setting = self.settings_selection
            
    def adjust_setting(self, delta):
        """Adjust the currently selected setting"""
        if self.adjusting_setting == 0:  # Master Volume
            self.settings["master_volume"] = max(0.0, min(1.0, self.settings["master_volume"] + delta))
        elif self.adjusting_setting == 1:  # SFX Volume
            self.settings["sfx_volume"] = max(0.0, min(1.0, self.settings["sfx_volume"] + delta))
        elif self.adjusting_setting == 2:  # Music Volume
            self.settings["music_volume"] = max(0.0, min(1.0, self.settings["music_volume"] + delta))
        elif self.adjusting_setting == 7:  # Scroll Speed
            self.settings["scroll_speed"] = max(0.01, min(1.0, self.settings["scroll_speed"] + delta * 0.05))
        elif self.adjusting_setting == 8:  # Background R
            self.settings["background_color_r"] = max(0, min(255, self.settings["background_color_r"] + int(delta * 25.5)))
        elif self.adjusting_setting == 9:  # Background G
            self.settings["background_color_g"] = max(0, min(255, self.settings["background_color_g"] + int(delta * 25.5)))
        elif self.adjusting_setting == 10:  # Background B
            self.settings["background_color_b"] = max(0, min(255, self.settings["background_color_b"] + int(delta * 25.5)))
        elif self.adjusting_setting == 11:  # Doodler R
            self.settings["doodler_color_r"] = max(0, min(255, self.settings["doodler_color_r"] + int(delta * 25.5)))
        elif self.adjusting_setting == 12:  # Doodler G
            self.settings["doodler_color_g"] = max(0, min(255, self.settings["doodler_color_g"] + int(delta * 25.5)))
        elif self.adjusting_setting == 13:  # Doodler B
            self.settings["doodler_color_b"] = max(0, min(255, self.settings["doodler_color_b"] + int(delta * 25.5)))
        
        # Apply changes immediately
        self.apply_audio_settings()
        
        # Update color scheme for RGB changes
        if (8 <= self.adjusting_setting <= 13):
            self.update_color_scheme()
        
        # Play a test sound for immediate feedback
        if self.adjusting_setting in [0, 1]:  # Master or SFX volume
            self.play_sound('jump')
    
    def toggle_music(self):
        """Toggle music on/off"""
        self.settings["music_enabled"] = not self.settings["music_enabled"]
        self.update_music_playback()
        self.save_settings()  # Save the setting change
    
    def toggle_particles(self):
        """Toggle particle effects on/off"""
        self.settings["particles_enabled"] = not self.settings["particles_enabled"]
        # Clear existing particles when disabled
        if not self.settings["particles_enabled"]:
            self.particle_system.force_cleanup(0)  # Clear all particles and return to pool
        
        # Update particle system settings based on performance mode
        self.particle_system.update_settings(
            max_particles=self.settings.get("max_particles", 500),
            pool_size=self.settings.get("particle_pool_size", 200),
            performance_mode=self.settings.get("performance_mode", False)
        )
    
    def _monitor_particle_performance(self):
        """Monitor particle system performance and auto-adjust if needed"""
        if not hasattr(self, '_performance_check_counter'):
            self._performance_check_counter = 0
            self._performance_issues_detected = 0
        
        self._performance_check_counter += 1
        
        # Check performance every 15 seconds (900 frames at 60 FPS)
        if self._performance_check_counter >= 900:
            stats = self.particle_system.get_performance_stats()
            platform_count = len(self.platforms)
            
            # Detect performance issues
            particle_issues = stats['particles_disabled'] or stats['particle_count'] > self.settings.get("max_particles", 500) * 0.9
            platform_issues = platform_count > self.max_platforms * 0.95  # Alert at 95% of limit
            
            if particle_issues or platform_issues:
                self._performance_issues_detected += 1
            else:
                # Reset counter if performance is good
                self._performance_issues_detected = max(0, self._performance_issues_detected - 1)
            
            # Auto-enable performance mode if consistent issues (3 checks = 15 seconds)
            if self._performance_issues_detected >= 3 and not self.settings.get("performance_mode", False):
                self.settings["performance_mode"] = True
                self.particle_system.update_settings(
                    max_particles=min(self.settings.get("max_particles", 500), 200),
                    performance_mode=True
                )
                
                # More aggressive platform cleanup in performance mode
                if platform_issues:
                    self.max_platforms = min(self.max_platforms, 10)  # Reduce limit
                    self.platform_cleanup_distance = SCREEN_HEIGHT * 2.5  # Less aggressive to preserve reachable platforms
                    
                # Optionally show a message to the user
                # print("Performance mode auto-enabled due to system load")
            
            # Reset counter
            self._performance_check_counter = 0
    
    def _monitor_and_adapt_performance(self):
        """Monitor overall game performance and adapt settings dynamically"""
        if not hasattr(self, '_frame_start_time'):
            self._frame_start_time = time.time()
            return
            
        # Calculate frame time
        current_time = time.time()
        frame_time = current_time - self._frame_start_time
        self._frame_start_time = current_time
        
        # Add to rolling window of frame times (last 60 frames)
        self.frame_times.append(frame_time)
        if len(self.frame_times) > 60:
            self.frame_times.pop(0)
        
        self.fps_check_counter += 1
        
        # Check performance every 10 seconds
        if self.fps_check_counter >= self.fps_check_interval and len(self.frame_times) >= 30:
            avg_frame_time = sum(self.frame_times) / len(self.frame_times)
            current_fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 60
            
            # Detect performance degradation
            if current_fps < self.min_acceptable_fps and not self.performance_mode:
                self.performance_mode = True
                self._enable_emergency_performance_mode()
                
            # Restore performance if FPS is good for sustained period
            elif current_fps > self.target_fps * 0.9 and self.performance_mode:
                # Wait for sustained good performance before disabling performance mode
                if not hasattr(self, '_good_performance_counter'):
                    self._good_performance_counter = 0
                self._good_performance_counter += 1
                
                # Disable performance mode after 15 seconds of good FPS
                if self._good_performance_counter >= 5:  # 5 checks × 3 seconds = 15 seconds
                    self.performance_mode = False
                    self._disable_emergency_performance_mode()
                    self._good_performance_counter = 0
            else:
                self._good_performance_counter = 0
                
            self.fps_check_counter = 0
    
    def _enable_emergency_performance_mode(self):
        """Enable emergency performance optimizations"""
        # Reduce limits very aggressively
        self.max_platforms = 10  # Keep consistent with main limit
        self.max_powerups = 8
        self.max_teleport_effects = 15
        
        # Increase cleanup frequency dramatically
        self.platform_cleanup_frequency = 15  # Every 0.25 seconds
        self.sprite_cleanup_frequency = 20   # Every 0.33 seconds
        
        # Reduce cleanup distances (less aggressive to preserve emergency platforms)
        self.platform_cleanup_distance = SCREEN_HEIGHT * 2.0  # Keep reasonable distance
        self.powerup_cleanup_distance = SCREEN_HEIGHT * 2.0
        
        # Optimize particle system
        self.particle_system.update_settings(
            max_particles=150,
            performance_mode=True
        )
        
        # Reduce spatial structure update frequency
        self.spatial_update_frequency = 60  # Every 1 second instead of 0.5
        
    def _disable_emergency_performance_mode(self):
        """Restore normal performance settings"""
        # Restore normal limits
        self.max_platforms = 10  # Keep consistent with main limit
        self.max_powerups = 20 
        self.max_teleport_effects = 50
        
        # Restore normal cleanup frequency
        self.platform_cleanup_frequency = 60   # Every 1 second
        self.sprite_cleanup_frequency = 90     # Every 1.5 seconds
        
        # Restore normal cleanup distances
        self.platform_cleanup_distance = SCREEN_HEIGHT * 1.2
        self.powerup_cleanup_distance = SCREEN_HEIGHT * 3.0
        
        # Restore particle system
        self.particle_system.update_settings(
            max_particles=self.settings.get("max_particles", 500),
            performance_mode=False
        )
        
        # Restore spatial structure update frequency
        self.spatial_update_frequency = 30  # Every 0.5 seconds
    
    def validate_settings_structure(self):
        """Validate and repair the settings structure if needed"""
        try:
            # Check if basic structure exists
            if not hasattr(self, 'settings_tab_names') or not self.settings_tab_names:
                self.settings_tab_names = ["Audio", "Visual", "Controls", "Game"]
                
            if not hasattr(self, 'settings_structure') or not self.settings_structure:
                # Use the complete structure from __init__
                self.rebuild_settings_structure()
                
            # Validate structure format
            for tab_name in self.settings_tab_names:
                if tab_name not in self.settings_structure:
                    self.rebuild_settings_structure()
                    break
                    
                # Check that each tab has properly formatted sections
                for section_name, section_data in self.settings_structure[tab_name].items():
                    if not isinstance(section_data, dict):
                        self.rebuild_settings_structure()
                        break
                    if "expanded" not in section_data or "options" not in section_data:
                        self.rebuild_settings_structure()
                        break
            
            # Validate current tab index
            if not hasattr(self, 'current_settings_tab') or self.current_settings_tab >= len(self.settings_tab_names):
                self.current_settings_tab = 0
                
            # Validate current option
            if not hasattr(self, 'current_option'):
                self.current_option = 0
                
            print("OK: Settings structure validated and repaired if needed")
            
        except Exception as e:
            print(f"WARNING: Settings structure validation failed: {e}")
            # Set minimal fallback structure
            self.rebuild_settings_structure()
    
    def rebuild_settings_structure(self):
        """Rebuild the complete settings structure"""
        self.settings_tab_names = ["Audio", "Visual", "Text", "Controls", "Game"]
        self.settings_structure = {
            "Audio": {
                "Volume Control": {
                    "expanded": True,
                    "options": ["Master Volume", "SFX Volume", "Music Volume"]
                },
                "Audio Options": {
                    "expanded": True, 
                    "options": ["Music Toggle"]
                }
            },
            "Visual": {
                "Display Effects": {
                    "expanded": True,
                    "options": ["Particle Effects", "Colorblind Mode", "Smooth Scrolling"]
                },
                "Background Colors": {
                    "expanded": True,
                    "options": ["Background R", "Background G", "Background B"]
                },
                "Doodler Colors": {
                    "expanded": True,
                    "options": ["Doodler R", "Doodler G", "Doodler B"]
                },
                "Palette Preview": {
                    "expanded": False,
                    "options": []
                },
                "Performance": {
                    "expanded": False,
                    "options": ["Scroll Speed"]
                }
            },
            "Text": {
                "Text Colors": {
                    "expanded": True,
                    "options": ["Menu Text Color", "UI Text Color", "Score Text Color"]
                }
            },
            "Controls": {
                "Key Bindings": {
                    "expanded": True,
                    "options": ["Key Bindings"]
                }
            },
            "Game": {
                "Gameplay": {
                    "expanded": True,
                    "options": ["Immediate Death", "Safety Net", "Reset High Scores"]
                },
                "Tutorial": {
                    "expanded": True,
                    "options": ["Tutorial"]
                }
            }
        }
        self.current_settings_tab = 0
        self.current_option = 0
        self.current_section = None
    
    def get_current_tab_sections(self):
        """Get sections for the current tab"""
        try:
            if not hasattr(self, 'settings_tab_names') or not hasattr(self, 'settings_structure'):
                return {}
                
            # Ensure current_settings_tab is an integer
            if not isinstance(self.current_settings_tab, int):
                self.current_settings_tab = 0
                
            if self.current_settings_tab >= len(self.settings_tab_names):
                self.current_settings_tab = 0  # Reset to safe value
                
            tab_name = self.settings_tab_names[self.current_settings_tab]
            return self.settings_structure.get(tab_name, {})
        except Exception as e:
            print(f"Error getting current tab sections: {e}")
            return {}
    
    def get_visible_options(self):
        """Get all visible options in current tab (from expanded sections)"""
        try:
            sections = self.get_current_tab_sections()
            options = []
            option_to_section = {}
            
            for section_name, section_data in sections.items():
                if isinstance(section_data, dict) and section_data.get("expanded", False):
                    for option in section_data.get("options", []):
                        options.append(option)
                        option_to_section[option] = section_name
            
            return options, option_to_section
        except Exception as e:
            print(f"Error getting visible options: {e}")
            return [], {}
    
    def toggle_section(self, section_name):
        """Toggle expansion state of a section"""
        try:
            # Ensure current_settings_tab is an integer
            if not isinstance(self.current_settings_tab, int):
                self.current_settings_tab = 0
                
            tab_name = self.settings_tab_names[self.current_settings_tab]
            if section_name in self.settings_structure[tab_name]:
                current_state = self.settings_structure[tab_name][section_name]["expanded"]
                self.settings_structure[tab_name][section_name]["expanded"] = not current_state
        except Exception as e:
            print(f"Error toggling section {section_name}: {e}")
    
    def get_option_index_from_name(self, option_name):
        """Get the original settings index from option name"""
        # Map new option names to original indices for compatibility
        option_mapping = {
            "Master Volume": 0, "SFX Volume": 1, "Music Volume": 2, "Music Toggle": 3,
            "Particle Effects": 4, "Colorblind Mode": 5, "Smooth Scrolling": 6, "Scroll Speed": 7,
            "Background R": 8, "Background G": 9, "Background B": 10,
            "Doodler R": 11, "Doodler G": 12, "Doodler B": 13,
            "Tutorial": 14, "Key Bindings": 15,
            "Immediate Death": 17, "Reset High Scores": 22,
            # New text color options (3-button system)
            "Menu Text Color": 19, "UI Text Color": 20, "Score Text Color": 21
        }
        return option_mapping.get(option_name, 0)

    # =========================================================================
    # DEBUG AND DIAGNOSTICS
    # =========================================================================
    
    def get_debug_info(self):
        """Get comprehensive debug information including all optimization stats"""
        particle_stats = self.particle_system.get_performance_stats()
        platform_pool_stats = self.platform_pool.get_pool_stats()
        powerup_pool_stats = self.powerup_pool.get_pool_stats()
        particle_pool_stats = self.particle_pool.get_pool_stats()
        spatial_stats = self.spatial_grid.get_stats()
        
        return {
            "particle_stats": particle_stats,
            "total_platforms": len(self.platforms) if hasattr(self, 'platforms') else 0,
            "visible_platforms": len(self.visible_platforms) if hasattr(self, 'visible_platforms') else 0,
            "platform_limit": getattr(self, 'max_platforms', 200),
            "total_powerups": len(self.powerups) if hasattr(self, 'powerups') else 0,
            "powerup_limit": getattr(self, 'max_powerups', 20),
            "cleanup_distance": getattr(self, 'platform_cleanup_distance', 0),
            "teleport_effects": len(self.teleport_effects) if hasattr(self, 'teleport_effects') else 0,
            "max_teleport_effects": getattr(self, 'max_teleport_effects', 50),
            "platform_pool": platform_pool_stats,
            "powerup_pool": powerup_pool_stats,
            "particle_pool": particle_pool_stats,
            "spatial_grid": spatial_stats,
            "performance_mode": self.settings.get("performance_mode", False),
            "fps": self.clock.get_fps() if hasattr(self, 'clock') else 0
        }
    
    def toggle_colorblind_mode(self):
        """Toggle colorblind-friendly mode on/off"""
        self.settings["colorblind_mode"] = not self.settings["colorblind_mode"]
        # Update color scheme immediately
        self.update_color_scheme()
    
    def toggle_tutorial(self):
        """Toggle tutorial system on/off"""
        self.settings["tutorial_enabled"] = not self.settings["tutorial_enabled"]
        # If tutorial is disabled, stop any active tutorial
        if not self.settings["tutorial_enabled"]:
            self.tutorial.stop()
        # If re-enabled and already completed, allow it to play again next game
        elif self.settings["tutorial_enabled"]:
            self.settings["tutorial_completed"] = False
    
    def reset_high_scores(self):
        """Reset all high scores to default values with confirmation"""
        if not self.reset_confirmation_active:
            # First press - activate confirmation
            self.reset_confirmation_active = True
            self.reset_confirmation_timer = 300  # 5 seconds at 60 FPS
        else:
            # Second press within timer - actually reset
            self.reset_confirmation_active = False
            self.reset_confirmation_timer = 0
            
            # Reset high scores dictionary
            self.high_scores = {
                "normal": [],
                "hard": [],
                "typing": {"easy": [], "medium": [], "hard": [], "extreme": []}
            }
            
            # Save the reset high scores to file
            try:
                with open(self.high_scores_file, 'w') as f:
                    json.dump(self.high_scores, f, indent=4)
                print("High scores reset successfully")
            except IOError:
                print("Failed to save reset high scores")
            
    def toggle_smooth_scrolling(self):
        """Toggle smooth scrolling on/off"""
        self.settings["scroll_smooth"] = not self.settings["scroll_smooth"]
        # When disabling smooth scrolling, snap camera to target immediately
        if not self.settings["scroll_smooth"]:
            self.camera_y = self.target_camera_y
    
    def toggle_immediate_death(self):
        """Toggle immediate death when falling off screen"""
        self.settings["immediate_death"] = not self.settings["immediate_death"]
    
    def get_color(self, color_name):
        """Get color based on current colorblind mode setting"""
        # Custom colors from settings
        if color_name == 'CUSTOM_DOODLER':
            return (self.settings["doodler_color_r"], 
                   self.settings["doodler_color_g"], 
                   self.settings["doodler_color_b"])
        elif color_name == 'CUSTOM_BACKGROUND':
            return (self.settings["background_color_r"], 
                   self.settings["background_color_g"], 
                   self.settings["background_color_b"])
        elif color_name == 'CUSTOM_MENU_TEXT':
            return self.get_text_color_rgb(self.settings.get("menu_text_color", "black"))
        elif color_name == 'CUSTOM_UI_TEXT':
            return self.get_text_color_rgb(self.settings.get("ui_text_color", "black"))
        elif color_name == 'CUSTOM_SCORE_TEXT':
            return self.get_text_color_rgb(self.settings.get("score_text_color", "white"))
        elif color_name == 'SCORE_TEXT':
            # Unified score text mapping (adapts in colorblind mode)
            if self.settings.get("colorblind_mode"):
                return (0, 0, 0)  # High contrast on adjusted palettes
            return (0, 0, 0)
        elif color_name == 'WARNING_TEXT':
            # Warnings/success indicators mapping
            if self.settings.get("colorblind_mode"):
                return CB_ORANGE  # More distinguishable than pure red/green
            return (0, 150, 0)  # Original green success/check color
        
        standard_colors = {
            'GREEN': (0, 255, 0),
            'BLUE': (0, 0, 255),
            'RED': (255, 0, 0),
            'YELLOW': (255, 255, 0),
            'BROWN': (139, 69, 19),
            'LIGHT_BLUE': (173, 216, 230),
            'DARK_GREEN': (0, 128, 0),
            'ORANGE': (255, 165, 0),
            'PURPLE': (128, 0, 128),
            'PINK': (255, 192, 203)
        }
        
        colorblind_colors = {
            'GREEN': CB_GREEN,
            'BLUE': CB_BLUE,
            'RED': CB_RED,
            'YELLOW': CB_YELLOW,
            'BROWN': CB_BROWN,
            'LIGHT_BLUE': CB_LIGHT_BLUE,
            'DARK_GREEN': CB_DARK_GREEN,
            'ORANGE': CB_ORANGE,
            'PURPLE': CB_PURPLE,
            'PINK': CB_LIGHT_BLUE  # Use the same colorblind-friendly color
        }
        
        if self.settings["colorblind_mode"]:
            return colorblind_colors.get(color_name, standard_colors.get(color_name, WHITE))
        else:
            return standard_colors.get(color_name, WHITE)
    
    def get_text_color_rgb(self, color_preset):
        """Convert text color preset to RGB tuple"""
        color_presets = {
            "white": (255, 255, 255),
            "gray": (128, 128, 128),
            "black": (0, 0, 0)
        }
        return color_presets.get(color_preset, (0, 0, 0))  # Default to black
    
    def cycle_text_color(self, setting_key):
        """Cycle through text color options: white -> gray -> black -> white"""
        colors = ["white", "gray", "black"]
        current_color = self.settings.get(setting_key, "black")
        
        try:
            current_index = colors.index(current_color)
            next_index = (current_index + 1) % len(colors)
            self.settings[setting_key] = colors[next_index]
        except ValueError:
            # If current color is invalid, default to black
            self.settings[setting_key] = "black"
        
        self.save_settings()
    
    def cycle_text_color_forward(self):
        """Cycle current text color setting forward"""
        if self.adjusting_setting == 19:
            self.cycle_text_color("menu_text_color")
        elif self.adjusting_setting == 20:
            self.cycle_text_color("ui_text_color")
        elif self.adjusting_setting == 21:
            self.cycle_text_color("score_text_color")
    
    def cycle_text_color_backward(self):
        """Cycle current text color setting backward"""
        setting_key = None
        if self.adjusting_setting == 19:
            setting_key = "menu_text_color"
        elif self.adjusting_setting == 20:
            setting_key = "ui_text_color"
        elif self.adjusting_setting == 21:
            setting_key = "score_text_color"
        
        if setting_key:
            colors = ["white", "gray", "black"]
            current_color = self.settings.get(setting_key, "black")
            
            try:
                current_index = colors.index(current_color)
                prev_index = (current_index - 1) % len(colors)
                self.settings[setting_key] = colors[prev_index]
            except ValueError:
                # If current color is invalid, default to black
                self.settings[setting_key] = "black"
            
            self.save_settings()
    
    def draw_text_color_buttons(self, original_index, x, y, selected):
        """Draw 3-button color selection for text colors"""
        # Get the current setting key
        setting_key = None
        if original_index == 19:
            setting_key = "menu_text_color"
        elif original_index == 20:
            setting_key = "ui_text_color"
        elif original_index == 21:
            setting_key = "score_text_color"
        
        if not setting_key:
            return
            
        current_color = self.settings.get(setting_key, "black")
        colors = ["white", "gray", "black"]
        color_names = ["White", "Gray", "Black"]
        button_width = 75
        button_height = 30
        button_spacing = 8
        
        for i, (color, name) in enumerate(zip(colors, color_names)):
            button_x = x + i * (button_width + button_spacing)
            button_rect = pygame.Rect(button_x, y, button_width, button_height)
            
            # Determine button appearance
            is_current = (color == current_color)
            
            # Button background color
            if is_current and selected:
                bg_color = (100, 150, 255)  # Bright blue for selected current
            elif is_current:
                bg_color = (150, 150, 255)  # Light blue for current
            elif selected:
                bg_color = (200, 200, 200)  # Light gray for selected
            else:
                bg_color = (240, 240, 240)  # Very light gray for inactive
            
            # Draw button
            pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=4)
            pygame.draw.rect(self.screen, BLACK, button_rect, 2, border_radius=4)
            
            # Button text
            text_color = BLACK if bg_color != BLACK else WHITE
            text_surface = self.font.render(name, True, text_color)
            text_rect = text_surface.get_rect(center=button_rect.center)
            self.screen.blit(text_surface, text_rect)
    
    def update_color_scheme(self):
        """Update color scheme and recreate visual elements"""
        # Recreate doodler if it exists
        if hasattr(self, 'doodler') and self.doodler:
            old_pos = (self.doodler.rect.centerx, self.doodler.rect.centery)
            old_vel = (self.doodler.vel_x, self.doodler.vel_y)
            old_powerups = {
                'shield': self.doodler.has_shield,
                'magnet': self.doodler.magnet_active,
                'magnet_timer': self.doodler.magnet_timer,
                'frozen': self.doodler.frozen,
                'facing_left': self.doodler.facing_left
            }
            
            # Remove old doodler
            self.all_sprites.remove(self.doodler)
            
            # Create new doodler with updated colors
            self.doodler = Doodler(old_pos[0], old_pos[1], self)
            self.doodler.rect.centerx, self.doodler.rect.centery = old_pos
            self.doodler.vel_x, self.doodler.vel_y = old_vel
            self.doodler.has_shield = old_powerups['shield']
            self.doodler.magnet_active = old_powerups['magnet']
            self.doodler.magnet_timer = old_powerups['magnet_timer']
            self.doodler.frozen = old_powerups['frozen']
            self.doodler.facing_left = old_powerups['facing_left']
            
            self.all_sprites.add(self.doodler)
            
    def select_difficulty(self):
        """Select difficulty and start typing mode"""
        difficulties = [TypingDifficulty.EASY, TypingDifficulty.MEDIUM, TypingDifficulty.HARD, TypingDifficulty.EXTREME]
        self.selected_difficulty = difficulties[self.difficulty_selection]
        
        # Set up lives based on difficulty
        self.typing_lives = self.typing_challenge.difficulty_settings[self.selected_difficulty]["lives"]
        self.max_typing_lives = self.typing_lives
        
        # Configure typing challenge
        self.typing_challenge.set_difficulty(self.selected_difficulty)
        
        # Start the game
        self.start_game()
            
    def start_game(self):
        """Start a new game"""
        self.init_game_objects()
        self.game_state = GameState.PLAYING
        
        # Record game start in statistics
        self.statistics.record_game_start(self.game_mode.value)
        self.game_start_time = time.time()
        
        # Start tutorial for new players if enabled
        if (self.settings.get("tutorial_enabled", True) and 
            not self.settings.get("tutorial_completed", False) and
            self.score == 0):
            self.tutorial.start()
                        
    def check_game_over(self):
        """Check if game is over"""
        # Game over when doodler falls off screen (relative to camera) OR falls too far from start
        if self.doodler:
            doodler_screen_y = self.doodler.rect.y - self.camera_y
            
            # Determine death threshold based on settings
            death_threshold = SCREEN_HEIGHT if self.settings.get("immediate_death", True) else SCREEN_HEIGHT + 100
            
            # Check absolute fall distance to prevent infinite falling
            fall_distance = self.doodler.rect.y - self.initial_doodler_y
            max_fall = self.max_fall_distance
            
            # Death occurs if: camera-relative position exceeds threshold OR absolute fall distance exceeded
            death_by_screen = doodler_screen_y > death_threshold
            death_by_fall_limit = fall_distance > max_fall
            
            if death_by_screen or death_by_fall_limit:
                # Check for shield protection
                if self.doodler.has_shield:
                    # Shield saves the player - teleport to a safe platform
                    old_pos = (self.doodler.rect.centerx, self.doodler.rect.centery)
                    self.doodler.has_shield = False
                    safe_platforms = [p for p in self.platforms if p.rect.y < SCREEN_HEIGHT - 200]
                    if safe_platforms:
                        safe_platform = random.choice(safe_platforms)
                        self.doodler.rect.centerx = safe_platform.rect.centerx
                        self.doodler.rect.bottom = safe_platform.rect.top
                        self.doodler.vel_y = JUMP_POWER * 0.5  # Small bounce
                        self.play_sound('jump')
                        
                        # Create shield protection particle effect
                        if self.settings["particles_enabled"]:
                            shield_colors = [(0, 191, 255), (135, 206, 235), (255, 255, 255)]
                            # Particles at old position (falling position)
                            self.particle_system.add_particles(
                                old_pos[0], old_pos[1], 15, shield_colors, (6, 5), (4, 8), (80, 120), "powerup"
                            )
                            # Particles at new position (safe position)
                            self.particle_system.add_particles(
                                self.doodler.rect.centerx, self.doodler.rect.centery, 
                                15, shield_colors, (6, 5), (4, 8), (80, 120), "powerup"
                            )
                        return  # Don't end the game
                
                # No shield or no safe platforms - game over
                # Record game end in statistics
                if self.game_start_time:
                    duration = time.time() - self.game_start_time
                    self.statistics.record_game_end(self.score, duration, self.game_mode)
                
                # Check for new high score before transitioning to game over
                self.new_high_score = self.add_high_score(self.score, self.game_mode)
                if self.new_high_score:
                    self.play_sound('high_score')
                    self.celebration_timer = 180  # 3 seconds at 60 FPS
                    self.statistics.record_achievement("new_high_score", self.score)
                else:
                    self.play_sound('game_over')
                
                # Save statistics
                self.save_statistics()
                self.game_state = GameState.GAME_OVER
            
    def restart_game(self):
        """Restart the game with current mode"""
        # Always clear pause state when restarting (prevents freeze after pause-menu restart)
        self.paused = False
        self.saved_game_state = None

        # Basic flags
        self.new_high_score = False
        self.celebration_timer = 0

        # Defensive resets to avoid residual state after rapid restarts
        if self.doodler:
            self.doodler.frozen = False
            self.doodler.on_ice = False
            self.doodler.has_shield = False  # Clear shield to prevent unexpected fall protection loops
            self.doodler.magnet_active = False
            self.doodler.magnet_timer = 0

        # Clear transient visual effects / particles to prevent buildup causing perceived freeze
        if hasattr(self, 'teleport_effects'):
            self.teleport_effects.clear()
        if hasattr(self, 'particle_system'):
            # Hard reset particle buffers/pools
            self.particle_system.particles.clear()

        # Clear bounce tracking so first platform interaction works reliably
        self.last_bounce_platform = None
        self.bounce_cooldown = 0

        # Force path regeneration for Hard mode to avoid stale path references after multiple restarts
        self.path_generated = False
        self.path_platforms = []
        self.current_path_index = 0

        # CRITICAL: Reset frame counter for starting platform grace period
        self.frames_since_start = 0

        # Clear special collections to avoid stale items from prior run
        if hasattr(self, 'multipliers'):
            self.clear_collection(self.multipliers)
        if hasattr(self, 'powerups'):
            self.clear_collection(self.powerups)

        # Reset tutorial state if enabled so it restarts cleanly
        if self.settings.get("tutorial_enabled", True) and hasattr(self, 'tutorial'):
            # If tutorial object supports reset, call it; start_game may start it based on settings
            if hasattr(self.tutorial, 'reset'):
                self.tutorial.reset()

        # Start fresh game objects (sets game_state=PLAYING and records stats)
        self.start_game()
        
    def load_high_scores(self):
        """Load high scores from JSON file"""
        try:
            with open(self.high_scores_file, 'r') as f:
                data = json.load(f)
                # Ensure we have separate lists for each mode
                if 'normal' not in data:
                    data['normal'] = []
                if 'hard' not in data:
                    data['hard'] = []
                if 'typing' not in data:
                    data['typing'] = []
                return data
        except (FileNotFoundError, json.JSONDecodeError):
            # Return default structure if file doesn't exist or is corrupted
            return {'normal': [], 'hard': [], 'typing': []}
    
    def save_high_scores(self):
        """Save high scores to JSON file"""
        try:
            with open(self.high_scores_file, 'w') as f:
                json.dump(self.high_scores, f, indent=2)
        except IOError:
            pass  # Fail silently if can't save
    
    def add_high_score(self, score, mode):
        """Add a new score and return True if it's a new high score"""
        mode_key = mode.value.lower()  # Convert enum to string
        
        # Ensure the mode key exists in high scores
        if mode_key not in self.high_scores:
            self.high_scores[mode_key] = []
            
        scores = self.high_scores[mode_key]
        
        # Add the new score
        scores.append(score)
        # Sort in descending order and keep only top 5
        scores.sort(reverse=True)
        self.high_scores[mode_key] = scores[:5]
        
        # Save to file
        self.save_high_scores()
        
        # Check if this score is in the top 5 (new high score)
        return score in self.high_scores[mode_key]
    
    def get_top_scores(self, mode):
        """Get top 5 scores for a specific mode"""
        mode_key = mode.value.lower()
        scores = self.high_scores.get(mode_key, [])
        
        # Handle typing mode which has nested difficulty structure
        if mode_key == "typing" and isinstance(scores, dict):
            # Combine all typing difficulty scores with their difficulty labels
            all_typing_scores = []
            for difficulty, difficulty_scores in scores.items():
                if isinstance(difficulty_scores, list):
                    for score in difficulty_scores:
                        all_typing_scores.append((score, difficulty.capitalize()))
            # Sort by score (first element of tuple) in descending order
            all_typing_scores.sort(key=lambda x: x[0], reverse=True)
            return all_typing_scores[:5]
        
        return scores if isinstance(scores, list) else []
        
    def toggle_fullscreen(self):
        """Toggle between fullscreen and windowed mode"""
        self.fullscreen = not self.fullscreen
        
        if self.fullscreen:
            # Switch to fullscreen
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            # Switch back to windowed mode
            self.screen = pygame.display.set_mode(self.windowed_size)
            
        # Update screen dimensions if needed for fullscreen scaling
        current_width, current_height = self.screen.get_size()
        
        # If in fullscreen, we might want to scale the game or keep original dimensions
        # For now, we'll keep the game logic at original size but display fullscreen

    # =========================================================================
    # MAIN RENDERING SYSTEM
    # =========================================================================
        
    def draw(self):
        """Draw everything on screen with robust error handling"""
        try:
            if self.game_state == GameState.MENU:
                self.draw_menu()
            elif self.game_state == GameState.PLAY_GAME_SELECT:
                self.draw_play_game_select()
            elif self.game_state == GameState.DIFFICULTY_SELECT:
                self.draw_difficulty_select()
            elif self.game_state == GameState.SETTINGS:
                self.draw_settings()
            elif self.game_state == GameState.INSTRUCTIONS:
                self.draw_instructions()
            elif self.game_state == GameState.STATISTICS:
                self.draw_statistics()
            elif self.game_state == GameState.PLAYING:
                self.draw_game()
            elif self.game_state == GameState.PAUSED:
                self.draw_pause_screen()
            elif self.game_state == GameState.GAME_OVER:
                self.draw_game_over()
        except Exception as e:
            # Prevent full game closure on unexpected render errors
            print(f"Draw error: {e}")
            try:
                self.screen.fill(BLACK)
                if hasattr(self, 'font'):
                    err = self.font.render("Rendering Error - Returning to Menu", True, WHITE)
                    self.screen.blit(err, (20, 20))
                self.game_state = GameState.MENU
            except Exception as nested:
                print(f"Nested draw recovery error: {nested}")
        
        # Draw screenshot message if active
        try:
            if self.screenshot_timer > 0 and self.screenshot_message:
                self.draw_screenshot_message()
        except Exception as sm_err:
            print(f"Screenshot message draw error: {sm_err}")
        
        pygame.display.flip()
        
    def draw_menu(self):
        """Draw the main menu"""
        # Background gradient effect
        for y in range(SCREEN_HEIGHT):
            color_value = int(173 + (y / SCREEN_HEIGHT) * 50)  # Light blue gradient
            color = (color_value, 216, 230)
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # Title
        title_text = self.large_font.render("DOODLE JUMP", True, BLACK)
        title_shadow = self.large_font.render("DOODLE JUMP", True, GRAY)
        self.screen.blit(title_shadow, (SCREEN_WIDTH // 2 - title_text.get_width() // 2 + 3, 103))
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))
        
        # Clear and rebuild button rectangles for mouse interaction
        self.menu_button_rects = []
        
        # Menu options
        start_y = 250
        for i, option in enumerate(self.menu_options):
            color = WHITE if i == self.menu_selection else BLACK
            bg_color = DARK_GREEN if i == self.menu_selection else None
            
            option_text = self.font.render(option, True, color)
            option_rect = option_text.get_rect()
            option_rect.centerx = SCREEN_WIDTH // 2
            option_rect.y = start_y + i * 50
            
            # Create clickable area (larger than text for easier clicking)
            button_rect = option_rect.inflate(40, 20)
            self.menu_button_rects.append(button_rect)
            
            # Draw selection background with hover effect
            if i == self.menu_selection:
                pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=5)
                # Add a glow effect for selected item
                glow_rect = button_rect.inflate(4, 4)
                pygame.draw.rect(self.screen, (0, 200, 0, 100), glow_rect, 3, border_radius=7)
            
            # Draw subtle border for better visual feedback
            border_color = GRAY if i != self.menu_selection else WHITE
            pygame.draw.rect(self.screen, border_color, button_rect, 2, border_radius=5)
                
            self.screen.blit(option_text, option_rect)
        
        # High Scores Display
        self.draw_high_scores_on_menu()
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        instruction_text = instruction_font.render("Use UP/DOWN arrows or MOUSE to navigate, ENTER/CLICK to select", True, GRAY)
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 50))
    
    def draw_high_scores_on_menu(self):
        """Draw high scores on the menu screen"""
        high_score_font = pygame.font.Font(None, 28)
        small_font = pygame.font.Font(None, 24)
        
        # Position for high scores (right side of screen)
        start_x = SCREEN_WIDTH - 200
        start_y = 200
        
        # Title
        title_text = high_score_font.render("HIGH SCORES", True, BLACK)
        self.screen.blit(title_text, (start_x, start_y))
        
        # Normal Mode Scores
        normal_title = small_font.render("Normal Mode:", True, BLACK)
        self.screen.blit(normal_title, (start_x, start_y + 35))
        
        normal_scores = self.get_top_scores(GameMode.NORMAL)
        for i, score in enumerate(normal_scores[:3]):  # Show only top 3 to save space
            score_text = small_font.render(f"{i + 1}. {score}", True, BLACK)
            self.screen.blit(score_text, (start_x + 10, start_y + 60 + i * 18))
        
        # Fill empty slots
        for i in range(len(normal_scores), 3):
            empty_text = small_font.render(f"{i + 1}. ---", True, GRAY)
            self.screen.blit(empty_text, (start_x + 10, start_y + 60 + i * 18))
        
        # Hard Mode Scores
        hard_title = small_font.render("Hard Mode:", True, RED)
        self.screen.blit(hard_title, (start_x, start_y + 125))
        
        hard_scores = self.get_top_scores(GameMode.HARD)
        for i, score in enumerate(hard_scores[:3]):  # Show only top 3 to save space
            score_text = small_font.render(f"{i + 1}. {score}", True, BLACK)
            self.screen.blit(score_text, (start_x + 10, start_y + 150 + i * 18))
        
        # Fill empty slots
        for i in range(len(hard_scores), 3):
            empty_text = small_font.render(f"{i + 1}. ---", True, GRAY)
            self.screen.blit(empty_text, (start_x + 10, start_y + 150 + i * 18))
        
        # Typing Mode Scores
        typing_title = small_font.render("Typing Mode:", True, BLACK)
        self.screen.blit(typing_title, (start_x, start_y + 215))
        
        typing_scores = self.get_top_scores(GameMode.TYPING)
        for i, score_data in enumerate(typing_scores[:3]):  # Show only top 3 to save space
            if isinstance(score_data, tuple):
                score, difficulty = score_data
                score_text = small_font.render(f"{i + 1}. {score} - {difficulty}", True, BLACK)
            else:
                # Fallback for old format
                score_text = small_font.render(f"{i + 1}. {score_data}", True, BLACK)
            self.screen.blit(score_text, (start_x + 10, start_y + 240 + i * 18))
        
        # Fill empty slots
        for i in range(len(typing_scores), 3):
            empty_text = small_font.render(f"{i + 1}. ---", True, GRAY)
            self.screen.blit(empty_text, (start_x + 10, start_y + 240 + i * 18))
        
    def draw_difficulty_select(self):
        """Draw the difficulty selection screen"""
        # Background gradient effect
        for y in range(SCREEN_HEIGHT):
            color_value = int(173 + (y / SCREEN_HEIGHT) * 50)  # Light blue gradient
            color = (color_value, 216, 230)
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # Title
        title_text = self.large_font.render("SELECT DIFFICULTY", True, BLACK)
        title_shadow = self.large_font.render("SELECT DIFFICULTY", True, GRAY)
        self.screen.blit(title_shadow, (SCREEN_WIDTH // 2 - title_text.get_width() // 2 + 3, 103))
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))
        
        # Clear and rebuild button rectangles for mouse interaction
        self.difficulty_button_rects = []
        
        # Difficulty options
        start_y = 200
        for i, option in enumerate(self.difficulty_options):
            color = WHITE if i == self.difficulty_selection else BLACK
            bg_color = DARK_GREEN if i == self.difficulty_selection else None
            
            option_text = self.font.render(option, True, color)
            option_rect = option_text.get_rect()
            option_rect.centerx = SCREEN_WIDTH // 2
            option_rect.y = start_y + i * 110  # Increased spacing from 90 to 110
            
            # Create clickable area that properly includes both title and description text
            # Need to account for the longest description text width
            # Description is 30 pixels below + description height (~24px) + padding
            button_rect = option_rect.inflate(180, 70)  # Reduced padding to prevent overlap
            self.difficulty_button_rects.append(button_rect)
            
            # Draw selection background with hover effect
            if i == self.difficulty_selection:
                pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=5)
                # Add a glow effect for selected item
                glow_rect = button_rect.inflate(4, 4)
                pygame.draw.rect(self.screen, (0, 200, 0, 100), glow_rect, 3, border_radius=7)
            
            # Draw subtle border for better visual feedback
            border_color = GRAY if i != self.difficulty_selection else WHITE
            pygame.draw.rect(self.screen, border_color, button_rect, 2, border_radius=5)
                
            self.screen.blit(option_text, option_rect)
            
            # Draw difficulty descriptions
            descriptions = [
                "Perfect for beginners - plenty of time and lives",
                "Balanced challenge - good for practice",
                "Quick typing required - limited safety net", 
                "Lightning fast - no room for error!"
            ]
            
            desc_color = WHITE if i == self.difficulty_selection else GRAY
            desc_text = pygame.font.Font(None, 24).render(descriptions[i], True, desc_color)
            desc_rect = desc_text.get_rect()
            desc_rect.centerx = SCREEN_WIDTH // 2
            desc_rect.y = option_rect.y + 30
            self.screen.blit(desc_text, desc_rect)
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        instruction_text = instruction_font.render("Use UP/DOWN arrows or MOUSE to navigate, ENTER/CLICK to select, ESC to go back", True, GRAY)
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 30))
    
    def draw_play_game_select(self):
        """Draw the play game selection screen"""
        # Background gradient effect
        for y in range(SCREEN_HEIGHT):
            color_value = int(135 + (y / SCREEN_HEIGHT) * 50)  # Green gradient
            color = (color_value, 206, color_value)
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # Title
        title_text = self.large_font.render("PLAY GAME", True, BLACK)
        title_shadow = self.large_font.render("PLAY GAME", True, GRAY)
        self.screen.blit(title_shadow, (SCREEN_WIDTH // 2 - title_text.get_width() // 2 + 3, 103))
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))
        
        # Subtitle
        subtitle_text = self.font.render("Choose Game Mode", True, DARK_GREEN)
        self.screen.blit(subtitle_text, (SCREEN_WIDTH // 2 - subtitle_text.get_width() // 2, 160))
        
        # Clear and rebuild button rectangles for mouse interaction
        if not hasattr(self, 'play_game_button_rects'):
            self.play_game_button_rects = []
        self.play_game_button_rects.clear()
        
        # Game mode options
        start_y = 220
        for i, option in enumerate(self.play_game_options):
            color = WHITE if i == self.play_game_selection else BLACK
            bg_color = DARK_GREEN if i == self.play_game_selection else None
            
            option_text = self.font.render(option, True, color)
            option_rect = option_text.get_rect()
            option_rect.centerx = SCREEN_WIDTH // 2
            option_rect.y = start_y + i * 90
            
            # Calculate needed width for the text and description
            descriptions = [
                "Standard Doodle Jump - 10 platforms, powerups enabled",
                "No powerups, platforms disappear faster",
                "Return to main menu"
            ]
            desc_text = pygame.font.Font(None, 24).render(descriptions[i], True, GRAY)
            
            # Create clickable area that covers both title and description
            text_width = max(option_text.get_width(), desc_text.get_width())
            click_rect = pygame.Rect(0, 0, text_width + 40, 80)  # Add padding
            click_rect.centerx = SCREEN_WIDTH // 2
            click_rect.y = option_rect.y - 10
            self.play_game_button_rects.append(click_rect)
            
            # Draw background for selected option
            if bg_color:
                pygame.draw.rect(self.screen, bg_color, click_rect)
                pygame.draw.rect(self.screen, WHITE, click_rect, 2)
            
            # Draw option text
            self.screen.blit(option_text, option_rect)
            
            # Draw description (using text already calculated above)
            desc_color = WHITE if i == self.play_game_selection else GRAY
            desc_text_colored = pygame.font.Font(None, 24).render(descriptions[i], True, desc_color)
            desc_rect = desc_text_colored.get_rect()
            desc_rect.centerx = SCREEN_WIDTH // 2
            desc_rect.y = option_rect.y + 30
            self.screen.blit(desc_text_colored, desc_rect)
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        instruction_text = instruction_font.render("Use UP/DOWN arrows or MOUSE to navigate, ENTER/CLICK to select, ESC to go back", True, GRAY)
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 50))
        
    def draw_settings(self):
        """Draw the organized settings menu with tabs and collapsible sections"""
        try:
            if self.in_key_binding_menu:
                self.draw_key_bindings()
                return
                
            # Ensure required attributes exist
            if not hasattr(self, 'settings_tab_names') or not hasattr(self, 'current_settings_tab'):
                # Fallback to basic settings if tabbed structure is missing
                self.draw_basic_settings_fallback()
                return
            
            # Background gradient effect
            for y in range(SCREEN_HEIGHT):
                color_value = int(173 + (y / SCREEN_HEIGHT) * 50)  # Light blue gradient
                color = (color_value, 216, 230)
                pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
            
            # Title
            title_text = self.large_font.render("SETTINGS", True, BLACK)
            title_shadow = self.large_font.render("SETTINGS", True, GRAY)
            self.screen.blit(title_shadow, (SCREEN_WIDTH // 2 - title_text.get_width() // 2 + 3, 53))
            self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 50))
        except Exception as e:
            print(f"Error drawing settings header: {e}")
            self.draw_basic_settings_fallback()
            return
        
        try:
            # Clear button rectangles
            self.settings_button_rects = []
            self.tab_button_rects = []
            self.section_button_rects = []
            self.slider_rects = []  # Clear slider rectangles
            
            # Draw tabs
            self.draw_settings_tabs()
            
            # Draw current tab content
            current_tab = self.settings_tab_names[self.current_settings_tab]
            subtitle_text = self.font.render(f"{current_tab} Settings", True, BLACK)
            self.screen.blit(subtitle_text, (SCREEN_WIDTH // 2 - subtitle_text.get_width() // 2, 140))
            
            # Draw sections and options
            self.draw_settings_sections()

            # Palette preview is now drawn only when its section is expanded (handled in draw_settings_sections)
            
            # Instructions
            self.draw_settings_instructions()
        except Exception as e:
            print(f"Error drawing settings content: {e}")
            self.draw_basic_settings_fallback()
    
    def draw_basic_settings_fallback(self):
        """Fallback settings menu in case of errors with the tabbed interface"""
        try:
            # Background
            self.screen.fill(self.get_color('CUSTOM_BACKGROUND'))
            
            # Title
            title_text = self.large_font.render("SETTINGS", True, BLACK)
            self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 50))
            
            # Error message
            error_text = self.font.render("Settings menu error - using basic fallback", True, RED)
            self.screen.blit(error_text, (SCREEN_WIDTH // 2 - error_text.get_width() // 2, 100))
            
            # Basic options
            basic_options = ["Volume: 70%", "Particles: ON", "Back to Menu"]
            for i, option in enumerate(basic_options):
                color = WHITE if i == 0 else BLACK  # Highlight first option
                text = self.font.render(option, True, color)
                self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 150 + i * 40))
            
            # Instructions
            instruction_text = pygame.font.Font(None, 20).render("ESC to return to menu", True, GRAY)
            self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 30))
            
        except Exception as fallback_error:
            print(f"Critical error in settings fallback: {fallback_error}")
            # Last resort - just fill screen and show error
            self.screen.fill(BLACK)
            try:
                error_font = pygame.font.Font(None, 48)
                error_text = error_font.render("Settings Error - Press ESC", True, WHITE)
                self.screen.blit(error_text, (SCREEN_WIDTH // 2 - error_text.get_width() // 2, SCREEN_HEIGHT // 2))
            except:
                pass  # If even this fails, just show black screen
        
    def draw_settings_tabs(self):
        """Draw the settings tabs with hover effects"""
        tab_width = SCREEN_WIDTH // len(self.settings_tab_names)
        tab_height = 40
        start_y = 100
        
        # Get mouse position for hover detection
        mouse_pos = pygame.mouse.get_pos()
        
        for i, tab_name in enumerate(self.settings_tab_names):
            # Tab rectangle
            tab_rect = pygame.Rect(i * tab_width, start_y, tab_width, tab_height)
            self.tab_button_rects.append(tab_rect)
            
            # Check hover state
            is_hovered = tab_rect.collidepoint(mouse_pos) and not self.dragging_slider
            
            # Tab colors with hover effect
            if i == self.current_settings_tab:
                bg_color = BLACK
                text_color = WHITE
                border_color = WHITE
            elif is_hovered:
                # Hover effect: lighter gray background
                bg_color = (200, 200, 200)
                text_color = BLACK
                border_color = (150, 150, 150)
            else:
                bg_color = GRAY
                text_color = BLACK
                border_color = BLACK
                
            # Draw tab background
            pygame.draw.rect(self.screen, bg_color, tab_rect, border_radius=5)
            pygame.draw.rect(self.screen, border_color, tab_rect, 2, border_radius=5)
            
            # Add glow effect for hovered tabs (not current)
            if is_hovered and i != self.current_settings_tab:
                glow_rect = tab_rect.inflate(2, 2)
                pygame.draw.rect(self.screen, (180, 180, 180), glow_rect, 3, border_radius=7)
            
            # Tab text
            tab_text = self.font.render(tab_name, True, text_color)
            text_rect = tab_text.get_rect(center=tab_rect.center)
            self.screen.blit(tab_text, text_rect)
    
    def draw_settings_sections(self):
        """Draw collapsible sections and their options"""
        # Clear input field rects for fresh tracking
        self.text_input_rects = []
        
        sections = self.get_current_tab_sections()
        start_y = 180  # Increased spacing to prevent overlap with subtitle
        current_y = start_y
        
        visible_options, option_to_section = self.get_visible_options()
        option_index = 0
        
        for section_name, section_data in sections.items():
            # Draw section header
            current_y = self.draw_section_header(section_name, section_data["expanded"], current_y)
            
            # Draw section options if expanded
            if section_data["expanded"]:
                if section_name == "Palette Preview":
                    panel_height = self.draw_colorblind_palette_preview(current_y)
                    # Advance below the panel with extra spacing
                    current_y += panel_height + 15
                    continue
                for option_name in section_data["options"]:
                    current_y = self.draw_setting_option(option_name, option_index, current_y)
                    option_index += 1
                    
                current_y += 10  # Extra spacing after section
    
    def draw_section_header(self, section_name, expanded, y_pos):
        """Draw a collapsible section header with hover effects"""
        # Section background
        section_rect = pygame.Rect(50, y_pos, SCREEN_WIDTH - 100, 35)
        self.section_button_rects.append((section_rect, section_name))
        
        # Get mouse position for hover detection
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = section_rect.collidepoint(mouse_pos) and not self.dragging_slider
        
        # Colors based on selection and hover
        if self.current_section == section_name:
            bg_color = (100, 150, 100)
            text_color = WHITE
            border_color = WHITE
        elif is_hovered:
            # Hover effect: slightly darker green
            bg_color = (160, 180, 160)
            text_color = BLACK
            border_color = (120, 140, 120)
        else:
            bg_color = (180, 200, 180)
            text_color = BLACK
            border_color = BLACK
            
        # Draw section background
        pygame.draw.rect(self.screen, bg_color, section_rect, border_radius=3)
        pygame.draw.rect(self.screen, border_color, section_rect, 2, border_radius=3)
        
        # Add glow effect for hovered sections (not current)
        if is_hovered and self.current_section != section_name:
            glow_rect = section_rect.inflate(2, 2)
            pygame.draw.rect(self.screen, (140, 160, 140), glow_rect, 2, border_radius=5)
        
        # Expansion indicator
        indicator = "▼" if expanded else "▶"
        indicator_text = self.font.render(indicator, True, text_color)
        self.screen.blit(indicator_text, (section_rect.x + 10, section_rect.y + 8))
        
        # Section name
        section_text = self.font.render(section_name, True, text_color)
        self.screen.blit(section_text, (section_rect.x + 40, section_rect.y + 8))
        
        return y_pos + 40
    
    def draw_setting_option(self, option_name, option_index, y_pos):
        """Draw a single setting option with its value and controls with hover effects"""
        # Get original option index for compatibility
        original_index = self.get_option_index_from_name(option_name)
        
        # Get mouse position for hover detection
        mouse_pos = pygame.mouse.get_pos()
        button_rect = pygame.Rect(40, y_pos - 2, SCREEN_WIDTH - 200, 34)
        is_hovered = button_rect.collidepoint(mouse_pos) and not self.dragging_slider
        
        # Colors with hover effects
        selected = (option_index == self.current_option)
        
        if selected:
            # Selected state
            bg_color = BLACK
            text_color = WHITE
            border_color = WHITE
        elif is_hovered:
            # Hover state
            bg_color = (230, 230, 230)
            text_color = BLACK
            border_color = (180, 180, 180)
        else:
            # Normal state
            bg_color = None
            text_color = BLACK
            border_color = None
        
        # Draw background with hover/selection effects
        if bg_color:
            pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=3)
        
        # Draw border for hover effect
        if border_color:
            pygame.draw.rect(self.screen, border_color, button_rect, 2, border_radius=3)
            
        # Add subtle glow for hovered items (not selected)
        if is_hovered and not selected:
            glow_rect = button_rect.inflate(2, 2)
            pygame.draw.rect(self.screen, (200, 200, 200), glow_rect, 1, border_radius=5)
        
        # Option text (shifted left to make room for RGB previews and inputs)
        option_text = self.font.render(f"  {option_name}", True, text_color)
        option_rect = pygame.Rect(50, y_pos, 200, 30)  # Shifted from 80 to 50
        self.screen.blit(option_text, (option_rect.x, option_rect.y + 5))
        
        # Draw value and controls
        self.draw_option_value_and_controls(option_name, original_index, y_pos, selected)
        
        # Add to button rects for mouse interaction (adjusted for new layout)
        self.settings_button_rects.append((button_rect, option_index))
        
        return y_pos + 45
    
    def draw_option_value_and_controls(self, option_name, original_index, y_pos, selected):
        """Draw the value display and controls for a setting option"""
        value_x = SCREEN_WIDTH - 450  # Shifted left to make room for RGB controls
        
        # Get value text and color
        value_text, value_color = self.get_option_value_display(option_name, original_index)
        
        # Display value
        if value_text:
            color = value_color if not selected else WHITE
            value_display = self.font.render(value_text, True, color)
            self.screen.blit(value_display, (value_x, y_pos + 5))
            
        # Draw sliders for appropriate settings
        if self.should_draw_slider(original_index):
            slider_x = value_x + 80
            self.draw_setting_slider(original_index, slider_x, y_pos + 8)
            
            # Add RGB color preview and input field for RGB settings
            if self.is_rgb_setting(original_index):
                self.draw_rgb_color_preview(original_index, slider_x + 140, y_pos + 5)
                self.draw_rgb_input_field(original_index, slider_x + 180, y_pos + 5)
        # Draw 3-button controls for text colors
        elif original_index in [19, 20, 21]:
            self.draw_text_color_buttons(original_index, value_x + 150, y_pos, selected)
    
    def get_option_value_display(self, option_name, original_index):
        """Get the display text and color for an option value"""
        if original_index == 0:  # Master Volume
            return f"{int(self.settings['master_volume'] * 100)}%", BLACK
        elif original_index == 1:  # SFX Volume
            return f"{int(self.settings['sfx_volume'] * 100)}%", BLACK
        elif original_index == 2:  # Music Volume
            return f"{int(self.settings['music_volume'] * 100)}%", BLACK
        elif original_index == 3:  # Music Toggle
            enabled = self.settings["music_enabled"]
            return "ON" if enabled else "OFF", BLACK if enabled else RED
        elif original_index == 4:  # Particle Effects
            enabled = self.settings["particles_enabled"]
            return "ON" if enabled else "OFF", BLACK if enabled else RED
        elif original_index == 5:  # Colorblind Mode
            enabled = self.settings["colorblind_mode"]
            return "ON" if enabled else "OFF", BLACK if enabled else RED
        elif original_index == 6:  # Smooth Scrolling
            enabled = self.settings["scroll_smooth"]
            return "ON" if enabled else "OFF", BLACK if enabled else RED
        elif original_index == 7:  # Scroll Speed
            return f"{int(self.settings['scroll_speed'] * 100)}%", BLACK
        elif original_index == 8:  # Background R
            return str(self.settings['background_color_r']), BLACK
        elif original_index == 9:  # Background G
            return str(self.settings['background_color_g']), BLACK
        elif original_index == 10:  # Background B
            return str(self.settings['background_color_b']), BLACK
        elif original_index == 11:  # Doodler R
            return str(self.settings['doodler_color_r']), BLACK
        elif original_index == 12:  # Doodler G
            return str(self.settings['doodler_color_g']), BLACK
        elif original_index == 13:  # Doodler B
            return str(self.settings['doodler_color_b']), BLACK
        elif original_index == 14:  # Tutorial
            enabled = self.settings["tutorial_enabled"]
            return "ON" if enabled else "OFF", BLACK if enabled else RED
        elif original_index == 15:  # Key Bindings
            return "Configure...", BLACK
        elif original_index == 17:  # Immediate Death
            enabled = self.settings["immediate_death"]
            return "ON" if enabled else "OFF", BLACK if enabled else RED
        elif original_index == 19:  # Menu Text Color
            color = self.settings.get('menu_text_color', 'black').title()
            return color, self.get_text_color_rgb(color.lower())
        elif original_index == 20:  # UI Text Color
            color = self.settings.get('ui_text_color', 'black').title()
            return color, self.get_text_color_rgb(color.lower())
        elif original_index == 21:  # Score Text Color
            color = self.settings.get('score_text_color', 'white').title()
            return color, self.get_text_color_rgb(color.lower())
        elif original_index == 22:  # Reset High Scores
            if self.reset_confirmation_active:
                remaining_time = int(self.reset_confirmation_timer / 60) + 1
                return f"Press again to confirm ({remaining_time}s)", (255, 165, 0)  # Orange
            else:
                return "Reset...", RED
        return "", BLACK
    
    def should_draw_slider(self, original_index):
        """Check if a slider should be drawn for this setting"""
        return original_index < 3 or original_index == 7 or (8 <= original_index <= 13)
    
    def is_rgb_setting(self, original_index):
        """Check if this is an RGB color setting"""
        return (8 <= original_index <= 13)
    
    def draw_setting_slider(self, original_index, x, y):
        """Draw a slider for a setting"""
        slider_width = 120
        slider_height = 15
        
        # Slider background
        slider_bg = pygame.Rect(x, y, slider_width, slider_height)
        pygame.draw.rect(self.screen, GRAY, slider_bg, border_radius=7)
        
        # Add thin black outline around the slider
        pygame.draw.rect(self.screen, BLACK, slider_bg, 1, border_radius=7)
        
        # Store slider rectangle for mouse interaction
        self.slider_rects.append({
            'rect': slider_bg,
            'index': original_index,
            'width': slider_width
        })
        
        # Get fill value and color
        fill_width, fill_color = self.get_slider_fill(original_index, slider_width)
        
        # Slider fill
        if fill_width > 0:
            slider_fill = pygame.Rect(x, y, fill_width, slider_height)
            pygame.draw.rect(self.screen, fill_color, slider_fill, border_radius=7)
        
        # Slider handle
        handle_x = x + fill_width - 6
        handle_rect = pygame.Rect(handle_x, y - 2, 12, slider_height + 4)
        # Use white handle for volume and scroll speed sliders, black for color sliders
        handle_color = WHITE if original_index in [0, 1, 2, 7] else BLACK
        pygame.draw.rect(self.screen, handle_color, handle_rect, border_radius=6)
        
        # Add visual feedback if this slider is being dragged
        if self.dragging_slider and self.dragging_slider_index == original_index:
            # Draw a glow effect around the slider
            glow_rect = pygame.Rect(x - 3, y - 3, slider_width + 6, slider_height + 6)
            pygame.draw.rect(self.screen, (255, 255, 0), glow_rect, 2, border_radius=9)
    
    def get_slider_fill(self, original_index, slider_width):
        """Get the fill width and color for a slider"""
        if original_index == 0:  # Master Volume
            return int(slider_width * self.settings["master_volume"]), WHITE
        elif original_index == 1:  # SFX Volume
            return int(slider_width * self.settings["sfx_volume"]), WHITE
        elif original_index == 2:  # Music Volume
            return int(slider_width * self.settings["music_volume"]), WHITE
        elif original_index == 7:  # Scroll Speed
            return int(slider_width * self.settings["scroll_speed"]), WHITE
        elif original_index == 8:  # Background R
            return int(slider_width * (self.settings["background_color_r"] / 255)), (255, 0, 0)
        elif original_index == 9:  # Background G
            return int(slider_width * (self.settings["background_color_g"] / 255)), (0, 255, 0)
        elif original_index == 10:  # Background B
            return int(slider_width * (self.settings["background_color_b"] / 255)), (0, 0, 255)
        elif original_index == 11:  # Doodler R
            return int(slider_width * (self.settings["doodler_color_r"] / 255)), (255, 100, 100)
        elif original_index == 12:  # Doodler G
            return int(slider_width * (self.settings["doodler_color_g"] / 255)), (100, 255, 100)
        elif original_index == 13:  # Doodler B
            return int(slider_width * (self.settings["doodler_color_b"] / 255)), (100, 100, 255)
        return 0, BLACK
    
    def draw_settings_instructions(self):
        """Draw instruction text and back button for the settings menu with hover effects"""
        instruction_font = pygame.font.Font(None, 20)
        
        # Calculate button size based on text to ensure text is fully enveloped
        button_text = "Back to Menu"
        text_surface = self.font.render(button_text, True, WHITE)
        text_width = text_surface.get_width()
        
        # Add padding to ensure text is fully enveloped (20 pixels on each side)
        button_width = text_width + 40
        button_height = 40
        button_x = SCREEN_WIDTH // 2 - button_width // 2
        button_y = SCREEN_HEIGHT - 80
        
        # Create button rectangle for click detection
        back_button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        
        # Store button rect for mouse interaction (initialize if needed)
        if not hasattr(self, 'back_to_menu_button_rect'):
            self.back_to_menu_button_rect = back_button_rect
        else:
            self.back_to_menu_button_rect = back_button_rect
        
        # Get mouse position for hover detection
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = back_button_rect.collidepoint(mouse_pos) and not self.dragging_slider
        
        # Button colors with hover effect
        if is_hovered:
            # Hover state: lighter background, darker border
            bg_color = (70, 70, 70)
            border_color = (200, 200, 200)
            text_color = WHITE
        else:
            # Normal state
            bg_color = BLACK
            border_color = WHITE
            text_color = WHITE
        
        # Draw button background with hover effect
        pygame.draw.rect(self.screen, bg_color, back_button_rect, border_radius=5)
        pygame.draw.rect(self.screen, border_color, back_button_rect, 2, border_radius=5)
        
        # Add glow effect when hovered
        if is_hovered:
            glow_rect = back_button_rect.inflate(4, 4)
            pygame.draw.rect(self.screen, (150, 150, 150), glow_rect, 2, border_radius=7)
        
        # Draw button text (use the pre-calculated text surface with current color)
        button_text_surface = self.font.render(button_text, True, text_color)
        text_rect = button_text_surface.get_rect(center=back_button_rect.center)
        self.screen.blit(button_text_surface, text_rect)
        
        # Draw instruction text at the very bottom of the screen
        if self.adjusting_setting is not None:
            instruction_text = instruction_font.render("LEFT/RIGHT to adjust, ENTER to confirm, ESC to cancel", True, GRAY)
        elif self.dragging_slider:
            instruction_text = instruction_font.render("Dragging slider - release mouse to finish", True, GRAY)
        else:
            instruction_text = instruction_font.render("TAB: switch tabs, UP/DOWN: navigate, ENTER: adjust, CLICK: adjust sliders, ESC: return", True, GRAY)
            
        # Position instruction text at the very bottom of the screen (25 pixels from bottom edge)
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 25))

    def draw_colorblind_palette_preview(self, y_pos):
        """Render a wide horizontal palette preview to avoid overlapping other settings UI.
        Returns the vertical space consumed (panel height)."""
        try:
            # Palettes
            standard = [
                ("GREEN", (0, 255, 0)), ("BLUE", (0, 0, 255)), ("RED", (255, 0, 0)), ("YELLOW", (255, 255, 0)),
                ("BROWN", (139, 69, 19)), ("LIGHT", (173, 216, 230)), ("DARK", (0, 128, 0)), ("ORANGE", (255, 165, 0)),
                ("PURPLE", (128, 0, 128)), ("PINK", (255, 192, 203))
            ]
            colorblind_map = {
                "GREEN": CB_GREEN, "BLUE": CB_BLUE, "RED": CB_RED, "YELLOW": CB_YELLOW,
                "BROWN": CB_BROWN, "LIGHT": CB_LIGHT_BLUE, "DARK": CB_DARK_GREEN, "ORANGE": CB_ORANGE,
                "PURPLE": CB_PURPLE, "PINK": CB_LIGHT_BLUE
            }
            panel_margin = 50
            panel_width = SCREEN_WIDTH - panel_margin * 2
            box_h = 34
            gap_x = 10
            box_w = 60
            total_width = len(standard) * box_w + (len(standard) - 1) * gap_x
            if total_width > panel_width - 40:  # shrink boxes to fit
                box_w = int((panel_width - 40 - (len(standard) - 1) * gap_x) / len(standard))
                total_width = len(standard) * box_w + (len(standard) - 1) * gap_x
            panel_height = 180
            panel_rect = pygame.Rect(panel_margin, y_pos + 5, panel_width, panel_height)
            pygame.draw.rect(self.screen, (240, 240, 240), panel_rect, border_radius=8)
            pygame.draw.rect(self.screen, BLACK, panel_rect, 2, border_radius=8)

            # Title
            title = self.font.render("Palette Preview", True, BLACK)
            self.screen.blit(title, (panel_rect.x + 12, panel_rect.y + 12))

            small_font = pygame.font.Font(None, 22)
            start_x = panel_rect.x + (panel_rect.width - total_width) // 2
            std_y = panel_rect.y + 55
            cb_y = std_y + box_h + 40

            std_header = small_font.render("Standard", True, BLACK)
            cb_header = small_font.render("Colorblind", True, BLACK)
            self.screen.blit(std_header, (start_x, std_y - 24))
            self.screen.blit(cb_header, (start_x, cb_y - 24))

            for i, (name, std_color) in enumerate(standard):
                x = start_x + i * (box_w + gap_x)
                std_rect = pygame.Rect(x, std_y, box_w, box_h)
                cb_rect = pygame.Rect(x, cb_y, box_w, box_h)
                # Draw standard color box with name inside
                pygame.draw.rect(self.screen, std_color, std_rect, border_radius=5)
                pygame.draw.rect(self.screen, BLACK, std_rect, 2, border_radius=5)
                label_std = small_font.render(name, True, BLACK)
                self.screen.blit(label_std, (std_rect.x + (box_w - label_std.get_width()) // 2, std_rect.y + (box_h - label_std.get_height()) // 2))
                # Draw colorblind equivalent
                cb_color = colorblind_map[name]
                pygame.draw.rect(self.screen, cb_color, cb_rect, border_radius=5)
                pygame.draw.rect(self.screen, BLACK, cb_rect, 2, border_radius=5)
                if self.settings.get('colorblind_mode'):
                    pygame.draw.line(self.screen, BLACK, (cb_rect.x, cb_rect.y), (cb_rect.right, cb_rect.bottom), 1)
                    pygame.draw.line(self.screen, BLACK, (cb_rect.right, cb_rect.y), (cb_rect.x, cb_rect.bottom), 1)
                # Name inside second row too for clarity
                label_cb = small_font.render(name, True, BLACK)
                self.screen.blit(label_cb, (cb_rect.x + (box_w - label_cb.get_width()) // 2, cb_rect.y + (box_h - label_cb.get_height()) // 2))
            return panel_height
        except Exception as e:
            print(f"Palette preview error: {e}")
            return 0
    
    def handle_slider_mouse_click(self, pos):
        """Handle mouse clicks on sliders"""
        try:
            for slider_info in self.slider_rects:
                if slider_info['rect'].collidepoint(pos):
                    # Start dragging this slider
                    self.dragging_slider = True
                    self.dragging_slider_index = slider_info['index']
                    self.mouse_down_on_slider = True
                    
                    # Calculate and set the new value immediately
                    self.update_slider_from_mouse(pos, slider_info)
                    break
        except Exception as e:
            print(f"Slider mouse click error: {e}")
    
    def handle_slider_mouse_drag(self, pos):
        """Handle mouse drag on sliders"""
        if self.dragging_slider and self.dragging_slider_index is not None:
            try:
                # Find the slider being dragged
                for slider_info in self.slider_rects:
                    if slider_info['index'] == self.dragging_slider_index:
                        self.update_slider_from_mouse(pos, slider_info)
                        break
            except Exception as e:
                print(f"Slider mouse drag error: {e}")
    
    def update_slider_from_mouse(self, pos, slider_info):
        """Update slider value based on mouse position"""
        try:
            slider_rect = slider_info['rect']
            slider_width = slider_info['width']
            original_index = slider_info['index']
            
            # Calculate relative position within slider (0.0 to 1.0)
            relative_x = pos[0] - slider_rect.x
            relative_x = max(0, min(slider_width, relative_x))  # Clamp to slider bounds
            ratio = relative_x / slider_width
            
            # Update the setting based on the slider type
            if original_index == 0:  # Master Volume
                self.settings["master_volume"] = ratio
            elif original_index == 1:  # SFX Volume
                self.settings["sfx_volume"] = ratio
            elif original_index == 2:  # Music Volume
                self.settings["music_volume"] = ratio
            elif original_index == 7:  # Scroll Speed
                self.settings["scroll_speed"] = max(0.01, ratio)  # Minimum scroll speed
            elif original_index == 8:  # Background R
                self.settings["background_color_r"] = int(ratio * 255)
            elif original_index == 9:  # Background G
                self.settings["background_color_g"] = int(ratio * 255)
            elif original_index == 10:  # Background B
                self.settings["background_color_b"] = int(ratio * 255)
            elif original_index == 11:  # Doodler R
                self.settings["doodler_color_r"] = int(ratio * 255)
            elif original_index == 12:  # Doodler G
                self.settings["doodler_color_g"] = int(ratio * 255)
            elif original_index == 13:  # Doodler B
                self.settings["doodler_color_b"] = int(ratio * 255)
            
            # Apply changes immediately
            self.apply_audio_settings()
            
            # Update color scheme for RGB changes
            if 8 <= original_index <= 13:
                self.update_color_scheme()
                # If text input is active for this field, update the text to match slider
                if self.text_input_active and self.text_input_field == original_index:
                    self.text_input_text = str(self.get_rgb_setting_value(original_index))
                
            # Play feedback sound for volume changes
            if original_index in [0, 1]:  # Master or SFX volume
                self.play_sound('jump')
                
        except Exception as e:
            print(f"Slider update error: {e}")
    
    def handle_slider_mouse_release(self):
        """Handle mouse release for sliders"""
        self.dragging_slider = False
        self.dragging_slider_index = None
        self.mouse_down_on_slider = False
    
    def draw_rgb_color_preview(self, original_index, x, y):
        """Draw a small color preview box for RGB settings"""
        preview_size = 25
        preview_rect = pygame.Rect(x, y, preview_size, preview_size)
        
        # Get the current color values
        if 8 <= original_index <= 10:  # Background RGB
            r = self.settings['background_color_r']
            g = self.settings['background_color_g']  
            b = self.settings['background_color_b']
        elif 11 <= original_index <= 13:  # Doodler RGB
            r = self.settings['doodler_color_r']
            g = self.settings['doodler_color_g']
            b = self.settings['doodler_color_b']
        else:
            return  # Not an RGB setting
            
        # Draw the color preview
        color = (r, g, b)
        pygame.draw.rect(self.screen, color, preview_rect)
        pygame.draw.rect(self.screen, BLACK, preview_rect, 2)  # Border
    
    def draw_rgb_input_field(self, original_index, x, y):
        """Draw a text input field for RGB values"""
        input_width = 50
        input_height = 25
        input_rect = pygame.Rect(x, y, input_width, input_height)
        
        # Store rect for mouse interaction
        self.text_input_rects.append({
            'rect': input_rect,
            'index': original_index
        })
        
        # Get current value
        current_value = self.get_rgb_setting_value(original_index)
        
        # Determine if this field is active
        is_active = (self.text_input_active and self.text_input_field == original_index)
        
        # Background color
        bg_color = WHITE if is_active else (240, 240, 240)
        border_color = DARK_GREEN if is_active else GRAY
        
        # Draw input field
        pygame.draw.rect(self.screen, bg_color, input_rect)
        pygame.draw.rect(self.screen, border_color, input_rect, 2)
        
        # Display text
        if is_active and self.text_input_text:
            display_text = self.text_input_text
        else:
            display_text = str(current_value)
            
        # Render text
        text_surface = self.font.render(display_text, True, BLACK)
        text_x = input_rect.x + 5
        text_y = input_rect.y + (input_rect.height - text_surface.get_height()) // 2
        self.screen.blit(text_surface, (text_x, text_y))
        
        # Draw cursor if active
        if is_active:
            cursor_x = text_x + text_surface.get_width() + 2
            cursor_y = text_y
            pygame.draw.line(self.screen, BLACK, (cursor_x, cursor_y), (cursor_x, cursor_y + text_surface.get_height()), 1)
    
    def get_rgb_setting_value(self, original_index):
        """Get the current value for an RGB setting"""
        if original_index == 8:  # Background R
            return self.settings['background_color_r']
        elif original_index == 9:  # Background G
            return self.settings['background_color_g']
        elif original_index == 10:  # Background B
            return self.settings['background_color_b']
        elif original_index == 11:  # Doodler R
            return self.settings['doodler_color_r']
        elif original_index == 12:  # Doodler G
            return self.settings['doodler_color_g']
        elif original_index == 13:  # Doodler B
            return self.settings['doodler_color_b']
        return 0
    
    def handle_rgb_text_input(self, key):
        """Handle text input for RGB value fields"""
        if key == pygame.K_ESCAPE:
            # Cancel input
            self.text_input_active = False
            self.text_input_field = None
            self.text_input_text = ""
        elif key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
            # Apply the entered value
            self.apply_rgb_text_input()
            self.text_input_active = False
            self.text_input_field = None
            self.text_input_text = ""
        elif key == pygame.K_BACKSPACE:
            # Remove last character
            if self.text_input_text:
                self.text_input_text = self.text_input_text[:-1]
        else:
            # Add character if it's a digit and within limits
            char = pygame.key.name(key)
            if char.isdigit() and len(self.text_input_text) < 3:
                self.text_input_text += char
                # Don't allow values over 255
                temp_value = int(self.text_input_text)
                if temp_value > 255:
                    self.text_input_text = self.text_input_text[:-1]
    
    def apply_rgb_text_input(self):
        """Apply the text input value to the RGB setting"""
        if not self.text_input_text.isdigit():
            return
            
        value = int(self.text_input_text)
        value = max(0, min(255, value))  # Clamp to valid range
        
        # Apply to the appropriate setting
        if self.text_input_field == 8:  # Background R
            self.settings['background_color_r'] = value
        elif self.text_input_field == 9:  # Background G
            self.settings['background_color_g'] = value
        elif self.text_input_field == 10:  # Background B
            self.settings['background_color_b'] = value
        elif self.text_input_field == 11:  # Doodler R
            self.settings['doodler_color_r'] = value
        elif self.text_input_field == 12:  # Doodler G
            self.settings['doodler_color_g'] = value
        elif self.text_input_field == 13:  # Doodler B
            self.settings['doodler_color_b'] = value
            
        # Update color scheme to reflect the changes
        self.update_color_scheme()
    
    def handle_text_input_click(self, pos):
        """Handle mouse clicks on text input fields"""
        try:
            for input_info in self.text_input_rects:
                if input_info['rect'].collidepoint(pos):
                    # Activate text input for this RGB field
                    self.text_input_active = True
                    self.text_input_field = input_info['index']
                    # Initialize with current value
                    current_value = self.get_rgb_setting_value(input_info['index'])
                    self.text_input_text = str(current_value)
                    break
            else:
                # Click outside text input fields - deactivate text input
                if self.text_input_active:
                    # Apply current text if valid before deactivating
                    if self.text_input_text.isdigit():
                        self.apply_rgb_text_input()
                    self.text_input_active = False
                    self.text_input_field = None
                    self.text_input_text = ""
        except Exception as e:
            print(f"Text input click error: {e}")
            pass
        
    def draw_key_bindings(self):
        """Draw the key bindings menu"""
        # Background gradient effect
        for y in range(SCREEN_HEIGHT):
            color_value = int(173 + (y / SCREEN_HEIGHT) * 50)  # Light blue gradient
            color = (color_value, 216, 230)
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # Title
        title_text = self.large_font.render("KEY BINDINGS", True, BLACK)
        title_shadow = self.large_font.render("KEY BINDINGS", True, GRAY)
        self.screen.blit(title_shadow, (SCREEN_WIDTH // 2 - title_text.get_width() // 2 + 3, 53))
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 50))
        
        # Subtitle
        if self.waiting_for_key:
            subtitle_text = f"Press a key for {self.key_binding_options[self.key_binding_selection]}..."
            subtitle_font = self.font.render(subtitle_text, True, RED)
        else:
            subtitle_text = "Configure your controls"
            subtitle_font = self.font.render(subtitle_text, True, DARK_GREEN)
        self.screen.blit(subtitle_font, (SCREEN_WIDTH // 2 - subtitle_font.get_width() // 2, 110))
        
        # Clear and rebuild button rectangles for mouse interaction
        self.key_binding_button_rects = []
        
        # Get mouse position for hover detection
        mouse_pos = pygame.mouse.get_pos()
        
        # Key binding options
        start_y = 160
        for i, option in enumerate(self.key_binding_options):
            if i == len(self.key_binding_options) - 1:  # "Back to Settings"
                option_text = self.font.render(option, True, BLACK)
                option_rect = option_text.get_rect()
                option_rect.centerx = SCREEN_WIDTH // 2
                option_rect.y = start_y + i * 50
                
                button_rect = option_rect.inflate(40, 20)
                self.key_binding_button_rects.append(button_rect)
                
                # Check hover state
                is_hovered = button_rect.collidepoint(mouse_pos)
                is_selected = (i == self.key_binding_selection)
                
                # Determine colors
                if is_selected:
                    bg_color = DARK_GREEN
                    text_color = WHITE
                    border_color = WHITE
                elif is_hovered:
                    bg_color = (200, 200, 200)
                    text_color = BLACK
                    border_color = (150, 150, 150)
                else:
                    bg_color = None
                    text_color = BLACK
                    border_color = GRAY
                
                # Draw background and effects
                if bg_color:
                    pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=5)
                    if is_selected:
                        glow_rect = button_rect.inflate(4, 4)
                        pygame.draw.rect(self.screen, (0, 200, 0, 100), glow_rect, 3, border_radius=7)
                    elif is_hovered:
                        glow_rect = button_rect.inflate(2, 2)
                        pygame.draw.rect(self.screen, (180, 180, 180), glow_rect, 2, border_radius=7)
                
                # Draw border
                pygame.draw.rect(self.screen, border_color, button_rect, 2, border_radius=5)
                
                # Render text with correct color
                if text_color != BLACK:
                    option_text = self.font.render(option, True, text_color)
                self.screen.blit(option_text, option_rect)
                continue
            
            # Get current keys for this action
            action_key = self.key_binding_keys[i]
            current_keys = self.settings["key_bindings"][action_key]
            key_names = [self.get_key_name(key) for key in current_keys]
            keys_text = " + ".join(key_names) if key_names else "None"
            
            # Create clickable area
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, start_y + i * 50 - 10, 400, 40)
            self.key_binding_button_rects.append(button_rect)
            
            # Check hover and selection states
            is_hovered = button_rect.collidepoint(mouse_pos)
            is_selected = (i == self.key_binding_selection)
            
            # Determine colors based on state
            if is_selected:
                bg_color = DARK_GREEN
                text_color = WHITE
                key_color = WHITE
                border_color = WHITE
            elif is_hovered:
                bg_color = (230, 230, 230)
                text_color = BLACK
                key_color = BLUE
                border_color = (150, 150, 150)
            else:
                bg_color = None
                text_color = BLACK
                key_color = BLUE
                border_color = GRAY
            
            # Draw background and effects
            if bg_color:
                pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=5)
                if is_selected:
                    glow_rect = button_rect.inflate(4, 4)
                    pygame.draw.rect(self.screen, (0, 200, 0, 100), glow_rect, 3, border_radius=7)
                elif is_hovered:
                    glow_rect = button_rect.inflate(2, 2)
                    pygame.draw.rect(self.screen, (200, 200, 200), glow_rect, 2, border_radius=7)
            
            # Draw border
            pygame.draw.rect(self.screen, border_color, button_rect, 2, border_radius=5)
            
            # Action name
            option_text = self.font.render(f"{option}:", True, text_color)
            option_rect = option_text.get_rect()
            option_rect.x = SCREEN_WIDTH // 2 - 180
            option_rect.y = start_y + i * 50
            
            # Key display
            keys_display = self.font.render(keys_text, True, key_color)
            keys_rect = keys_display.get_rect()
            keys_rect.x = SCREEN_WIDTH // 2 + 20
            keys_rect.y = option_rect.y
            
            self.screen.blit(option_text, option_rect)
            self.screen.blit(keys_display, keys_rect)
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        if self.waiting_for_key:
            instruction_text = instruction_font.render("Press any key to assign, ESC to cancel", True, RED)
        else:
            instruction_text = instruction_font.render("UP/DOWN to navigate, ENTER to remap key, ESC to return", True, GRAY)
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 50))
        
    def create_platform_preview(self, platform_type, width=60, height=16):
        """Create a small preview image of a platform type for instructions"""
        surface = pygame.Surface((width, height))
        brown = self.get_color('BROWN')
        blue = self.get_color('BLUE')
        red = self.get_color('RED')
        orange = self.get_color('ORANGE')
        light_blue = self.get_color('LIGHT_BLUE')
        purple = self.get_color('PURPLE')
        pink = self.get_color('PINK')
        white = self.get_color('WHITE')
        black = self.get_color('BLACK')
        yellow = self.get_color('YELLOW')
        
        if platform_type == PlatformType.STATIC:
            surface.fill(brown)
        elif platform_type == PlatformType.MOVING:
            surface.fill(blue)
        elif platform_type == PlatformType.BREAKABLE:
            surface.fill(white)
            pygame.draw.rect(surface, black, (0, 0, width, height), 2)
        elif platform_type == PlatformType.SPRING:
            surface.fill(brown)
            pygame.draw.rect(surface, red, (width//2 - 5, 0, 10, 6))
        elif platform_type == PlatformType.JETPACK:
            surface.fill(brown)
            pygame.draw.rect(surface, orange, (width//2 - 8, 0, 16, 8))
        elif platform_type == PlatformType.ICE:
            surface.fill(light_blue)
            for i in range(0, width, 8):
                pygame.draw.line(surface, white, (i, 2), (i + 4, 2), 1)
        elif platform_type == PlatformType.CONVEYOR:
            surface.fill(brown)
            for i in range(8, width - 8, 12):
                pygame.draw.polygon(surface, yellow, [(i, 5), (i + 6, 7), (i, 9)])
        elif platform_type == PlatformType.PORTAL:
            surface.fill(purple)
            center_x, center_y = width // 2, height // 2
            for radius in range(3, 8, 2):
                pygame.draw.circle(surface, (200, 100, 200), (center_x, center_y), radius, 1)
        elif platform_type == PlatformType.DISAPPEARING:
            surface.fill(pink)
            for x in range(6, width, 10):
                for y in range(4, height, 8):
                    pygame.draw.circle(surface, (255, 150, 150), (x, y), 1)
        return surface
    
    def draw_instructions(self):
        """Draw the instructions screen in two columns"""
        self.screen.fill(self.get_color('CUSTOM_BACKGROUND'))
        
        # Title
        title_font = pygame.font.Font(None, 50)
        title_text = title_font.render("INSTRUCTIONS", True, BLACK)
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 30))
        
        # Left column sections: Objective, Controls, Platform Types
        left_sections = [
            ("OBJECTIVE:", None),
            ("Guide the Doodler upward without falling!", None),
            ("CONTROLS:", None),
            ("• Arrow Keys / WASD - Move", None),
            ("• P - Pause (Normal)", None),
            ("• ESC - Pause (Typing) / Menu", None),
            ("• F11 - Fullscreen toggle", None),
            ("PLATFORM TYPES:", None),
            ("• Brown - Static", PlatformType.STATIC),
            ("• Blue - Moving", PlatformType.MOVING),
            ("• Purple - Portal (teleport to pair)", PlatformType.PORTAL),
            ("• Pink - Disappearing (vanish in 2-3s)", PlatformType.DISAPPEARING),
            ("• Spring - Higher jump", PlatformType.SPRING),
            ("• Jetpack - Super jump", PlatformType.JETPACK),
        ]
        
        # Right column sections: Powerups, Typing Mode, Gameplay
        right_sections = [
            ("POWERUPS:", None),
            ("• 🚀 Rocket - High boost + trail", None),
            ("• 🧲 Magnet - Pulls to platforms", None),
            ("• 🛡️ Shield - One fall protection", None),
            ("• ⏰ Time Slow - Slows typing timer", None),
            ("TYPING MODE DIFFICULTIES:", None),
            ("• Easy: 8s, 3 lives", None),
            ("• Medium: 5s, 2 lives", None),
            ("• Hard: 3s, 1 life", None),
            ("• Extreme: 2s, 0 lives", None),
            ("TYPING GAMEPLAY:", None),
            ("Type words correctly to teleport!", None),
            ("Lives give second chances (not Extreme).", None),
            ("Press SPACE or ESC for menu", None)
        ]
        
        instruction_font = pygame.font.Font(None, 24)  # Slightly smaller for two columns
        line_height = 18
        section_spacing = 6
        headers = {"OBJECTIVE:", "CONTROLS:", "PLATFORM TYPES:", "POWERUPS:", "TYPING MODE DIFFICULTIES:", "TYPING GAMEPLAY:"}
        
        # Column positions
        col_padding = 30
        col1_x = col_padding
        col2_x = SCREEN_WIDTH // 2 + 10
        start_y = 85
        
        # Render helper
        def render_column(lines, start_x, start_y):
            y = start_y
            for text_line, platform_type in lines:
                is_header = text_line in headers
                if is_header and y != start_y:
                    y += section_spacing
                x_offset = start_x + (0 if is_header else 20 if text_line.startswith("•") else 10)
                text_surface = instruction_font.render(text_line, True, BLACK)
                self.screen.blit(text_surface, (x_offset, y))
                if platform_type is not None:
                    preview = self.create_platform_preview(platform_type)
                    preview_x = x_offset + text_surface.get_width() + 8
                    preview_y = y + (text_surface.get_height() - preview.get_height()) // 2
                    self.screen.blit(preview, (preview_x, preview_y))
                y += line_height
            return y
        
        # Render both columns
        render_column(left_sections, col1_x, start_y)
        render_column(right_sections, col2_x, start_y)
            
    def draw_statistics(self):
        """Draw the statistics screen with optimized layout to fit on screen"""
        self.screen.fill(self.get_color('CUSTOM_BACKGROUND'))
        
        # Title - smaller font to save space
        title_font = pygame.font.Font(None, 42)
        title_text = title_font.render("GAME STATISTICS", True, BLACK)
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 20))
        
        # Use smaller fonts and tighter spacing to fit more content
        header_font = pygame.font.Font(None, 26)
        stats_font = pygame.font.Font(None, 22)
        small_font = pygame.font.Font(None, 20)
        
        # Calculate available space
        available_height = SCREEN_HEIGHT - 100  # Title + bottom instruction space
        
        # Create two-column layout for better space usage
        col1_x = 40
        col2_x = SCREEN_WIDTH // 2 + 20
        col_width = SCREEN_WIDTH // 2 - 60
        
        current_y = 60
        line_height = 20
        section_spacing = 8
        
        # Column 1: Overall Stats and Powerups
        # Overall Stats section
        text = header_font.render("Overall Stats:", True, BLACK)
        self.screen.blit(text, (col1_x, current_y))
        current_y += 24
        
        stats_data = [
            f"Total Games: {self.statistics.total_games_played}",
            f"Normal Mode: {self.statistics.total_normal_games}",
            f"Hard Mode: {self.statistics.total_hard_games}",
            f"Typing Mode: {self.statistics.total_typing_games}",
            f"Highest Score: {self.statistics.highest_score}",
            f"Best Streak: {self.statistics.best_score_streak}",
            f"Total Jumps: {self.statistics.total_jumps}",
            f"Powerups Collected: {self.statistics.total_powerups_collected}"
        ]
        
        for stat in stats_data:
            text = stats_font.render(stat, True, BLACK)
            self.screen.blit(text, (col1_x, current_y))
            current_y += line_height
        
        current_y += section_spacing
        
        # Powerups section (if any collected)
        if any(count > 0 for count in self.statistics.powerups_collected.values()):
            text = header_font.render("Powerups:", True, BLACK)
            self.screen.blit(text, (col1_x, current_y))
            current_y += 24
            
            for powerup_type, count in self.statistics.powerups_collected.items():
                if count > 0:  # Only show collected powerups
                    stat_text = f"{powerup_type.title()}: {count}"
                    text = small_font.render(stat_text, True, BLACK)
                    self.screen.blit(text, (col1_x, current_y))
                    current_y += line_height - 2
        
        # Column 2: Typing Stats and Session Info
        col2_y = 60
        
        # Typing Stats section
        typing_accuracy = 0
        if self.statistics.typing_stats["total_typing_challenges"] > 0:
            typing_accuracy = (self.statistics.typing_stats["successful_typing_challenges"] / 
                             self.statistics.typing_stats["total_typing_challenges"]) * 100
        
        text = header_font.render("Typing Stats:", True, BLACK)
        self.screen.blit(text, (col2_x, col2_y))
        col2_y += 24
        
        typing_data = [
            f"Challenges: {self.statistics.typing_stats['total_typing_challenges']}",
            f"Successful: {self.statistics.typing_stats['successful_typing_challenges']}",
            f"Accuracy: {typing_accuracy:.1f}%",
            f"Best WPM: {self.statistics.typing_stats['best_wpm']:.1f}",
            f"Avg WPM: {self.statistics.typing_stats['average_wpm']:.1f}",
            f"Best Streak: {self.statistics.typing_stats['best_typing_streak']}"
        ]
        
        for stat in typing_data:
            text = stats_font.render(stat, True, BLACK)
            self.screen.blit(text, (col2_x, col2_y))
            col2_y += line_height
        
        col2_y += section_spacing
        
        # Session Stats section
        text = header_font.render("Session Stats:", True, BLACK)
        self.screen.blit(text, (col2_x, col2_y))
        col2_y += 24
        
        # Calculate session duration
        session_duration = 0
        if self.statistics.session_start_time:
            session_duration = (time.time() - self.statistics.session_start_time)
        
        session_data = [
            f"Games This Session: {self.statistics.session_games}",
            f"Session Time: {session_duration:.1f}s"
        ]
        
        for stat in session_data:
            text = stats_font.render(stat, True, BLACK)
            self.screen.blit(text, (col2_x, col2_y))
            col2_y += line_height
        
        col2_y += section_spacing
        
        # Achievements section (compact display)
        unlocked_achievements = [name for name, unlocked in self.statistics.achievements.items() if unlocked]
        text = header_font.render("Achievements:", True, BLACK)
        self.screen.blit(text, (col2_x, col2_y))
        col2_y += 24
        
        if unlocked_achievements:
            # Show first few achievements, then count if more
            max_shown = 6
            shown_achievements = unlocked_achievements[:max_shown]
            
            for achievement in shown_achievements:
                display_name = achievement.replace('_', ' ').title()
                # Truncate long achievement names
                if len(display_name) > 25:
                    display_name = display_name[:22] + "..."
                text = small_font.render(display_name, True, BLACK)
                self.screen.blit(text, (col2_x, col2_y))
                col2_y += line_height - 2
            
            if len(unlocked_achievements) > max_shown:
                remaining = len(unlocked_achievements) - max_shown
                text = small_font.render(f"... and {remaining} more", True, BLACK)
                self.screen.blit(text, (col2_x, col2_y))
        else:
            text = stats_font.render("None unlocked yet", True, BLACK)
            self.screen.blit(text, (col2_x, col2_y))
        
        # Bottom instruction
        instruction_font = pygame.font.Font(None, 24)
        instruction_text = instruction_font.render("Press ESC or SPACE to return to menu", True, BLACK)
        self.screen.blit(instruction_text, 
                        (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 30))
            
    def draw_game(self):
        """Optimized game drawing with dirty rectangles, hardware acceleration, and sprite batching"""
        # Get dirty rectangles for optimized rendering
        if self.use_dirty_rects:
            dirty_rects = self.dirty_rect_manager.get_dirty_rects()
            
            # If we need full screen redraw or have many dirty rects
            if len(dirty_rects) == 1 and dirty_rects[0] == self.dirty_rect_manager.full_screen_rect:
                self.screen.fill(self.get_color('CUSTOM_BACKGROUND'))
                self._draw_all_game_elements()
            elif dirty_rects:
                # Clear only dirty areas and redraw them
                for rect in dirty_rects:
                    self.screen.fill(self.get_color('CUSTOM_BACKGROUND'), rect)
                self._draw_game_elements_dirty_rects(dirty_rects)
            else:
                # No changes needed - skip drawing
                return
        else:
            # Traditional full-screen rendering
            self.screen.fill(self.get_color('CUSTOM_BACKGROUND'))
            self._draw_all_game_elements()
    
    def _draw_all_game_elements(self):
        """Draw all game elements (used for full screen updates)"""
        # Draw rocket trail effect
        if self.doodler and len(self.doodler.rocket_trail) > 1:
            self._draw_rocket_trail()
        
        # Update and draw sprites with optimizations
        self._update_and_draw_sprites_optimized()
        
        # Draw UI elements
        self._draw_ui_elements()
        
        # Draw active effects
        self._draw_effects()
    
    def _draw_game_elements_dirty_rects(self, dirty_rects):
        """Draw game elements for specific dirty rectangles"""
        # For dirty rectangle rendering, we still need to draw everything
        # but we can optimize by checking what intersects with dirty areas
        self._draw_all_game_elements()
    
    def _draw_rocket_trail(self):
        """Draw doodler rocket trail effect"""
        for i in range(len(self.doodler.rocket_trail) - 1):
            start_pos = (self.doodler.rocket_trail[i][0], self.doodler.rocket_trail[i][1] - self.camera_y)
            end_pos = (self.doodler.rocket_trail[i + 1][0], self.doodler.rocket_trail[i + 1][1] - self.camera_y)
            # Fade trail from red to orange to yellow
            alpha = int(255 * (i / len(self.doodler.rocket_trail)))
            color = (255, max(0, 255 - i * 15), max(0, 100 - i * 10))
            if start_pos[1] < SCREEN_HEIGHT and end_pos[1] < SCREEN_HEIGHT:
                pygame.draw.line(self.screen, color, start_pos, end_pos, max(1, 5 - i // 3))
    
    def _update_and_draw_sprites_optimized(self):
        """Update sprite visibility and draw with optimizations"""
        # Update visible platforms for culling (now using direct drawing in draw_culled_sprites)
        # self.update_visible_platforms()  # Disabled - using direct bounds checking instead
        
        if self.use_sprite_batching:
            # Use sprite batching for optimized rendering
            self._draw_sprites_batched()
        else:
            # Traditional sprite drawing
            self.draw_culled_sprites()
    
    def _draw_sprites_batched(self):
        """Draw sprites using batching system"""
        camera_offset = (0, -self.camera_y)
        
        # Clear previous batches
        self.sprite_batcher.clear_all_batches()
        
        # Add platforms to batch (layer 1)
        for platform in self.visible_platforms:
            self.sprite_batcher.add_sprite_to_batch(platform, 'platforms', layer=1)
        
        # Add powerups to batch (layer 2)
        for powerup in self.powerups:
            if self._is_sprite_visible(powerup):
                self.sprite_batcher.add_sprite_to_batch(powerup, 'powerups', layer=2)
        
        # Add doodler (layer 3)
        if self.doodler:
            self.sprite_batcher.add_sprite_to_batch(self.doodler, 'ui_elements', layer=3)
        
        # Render batches in order
        for batch_type in ['platforms', 'powerups', 'ui_elements']:
            self.sprite_batcher.batch_render_sprites(self.screen, batch_type, camera_offset)
    
    def _is_sprite_visible(self, sprite):
        """Check if sprite is visible on screen"""
        if not hasattr(sprite, 'rect'):
            return False
        
        sprite_screen_y = sprite.rect.y + self.camera_y
        return -50 <= sprite_screen_y <= SCREEN_HEIGHT + 50
    
    def _draw_ui_elements(self):
        """Draw UI elements with hardware acceleration where possible"""
        # Use color pool for text colors
        score_color = self.get_color('SCORE_TEXT')
        
        # Create UI surface for batching if using hardware acceleration
        if self.use_hardware_accel:
            # Use hardware-accelerated text rendering
            score_text = self.font.render(f"Score: {self.score}", True, score_color)
            optimized_text = self.hardware_accel_manager.convert_surface_optimal(score_text)
            self.screen.blit(optimized_text, (10, 10))
        else:
            # Standard text rendering
            score_text = self.font.render(f"Score: {self.score}", True, score_color)
            self.screen.blit(score_text, (10, 10))
        
        # Draw game mode info
        if self.game_mode == GameMode.TYPING:
            mode_text = self.font.render(f"Mode: Typing ({self.selected_difficulty.value.title()})", True, BLACK)
            if self.use_hardware_accel:
                mode_text = self.hardware_accel_manager.convert_surface_optimal(mode_text)
            self.screen.blit(mode_text, (10, 50))
            
            # Draw lives indicator
            self._draw_lives_indicator()
        elif self.game_mode == GameMode.NORMAL:
            mode_text = self.font.render("Mode: Normal", True, BLACK)
            if self.use_hardware_accel:
                mode_text = self.hardware_accel_manager.convert_surface_optimal(mode_text)
            self.screen.blit(mode_text, (10, 50))
        elif self.game_mode == GameMode.HARD:
            mode_text = self.font.render("Mode: Hard", True, BLACK)
            if self.use_hardware_accel:
                mode_text = self.hardware_accel_manager.convert_surface_optimal(mode_text)
            self.screen.blit(mode_text, (10, 50))
        
        # Draw typing challenge
        if self.typing_challenge.active:
            self.typing_challenge.draw(self.screen)
            
        # Draw powerup indicators
        self.draw_powerup_indicators()
    
    def _draw_lives_indicator(self):
        """Draw lives indicator for typing mode"""
        if self.max_typing_lives > 0:
            # Draw heart icons for lives (moved to align with left text)
            for i in range(self.max_typing_lives):
                x = 10 + (i * 25)  # Align with left side text (moved from x=160)
                y = 95
                color = RED if i < self.typing_lives else GRAY
                # More symmetrical heart shape using overlapping circles
                pygame.draw.circle(self.screen, color, (x + 3, y - 2), 6)  # Left heart lobe
                pygame.draw.circle(self.screen, color, (x + 9, y - 2), 6)  # Right heart lobe
                pygame.draw.circle(self.screen, color, (x + 6, y + 2), 5)  # Center overlap for smooth connection
        else:
            extreme_text = self.font.render("EXTREME MODE - NO LIVES!", True, RED)
            if self.use_hardware_accel:
                extreme_text = self.hardware_accel_manager.convert_surface_optimal(extreme_text)
            self.screen.blit(extreme_text, (10, 90))
    
    def _draw_effects(self):
        """Draw visual effects with batching"""
        # Batch teleport effects
        if self.teleport_effects:
            teleport_sprites = list(self.teleport_effects)
            if self.use_sprite_batching:
                for effect in teleport_sprites:
                    self.sprite_batcher.add_sprite_to_batch(effect, 'effects', layer=4)
                self.sprite_batcher.batch_render_sprites(self.screen, 'effects')
            else:
                for effect in teleport_sprites:
                    effect.draw(self.screen)
        
        # Draw particle effects
        if self.settings["particles_enabled"]:
            self.particle_system.draw(self.screen, self.camera_y)
    
    def draw_powerup_indicators(self):
        """Draw active powerup indicators"""
        indicator_y = SCREEN_HEIGHT - 100
        indicator_x = 10
        
        if self.doodler.has_shield:
            shield_text = self.font.render("🛡️ SHIELD", True, (0, 191, 255))
            self.screen.blit(shield_text, (indicator_x, indicator_y))
            indicator_y -= 30
            
        if self.doodler.magnet_active:
            magnet_text = self.font.render("🧲 MAGNET", True, (255, 0, 255))
            self.screen.blit(magnet_text, (indicator_x, indicator_y))
            indicator_y -= 30
            
        if self.time_slow_active:
            time_text = self.font.render("⏰ TIME SLOW", True, (255, 215, 0))
            self.screen.blit(time_text, (indicator_x, indicator_y))
            
        # Draw tutorial overlay if active
        if self.settings.get("tutorial_enabled", True):
            self.tutorial.draw(self.screen)

    # =========================================================================
    # PERFORMANCE OPTIMIZATION AND SPATIAL SYSTEMS
    # =========================================================================
    
    def update_sprite_tracking(self):
        """Update sprite tracking for dirty rectangle system"""
        if not self.use_dirty_rects:
            return
        
        # Track doodler movement
        if self.doodler:
            self.dirty_rect_manager.track_sprite_movement(self.doodler, 'doodler')
        
        # Track platform movements (if any are moving)
        for i, platform in enumerate(self.platforms):
            self.dirty_rect_manager.track_sprite_movement(platform, f'platform_{i}')
        
        # Track powerup movements
        for i, powerup in enumerate(self.powerups):
            self.dirty_rect_manager.track_sprite_movement(powerup, f'powerup_{i}')
        
        # Track teleport effects
        for i, effect in enumerate(self.teleport_effects):
            if hasattr(effect, 'rect'):
                self.dirty_rect_manager.track_sprite_movement(effect, f'teleport_{i}')
        
        # Add dirty rectangles for UI elements that change
        if hasattr(self, '_last_score') and self._last_score != self.score:
            # Score changed - mark score area as dirty
            self.dirty_rect_manager.add_dirty_area(10, 10, 200, 30)
            self._last_score = self.score
        
        if hasattr(self, '_last_camera_y') and abs(self._last_camera_y - self.camera_y) > 1:
            # Camera moved significantly - force full redraw
            self.dirty_rect_manager.force_full_screen_update()
            self._last_camera_y = self.camera_y
        elif not hasattr(self, '_last_camera_y'):
            self._last_camera_y = self.camera_y
    
    def track_sprite_removal(self, sprite_id):
        """Track when a sprite is removed for dirty rectangle management"""
        if self.use_dirty_rects:
            self.dirty_rect_manager.track_object_removal(sprite_id)
    
    def get_rendering_stats(self):
        """Get comprehensive rendering system statistics"""
        stats = {
            'dirty_rect_manager': self.dirty_rect_manager.get_stats() if self.use_dirty_rects else None,
            'hardware_accel_manager': self.hardware_accel_manager.get_stats() if self.use_hardware_accel else None,
            'sprite_batcher': self.sprite_batcher.get_batch_stats() if self.use_sprite_batching else None,
            'layered_sprites': {
                'all_sprites': len(self.all_sprites),
                'platforms': len(self.platforms),
                'powerups': len(self.powerups),
                'visible_platforms': len(self.visible_platforms)
            },
            'rendering_settings': {
                'use_dirty_rects': self.use_dirty_rects,
                'use_hardware_accel': self.use_hardware_accel,
                'use_sprite_batching': self.use_sprite_batching
            }
        }
        return stats
    
    def toggle_rendering_optimization(self, optimization_type):
        """Toggle specific rendering optimizations at runtime"""
        if optimization_type == "dirty_rects":
            self.use_dirty_rects = not self.use_dirty_rects
            if self.use_dirty_rects:
                self.dirty_rect_manager.force_full_screen_update()
        elif optimization_type == "hardware_accel":
            self.use_hardware_accel = not self.use_hardware_accel
        elif optimization_type == "sprite_batching":
            self.use_sprite_batching = not self.use_sprite_batching
        else:
            print(f"Unknown optimization type: {optimization_type}")
            return False
        
        print(f"Toggled {optimization_type}: {getattr(self, f'use_{optimization_type}')}")
        return True
    
    def update_visible_platforms(self):
        """Update the visible platforms group for sprite culling"""
        self.visible_platforms.empty()
        
        # Calculate visible area with generous padding (world coordinates)
        visible_top = self.camera_y - 300  # Much larger padding above screen
        visible_bottom = self.camera_y + SCREEN_HEIGHT + 300  # Much larger padding below screen
        
        # Only add platforms that are visible (compare world coordinates)
        for platform in self.platforms:
            if visible_top <= platform.rect.y <= visible_bottom:
                self.visible_platforms.add(platform)
    
    def draw_culled_sprites(self):
        """Draw only visible sprites for better performance"""
        # Draw platforms directly with generous bounds (bypass complex culling system)
        visible_top = self.camera_y - 400  # Very generous padding
        visible_bottom = self.camera_y + SCREEN_HEIGHT + 400
        
        for platform in self.platforms:
            # Simple bounds check - if platform is anywhere near the screen, draw it
            if visible_top <= platform.rect.y <= visible_bottom:
                # Apply camera transformation (subtract camera_y to convert world to screen coordinates)
                draw_rect = platform.rect.copy()
                draw_rect.y -= self.camera_y
                self.screen.blit(platform.image, draw_rect)
                # Add thin black outline to all platforms
                pygame.draw.rect(self.screen, (0, 0, 0), draw_rect, 1)
                
        
        # Draw powerups with generous bounds
        visible_top = self.camera_y - 400
        visible_bottom = self.camera_y + SCREEN_HEIGHT + 400
        
        for powerup in self.powerups:
            if visible_top <= powerup.rect.y <= visible_bottom:
                draw_rect = powerup.rect.copy()
                draw_rect.y -= self.camera_y
                self.screen.blit(powerup.image, draw_rect)
                # Add thin black outline to all powerups
                pygame.draw.rect(self.screen, (0, 0, 0), draw_rect, 1)
        
        # Draw doodler (always visible)
        if self.doodler:
            draw_rect = self.doodler.rect.copy()
            draw_rect.y -= self.camera_y
            self.screen.blit(self.doodler.image, draw_rect)
        
        # Draw particle system
        if hasattr(self, 'particle_system'):
            self.particle_system.draw(self.screen, self.camera_y)
        
        # Draw teleport effects
        for effect in self.teleport_effects:
            effect.draw(self.screen, self.camera_y)
    
    def update_spatial_structures(self, force_update=False):
        """Update all spatial data structures with current object positions"""
        # Increment counter and check if update is needed
        self.spatial_update_counter += 1
        
        # Only update if forced or enough time has passed or structures are dirty
        should_update = (force_update or 
                        self.spatial_update_counter >= self.spatial_update_frequency or 
                        self.spatial_structures_dirty)
        
        if not should_update:
            return
            
        # Reset counter and dirty flag
        self.spatial_update_counter = 0
        self.spatial_structures_dirty = False
        
        # Clear all spatial structures
        self.spatial_grid.clear()
        self.quadtree.clear() 
        self.spatial_hash.clear()
        
        # Insert all platforms into all spatial structures
        for platform in self.platforms:
            self.spatial_grid.insert(platform, platform.rect)
            self.quadtree.insert(platform, platform.rect)
            self.spatial_hash.insert(platform, platform.rect)
        
        # Insert all powerups into all spatial structures  
        for powerup in self.powerups:
            self.spatial_grid.insert(powerup, powerup.rect)
            self.quadtree.insert(powerup, powerup.rect)
            self.spatial_hash.insert(powerup, powerup.rect)
    
    def mark_spatial_structures_dirty(self):
        """Mark spatial structures as needing update"""
        self.spatial_structures_dirty = True
    
    def update_spatial_grid(self):
        """Legacy method - calls enhanced spatial structure update"""
        self.update_spatial_structures()
    
    def switch_collision_system(self, system_type):
        """Switch between collision detection systems"""
        valid_systems = ["spatial_grid", "quadtree", "spatial_hash"]
        if system_type in valid_systems:
            self.collision_system_type = system_type
            print(f"Switched to collision system: {system_type}")
        else:
            print(f"Invalid collision system. Valid options: {valid_systems}")
    
    def get_collision_system_stats(self):
        """Get performance statistics for all collision systems"""
        stats = {
            'spatial_grid': self.spatial_grid.get_stats(),
            'quadtree': self.quadtree.get_stats(),
            'spatial_hash': self.spatial_hash.get_stats(),
            'batch_processor': self.batch_processor.get_stats(),
            'current_system': self.collision_system_type
        }
        return stats
    
    def get_object_pool_stats(self):
        """Get performance statistics for all object pools"""
        stats = {
            'rect_pool': self.rect_pool.get_stats(),
            'vector_pool': self.vector_pool.get_stats(),
            'surface_pool': self.surface_pool.get_stats(),
            'color_pool': self.color_pool.get_stats(),
            'particle_pool': self.particle_pool.get_pool_stats(),
            'platform_pool': self.platform_pool.get_pool_stats() if hasattr(self.platform_pool, 'get_pool_stats') else {},
            'powerup_pool': self.powerup_pool.get_pool_stats() if hasattr(self.powerup_pool, 'get_pool_stats') else {}
        }
        return stats
    
    def cleanup_distant_platforms(self):
        """Remove platforms that are far from the doodler to optimize performance"""
        # Skip cleanup in on-screen platform loop mode (recycling handles lifecycle)
        if getattr(self, 'on_screen_platform_loop', False):
            return 0
        
        # Safety check: if doodler is in danger, limit cleanup to prevent removing emergency platforms
        if self.doodler and self.doodler.rect.y > SCREEN_HEIGHT - 300:
            reachable_platforms = []
            max_horizontal_reach = DOODLER_SPEED * 15
            
            for platform in self.platforms:
                vertical_distance = abs(platform.rect.y - self.doodler.rect.y)
                horizontal_distance = abs(platform.rect.centerx - self.doodler.rect.centerx)
                
                if vertical_distance <= 200 and horizontal_distance <= max_horizontal_reach:
                    reachable_platforms.append(platform)
            
            # If less than 2 reachable platforms, skip aggressive cleanup
            if len(reachable_platforms) < 2:
                return 0
        
        platforms_to_remove = []
        
        # Use camera position for cleanup - only remove platforms when truly off-camera
        if self.doodler:
            # Calculate removal threshold - only when actually off screen (no extra distance)
            visible_bottom = self.camera_y + SCREEN_HEIGHT
            bottom_offscreen_buffer = 1000 if self.game_mode == GameMode.HARD else 800
            cleanup_threshold = visible_bottom + bottom_offscreen_buffer
            
            for platform in self.platforms:
                # Only remove platforms that are actually below the camera view (never remove above)
                if platform.rect.y > cleanup_threshold:
                    platforms_to_remove.append(platform)
        else:
            # Fallback to old camera-based method if no doodler
            camera_bottom = -self.camera_y + SCREEN_HEIGHT
            cleanup_threshold = camera_bottom + self.platform_cleanup_distance
            
            for platform in self.platforms:
                if platform.rect.y > cleanup_threshold:
                    platforms_to_remove.append(platform)
        
        # Remove platforms and return them to the pool
        for platform in platforms_to_remove:
            if getattr(platform, 'is_starting_platform', False):
                continue  # Never remove starting platform here
            self.platforms.remove(platform)
            self.all_sprites.remove(platform)
            self.platform_pool.return_platform(platform)
        
        return len(platforms_to_remove)
    
    def enforce_platform_limit(self):
        """Enforce maximum platform count by removing oldest platforms"""
        # Skip enforcement in on-screen platform loop mode (recycling maintains count)
        if getattr(self, 'on_screen_platform_loop', False):
            return 0
        
        if len(self.platforms) <= self.max_platforms:
            return 0
            
        platforms_to_remove = []
        # Sort platforms by Y position (higher Y = lower on screen = older)
        sorted_platforms = sorted(self.platforms, key=lambda p: p.rect.y, reverse=True)
        
        # With low platform limits, we need to be more aggressive
        excess_count = len(self.platforms) - self.max_platforms
        visible_bottom = self.camera_y + SCREEN_HEIGHT
        bottom_offscreen_buffer = 1000 if self.game_mode == GameMode.HARD else 800
        
        # For very low limits, remove platforms more aggressively
        if self.max_platforms <= 15:
            # Remove oldest platforms regardless of position (but prefer off-screen)
            removed = 0
            for platform in sorted_platforms:
                if removed >= excess_count:
                    break
                # Prioritize off-screen platforms, but remove any if needed
                if platform.rect.y > visible_bottom or removed < excess_count:
                    # Keep at least one platform below doodler for emergency
                    if platform.rect.y > self.doodler.rect.y + 50:
                        platforms_to_remove.append(platform)
                        removed += 1
        else:
            # Original behavior for higher limits
            off_camera_threshold = visible_bottom + bottom_offscreen_buffer
            for i in range(excess_count):
                if i < len(sorted_platforms):
                    platform = sorted_platforms[i]
                    if platform.rect.y > off_camera_threshold:
                        platforms_to_remove.append(platform)
                else:
                    # Don't remove platforms that are still visible or near-visible
                    break
        
        # Remove platforms and return them to the pool
        for platform in platforms_to_remove:
            if getattr(platform, 'is_starting_platform', False):
                continue
            self.platforms.remove(platform)
            self.all_sprites.remove(platform)
            self.platform_pool.return_platform(platform)
        
        return len(platforms_to_remove)
    
    def manage_platform_streaming(self):
        """Manage platform loading and unloading based on distance from camera"""
        # Ensure we have enough platforms above the camera
        if not self.platforms:
            return
            
        try:
            # Find highest platform
            highest_platform_y = min([p.rect.y for p in self.platforms])
            
            # If highest platform is too close to camera, generate more platforms (throttled for 75% reduction)
            distance_to_highest = self.camera_y - highest_platform_y
            if distance_to_highest < self.platform_load_distance * 0.5:  # Make threshold more strict (75% reduction)
                # Add throttling for streaming generation
                if not hasattr(self, '_streaming_generation_counter'):
                    self._streaming_generation_counter = 0
                
                if self._streaming_generation_counter == 0:
                    self.generate_platforms_above()
                    self._streaming_generation_counter = 120  # Wait 2 seconds between streaming generations (75% reduction)
                else:
                    self._streaming_generation_counter -= 1
            
            # CRITICAL FIX: Also check for platforms below when doodler is falling (throttled)
            # Find lowest platform
            lowest_platform_y = max([p.rect.y for p in self.platforms])
            
            # Check if we need platforms below (when doodler might be falling down)
            # If doodler is below all platforms, generate platforms immediately
            if self.doodler and self.doodler.rect.y > lowest_platform_y + 400:  # Increase threshold for 75% reduction
                # Add throttling for emergency generation
                if not hasattr(self, '_emergency_generation_counter'):
                    self._emergency_generation_counter = 0
                
                if self._emergency_generation_counter == 0:
                    # Emergency platform generation - create platforms directly around doodler
                    self.generate_emergency_platforms_around_doodler()
                    self.generate_platforms_below()
                    self._emergency_generation_counter = 180  # Wait 3 seconds between emergency generations
                else:
                    self._emergency_generation_counter -= 1
                
        except ValueError:
            # No platforms available, generate initial platforms
            self.generate_initial_platforms()
    
    def optimize_platforms(self):
        """Run all platform optimization routines"""
        # Skip optimization in on-screen platform loop mode (recycling handles everything)
        if getattr(self, 'on_screen_platform_loop', False):
            return {
                'removed_distant': 0,
                'removed_excess': 0,
                'total_platforms': len(self.platforms),
                'cleanup_triggered': False
            }
        
        self.platform_cleanup_counter += 1
        
        # In Hard mode, skip aggressive limit enforcement. Only rely on
        # camera-based cleanup and broken platform removal elsewhere.
        if self.game_mode == GameMode.HARD:
            return {
                'removed_distant': 0,
                'removed_excess': 0,
                'total_platforms': len(self.platforms),
                'cleanup_triggered': False
            }
        
        # Hard mode grace period: extended to 3s with gradual limit enforcement
        grace_active = self.game_mode == GameMode.HARD and getattr(self, 'game_start_time', None) and (time.time() - self.game_start_time) < 3.0
        
        if grace_active:
            # During grace: only enforce max_platforms limit, no aggressive cleanup
            if len(self.platforms) > self.max_platforms:
                excess = len(self.platforms) - self.max_platforms
                platforms_list = list(self.platforms)
                platforms_list.sort(key=lambda p: p.rect.y, reverse=True)
                
                removed = 0
                for platform in platforms_list:
                    if getattr(platform, 'is_starting_platform', False):
                        continue
                    bottom_offscreen_buffer = 1000 if self.game_mode == GameMode.HARD else 800
                    if platform.rect.y > self.camera_y + SCREEN_HEIGHT + bottom_offscreen_buffer:
                        self.platforms.remove(platform)
                        self.all_sprites.remove(platform)
                        self.platform_pool.return_platform(platform)
                        removed += 1
                        if removed >= excess:
                            break
            
            return {
                'removed_distant': 0,
                'removed_excess': removed if len(self.platforms) > self.max_platforms else 0,
                'total_platforms': len(self.platforms),
                'cleanup_triggered': False
            }
        
        removed_distant = 0
        removed_excess = 0
        
        # For low platform limits, be much more aggressive
        if self.max_platforms <= 15:
            force_cleanup = len(self.platforms) > self.max_platforms
        else:
            force_cleanup = len(self.platforms) > self.max_platforms + 3
        
        # Immediate hard limit enforcement for extreme cases
        if len(self.platforms) > self.max_platforms + 2:  # Emergency cleanup when over limit
            # Remove only platforms that are actually off-camera
            platforms_list = list(self.platforms)
            platforms_list.sort(key=lambda p: p.rect.y, reverse=True)
            bottom_offscreen_buffer = 1000 if self.game_mode == GameMode.HARD else 800
            visible_bottom = self.camera_y + SCREEN_HEIGHT + bottom_offscreen_buffer
            
            # For low limits, remove more aggressively
            if self.max_platforms <= 15:
                to_remove = len(platforms_list) - self.max_platforms
                to_remove = max(to_remove, int(len(platforms_list) * 0.5))  # Remove at least 50%
            else:
                to_remove = int(len(platforms_list) * 0.2)  # Remove only 20% for higher limits
                
            for i in range(min(to_remove, len(platforms_list))):
                platform = platforms_list[i]
                # For low limits, remove platforms more aggressively
                if getattr(platform, 'is_starting_platform', False):
                    continue  # Never remove starting platform here
                if (self.max_platforms <= 15 and platform.rect.y > self.doodler.rect.y + 100) or platform.rect.y > visible_bottom:
                    self.platforms.remove(platform)
                    self.all_sprites.remove(platform)
                    self.platform_pool.return_platform(platform)
                    removed_excess += 1
        
        # Hard limit enforcement - for low limits, be more aggressive
        if self.max_platforms <= 15:
            if len(self.platforms) > self.max_platforms:
                force_cleanup = True
        else:
            if len(self.platforms) > self.max_platforms + 2:
                force_cleanup = True
        
        # For low limits, cleanup every frame when over limit; otherwise periodic cleanup
        should_cleanup = force_cleanup
        if self.max_platforms <= 15:
            should_cleanup = should_cleanup or len(self.platforms) > self.max_platforms
        else:
            should_cleanup = should_cleanup or self.platform_cleanup_counter >= self.platform_cleanup_frequency
        
        if should_cleanup:
            # Clean up distant platforms
            removed_distant = self.cleanup_distant_platforms()
            
            # Enforce platform limit
            removed_excess = self.enforce_platform_limit()
            
            # Reset counter
            self.platform_cleanup_counter = 0
        
        # Manage platform streaming (throttled to reduce over-generation)
        if not hasattr(self, '_streaming_counter'):
            self._streaming_counter = 0
        self._streaming_counter += 1
        if self._streaming_counter >= 5:  # Check more often to avoid gaps above
            self.manage_platform_streaming()
            self._streaming_counter = 0
        
        # For low limits, add immediate hard enforcement at the end
        if self.max_platforms <= 15 and len(self.platforms) > self.max_platforms:
            # Immediate hard limit enforcement - remove oldest platforms regardless
            excess = len(self.platforms) - self.max_platforms
            platforms_list = list(self.platforms)
            platforms_list.sort(key=lambda p: p.rect.y, reverse=True)  # Sort by Y, remove bottom ones
            
            for i in range(min(excess, len(platforms_list))):
                platform = platforms_list[i]
                if getattr(platform, 'is_starting_platform', False):
                    continue
                # Keep at least one platform above doodler
                if len(self.platforms) > 3 and platform.rect.y > self.doodler.rect.y + 50:
                    self.platforms.remove(platform)
                    self.all_sprites.remove(platform)
                    self.platform_pool.return_platform(platform)
                    removed_excess += 1
                    if len(self.platforms) <= self.max_platforms:
                        break
        
        # Final safety check - only remove platforms that are actually off-camera
        if len(self.platforms) > self.max_platforms + 3:  # Only if significantly over limit
            excess = len(self.platforms) - self.max_platforms
            platforms_list = list(self.platforms)
            platforms_list.sort(key=lambda p: p.rect.y, reverse=True)  # Sort by Y, remove bottom ones
            bottom_offscreen_buffer = 1000 if self.game_mode == GameMode.HARD else 800
            visible_bottom = self.camera_y + SCREEN_HEIGHT + bottom_offscreen_buffer
            
            for i in range(min(excess, len(platforms_list))):
                platform = platforms_list[i]
                if getattr(platform, 'is_starting_platform', False):
                    continue
                # Only remove platforms that are actually off-camera
                if platform.rect.y > visible_bottom:
                    self.platforms.remove(platform)
                    self.all_sprites.remove(platform)
                    self.platform_pool.return_platform(platform)
                    removed_excess += 1
                else:
                    # Stop removing if we hit platforms that are still on or near camera
                    break
        
        # Final enforcement of platform limit
        self.enforce_simple_platform_limit()
        
        # Return cleanup statistics for monitoring
        return {
            'removed_distant': removed_distant,
            'removed_excess': removed_excess,
            'total_platforms': len(self.platforms),
            'cleanup_triggered': self.platform_cleanup_counter == 0
        }
    
    def enforce_simple_platform_limit(self):
        """Simple and reliable platform limit enforcement"""
        # Skip enforcement in on-screen platform loop mode (recycling maintains count)
        if getattr(self, 'on_screen_platform_loop', False):
            return
        
        # No cap enforcement in Hard mode
        if self.game_mode == GameMode.HARD:
            return
        bottom_offscreen_buffer = 800
        while len(self.platforms) > self.max_platforms:
            # Remove only platforms that are truly off-camera (respect extended buffer)
            platforms_list = list(self.platforms)
            platforms_list.sort(key=lambda p: p.rect.y, reverse=True)

            removal_threshold = self.camera_y + SCREEN_HEIGHT + bottom_offscreen_buffer
            candidate = None
            for p in platforms_list:
                if getattr(p, 'is_starting_platform', False):
                    continue
                if p.rect.y > removal_threshold:
                    candidate = p
                    break

            if candidate is None:
                break  # Nothing safely removable without touching near-visible platforms

            self.platforms.remove(candidate)
            self.all_sprites.remove(candidate)
            self.platform_pool.return_platform(candidate)
    
    def batch_cleanup_teleport_effects(self):
        """Batch cleanup of expired teleport effects instead of per-frame list comprehension"""
        original_count = len(self.teleport_effects)
        
        # Create new deque with only active effects
        active_effects = deque(maxlen=self.max_teleport_effects)
        
        # Filter active effects
        for effect in self.teleport_effects:
            if effect.update():  # Update and check if still active
                active_effects.append(effect)
        
        # Replace the deque
        self.teleport_effects = active_effects
        
        return original_count - len(self.teleport_effects)
    
    def optimize_teleport_effects(self):
        """Optimize teleport effects with batch cleanup and efficient data structures"""
        self.teleport_cleanup_counter += 1
        effects_removed = 0
        
        # Periodic batch cleanup (every second)
        if self.teleport_cleanup_counter >= self.teleport_cleanup_frequency:
            effects_removed = self.batch_cleanup_teleport_effects()
            self.teleport_cleanup_counter = 0
        
        # Return statistics for monitoring
        return {
            'active_effects': len(self.teleport_effects),
            'max_effects': self.max_teleport_effects,
            'effects_removed': effects_removed,
            'cleanup_triggered': self.teleport_cleanup_counter == 0
        }
    
    def add_teleport_effect(self, start_pos, end_pos):
        """Add a teleport effect with automatic limit enforcement via deque"""
        teleport_effect = TeleportEffect(start_pos, end_pos)
        # deque automatically removes oldest effects when maxlen is reached
        self.teleport_effects.append(teleport_effect)
        
        return len(self.teleport_effects)
    
    def cleanup_distant_powerups(self):
        """Remove powerups that are far below the camera"""
        powerups_to_remove = []
        cleanup_threshold = self.camera_y + self.powerup_cleanup_distance
        
        for powerup in self.powerups:
            if powerup.rect.y > cleanup_threshold:
                powerups_to_remove.append(powerup)
        
        # Remove powerups and return them to the pool
        for powerup in powerups_to_remove:
            self.powerups.remove(powerup)
            self.all_sprites.remove(powerup)
            self.powerup_pool.return_powerup(powerup)
        
        return len(powerups_to_remove)
    
    def enforce_powerup_limit(self):
        """Enforce maximum powerup count by removing oldest powerups"""
        if len(self.powerups) <= self.max_powerups:
            return 0
            
        powerups_to_remove = []
        # Sort powerups by Y position (higher Y = lower on screen = older)
        sorted_powerups = sorted(self.powerups, key=lambda p: p.rect.y, reverse=True)
        
        # Remove the oldest powerups until we're under the limit
        excess_count = len(self.powerups) - self.max_powerups
        for i in range(excess_count):
            powerup = sorted_powerups[i]
            # Don't remove powerups that are too close to the camera
            if powerup.rect.y > self.camera_y + SCREEN_HEIGHT + 100:
                powerups_to_remove.append(powerup)
        
        # Remove powerups and return them to the pool
        for powerup in powerups_to_remove:
            self.powerups.remove(powerup)
            self.all_sprites.remove(powerup)
            self.powerup_pool.return_powerup(powerup)
        
        return len(powerups_to_remove)
    
    def aggressive_sprite_cleanup(self):
        """Perform aggressive cleanup of all sprite types"""
        self.sprite_cleanup_counter += 1
        
        removed_powerups = 0
        removed_excess_powerups = 0
        
        # Periodic cleanup (every 1.5 seconds)
        if self.sprite_cleanup_counter >= self.sprite_cleanup_frequency:
            # Clean up distant powerups
            removed_powerups = self.cleanup_distant_powerups()
            
            # Enforce powerup limit
            removed_excess_powerups = self.enforce_powerup_limit()
            
            # Clean up spatial grid by rebuilding it
            self.update_spatial_grid()
            
            # Reset counter
            self.sprite_cleanup_counter = 0
        
        # Return cleanup statistics
        return {
            'removed_distant_powerups': removed_powerups,
            'removed_excess_powerups': removed_excess_powerups,
            'total_powerups': len(self.powerups),
            'cleanup_triggered': self.sprite_cleanup_counter == 0
        }
    
    def optimized_collision_detection(self):
        """Advanced collision detection with spatial hashing, quadtree, and bounding box culling"""
        if self.doodler.vel_y > 0:  # Only when falling
            # Create query rectangle with expansion for bounding box culling (use rect pool)
            base_rect = self.rect_pool.get_rect(
                self.doodler.rect.left - 10,
                self.doodler.rect.top - 5,
                self.doodler.rect.width + 20,
                self.doodler.rect.height + 15
            )
            
            # Expanded rectangle for loose collision detection (use rect pool)
            expanded_rect = self.rect_pool.get_rect(
                base_rect.x - 15,
                base_rect.y - 15,
                base_rect.width + 30,
                base_rect.height + 30
            )
            
            # Choose collision detection system based on configuration
            if self.collision_system_type == "quadtree":
                nearby_platforms = self.quadtree.query_rect(expanded_rect)
            elif self.collision_system_type == "spatial_hash":
                nearby_platforms = self.spatial_hash.query_rect(expanded_rect)
            else:  # Default to spatial_grid
                nearby_platforms = self.spatial_grid.query_rect(expanded_rect)
            
            # Pre-filter platforms using bounding box culling
            valid_platforms = []
            for platform in nearby_platforms:
                if platform in self.platforms:
                    platform_rect = platform.rect
                    if BoundingBoxCuller.fast_aabb_check(base_rect, platform_rect):
                        valid_platforms.append(platform)
            
            # Batch process collisions if we have many platforms
            if len(valid_platforms) > self.batch_processor.batch_size:
                # Convert platform objects to dictionaries for batch processing
                platform_dicts = []
                for platform in valid_platforms:
                    platform_dicts.append({
                        'x': platform.rect.centerx,
                        'y': platform.rect.centery,
                        'platform_obj': platform
                    })
                
                doodler_dict = {
                    'x': self.doodler.rect.centerx,
                    'y': self.doodler.rect.centery,
                    'vy': self.doodler.vel_y
                }
                
                # Use batch processing with rect pool
                collision_results = self.batch_processor.process_platform_batch(doodler_dict, platform_dicts, self.rect_pool)
                
                # Process results
                for platform_dict in collision_results:
                    platform = platform_dict['platform_obj']
                    if self.doodler.rect.colliderect(platform.rect):
                        # Check if doodler is landing on top of platform
                        if (self.doodler.rect.bottom <= platform.rect.top + 20 and
                            self.doodler.rect.centerx >= platform.rect.left and
                            self.doodler.rect.centerx <= platform.rect.right):
                            # Return rects to pool before returning
                            self.rect_pool.return_rect(base_rect)
                            self.rect_pool.return_rect(expanded_rect)
                            return platform  # Early exit - found valid collision
            else:
                # Standard collision detection for smaller sets
                for platform in valid_platforms:
                    if self.doodler.rect.colliderect(platform.rect):
                        # Check if doodler is landing on top of platform
                        if (self.doodler.rect.bottom <= platform.rect.top + 20 and
                            self.doodler.rect.centerx >= platform.rect.left and
                            self.doodler.rect.centerx <= platform.rect.right):
                            # Return rects to pool before returning
                            self.rect_pool.return_rect(base_rect)
                            self.rect_pool.return_rect(expanded_rect)
                            return platform  # Early exit - found valid collision
            
            # Return rects to pool at method end
            self.rect_pool.return_rect(base_rect)
            self.rect_pool.return_rect(expanded_rect)
                        
        return None  # No collision found
    
    def optimized_powerup_collision_detection(self):
        """Advanced powerup collision detection with spatial systems and batch processing"""
        # Create query rectangle with bounding box expansion (use rect pool)
        base_rect = self.rect_pool.get_rect(
            self.doodler.rect.left - 5,
            self.doodler.rect.top - 5,
            self.doodler.rect.width + 10,
            self.doodler.rect.height + 10
        )
        
        # Expanded rectangle for loose collision detection (use rect pool)
        expanded_rect = self.rect_pool.get_rect(
            base_rect.x - 10,
            base_rect.y - 10,
            base_rect.width + 20,
            base_rect.height + 20
        )
        
        # Choose collision detection system
        if self.collision_system_type == "quadtree":
            nearby_powerups = self.quadtree.query_rect(expanded_rect)
        elif self.collision_system_type == "spatial_hash":
            nearby_powerups = self.spatial_hash.query_rect(expanded_rect)
        else:  # Default to spatial_grid
            nearby_powerups = self.spatial_grid.query_rect(expanded_rect)
        
        # Pre-filter using bounding box culling
        valid_powerups = []
        for powerup in nearby_powerups:
            if powerup in self.powerups:
                if BoundingBoxCuller.fast_aabb_check(base_rect, powerup.rect):
                    valid_powerups.append(powerup)
        
        collected_powerups = []
        
        # Use batch processing for larger sets
        if len(valid_powerups) > self.batch_processor.batch_size:
            # Convert to format for batch processing
            powerup_dicts = []
            for powerup in valid_powerups:
                powerup_dicts.append({
                    'x': powerup.rect.centerx,
                    'y': powerup.rect.centery,
                    'powerup_obj': powerup
                })
            
            doodler_dict = {
                'x': self.doodler.rect.centerx,
                'y': self.doodler.rect.centery
            }
            
            # Batch process collisions with rect pool
            collision_results = self.batch_processor.process_powerup_batch(doodler_dict, powerup_dicts, self.rect_pool)
            
            # Process results
            for powerup_dict in collision_results:
                powerup = powerup_dict['powerup_obj']
                if self.doodler.rect.colliderect(powerup.rect):
                    collected_powerups.append(powerup)
                    # Remove immediately to avoid double collection
                    self.powerups.remove(powerup)
                    self.all_sprites.remove(powerup)
                    self.powerup_pool.return_powerup(powerup)
        else:
            # Standard processing for smaller sets
            for powerup in valid_powerups:
                if self.doodler.rect.colliderect(powerup.rect):
                    collected_powerups.append(powerup)
                    # Remove immediately to avoid double collection
                    self.powerups.remove(powerup)
                    self.all_sprites.remove(powerup)
                    self.powerup_pool.return_powerup(powerup)
        
        # Return rects to pool before returning
        self.rect_pool.return_rect(base_rect)
        self.rect_pool.return_rect(expanded_rect)
        
        return collected_powerups
            
    def draw_game_over(self):
        """Draw the game over screen"""
        # Draw the game in background (faded)
        self.draw_game()
        
        # Overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))
        
        # New High Score Celebration
        if self.new_high_score and self.celebration_timer > 0:
            self.celebration_timer -= 1
            # Animated celebration text
            scale = 1.0 + 0.3 * math.sin(self.celebration_timer * 0.3)
            celebration_font = pygame.font.Font(None, int(60 * scale))
            colors = [RED, ORANGE, (255, 215, 0), GREEN, BLUE, (128, 0, 128)]  # Rainbow colors
            color = colors[(self.celebration_timer // 10) % len(colors)]
            
            celebration_text = celebration_font.render("NEW HIGH SCORE!", True, color)
            celebration_rect = celebration_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150))
            
            # Add glow effect
            for offset in [(2, 2), (-2, -2), (2, -2), (-2, 2)]:
                glow_text = celebration_font.render("NEW HIGH SCORE!", True, WHITE)
                glow_rect = glow_text.get_rect(center=(celebration_rect.centerx + offset[0], celebration_rect.centery + offset[1]))
                self.screen.blit(glow_text, glow_rect)
            
            self.screen.blit(celebration_text, celebration_rect)
        
        # Game over text
        game_over_text = self.large_font.render("Game Over!", True, RED)
        final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        
        # Show current mode's high score
        mode_scores = self.get_top_scores(self.game_mode)
        best_score_text = ""
        if mode_scores:
            best_score_text = f"Best {self.game_mode.value.title()}: {mode_scores[0]}"
        else:
            best_score_text = f"First {self.game_mode.value.title()} Score!"
        best_text = self.font.render(best_score_text, True, (255, 215, 0))  # Gold color
        
        restart_text = self.font.render("Press SPACE to restart or ESC for menu", True, WHITE)
        
        # Position text based on celebration status
        title_y = SCREEN_HEIGHT // 2 - 100 if not (self.new_high_score and self.celebration_timer > 0) else SCREEN_HEIGHT // 2 - 50
        
        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, title_y))
        self.screen.blit(final_score_text, (SCREEN_WIDTH // 2 - final_score_text.get_width() // 2, title_y + 80))
        self.screen.blit(best_text, (SCREEN_WIDTH // 2 - best_text.get_width() // 2, title_y + 110))
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, title_y + 140))
    
    def draw_pause_screen(self):
        """Draw the pause screen with clickable buttons"""
        # Draw the game in background (faded)
        self.draw_game()
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        # Pause title
        pause_text = self.large_font.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120))
        self.screen.blit(pause_text, pause_rect)
        
        # Define button options
        button_options = [
            "Resume Game",
            "Restart Game", 
            "Take Screenshot",
            "Main Menu"
        ]
        
        # Clear previous button rects
        self.pause_button_rects = []
        
        # Button styling
        button_width = 250
        button_height = 50
        button_spacing = 15
        start_y = SCREEN_HEIGHT // 2 - 40
        
        # Draw clickable buttons
        for i, option in enumerate(button_options):
            button_y = start_y + i * (button_height + button_spacing)
            button_x = (SCREEN_WIDTH - button_width) // 2
            
            # Create button rect
            button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            self.pause_button_rects.append(button_rect)
            
            # Button background with hover effect
            mouse_pos = pygame.mouse.get_pos()
            is_hovered = button_rect.collidepoint(mouse_pos)
            
            if is_hovered:
                # Lighter background for hover
                button_color = (70, 70, 70)
                border_color = (150, 150, 150)
            else:
                # Normal button background
                button_color = (50, 50, 50)
                border_color = (100, 100, 100)
            
            # Draw button background
            pygame.draw.rect(self.screen, button_color, button_rect)
            pygame.draw.rect(self.screen, border_color, button_rect, 2)
            
            # Draw button text
            text_color = WHITE if is_hovered else (200, 200, 200)
            text = self.font.render(option, True, text_color)
            text_rect = text.get_rect(center=button_rect.center)
            self.screen.blit(text, text_rect)
        
        # Draw keyboard shortcuts hint at bottom
        hint_text = "Keyboard: ESC=Resume, R=Restart, F12=Screenshot, M=Menu"
        hint_surface = pygame.font.Font(None, 20).render(hint_text, True, (150, 150, 150))
        hint_rect = hint_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(hint_surface, hint_rect)
    
    def draw_screenshot_message(self):
        """Draw screenshot confirmation message"""
        if not self.screenshot_message or self.screenshot_timer <= 0:
            return
        
        # Message background
        message_text = self.font.render(self.screenshot_message, True, WHITE)
        padding = 10
        bg_rect = message_text.get_rect()
        bg_rect.inflate_ip(padding * 2, padding * 2)
        bg_rect.topleft = (10, 10)
        
        # Draw semi-transparent background
        bg_surface = pygame.Surface(bg_rect.size)
        bg_surface.fill(BLACK)
        bg_surface.set_alpha(200)
        self.screen.blit(bg_surface, bg_rect)
        
        # Draw message text
        text_rect = message_text.get_rect()
        text_rect.center = bg_rect.center
        self.screen.blit(message_text, text_rect)

    # =========================================================================
    # MAIN GAME LOOP AND PHYSICS
    # =========================================================================
        
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            
            # Handle reset confirmation timer (in all game states)
            if self.reset_confirmation_active and self.reset_confirmation_timer > 0:
                self.reset_confirmation_timer -= 1
                if self.reset_confirmation_timer <= 0:
                    self.reset_confirmation_active = False
            
            if self.game_state == GameState.PLAYING and not self.paused:
                # Update game objects
                self.all_sprites.update()
                # Increment frame counter for grace-period logic
                if hasattr(self, 'frames_since_start'):
                    self.frames_since_start += 1
                
                # Update bounce cooldown to prevent infinite loops
                if self.bounce_cooldown > 0:
                    self.bounce_cooldown -= 1
                    if self.bounce_cooldown == 0:
                        self.last_bounce_platform = None
                
                # Update sprite tracking for dirty rectangle system (before movement)
                self.update_sprite_tracking()
                
                # Ensure background music keeps playing (check every few seconds)
                self.check_music_playback()
                
                # Optimize platform management for performance
                platform_stats = self.optimize_platforms()
                
                # Aggressive sprite cleanup for all object types
                sprite_stats = self.aggressive_sprite_cleanup()
                
                # Update spatial grid for efficient collision detection (only when needed)
                if sprite_stats.get('cleanup_triggered', False) or platform_stats.get('cleanup_triggered', False):
                    self.update_spatial_grid()
                
                # Throttled spatial structure update for performance
                self.update_spatial_structures()
                
                self.handle_collisions()
                typing_result = self.handle_typing_challenge()
                if typing_result == "game_over":
                    # Typing mode game over - trigger game over state
                    if self.game_start_time:
                        duration = time.time() - self.game_start_time
                        self.statistics.record_game_end(self.score, duration, self.game_mode)
                    
                    # Check for new high score before transitioning to game over
                    self.new_high_score = self.add_high_score(self.score, self.game_mode)
                    if self.new_high_score:
                        self.celebration_timer = 180  # 3 seconds at 60 FPS
                        self.statistics.record_achievement("new_high_score", self.score)
                    
                    # Save statistics
                    self.save_statistics()
                    self.game_state = GameState.GAME_OVER
                    return  # Skip other updates since game is over
                
                self.update_camera()
                self.check_game_over()
                
                # Update tutorial system
                if self.settings.get("tutorial_enabled", True):
                    self.tutorial.update()
                
                # Update visual effects with optimized teleport effects management
                teleport_stats = self.optimize_teleport_effects()
                self.particle_system.update()
                
                # Monitor particle system performance and auto-adjust if needed
                self._monitor_particle_performance()
                
                # Adaptive performance monitoring and optimization
                self._monitor_and_adapt_performance()
            
            # Always update screenshot timer if active
            if self.screenshot_timer > 0:
                self.screenshot_timer -= 1
                
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()

    def select_key_binding_option(self):
        """Handle key binding option selection"""
        if self.key_binding_selection == len(self.key_binding_options) - 1:  # Back to Settings
            self.in_key_binding_menu = False
        else:
            # Start remapping key
            action = self.key_binding_keys[self.key_binding_selection]
            current_keys = self.settings["key_bindings"][action]
            
            # Determine which key slot to remap (cycle through available slots)
            if len(current_keys) == 1:
                self.remapping_key_index = 0
            else:
                # Allow choosing which key to remap by cycling
                self.remapping_key_index = (self.remapping_key_index) % len(current_keys)
            
            self.remapping_action = action
            self.waiting_for_key = True
            
    def remap_key(self, new_key):
        """Remap a key binding"""
        if self.remapping_action and self.remapping_action in self.settings["key_bindings"]:
            current_keys = self.settings["key_bindings"][self.remapping_action]
            
            # Remove the key from other bindings to prevent conflicts
            for action, keys in self.settings["key_bindings"].items():
                if new_key in keys and action != self.remapping_action:
                    keys.remove(new_key)
                    
            # Update the current binding
            if self.remapping_key_index < len(current_keys):
                current_keys[self.remapping_key_index] = new_key
            else:
                current_keys.append(new_key)
                
            self.save_settings()
            
        self.remapping_action = None
        self.waiting_for_key = False

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main function to start the game"""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()

if __name__ == "__main__":
    main()