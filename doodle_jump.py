"""
Doodle Jump - Pygame Implementation
Capstone Project Phase 2

A vertical platformer where the player guides "The Doodler" upward across
an endless series of platforms without falling.

Features:
- Continuous vertical scrolling
- Basic jumping and gravity physics  
- Left-right movement
- Scoring system based on height climbed
- Platform variations (static, moving, breakable)
- Power-ups (springs, jetpacks)
- Typing challenge mode for practice
- Sound effects
- Procedural platform generation

Requirements: Python 3.8+, pygame

Author: [Your Name]
Date: November 2025
Version: 1.0
"""

import pygame
import random
import math
import json
import os
from typing import List, Tuple, Optional
from enum import Enum

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
LIGHT_BLUE = (173, 216, 230)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 128, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

# Physics Constants
GRAVITY = 0.8
JUMP_POWER = -16  # Increased slightly for better reachability
DOODLER_SPEED = 5
SCROLL_THRESHOLD = 200

class GameMode(Enum):
    NORMAL = "normal"
    TYPING = "typing"

class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    INSTRUCTIONS = "instructions"
    GAME_OVER = "game_over"
    DIFFICULTY_SELECT = "difficulty_select"
    SETTINGS = "settings"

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

class Doodler(pygame.sprite.Sprite):
    """The main player character - The Doodler"""
    
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)  # Enable transparency
        self.image.fill((0, 0, 0, 0))  # Transparent background
        # Draw simple doodler shape with black outline
        pygame.draw.circle(self.image, GREEN, (20, 15), 12)  # Body fill
        pygame.draw.circle(self.image, BLACK, (20, 15), 12, 2)  # Body outline
        pygame.draw.rect(self.image, GREEN, (8, 25, 8, 12))   # Left leg fill
        pygame.draw.rect(self.image, BLACK, (8, 25, 8, 12), 2)  # Left leg outline
        pygame.draw.rect(self.image, GREEN, (24, 25, 8, 12))  # Right leg fill
        pygame.draw.rect(self.image, BLACK, (24, 25, 8, 12), 2)  # Right leg outline
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        # Physics properties
        self.vel_x = 0
        self.vel_y = 0
        self.on_platform = False
        self.facing_left = False
        self.frozen = False  # For typing challenges
        
    def update(self):
        """Update doodler physics and movement"""
        # If frozen (during typing challenge), don't apply physics
        if self.frozen:
            return
            
        # Apply gravity
        self.vel_y += GRAVITY
        
        # Handle horizontal movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -DOODLER_SPEED
            self.facing_left = True
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = DOODLER_SPEED
            self.facing_left = False
        else:
            self.vel_x *= 0.8  # Friction
            
        # Screen wrap-around
        self.rect.x += self.vel_x
        if self.rect.right < 0:
            self.rect.left = SCREEN_WIDTH
        elif self.rect.left > SCREEN_WIDTH:
            self.rect.right = 0
            
        # Vertical movement
        self.rect.y += self.vel_y
        
    def jump(self):
        """Make the doodler jump"""
        self.vel_y = JUMP_POWER
        self.on_platform = False
        
    def super_jump(self, power_multiplier=2):
        """Super jump for power-ups"""
        self.vel_y = JUMP_POWER * power_multiplier
        self.on_platform = False

class Platform(pygame.sprite.Sprite):
    """Game platforms with different types and behaviors"""
    
    def __init__(self, x, y, platform_type=PlatformType.STATIC):
        super().__init__()
        self.platform_type = platform_type
        self.width = 80
        self.height = 20
        
        # Set platform appearance based on type
        if platform_type == PlatformType.STATIC:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(BROWN)
        elif platform_type == PlatformType.MOVING:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(BLUE)
            self.move_speed = 2
            self.move_direction = random.choice([-1, 1])
        elif platform_type == PlatformType.BREAKABLE:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(WHITE)  # Fill with white background
            # Draw thick black outline
            pygame.draw.rect(self.image, BLACK, (0, 0, self.width, self.height), 4)
            self.broken = False
        elif platform_type == PlatformType.SPRING:
            self.image = pygame.Surface((self.width, self.height + 10))
            self.image.fill(BROWN)
            pygame.draw.rect(self.image, RED, (30, -10, 20, 10))  # Spring visual
            self.height += 10
        elif platform_type == PlatformType.JETPACK:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill(BROWN)
            pygame.draw.rect(self.image, ORANGE, (25, -15, 30, 15))  # Jetpack visual
            
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.used = False  # For breakable platforms and power-ups
        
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
            
    def activate_power_up(self, doodler):
        """Activate power-up effects"""
        if self.platform_type == PlatformType.SPRING and not self.used:
            doodler.super_jump(1.5)
            self.used = True
            return "spring"
        elif self.platform_type == PlatformType.JETPACK and not self.used:
            doodler.super_jump(2.5)
            self.used = True
            return "jetpack"
        return None

