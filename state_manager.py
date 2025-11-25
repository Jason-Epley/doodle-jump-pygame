"""
State Pattern Architecture for Doodle Jump

This module implements a proper state pattern for managing game states with:
- Abstract base classes for states
- Clean state transitions
- State-specific event handling
- State context management
- Easy extensibility for new states
"""

import pygame
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Type, List
from enum import Enum
from dataclasses import dataclass
import time

class StateTransition(Enum):
    """Types of state transitions"""
    PUSH = "push"      # Add new state to stack
    POP = "pop"        # Remove current state
    REPLACE = "replace" # Replace current state
    CLEAR = "clear"    # Clear all states

@dataclass
class StateTransitionRequest:
    """Request for state transition"""
    transition_type: StateTransition
    target_state: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    
class GameStateBase(ABC):
    """Abstract base class for all game states"""
    
    def __init__(self, name: str, context: 'StateContext'):
        """
        Initialize game state
        
        Args:
            name: Unique name for this state
            context: State context for accessing game resources
        """
        self.name = name
        self.context = context
        self.active = False
        self.entered_at: Optional[float] = None
        self.data: Dict[str, Any] = {}
        
    @abstractmethod
    def enter(self, data: Optional[Dict[str, Any]] = None):
        """Called when entering this state"""
        pass
        
    @abstractmethod
    def exit(self):
        """Called when exiting this state"""
        pass
        
    @abstractmethod
    def update(self, dt: float) -> Optional[StateTransitionRequest]:
        """
        Update state logic
        
        Args:
            dt: Delta time since last update
            
        Returns:
            Optional state transition request
        """
        pass
        
    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> Optional[StateTransitionRequest]:
        """
        Handle pygame event
        
        Args:
            event: Pygame event
            
        Returns:
            Optional state transition request
        """
        pass
        
    @abstractmethod
    def draw(self, screen: pygame.Surface):
        """
        Draw state graphics
        
        Args:
            screen: Pygame surface to draw on
        """
        pass
        
    def pause(self):
        """Called when state is paused (another state pushed on top)"""
        pass
        
    def resume(self):
        """Called when state is resumed (overlaying state popped)"""
        pass
        
    def get_elapsed_time(self) -> float:
        """Get time elapsed since entering this state"""
        if self.entered_at is not None:
            return time.time() - self.entered_at
        return 0.0

