# Doodle Jump - Pygame Implementation
## Capstone Project Phase 2

A vertical platformer game where you guide "The Doodler" upward across an endless series of platforms without falling.

## Features

### Core Gameplay
- **Physics-based movement** with gravity and jumping mechanics
- **Left-right movement** with screen wrap-around
- **Scoring system** based on how high you climb
- **Intelligent platform generation** ensures all platforms are reachable
- **Fullscreen mode support** (F11 to toggle)

### Platform Variations
- **Static platforms** (brown) - Standard platforms
- **Moving platforms** (blue) - Platforms that move side to side
- **Breakable platforms** (gray) - Disappear after one use
- **Spring platforms** (brown with red spring) - Give you a higher jump
- **Jetpack platforms** (brown with orange jetpack) - Give you a super jump

### Game Modes
- **Normal Mode** - Standard Doodle Jump gameplay
- **Typing Mode** - Type random words to teleport to the next platform (great for typing practice!)
  - **Multiple Difficulties** - Choose your challenge level:
    - 🟢 **Easy**: 8-second timer, 3 extra lives
    - 🟡 **Medium**: 5-second timer, 2 extra lives  
    - 🟠 **Hard**: 3-second timer, 1 extra life
    - 🔴 **Extreme**: 2-second timer, no extra lives
  - **Lives System** - Get multiple chances on each platform (except Extreme mode)
  - **Visual Timer Bar** - Green → Yellow → Red as time runs out
  - **Freeze Mechanism** - Doodler stays on platform until word is typed or timer expires
  - **Auto-Teleport** - Successfully typing a word teleports you directly to the next platform above

### Controls

#### Main Menu
- **Up/Down Arrow Keys** - Navigate menu options
- **Mouse** - Hover to highlight, click to select
- **Enter** or **Space** - Select menu option
- **Escape** - Quit game

#### Difficulty Selection
- **Up/Down Arrow Keys** - Navigate difficulty options
- **Mouse** - Hover to highlight, click to select
- **Enter** or **Space** - Select difficulty
- **Escape** - Return to main menu

#### In Game
- **Arrow Keys** or **WASD** - Move left and right
- **T** - Toggle between Normal and Typing modes
- **F11** - Toggle fullscreen mode
- **Escape** - Return to main menu

#### Game Over Screen
- **Space** - Restart game with same mode
- **Mouse Click** - Restart game with same mode
- **Escape** - Return to main menu

#### Instructions Screen
- **Space** or **Escape** - Return to main menu
- **Mouse Click** - Return to main menu

## Installation and Setup

1. Make sure you have Python 3.8+ installed
2. Install Pygame:
   ```
   pip install pygame
   ```
3. Run the game:
   ```
   python doodle_jump.py
   ```

## How to Play

1. **Main Menu** - When you start the game, you'll see a main menu with options:
   - Start Normal Mode - Classic Doodle Jump gameplay
   - Start Typing Mode - Choose your difficulty and type words to teleport!
   - Instructions - View detailed game instructions
   - Quit - Exit the game

2. **Difficulty Selection** - When selecting Typing Mode, choose your challenge:
   - **Easy** - Perfect for beginners with plenty of time and lives
   - **Medium** - Balanced challenge good for practice
   - **Hard** - Quick typing required with limited safety net
   - **Extreme** - Lightning fast with no room for error!

3. **Navigation** - Use the Up/Down arrow keys or mouse to navigate, Enter or click to select

4. **Gameplay** - Once in game, use arrow keys or WASD to move left and right

## Sound Effects

- `jump.wav` - Jump sound
      - small jump for videogames by simoneyoh3998 -- https://freesound.org/s/500675/ -- License: Creative Commons 0
- `spring.wav` - Spring power-up sound
      - MGF_BB_HIT_25.wav by MGFaudio -- https://freesound.org/s/634374/ -- License: Attribution 4.0
- `jetpack.wav` - Jetpack power-up sound
      - Jetpack Loop by jacksonacademyashmore -- https://freesound.org/s/402816/ -- License: Creative Commons 0
- `break.wav` - Breaking platform sound
      - Crunch by JoMungus -- https://freesound.org/s/717619/ -- License: Creative Commons 0
- `bgm.wav` - Background music
      - Retro arcade music #3 by BloodPixelHero -- https://freesound.org/s/607942/ -- License: Attribution 4.0





The game will run without sound files, but they enhance the experience!

## Gameplay Tips

1. **Momentum is key** - Use left-right movement to position yourself for the next platform
2. **Look for power-ups** - Springs and jetpacks can help you reach much higher platforms
3. **Be careful with breakable platforms** - They disappear after you land on them
4. **In Typing Mode** - Type the displayed word correctly within the time limit to teleport to the next platform above
5. **Watch the timer** - The color-coded timer bar shows remaining time (Green → Yellow → Red)
6. **Use your lives wisely** - Failed attempts consume lives (except in Extreme mode where you fall immediately)
7. **Type quickly but accurately** - Speed matters, but wrong letters won't help!
8. **Teleportation bonus** - Successfully typing words teleports you directly upward with particle effects!
9. **Heart indicators** - Visual display shows remaining lives in the top-left corner
10. **Don't fall!** - If you fall below the screen, the game is over

## Technical Implementation

This game demonstrates several key programming concepts:
- **Object-oriented design** with classes for different game elements
- **Pygame sprite system** for efficient collision detection and rendering
- **Physics simulation** with gravity, velocity, and collision response
- **Procedural generation** for endless platform creation
- **Event handling** for user input and game state management

## Project Goals Achieved

✅ Basic jumping and gravity physics  
✅ Left-right movement with screen wrap  
✅ Scoring system tracking height climbed  
✅ Platform variations (static, moving, breakable)  
✅ Power-ups (springs, jetpacks)  
✅ Sound effects integration  
✅ Typing challenge mode for WPM practice  
✅ Procedural platform generation  
✅ Collision detection using Pygame sprites  
✅ Game over and restart functionality  

Enjoy playing Doodle Jump and improving your typing skills!