class TypingChallenge:
    """Typing challenge system for typing mode"""
    
    def __init__(self):
        self.words = [
            "jump", "high", "leap", "bounce", "fly", "soar", "climb", "rise",
            "spring", "bound", "vault", "hop", "skip", "launch", "ascend",
            "platform", "green", "doodle", "game", "pygame", "python", "code",
            "quick", "brown", "fox", "jumps", "over", "lazy", "dog", "typing"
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
        
    def start_challenge(self):
        """Start a new typing challenge"""
        self.current_word = random.choice(self.words)
        self.typed_word = ""
        self.active = True
        self.timer_start = pygame.time.get_ticks()
        self.timer_active = True
        
    def update(self):
        """Update the typing challenge timer"""
        if not self.active or not self.timer_active:
            return False
            
        # Check if timer has expired
        current_time = pygame.time.get_ticks()
        elapsed_time = (current_time - self.timer_start) / 1000.0
        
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
        
    def handle_key(self, key):
        """Handle typing input"""
        if not self.active:
            return False
            
        if key == pygame.K_BACKSPACE:
            self.typed_word = self.typed_word[:-1]
        else:
            char = pygame.key.name(key)
            if len(char) == 1 and char.isalpha():
                self.typed_word += char.lower()
                
        # Check if word is complete
        if self.typed_word == self.current_word:
            self.active = False
            self.timer_active = False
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
        
        # Draw difficulty indicator
        diff_text = pygame.font.Font(None, 24).render(f"Difficulty: {self.difficulty.value.upper()}", True, YELLOW)
        screen.blit(diff_text, (SCREEN_WIDTH // 2 - diff_text.get_width() // 2, SCREEN_HEIGHT // 2 - 70))
        
        # Draw target word
        target_text = self.font.render(f"Type: {self.current_word}", True, WHITE)
        screen.blit(target_text, (SCREEN_WIDTH // 2 - target_text.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        
        # Draw typed word
        typed_text = self.font.render(f"You: {self.typed_word}", True, YELLOW)
        screen.blit(typed_text, (SCREEN_WIDTH // 2 - typed_text.get_width() // 2, SCREEN_HEIGHT // 2))
        
        # Draw timer bar
        if self.timer_active:
            bar_width = 300
            bar_height = 20
            bar_x = SCREEN_WIDTH // 2 - bar_width // 2
            bar_y = SCREEN_HEIGHT // 2 + 40
            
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

class Particle:
    """Individual particle for visual effects"""
    
    def __init__(self, x, y, vel_x, vel_y, color, size, life_time):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
        self.size = size
        self.life_time = life_time
        self.age = 0
        self.gravity = 0.1
        
    def update(self):
        """Update particle position and age"""
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += self.gravity  # Apply gravity
        self.vel_x *= 0.98  # Air resistance
        self.age += 1
        return self.age < self.life_time
        
    def draw(self, screen):
        """Draw the particle"""
        if self.age >= self.life_time:
            return
            
        # Calculate alpha based on age
        alpha_ratio = 1.0 - (self.age / self.life_time)
        current_size = max(1, int(self.size * alpha_ratio))
        
        if current_size > 0:
            # Create surface with alpha for fade effect
            particle_surf = pygame.Surface((current_size * 2, current_size * 2), pygame.SRCALPHA)
            alpha = int(255 * alpha_ratio)
            color_with_alpha = (*self.color[:3], alpha)
            pygame.draw.circle(particle_surf, color_with_alpha, (current_size, current_size), current_size)
            screen.blit(particle_surf, (self.x - current_size, self.y - current_size))

class ParticleSystem:
    """Manages all particle effects"""
    
    def __init__(self):
        self.particles = []
        
    def add_explosion(self, x, y, color, count=10):
        """Add explosion particles"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            vel_x = math.cos(angle) * speed
            vel_y = math.sin(angle) * speed - random.uniform(1, 3)  # Slight upward bias
            size = random.uniform(2, 5)
            life_time = random.randint(30, 60)
            
            particle = Particle(x, y, vel_x, vel_y, color, size, life_time)
            self.particles.append(particle)
    
    def add_jump_particles(self, x, y):
        """Add particles when doodler jumps"""
        for _ in range(5):
            vel_x = random.uniform(-2, 2)
            vel_y = random.uniform(0, 2)
            size = random.uniform(1, 3)
            life_time = random.randint(15, 30)
            
            particle = Particle(x, y, vel_x, vel_y, WHITE, size, life_time)
            self.particles.append(particle)
    
    def add_platform_break_particles(self, x, y):
        """Add particles when platform breaks"""
        colors = [GRAY, WHITE, (200, 200, 200)]
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 4)
            vel_x = math.cos(angle) * speed
            vel_y = math.sin(angle) * speed - 1
            color = random.choice(colors)
            size = random.uniform(1, 4)
            life_time = random.randint(20, 40)
            
            particle = Particle(x + random.uniform(-40, 40), y, vel_x, vel_y, color, size, life_time)
            self.particles.append(particle)
    
    def add_power_up_particles(self, x, y, power_type):
        """Add particles for power-ups"""
        if power_type == "spring":
            color = RED
            count = 8
        elif power_type == "jetpack":
            color = ORANGE
            count = 12
        else:
            color = YELLOW
            count = 6
            
        for _ in range(count):
            angle = random.uniform(-math.pi/3, -2*math.pi/3)  # Upward direction
            speed = random.uniform(3, 7)
            vel_x = math.cos(angle) * speed
            vel_y = math.sin(angle) * speed
            size = random.uniform(2, 4)
            life_time = random.randint(25, 45)
            
            particle = Particle(x, y, vel_x, vel_y, color, size, life_time)
            self.particles.append(particle)
    
    def update(self):
        """Update all particles"""
        self.particles = [p for p in self.particles if p.update()]
        
    def draw(self, screen):
        """Draw all particles"""
        for particle in self.particles:
            particle.draw(screen)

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
        
    def draw(self, screen):
        """Draw the teleport effect"""
        if not self.active:
            return
            
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        progress = min(elapsed / self.duration, 1.0)
        
        # Create particles along the teleport path
        num_particles = 8
        for i in range(num_particles):
            t = (i / num_particles + progress) % 1.0
            x = self.start_pos[0] + (self.end_pos[0] - self.start_pos[0]) * t
            y = self.start_pos[1] + (self.end_pos[1] - self.start_pos[1]) * t
            
            # Particle properties
            alpha = int(255 * (1.0 - progress))
            size = int(8 * (1.0 - progress))
            
            if size > 0:
                # Create surface with per-pixel alpha
                particle_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                color_with_alpha = (*PURPLE, alpha)
                pygame.draw.circle(particle_surf, color_with_alpha, (size, size), size)
                screen.blit(particle_surf, (x - size, y - size))

class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Doodle Jump")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.running = True
        self.game_state = GameState.MENU
        self.game_mode = GameMode.NORMAL
        self.score = 0
        self.camera_y = 0
        self.game_over = False
        
        # High score system
        self.high_scores = self.load_high_scores()
        self.new_high_score = False
        
        # Display settings
        self.fullscreen = False
        self.windowed_size = (SCREEN_WIDTH, SCREEN_HEIGHT)
        
        # Menu state
        self.menu_selection = 0
        self.menu_options = ["Start Normal Mode", "Start Typing Mode", "Instructions", "Settings", "Quit"]
        
        # Difficulty selection state
        self.difficulty_selection = 0
        self.difficulty_options = ["Easy (8s, 3 lives)", "Medium (5s, 2 lives)", "Hard (3s, 1 life)", "Extreme (2s, 0 lives)"]
        self.selected_difficulty = TypingDifficulty.MEDIUM
        
        # Settings state
        self.settings_selection = 0
        self.settings_options = ["Music Volume", "SFX Volume", "Particles", "Back to Menu"]
        self.particles_enabled = True
        
        # Lives system
        self.typing_lives = 2  # Default medium difficulty
        self.max_typing_lives = 2
        
        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        
        # Typing system
        self.typing_challenge = TypingChallenge()
        
        # Game objects (will be created when starting game)
        self.doodler = None
        
        # Fonts
        self.font = pygame.font.Font(None, 36)
        self.large_font = pygame.font.Font(None, 72)
        
        # Visual effects
        self.teleport_effects = []
        self.particle_system = ParticleSystem()
        
        # Mouse support
        self.menu_button_rects = []
        self.difficulty_button_rects = []
        self.game_over_button_rects = []
        self.settings_button_rects = []
        
        # Sound effects (optional - will handle missing files gracefully)
        self.sounds = {}
        self.load_sounds()
        
        # Background music
        self.music_volume = 0.5
        self.sfx_volume = 0.7
        self.current_music = None
        self.load_background_music()
        
        # Start menu music
        self.play_music("menu")
        
    def load_high_scores(self):
        """Load high scores from JSON file"""
        scores_file = os.path.join(os.path.dirname(__file__), "high_scores.json")
        try:
            if os.path.exists(scores_file):
                with open(scores_file, 'r') as f:
                    data = json.load(f)
                    return data.get('scores', [])
            else:
                return []
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def save_high_scores(self):
        """Save high scores to JSON file"""
        scores_file = os.path.join(os.path.dirname(__file__), "high_scores.json")
        try:
            data = {'scores': self.high_scores}
            with open(scores_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Could not save high scores: {e}")
    
    def add_high_score(self, score):
        """Add a new high score and return if it's a new record"""
        self.high_scores.append(score)
        self.high_scores.sort(reverse=True)
        self.high_scores = self.high_scores[:5]  # Keep top 5
        self.save_high_scores()
        return score == max(self.high_scores) if self.high_scores else True
        
    def load_sounds(self):
        """Load sound effects if available"""
        sound_files = {
            'jump': 'jump.wav',
            'spring': 'spring.wav',
            'jetpack': 'jetpack.wav',
            'break': 'break.wav',
            'teleport': 'teleport.wav'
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
                
    def load_background_music(self):
        """Load background music files"""
        try:
            sounds_dir = os.path.join(os.path.dirname(__file__), "sounds")
            menu_music = os.path.join(sounds_dir, "menu_music.ogg")
            game_music = os.path.join(sounds_dir, "game_music.ogg")
            
            self.menu_music_path = menu_music if os.path.exists(menu_music) else None
            self.game_music_path = game_music if os.path.exists(game_music) else None
        except Exception:
            self.menu_music_path = None
            self.game_music_path = None
    
    def play_music(self, music_type):
        """Play background music"""
        try:
            if music_type == "menu" and self.menu_music_path:
                if self.current_music != "menu":
                    pygame.mixer.music.load(self.menu_music_path)
                    pygame.mixer.music.set_volume(self.music_volume)
                    pygame.mixer.music.play(-1)  # Loop indefinitely
                    self.current_music = "menu"
            elif music_type == "game" and self.game_music_path:
                if self.current_music != "game":
                    pygame.mixer.music.load(self.game_music_path)
                    pygame.mixer.music.set_volume(self.music_volume)
                    pygame.mixer.music.play(-1)  # Loop indefinitely
                    self.current_music = "game"
        except pygame.error:
            pass  # Handle missing music files gracefully
    
    def stop_music(self):
        """Stop background music"""
        pygame.mixer.music.stop()
        self.current_music = None
    
    def set_music_volume(self, volume):
        """Set music volume (0.0 to 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)
    
    def set_sfx_volume(self, volume):
        """Set sound effects volume (0.0 to 1.0)"""
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            if sound:
                sound.set_volume(self.sfx_volume)
            
    def play_sound(self, sound_name):
        """Play sound effect if available"""
        if sound_name in self.sounds and self.sounds[sound_name]:
            sound = self.sounds[sound_name]
            sound.set_volume(self.sfx_volume)
            sound.play()
            
    def init_game_objects(self):
        """Initialize game objects for a new game"""
        # Clear existing sprites
        self.all_sprites.empty()
        self.platforms.empty()
        
        # Reset game state
        self.score = 0
        self.camera_y = 0
        self.game_over = False
        
        # Create doodler
        self.doodler = Doodler(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.all_sprites.add(self.doodler)
        
        # Create initial platforms
        self.generate_initial_platforms()
        
        # Reset typing challenge
        self.typing_challenge.active = False
        
        # Reset lives for typing moden
        if self.game_mode == GameMode.TYPING:
            self.typing_lives = self.max_typing_lives
        
        # Clear visual effects
        self.teleport_effects = []
        self.particle_system = ParticleSystem()
            
    def generate_initial_platforms(self):
        """Generate initial set of platforms"""
        # Starting platform
        start_platform = Platform(SCREEN_WIDTH // 2 - 40, SCREEN_HEIGHT - 50, PlatformType.STATIC)
        self.platforms.add(start_platform)
        self.all_sprites.add(start_platform)
        
        last_x = SCREEN_WIDTH // 2  # Track last platform position for better placement
        
        # Generate platforms going up
        for i in range(20):
            # Improved platform spacing - ensure they're reachable
            vertical_spacing = random.randint(60, 90)  # Reduced from fixed 100
            y = SCREEN_HEIGHT - 150 - (i * vertical_spacing)
            
            # Better horizontal positioning - not too far from last platform
            if i == 0:
                x = random.randint(40, SCREEN_WIDTH - 120)
            else:
                # Keep platforms within reasonable horizontal distance
                max_horizontal_gap = 200  # Maximum horizontal distance from last platform
                min_x = max(40, last_x - max_horizontal_gap)
                max_x = min(SCREEN_WIDTH - 120, last_x + max_horizontal_gap)
                x = random.randint(min_x, max_x)
            
            last_x = x
            
            # Choose platform type with weighted probability (more static platforms)
            rand = random.random()
            if rand < 0.7:  # Increased static platform probability
                platform_type = PlatformType.STATIC
            elif rand < 0.82:
                platform_type = PlatformType.MOVING
            elif rand < 0.9:
                platform_type = PlatformType.BREAKABLE
            elif rand < 0.97:
                platform_type = PlatformType.SPRING
            else:
                platform_type = PlatformType.JETPACK
                
            platform = Platform(x, y, platform_type)
            self.platforms.add(platform)
            self.all_sprites.add(platform)
            
    def generate_platforms_above(self):
        """Generate new platforms above current view"""
        highest_platform = min([p.rect.y for p in self.platforms])
        
        # Find the highest platform's X position for better placement
        highest_platform_obj = None
        for platform in self.platforms:
            if platform.rect.y == highest_platform:
                highest_platform_obj = platform
                break
        
        last_x = highest_platform_obj.rect.centerx if highest_platform_obj else SCREEN_WIDTH // 2
        
        for i in range(5):
            # Better vertical spacing
            vertical_spacing = random.randint(65, 85)  # More consistent spacing
            y = highest_platform - 50 - (i * vertical_spacing)
            
            # Better horizontal positioning relative to previous platforms
            if i == 0:
                # First new platform should be reasonably close to the highest existing one
                max_horizontal_gap = 180
                min_x = max(40, last_x - max_horizontal_gap)
                max_x = min(SCREEN_WIDTH - 120, last_x + max_horizontal_gap)
                x = random.randint(min_x, max_x)
            else:
                # Subsequent platforms should be reachable from previous
                max_horizontal_gap = 200
                min_x = max(40, last_x - max_horizontal_gap)
                max_x = min(SCREEN_WIDTH - 120, last_x + max_horizontal_gap)
                x = random.randint(min_x, max_x)
            
            last_x = x
            
            # Platform type selection (favor static platforms for better gameplay)
            rand = random.random()
            if rand < 0.7:
                platform_type = PlatformType.STATIC
            elif rand < 0.82:
                platform_type = PlatformType.MOVING
            elif rand < 0.9:
                platform_type = PlatformType.BREAKABLE
            elif rand < 0.97:
                platform_type = PlatformType.SPRING
            else:
                platform_type = PlatformType.JETPACK
                
            platform = Platform(x, y, platform_type)
            self.platforms.add(platform)
            self.all_sprites.add(platform)
            
    def ensure_reachable_platform(self, doodler_x, doodler_y, max_jump_height=140):
        """Ensure there's at least one reachable platform above the doodler"""
        reachable_platforms = []
        
        for platform in self.platforms:
            # Check if platform is above doodler and within jump range
            if (platform.rect.y < doodler_y and 
                doodler_y - platform.rect.y <= max_jump_height):
                
                # Check horizontal reachability (considering doodler can move while jumping)
                horizontal_distance = abs(platform.rect.centerx - doodler_x)
                max_horizontal_reach = DOODLER_SPEED * 20  # Approximate horizontal reach during jump
                
                if horizontal_distance <= max_horizontal_reach:
                    reachable_platforms.append(platform)
        
        # If no reachable platforms found, add one
        if not reachable_platforms:
            safe_y = doodler_y - random.randint(80, 120)
            safe_x = doodler_x + random.randint(-100, 100)
            safe_x = max(40, min(SCREEN_WIDTH - 120, safe_x))  # Keep within bounds
            
            emergency_platform = Platform(safe_x, safe_y, PlatformType.STATIC)
            self.platforms.add(emergency_platform)
            self.all_sprites.add(emergency_platform)
            
    def handle_collisions(self):
        """Handle collisions between doodler and platforms"""
        if self.doodler.vel_y > 0:  # Only when falling
            collisions = pygame.sprite.spritecollide(self.doodler, self.platforms, False)
            
            for platform in collisions:
                # Check if doodler is landing on top of platform
                if (self.doodler.rect.bottom <= platform.rect.top + 20 and
                    self.doodler.rect.centerx >= platform.rect.left and
                    self.doodler.rect.centerx <= platform.rect.right):
                    
                    # Handle typing mode
                    if self.game_mode == GameMode.TYPING and not self.typing_challenge.active:
                        self.typing_challenge.start_challenge()
                        # In typing mode, freeze the doodler on the platform until typing is complete
                        self.doodler.frozen = True
                        self.doodler.vel_y = 0  # Stop falling
                        self.doodler.rect.bottom = platform.rect.top
                        return  # Don't jump until typing is complete
                    
                    # Regular jump
                    if self.game_mode == GameMode.NORMAL or not self.typing_challenge.active:
                        self.doodler.jump()
                        self.play_sound('jump')
                        
                        # Add jump particles
                        if self.particles_enabled:
                            self.particle_system.add_jump_particles(self.doodler.rect.centerx, self.doodler.rect.bottom)
                        
                        # Handle power-ups
                        power_up = platform.activate_power_up(self.doodler)
                        if power_up:
                            self.play_sound(power_up)
                            if self.particles_enabled:
                                self.particle_system.add_power_up_particles(platform.rect.centerx, platform.rect.centery, power_up)
                            
                        # Handle breakable platforms
                        if platform.platform_type == PlatformType.BREAKABLE:
                            platform.used = True
                            self.play_sound('break')
                            if self.particles_enabled:
                                self.particle_system.add_platform_break_particles(platform.rect.centerx, platform.rect.centery)
                            
    def handle_typing_challenge(self):
        """Handle typing challenge updates and timer"""
        if self.game_mode == GameMode.TYPING and self.typing_challenge.active:
            result = self.typing_challenge.update()
            
            if result == "timeout":
                # Timer expired - lose a life
                self.typing_lives -= 1
                self.doodler.frozen = False
                
                if self.typing_lives <= 0:
                    # No lives left - player falls
                    self.doodler.vel_y = GRAVITY * 2  # Start falling immediately with extra gravity
                    return "game_over"
                else:
                    # Still have lives - give another chance on same platform
                    self.typing_challenge.start_challenge()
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
        
        if next_platform:
            # Create teleport effect
            start_pos = (self.doodler.rect.centerx, self.doodler.rect.centery)
            end_pos = (next_platform.rect.centerx, next_platform.rect.top)
            teleport_effect = TeleportEffect(start_pos, end_pos)
            self.teleport_effects.append(teleport_effect)
            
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
                if self.particles_enabled:
                    self.particle_system.add_power_up_particles(next_platform.rect.centerx, next_platform.rect.centery, power_up)
                
            # Handle breakable platforms
            if next_platform.platform_type == PlatformType.BREAKABLE:
                next_platform.used = True
                self.play_sound('break')
                if self.particles_enabled:
                    self.particle_system.add_platform_break_particles(next_platform.rect.centerx, next_platform.rect.centery)
                
            return True
        else:
            # No platform found above, do a regular jump
            self.doodler.frozen = False
            self.doodler.jump()
            return False
                            
    def update_camera(self):
        """Update camera position for vertical scrolling"""
        if self.doodler.rect.y < SCROLL_THRESHOLD:
            scroll_amount = SCROLL_THRESHOLD - self.doodler.rect.y
            self.camera_y += scroll_amount
            
            # Move all sprites down
            self.doodler.rect.y += scroll_amount
            for sprite in self.platforms:
                sprite.rect.y += scroll_amount
                
            # Remove platforms that are too far down or broken
            for platform in self.platforms.copy():
                if platform.rect.y > SCREEN_HEIGHT + 100 or (hasattr(platform, 'broken') and platform.broken):
                    self.platforms.remove(platform)
                    self.all_sprites.remove(platform)
                    
            # Generate new platforms above
            self.generate_platforms_above()
            
            # Ensure there's always a reachable platform (safety mechanism)
            if self.game_mode == GameMode.NORMAL:  # Only in normal mode, typing mode has different mechanics
                self.ensure_reachable_platform(self.doodler.rect.centerx, self.doodler.rect.centery)
            
            # Update score based on height
            self.score = max(self.score, int(self.camera_y // 10))
            
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self.handle_mouse_click(event.pos)
                    
            elif event.type == pygame.MOUSEMOTION:
                self.handle_mouse_motion(event.pos)
                
            elif event.type == pygame.KEYDOWN:
                # Global fullscreen toggle (works in any state)
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                
                elif self.game_state == GameState.MENU:
                    self.handle_menu_input(event.key)
                    
                elif self.game_state == GameState.DIFFICULTY_SELECT:
                    self.handle_difficulty_input(event.key)
                    
                elif self.game_state == GameState.SETTINGS:
                    self.handle_settings_input(event.key)
                    
                elif self.game_state == GameState.INSTRUCTIONS:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_SPACE:
                        self.game_state = GameState.MENU
                        self.play_music("menu")
                        
                elif self.game_state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.restart_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.game_state = GameState.MENU
                        self.play_music("menu")
                        self.play_music("menu")
                        
                elif self.game_state == GameState.PLAYING:
                    # Handle typing mode
                    if self.typing_challenge.active:
                        if self.typing_challenge.handle_key(event.key):
                            # Typing complete - teleport to next platform
                            success = self.teleport_to_next_platform()
                            if success:
                                self.play_sound('teleport')  # Different sound for teleport
                            else:
                                # Fallback to regular jump if no platform found
                                self.play_sound('jump')
                    
                    if event.key == pygame.K_ESCAPE:
                        self.game_state = GameState.MENU
                        
    def handle_menu_input(self, key):
        """Handle menu navigation input"""
        if key == pygame.K_UP:
            self.menu_selection = (self.menu_selection - 1) % len(self.menu_options)
        elif key == pygame.K_DOWN:
            self.menu_selection = (self.menu_selection + 1) % len(self.menu_options)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            self.select_menu_option()
        elif key == pygame.K_ESCAPE:
            self.running = False
            
    def handle_mouse_click(self, pos):
        """Handle mouse click events"""
        if self.game_state == GameState.MENU:
            for i, rect in enumerate(self.menu_button_rects):
                if rect.collidepoint(pos):
                    self.menu_selection = i
                    self.select_menu_option()
                    break
                    
        elif self.game_state == GameState.DIFFICULTY_SELECT:
            for i, rect in enumerate(self.difficulty_button_rects):
                if rect.collidepoint(pos):
                    self.difficulty_selection = i
                    self.select_difficulty()
                    break
                    
        elif self.game_state == GameState.SETTINGS:
            for i, rect in enumerate(self.settings_button_rects):
                if rect.collidepoint(pos):
                    self.settings_selection = i
                    self.select_settings_option()
                    break
                    
        elif self.game_state == GameState.INSTRUCTIONS:
            # Click anywhere to return to menu
            self.game_state = GameState.MENU
            self.play_music("menu")
            
        elif self.game_state == GameState.GAME_OVER:
            # Check for button clicks
            for i, rect in enumerate(self.game_over_button_rects):
                if rect.collidepoint(pos):
                    if i == 0:  # Restart Game button
                        self.restart_game()
                    elif i == 1:  # Back to Menu button
                        self.game_state = GameState.MENU
                        self.play_music("menu")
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
                    
        elif self.game_state == GameState.DIFFICULTY_SELECT:
            for i, rect in enumerate(self.difficulty_button_rects):
                if rect.collidepoint(pos):
                    self.difficulty_selection = i
                    cursor_over_button = True
                    break
                    
        elif self.game_state == GameState.SETTINGS:
            for i, rect in enumerate(self.settings_button_rects):
                if rect.collidepoint(pos):
                    self.settings_selection = i
                    cursor_over_button = True
                    break
        
        # Change cursor to hand when over buttons
        if cursor_over_button:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
            
    def select_menu_option(self):
        """Handle menu option selection"""
        if self.menu_selection == 0:  # Start Normal Mode
            self.game_mode = GameMode.NORMAL
            self.start_game()
        elif self.menu_selection == 1:  # Start Typing Mode
            self.game_mode = GameMode.TYPING
            self.game_state = GameState.DIFFICULTY_SELECT
        elif self.menu_selection == 2:  # Instructions
            self.game_state = GameState.INSTRUCTIONS
        elif self.menu_selection == 3:  # Settings
            self.game_state = GameState.SETTINGS
        elif self.menu_selection == 4:  # Quit
            self.running = False
            
    def handle_difficulty_input(self, key):
        """Handle difficulty selection input"""
        if key == pygame.K_UP:
            self.difficulty_selection = (self.difficulty_selection - 1) % len(self.difficulty_options)
        elif key == pygame.K_DOWN:
            self.difficulty_selection = (self.difficulty_selection + 1) % len(self.difficulty_options)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            self.select_difficulty()
        elif key == pygame.K_ESCAPE:
            self.game_state = GameState.MENU
            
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
        
    def handle_settings_input(self, key):
        """Handle settings navigation input"""
        if key == pygame.K_UP:
            self.settings_selection = (self.settings_selection - 1) % len(self.settings_options)
        elif key == pygame.K_DOWN:
            self.settings_selection = (self.settings_selection + 1) % len(self.settings_options)
        elif key == pygame.K_LEFT:
            self.adjust_setting(-1)
        elif key == pygame.K_RIGHT:
            self.adjust_setting(1)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            self.select_settings_option()
        elif key == pygame.K_ESCAPE:
            self.game_state = GameState.MENU
            
    def adjust_setting(self, direction):
        """Adjust the currently selected setting"""
        if self.settings_selection == 0:  # Music Volume
            self.set_music_volume(self.music_volume + direction * 0.1)
        elif self.settings_selection == 1:  # SFX Volume
            self.set_sfx_volume(self.sfx_volume + direction * 0.1)
        elif self.settings_selection == 2:  # Particles
            if direction != 0:
                self.particles_enabled = not self.particles_enabled
                
    def select_settings_option(self):
        """Handle settings option selection"""
        if self.settings_selection == 2:  # Particles toggle
            self.particles_enabled = not self.particles_enabled
        elif self.settings_selection == 3:  # Back to Menu
            self.game_state = GameState.MENU
            
    def start_game(self):
        """Start a new game"""
        self.init_game_objects()
        self.game_state = GameState.PLAYING
        self.play_music("game")
                        
    def check_game_over(self):
        """Check if game is over"""
        if self.doodler and self.doodler.rect.y > SCREEN_HEIGHT + 100:
            self.game_state = GameState.GAME_OVER
            # Check for new high score
            self.new_high_score = self.add_high_score(self.score)
            
    def restart_game(self):
        """Restart the game with current mode"""
        self.start_game()
        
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
        
    def draw(self):
        """Draw everything on screen"""
        if self.game_state == GameState.MENU:
            self.draw_menu()
        elif self.game_state == GameState.DIFFICULTY_SELECT:
            self.draw_difficulty_select()
        elif self.game_state == GameState.INSTRUCTIONS:
            self.draw_instructions()
        elif self.game_state == GameState.SETTINGS:
            self.draw_settings()
        elif self.game_state == GameState.PLAYING:
            self.draw_game()
        elif self.game_state == GameState.GAME_OVER:
            self.draw_game_over()
            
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
        
        # High Scores Box
        high_scores_x = SCREEN_WIDTH - 200
        high_scores_y = 200
        pygame.draw.rect(self.screen, WHITE, (high_scores_x - 10, high_scores_y - 10, 180, 200), border_radius=5)
        pygame.draw.rect(self.screen, BLACK, (high_scores_x - 10, high_scores_y - 10, 180, 200), 2, border_radius=5)
        
        # High Scores Title
        high_score_title = pygame.font.Font(None, 28).render("HIGH SCORES", True, BLACK)
        self.screen.blit(high_score_title, (high_scores_x - 5, high_scores_y - 5))
        
        # Display top 5 scores
        for i, score in enumerate(self.high_scores[:5]):
            score_color = DARK_GREEN if i == 0 else BLACK
            score_text = pygame.font.Font(None, 24).render(f"{i+1}. {score}", True, score_color)
            self.screen.blit(score_text, (high_scores_x, high_scores_y + 25 + i * 25))
        
        if not self.high_scores:
            no_scores_text = pygame.font.Font(None, 20).render("No scores yet!", True, GRAY)
            self.screen.blit(no_scores_text, (high_scores_x, high_scores_y + 25))
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        instruction_text = instruction_font.render("Use UP/DOWN arrows or MOUSE to navigate, ENTER/CLICK to select", True, GRAY)
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 50))
        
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
        
        # Subtitle
        subtitle_text = self.font.render("Typing Mode Difficulty", True, DARK_GREEN)
        self.screen.blit(subtitle_text, (SCREEN_WIDTH // 2 - subtitle_text.get_width() // 2, 160))
        
        # Clear and rebuild button rectangles for mouse interaction
        self.difficulty_button_rects = []
        
        # Difficulty options
        start_y = 220
        for i, option in enumerate(self.difficulty_options):
            color = WHITE if i == self.difficulty_selection else BLACK
            bg_color = DARK_GREEN if i == self.difficulty_selection else None
            
            option_text = self.font.render(option, True, color)
            option_rect = option_text.get_rect()
            option_rect.centerx = SCREEN_WIDTH // 2
            option_rect.y = start_y + i * 60
            
            # Create clickable area (includes description area)
            button_rect = option_rect.inflate(40, 50)  # Larger to include description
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
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 50))
        
    def draw_instructions(self):
        """Draw the instructions screen"""
        self.screen.fill(LIGHT_BLUE)
        
        # Title
        title_font = pygame.font.Font(None, 54)  # Smaller title font
        title_text = title_font.render("INSTRUCTIONS", True, BLACK)
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 30))
        
        # Instructions text
        instructions = [
            "OBJECTIVE:",
            "Guide The Doodler upward across platforms without falling!",
            "",
            "CONTROLS:",
            "• Arrow Keys or WASD - Move left and right",
            "• F11 - Toggle fullscreen mode",
            "• ESC - Return to menu",
            "",
            "PLATFORM TYPES:",
            "• Brown - Static platforms",
            "• Blue - Moving platforms",
            "• Gray - Breakable platforms (disappear after use)",
            "• Brown with Red Spring - Higher jump",
            "• Brown with Orange Jetpack - Super jump",
            "",
            "TYPING MODE DIFFICULTIES:",
            "• Easy: 8 seconds, 3 lives - Perfect for beginners",
            "• Medium: 5 seconds, 2 lives - Balanced challenge", 
            "• Hard: 3 seconds, 1 life - Quick typing required",
            "• Extreme: 2 seconds, 0 lives - No room for error!",
            "",
            "TYPING GAMEPLAY:",
            "Type the displayed words correctly to teleport up!",
            "Lives system gives you second chances (except Extreme).",
            "",
            "Press SPACE or ESC to return to menu"
        ]
        
        instruction_font = pygame.font.Font(None, 28)  # Smaller instruction font
        start_y = 90
        for i, line in enumerate(instructions):
            if line.startswith("•"):
                color = DARK_GREEN
                x_offset = 40
            elif line.endswith(":"):
                color = BLACK
                x_offset = 20
            else:
                color = BLACK
                x_offset = 20
                
            if line:  # Skip empty lines
                text = instruction_font.render(line, True, color)
                self.screen.blit(text, (x_offset, start_y + i * 20))
                
    def draw_settings(self):
        """Draw the settings screen"""
        # Background gradient effect
        for y in range(SCREEN_HEIGHT):
            color_value = int(173 + (y / SCREEN_HEIGHT) * 50)  # Light blue gradient
            color = (color_value, 216, 230)
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # Title
        title_text = self.large_font.render("SETTINGS", True, BLACK)
        title_shadow = self.large_font.render("SETTINGS", True, GRAY)
        self.screen.blit(title_shadow, (SCREEN_WIDTH // 2 - title_text.get_width() // 2 + 3, 103))
        self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))
        
        # Clear and rebuild button rectangles for mouse interaction
        self.settings_button_rects = []
        
        # Settings options
        start_y = 200
        for i, option in enumerate(self.settings_options):
            color = WHITE if i == self.settings_selection else BLACK
            bg_color = DARK_GREEN if i == self.settings_selection else None
            
            # Create setting text with current values
            if i == 0:  # Music Volume
                display_text = f"Music Volume: {int(self.music_volume * 100)}%"
            elif i == 1:  # SFX Volume
                display_text = f"SFX Volume: {int(self.sfx_volume * 100)}%"
            elif i == 2:  # Particles
                display_text = f"Particles: {'ON' if self.particles_enabled else 'OFF'}"
            else:
                display_text = option
            
            option_text = self.font.render(display_text, True, color)
            option_rect = option_text.get_rect()
            option_rect.centerx = SCREEN_WIDTH // 2
            option_rect.y = start_y + i * 70
            
            # Create clickable area
            button_rect = option_rect.inflate(60, 30)
            self.settings_button_rects.append(button_rect)
            
            # Draw selection background with hover effect
            if i == self.settings_selection:
                pygame.draw.rect(self.screen, bg_color, button_rect, border_radius=5)
                # Add a glow effect for selected item
                glow_rect = button_rect.inflate(4, 4)
                pygame.draw.rect(self.screen, (0, 200, 0, 100), glow_rect, 3, border_radius=7)
            
            # Draw subtle border for better visual feedback
            border_color = GRAY if i != self.settings_selection else WHITE
            pygame.draw.rect(self.screen, border_color, button_rect, 2, border_radius=5)
                
            self.screen.blit(option_text, option_rect)
            
            # Add volume bars for volume settings
            if i <= 1:  # Volume settings
                volume = self.music_volume if i == 0 else self.sfx_volume
                bar_width = 200
                bar_height = 10
                bar_x = SCREEN_WIDTH // 2 - bar_width // 2
                bar_y = option_rect.y + 35
                
                # Background bar
                pygame.draw.rect(self.screen, GRAY, (bar_x, bar_y, bar_width, bar_height))
                # Volume bar
                fill_width = int(bar_width * volume)
                if fill_width > 0:
                    pygame.draw.rect(self.screen, GREEN, (bar_x, bar_y, fill_width, bar_height))
                # Border
                pygame.draw.rect(self.screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Instructions
        instruction_font = pygame.font.Font(None, 24)
        instruction_text = instruction_font.render("Use ARROW KEYS to adjust, ENTER/CLICK to toggle, ESC to go back", True, GRAY)
        self.screen.blit(instruction_text, (SCREEN_WIDTH // 2 - instruction_text.get_width() // 2, SCREEN_HEIGHT - 50))
            
    def draw_game(self):
        """Draw the main game"""
        self.screen.fill(LIGHT_BLUE)
        
        # Draw all sprites
        self.all_sprites.draw(self.screen)
        
        # Draw UI
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (10, 10))
        
        if self.game_mode == GameMode.TYPING:
            mode_text = self.font.render(f"Mode: Typing ({self.selected_difficulty.value.title()})", True, BLACK)
            self.screen.blit(mode_text, (10, 50))
            
            # Draw lives indicator
            if self.max_typing_lives > 0:
                lives_text = self.font.render(f"Lives: {self.typing_lives}/{self.max_typing_lives}", True, BLACK)
                self.screen.blit(lives_text, (10, 90))
                
                # Draw heart icons for lives
                for i in range(self.max_typing_lives):
                    x = 160 + (i * 25)  # Moved further right for better spacing
                    y = 95
                    color = RED if i < self.typing_lives else GRAY
                    # Simple heart shape using circles
                    pygame.draw.circle(self.screen, color, (x, y), 8)
                    pygame.draw.circle(self.screen, color, (x + 10, y), 8)
                    pygame.draw.polygon(self.screen, color, [(x - 8, y + 5), (x + 18, y + 5), (x + 5, y + 18)])
            else:
                extreme_text = self.font.render("EXTREME MODE - NO LIVES!", True, RED)
                self.screen.blit(extreme_text, (10, 90))
        else:
            mode_text = self.font.render(f"Mode: {self.game_mode.value.title()}", True, BLACK)
            self.screen.blit(mode_text, (10, 50))
        
        # Draw typing challenge
        if self.typing_challenge.active:
            self.typing_challenge.draw(self.screen)
            
        # Draw teleport effects
        for effect in self.teleport_effects:
            effect.draw(self.screen)
            
        # Draw particle effects
        if self.particles_enabled:
            self.particle_system.draw(self.screen)
            
    def draw_game_over(self):
        """Draw the game over screen"""
        # Draw the game in background (faded)
        self.draw_game()
        
        # Overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(128)
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        if self.new_high_score:
            game_over_text = self.large_font.render("NEW HIGH SCORE!", True, YELLOW)
        else:
            game_over_text = self.large_font.render("Game Over!", True, RED)
        
        final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        
        # Show current high score
        if self.high_scores:
            high_score_text = self.font.render(f"Best: {max(self.high_scores)}", True, YELLOW)
        else:
            high_score_text = self.font.render("First Game!", True, YELLOW)
        
        # Clickable buttons
        self.game_over_button_rects = []
        
        button_width = 200
        button_height = 40
        button_spacing = 20
        
        restart_button_rect = pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, SCREEN_HEIGHT // 2 + 60, button_width, button_height)
        menu_button_rect = pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, SCREEN_HEIGHT // 2 + 110, button_width, button_height)
        
        self.game_over_button_rects = [restart_button_rect, menu_button_rect]
        
        # Draw buttons
        pygame.draw.rect(self.screen, DARK_GREEN, restart_button_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, restart_button_rect, 2, border_radius=5)
        
        pygame.draw.rect(self.screen, GRAY, menu_button_rect, border_radius=5)
        pygame.draw.rect(self.screen, WHITE, menu_button_rect, 2, border_radius=5)
        
        # Button text
        restart_text = self.font.render("Restart Game", True, WHITE)
        menu_text = self.font.render("Back to Menu", True, WHITE)
        
        restart_text_rect = restart_text.get_rect(center=restart_button_rect.center)
        menu_text_rect = menu_text.get_rect(center=menu_button_rect.center)
        
        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(final_score_text, (SCREEN_WIDTH // 2 - final_score_text.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        self.screen.blit(high_score_text, (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, SCREEN_HEIGHT // 2 - 10))
        self.screen.blit(restart_text, restart_text_rect)
        self.screen.blit(menu_text, menu_text_rect)
        
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            
            if self.game_state == GameState.PLAYING:
                # Update game objects
                self.all_sprites.update()
                self.handle_collisions()
                self.handle_typing_challenge()
                self.update_camera()
                self.check_game_over()
                
                # Update visual effects
                self.teleport_effects = [effect for effect in self.teleport_effects if effect.update()]
                self.particle_system.update()
                
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()

def main():
    """Main function to start the game"""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"An error occurred: {e}")
        pygame.quit()

if __name__ == "__main__":
    main()