class MenuState(GameStateBase):
    """Main menu state"""
    
    def __init__(self, context: 'StateContext'):
        super().__init__("menu", context)
        self.selected_option = 0
        self.menu_options = ["Start Normal Mode", "Start Typing Mode", "Instructions", "Statistics", "Settings", "Quit"]
        self.button_rects = []
        
    def enter(self, data: Optional[Dict[str, Any]] = None):
        """Enter menu state"""
        self.active = True
        self.entered_at = time.time()
        self.selected_option = 0
        self.button_rects = []
        print(f"Entered {self.name} state")
        
    def exit(self):
        """Exit menu state"""
        self.active = False
        print(f"Exited {self.name} state")
        
    def update(self, dt: float) -> Optional[StateTransitionRequest]:
        """Update menu logic"""
        # Menu doesn't need regular updates
        return None
        
    def handle_event(self, event: pygame.event.Event) -> Optional[StateTransitionRequest]:
        """Handle menu events"""
        if event.type == pygame.KEYDOWN:
            if self.context.config.is_key_for_action(event.key, "menu_up"):
                self.selected_option = (self.selected_option - 1) % len(self.menu_options)
                self.context.play_sound("menu_navigate")
                
            elif self.context.config.is_key_for_action(event.key, "menu_down"):
                self.selected_option = (self.selected_option + 1) % len(self.menu_options)
                self.context.play_sound("menu_navigate")
                
            elif self.context.config.is_key_for_action(event.key, "menu_select"):
                return self._handle_menu_selection()
                
            elif self.context.config.is_key_for_action(event.key, "menu_back"):
                return StateTransitionRequest(StateTransition.CLEAR)  # Quit game
                
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                return self._handle_mouse_click(event.pos)
                
        elif event.type == pygame.MOUSEMOTION:
            self._handle_mouse_motion(event.pos)
            
        return None
        
    def draw(self, screen: pygame.Surface):
        """Draw menu"""
        # Background gradient
        for y in range(self.context.screen_height):
            color_value = int(173 + (y / self.context.screen_height) * 50)
            color = (color_value, 216, 230)
            pygame.draw.line(screen, color, (0, y), (self.context.screen_width, y))
            
        # Title
        title_font = self.context.get_font("title", 72)
        title_text = title_font.render("DOODLE JUMP", True, (0, 0, 0))
        title_shadow = title_font.render("DOODLE JUMP", True, (128, 128, 128))
        
        title_x = self.context.screen_width // 2 - title_text.get_width() // 2
        screen.blit(title_shadow, (title_x + 3, 103))
        screen.blit(title_text, (title_x, 100))
        
        # Menu options
        self.button_rects = []
        menu_font = self.context.get_font("menu", 36)
        start_y = 250
        
        for i, option in enumerate(self.menu_options):
            color = (255, 255, 255) if i == self.selected_option else (0, 0, 0)
            bg_color = (0, 100, 0) if i == self.selected_option else None
            
            option_text = menu_font.render(option, True, color)
            option_rect = option_text.get_rect()
            option_rect.centerx = self.context.screen_width // 2
            option_rect.y = start_y + i * 50
            
            # Create clickable area
            button_rect = option_rect.inflate(40, 20)
            self.button_rects.append(button_rect)
            
            # Draw selection background
            if bg_color:
                pygame.draw.rect(screen, bg_color, button_rect, border_radius=5)
                
            screen.blit(option_text, option_rect)
            
    def _handle_menu_selection(self) -> Optional[StateTransitionRequest]:
        """Handle menu option selection"""
        self.context.play_sound("menu_select")
        
        if self.selected_option == 0:  # Start Normal Mode
            return StateTransitionRequest(
                StateTransition.REPLACE, 
                "playing", 
                {"game_mode": "normal"}
            )
        elif self.selected_option == 1:  # Start Typing Mode
            return StateTransitionRequest(
                StateTransition.PUSH,
                "difficulty_select",
                {"return_state": "playing", "game_mode": "typing"}
            )
        elif self.selected_option == 2:  # Instructions
            return StateTransitionRequest(StateTransition.PUSH, "instructions")
        elif self.selected_option == 3:  # Statistics
            return StateTransitionRequest(StateTransition.PUSH, "statistics")
        elif self.selected_option == 4:  # Settings
            return StateTransitionRequest(StateTransition.PUSH, "settings")
        elif self.selected_option == 5:  # Quit
            return StateTransitionRequest(StateTransition.CLEAR)
            
        return None
        
    def _handle_mouse_click(self, pos) -> Optional[StateTransitionRequest]:
        """Handle mouse click on menu"""
        for i, rect in enumerate(self.button_rects):
            if rect.collidepoint(pos):
                self.selected_option = i
                return self._handle_menu_selection()
        return None
        
    def _handle_mouse_motion(self, pos):
        """Handle mouse motion for hover effects"""
        for i, rect in enumerate(self.button_rects):
            if rect.collidepoint(pos):
                self.selected_option = i
                break

class PlayingState(GameStateBase):
    """Main gameplay state"""
    
    def __init__(self, context: 'StateContext'):
        super().__init__("playing", context)
        self.game_mode = "normal"
        self.paused = False
        
    def enter(self, data: Optional[Dict[str, Any]] = None):
        """Enter playing state"""
        self.active = True
        self.entered_at = time.time()
        self.paused = False
        
        # Initialize game data from transition
        if data:
            self.game_mode = data.get("game_mode", "normal")
            
        # Initialize game objects through context
        self.context.init_game_objects(self.game_mode)
        
        print(f"Entered {self.name} state with mode: {self.game_mode}")
        
    def exit(self):
        """Exit playing state"""
        self.active = False
        self.context.cleanup_game_objects()
        print(f"Exited {self.name} state")
        
    def update(self, dt: float) -> Optional[StateTransitionRequest]:
        """Update game logic"""
        if not self.paused:
            # Update game objects through context
            transition_request = self.context.update_game_objects(dt)
            if transition_request:
                return transition_request
                
        return None
        
    def handle_event(self, event: pygame.event.Event) -> Optional[StateTransitionRequest]:
        """Handle playing state events"""
        if event.type == pygame.KEYDOWN:
            # Pause functionality
            if self.context.config.is_key_for_action(event.key, "pause"):
                return StateTransitionRequest(StateTransition.PUSH, "paused")
                
            # Quick restart
            elif self.context.config.is_key_for_action(event.key, "quick_restart"):
                return StateTransitionRequest(
                    StateTransition.REPLACE,
                    "playing", 
                    {"game_mode": self.game_mode}
                )
                
            # Screenshot
            elif self.context.config.is_key_for_action(event.key, "screenshot"):
                self.context.take_screenshot()
                
            # Exit to menu
            elif event.key == pygame.K_ESCAPE:
                return StateTransitionRequest(StateTransition.REPLACE, "menu")
                
        # Pass other events to game objects
        if not self.paused:
            return self.context.handle_game_event(event)
            
        return None
        
    def draw(self, screen: pygame.Surface):
        """Draw game"""
        # Draw game through context
        self.context.draw_game(screen)
        
    def pause(self):
        """Pause game when another state pushed"""
        self.paused = True
        
    def resume(self):
        """Resume game when overlaying state popped"""
        self.paused = False

class PausedState(GameStateBase):
    """Paused game state"""
    
    def __init__(self, context: 'StateContext'):
        super().__init__("paused", context)
        
    def enter(self, data: Optional[Dict[str, Any]] = None):
        """Enter paused state"""
        self.active = True
        self.entered_at = time.time()
        print(f"Entered {self.name} state")
        
    def exit(self):
        """Exit paused state"""
        self.active = False
        print(f"Exited {self.name} state")
        
    def update(self, dt: float) -> Optional[StateTransitionRequest]:
        """Update pause logic"""
        # Nothing to update while paused
        return None
        
    def handle_event(self, event: pygame.event.Event) -> Optional[StateTransitionRequest]:
        """Handle pause menu events"""
        if event.type == pygame.KEYDOWN:
            # Resume game
            if (self.context.config.is_key_for_action(event.key, "pause") or 
                event.key == pygame.K_ESCAPE):
                return StateTransitionRequest(StateTransition.POP)
                
            # Quick restart
            elif self.context.config.is_key_for_action(event.key, "quick_restart"):
                return StateTransitionRequest(
                    StateTransition.REPLACE,
                    "playing",
                    {"game_mode": self.context.get_current_game_mode()}
                )
                
            # Screenshot
            elif self.context.config.is_key_for_action(event.key, "screenshot"):
                self.context.take_screenshot()
                
            # Return to menu
            elif event.key == pygame.K_m or event.key == pygame.K_RETURN:
                return StateTransitionRequest(StateTransition.CLEAR)  # Clear to menu
                
        return None
        
    def draw(self, screen: pygame.Surface):
        """Draw pause screen"""
        # Draw game in background (faded)
        self.context.draw_game(screen)
        
        # Semi-transparent overlay
        overlay = pygame.Surface((self.context.screen_width, self.context.screen_height))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        screen.blit(overlay, (0, 0))
        
        # Pause title
        title_font = self.context.get_font("title", 72)
        pause_text = title_font.render("PAUSED", True, (255, 255, 255))
        pause_rect = pause_text.get_rect(center=(self.context.screen_width // 2, self.context.screen_height // 2 - 80))
        screen.blit(pause_text, pause_rect)
        
        # Pause menu options
        menu_font = self.context.get_font("menu", 36)
        options = [
            "Press P to Resume",
            "Press R to Restart", 
            "Press F12 for Screenshot",
            "Press M or ENTER for Main Menu",
            "Press ESC to Resume"
        ]
        
        start_y = self.context.screen_height // 2 - 20
        for i, option in enumerate(options):
            text = menu_font.render(option, True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.context.screen_width // 2, start_y + i * 35))
            screen.blit(text, text_rect)

class SettingsState(GameStateBase):
    """Settings menu state"""
    
    def __init__(self, context: 'StateContext'):
        super().__init__("settings", context)
        self.selected_option = 0
        self.settings_options = [
            "Master Volume", "SFX Volume", "Music Volume", "Music Toggle", 
            "Particle Effects", "Colorblind Mode", "Tutorial", "Key Bindings", "Back to Menu"
        ]
        self.adjusting_setting = None
        
    def enter(self, data: Optional[Dict[str, Any]] = None):
        """Enter settings state"""
        self.active = True
        self.entered_at = time.time()
        self.selected_option = 0
        self.adjusting_setting = None
        print(f"Entered {self.name} state")
        
    def exit(self):
        """Exit settings state"""
        self.active = False
        # Save settings when exiting
        self.context.save_config()
        print(f"Exited {self.name} state")
        
    def update(self, dt: float) -> Optional[StateTransitionRequest]:
        """Update settings logic"""
        return None
        
    def handle_event(self, event: pygame.event.Event) -> Optional[StateTransitionRequest]:
        """Handle settings events"""
        if event.type == pygame.KEYDOWN:
            if self.adjusting_setting is not None:
                # Handle setting adjustment
                return self._handle_setting_adjustment(event.key)
            else:
                # Handle menu navigation
                return self._handle_menu_navigation(event.key)
                
        return None
        
    def draw(self, screen: pygame.Surface):
        """Draw settings menu"""
        # Background
        screen.fill((173, 216, 230))  # Light blue
        
        # Title
        title_font = self.context.get_font("title", 72)
        title_text = title_font.render("SETTINGS", True, (0, 0, 0))
        title_x = self.context.screen_width // 2 - title_text.get_width() // 2
        screen.blit(title_text, (title_x, 100))
        
        # Settings options
        menu_font = self.context.get_font("menu", 36)
        start_y = 220
        
        for i, option in enumerate(self.settings_options):
            color = (255, 255, 255) if i == self.selected_option else (0, 0, 0)
            bg_color = (0, 100, 0) if i == self.selected_option else None
            
            option_text = menu_font.render(option, True, color)
            option_rect = option_text.get_rect()
            option_rect.centerx = self.context.screen_width // 2 - 100
            option_rect.y = start_y + i * 70
            
            # Draw selection background
            if bg_color:
                button_rect = option_rect.inflate(40, 20)
                pygame.draw.rect(screen, bg_color, button_rect, border_radius=5)
                
            screen.blit(option_text, option_rect)
            
            # Draw setting values
            self._draw_setting_value(screen, i, option_rect, menu_font)
            
    def _handle_menu_navigation(self, key: int) -> Optional[StateTransitionRequest]:
        """Handle settings menu navigation"""
        if self.context.config.is_key_for_action(key, "menu_up"):
            self.selected_option = (self.selected_option - 1) % len(self.settings_options)
        elif self.context.config.is_key_for_action(key, "menu_down"):
            self.selected_option = (self.selected_option + 1) % len(self.settings_options)
        elif self.context.config.is_key_for_action(key, "menu_select"):
            return self._handle_setting_selection()
        elif self.context.config.is_key_for_action(key, "menu_back"):
            return StateTransitionRequest(StateTransition.POP)
            
        return None
        
    def _handle_setting_selection(self) -> Optional[StateTransitionRequest]:
        """Handle setting option selection"""
        if self.selected_option == len(self.settings_options) - 1:  # Back to Menu
            return StateTransitionRequest(StateTransition.POP)
        elif self.selected_option == 7:  # Key Bindings
            return StateTransitionRequest(StateTransition.PUSH, "key_bindings")
        else:
            # Start adjusting this setting
            self.adjusting_setting = self.selected_option
            
        return None
        
    def _handle_setting_adjustment(self, key: int) -> Optional[StateTransitionRequest]:
        """Handle individual setting adjustment"""
        # Implementation depends on setting type
        # This is a simplified version
        if key == pygame.K_ESCAPE:
            self.adjusting_setting = None
        elif key == pygame.K_LEFT:
            self.context.adjust_setting(self.selected_option, -0.1)
        elif key == pygame.K_RIGHT:
            self.context.adjust_setting(self.selected_option, 0.1)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            self.context.toggle_setting(self.selected_option)
            self.adjusting_setting = None
            
        return None
        
    def _draw_setting_value(self, screen: pygame.Surface, index: int, option_rect: pygame.Rect, font: pygame.font.Font):
        """Draw the current value of a setting"""
        # Implementation depends on setting type - simplified version
        value_text = ""
        if index == 0:  # Master Volume
            volume = self.context.config.get("audio", "master_volume")
            value_text = f"{int(volume * 100)}%"
        elif index == 3:  # Music Toggle
            enabled = self.context.config.get("audio", "music_enabled")
            value_text = "ON" if enabled else "OFF"
            
        if value_text:
            color = (255, 255, 255) if index == self.selected_option else (0, 0, 0)
            value_display = font.render(value_text, True, color)
            value_rect = value_display.get_rect()
            value_rect.centerx = self.context.screen_width // 2 + 150
            value_rect.y = option_rect.y
            screen.blit(value_display, value_rect)

class StateContext:
    """Context for state management with access to game resources"""
    
    def __init__(self, screen_width: int = 800, screen_height: int = 600):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # These would be set by the main game class
        self.config = None
        self.asset_manager = None
        self.game_objects = None
        self.fonts = {}
        
    # Interface methods that states use to interact with game
    def play_sound(self, sound_id: str):
        """Play a sound effect"""
        if self.asset_manager:
            sound = self.asset_manager.load_asset(sound_id)
            if sound:
                sound.play()
                
    def get_font(self, font_id: str, size: int) -> pygame.font.Font:
        """Get a font for rendering"""
        font_key = f"{font_id}_{size}"
        if font_key not in self.fonts:
            # Create default font if asset manager not available
            self.fonts[font_key] = pygame.font.Font(None, size)
        return self.fonts[font_key]
        
    def is_key_for_action(self, key: int, action: str) -> bool:
        """Check if key is bound to action"""
        if self.config:
            return self.config.is_key_for_action(key, action)
        return False
        
    def init_game_objects(self, game_mode: str):
        """Initialize game objects for playing"""
        # Implementation would be in main game class
        pass
        
    def cleanup_game_objects(self):
        """Clean up game objects"""
        # Implementation would be in main game class
        pass
        
    def update_game_objects(self, dt: float) -> Optional[StateTransitionRequest]:
        """Update game objects and return transition request if needed"""
        # Implementation would be in main game class
        return None
        
    def handle_game_event(self, event: pygame.event.Event) -> Optional[StateTransitionRequest]:
        """Handle game-specific events"""
        # Implementation would be in main game class
        return None
        
    def draw_game(self, screen: pygame.Surface):
        """Draw the game"""
        # Implementation would be in main game class
        pass
        
    def take_screenshot(self):
        """Take a screenshot"""
        # Implementation would be in main game class
        pass
        
    def save_config(self):
        """Save configuration"""
        if self.config:
            self.config.save()
            
    def get_current_game_mode(self) -> str:
        """Get current game mode"""
        # Implementation would return current mode
        return "normal"
        
    def adjust_setting(self, setting_index: int, delta: float):
        """Adjust a setting value"""
        # Implementation would adjust the specific setting
        pass
        
    def toggle_setting(self, setting_index: int):
        """Toggle a boolean setting"""
        # Implementation would toggle the specific setting
        pass

class StateManager:
    """Manages game states using state pattern"""
    
    def __init__(self, context: StateContext):
        """
        Initialize state manager
        
        Args:
            context: State context for resource access
        """
        self.context = context
        self.states: Dict[str, GameStateBase] = {}
        self.state_stack: List[GameStateBase] = []
        self.pending_transitions: List[StateTransitionRequest] = []
        
        # Register default states
        self._register_default_states()
        
    def _register_default_states(self):
        """Register the default game states"""
        self.register_state(MenuState(self.context))
        self.register_state(PlayingState(self.context))
        self.register_state(PausedState(self.context))
        self.register_state(SettingsState(self.context))
        
    def register_state(self, state: GameStateBase):
        """Register a new state"""
        self.states[state.name] = state
        
    def push_state(self, state_name: str, data: Optional[Dict[str, Any]] = None):
        """Push a new state onto the stack"""
        if state_name not in self.states:
            raise ValueError(f"Unknown state: {state_name}")
            
        # Pause current state
        if self.state_stack:
            self.state_stack[-1].pause()
            
        # Enter new state
        new_state = self.states[state_name]
        new_state.enter(data)
        self.state_stack.append(new_state)
        
    def pop_state(self) -> bool:
        """Pop the current state from the stack"""
        if not self.state_stack:
            return False
            
        # Exit current state
        current_state = self.state_stack.pop()
        current_state.exit()
        
        # Resume previous state
        if self.state_stack:
            self.state_stack[-1].resume()
            
        return True
        
    def replace_state(self, state_name: str, data: Optional[Dict[str, Any]] = None):
        """Replace the current state"""
        if self.state_stack:
            self.state_stack[-1].exit()
            self.state_stack.pop()
            
        self.push_state(state_name, data)
        
    def clear_states(self):
        """Clear all states"""
        while self.state_stack:
            self.pop_state()
            
    def get_current_state(self) -> Optional[GameStateBase]:
        """Get the current active state"""
        return self.state_stack[-1] if self.state_stack else None
        
    def update(self, dt: float):
        """Update the current state"""
        if not self.state_stack:
            return
            
        current_state = self.state_stack[-1]
        transition_request = current_state.update(dt)
        
        if transition_request:
            self.pending_transitions.append(transition_request)
            
        # Process pending transitions
        self._process_transitions()
        
    def handle_event(self, event: pygame.event.Event):
        """Handle events in the current state"""
        if not self.state_stack:
            return
            
        current_state = self.state_stack[-1]
        transition_request = current_state.handle_event(event)
        
        if transition_request:
            self.pending_transitions.append(transition_request)
            
        # Process pending transitions
        self._process_transitions()
        
    def draw(self, screen: pygame.Surface):
        """Draw all states in the stack"""
        for state in self.state_stack:
            state.draw(screen)
            
    def _process_transitions(self):
        """Process all pending state transitions"""
        while self.pending_transitions:
            request = self.pending_transitions.pop(0)
            
            if request.transition_type == StateTransition.PUSH:
                self.push_state(request.target_state, request.data)
            elif request.transition_type == StateTransition.POP:
                self.pop_state()
            elif request.transition_type == StateTransition.REPLACE:
                self.replace_state(request.target_state, request.data)
            elif request.transition_type == StateTransition.CLEAR:
                self.clear_states()

# Utility functions for creating common state transition requests

def push_state(state_name: str, data: Optional[Dict[str, Any]] = None) -> StateTransitionRequest:
    """Create a push state transition request"""
    return StateTransitionRequest(StateTransition.PUSH, state_name, data)

def pop_state() -> StateTransitionRequest:
    """Create a pop state transition request"""
    return StateTransitionRequest(StateTransition.POP)

def replace_state(state_name: str, data: Optional[Dict[str, Any]] = None) -> StateTransitionRequest:
    """Create a replace state transition request"""
    return StateTransitionRequest(StateTransition.REPLACE, state_name, data)

def clear_states() -> StateTransitionRequest:
    """Create a clear states transition request"""
    return StateTransitionRequest(StateTransition.CLEAR)