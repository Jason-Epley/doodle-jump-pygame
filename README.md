# Doodle Jump - Pygame Implementation
## Capstone Project Phase 2

A vertical platformer where you guide the Doodler upward across an endless series of platforms without falling.

## Features

### Core Gameplay

- Physics-based movement with gravity and jumping
- Left-right movement with optional screen wrap
- Scoring based on how high you climb
- Intelligent platform path generation ensures reachable jumps
- Fullscreen mode support (press F11)

### Platform Types

- Brown — Static platforms
- Blue — Moving platforms
- Purple — Portal platforms (teleport to a paired platform)
- Pink — Disappearing platforms (vanish after 2–3 seconds)
- Brown with Red Spring — Higher jump
- Brown with Orange Jetpack — Super jump

### Power-ups

- 🚀 Rocket — Super high boost with trail effect
- 🧲 Magnet — Attracts you to nearby platforms
- 🛡️ Shield — Protects from one fall
- ⏰ Time Slow — Slows typing timer (typing mode only)

### Game Modes

- Normal Mode — Classic jumping gameplay
- Typing Mode — Type words to auto-teleport to the next platform
  - Multiple difficulties:
    - 🟢 Easy: 8-second timer, 3 extra lives
    - 🟡 Medium: 5-second timer, 2 extra lives
    - 🟠 Hard: 3-second timer, 1 extra life
    - 🔴 Extreme: 2-second timer, 0 extra lives
  - Lives system (except Extreme)
  - Visual timer bar (green → yellow → red)
  - Freeze on platform until word is typed or timer expires

## Controls

### Main Menu

- Up/Down Arrow Keys — Navigate menu options
- Mouse — Hover to highlight, click to select
- Enter or Space — Select option
- Escape — Quit game

### Difficulty Selection (Typing Mode)

- Up/Down Arrow Keys — Navigate difficulty options
- Mouse — Hover to highlight, click to select
- Enter or Space — Select difficulty
- Escape — Return to main menu

### In Game

- Arrow Keys or WASD — Move left and right
- P — Pause/Unpause (Normal mode)
- ESC — Pause/Unpause (Typing mode) or return to menu
- F11 — Toggle fullscreen

### Game Over Screen

- Space or Mouse Click — Restart with same mode
- Escape — Return to main menu

### Instructions Screen

- Space or Escape — Return to main menu

## Installation and Setup

- Make sure you have Python 3.8+ installed
- Install Pygame:

```bash
pip install pygame
```

- Run the game:

```bash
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

- `jump.wav` — Jump sound ("small jump for videogames" by simoneyoh3998 — [freesound](https://freesound.org/s/500675/) — CC0)
- `spring.wav` — Spring power-up (MGF_BB_HIT_25.wav by MGFaudio — [freesound](https://freesound.org/s/634374/) — Attribution 4.0)
- `jetpack.wav` — Jetpack power-up (Jetpack Loop by jacksonacademyashmore — [freesound](https://freesound.org/s/402816/) — CC0)
- `break.wav` — Disappearing platform vanish (Crunch by JoMungus — [freesound](https://freesound.org/s/717619/) — CC0)
- `rocket.wav` — Rocket power-up
- `magnet.wav` — Magnet power-up
- `shield.wav` — Shield power-up
- `time_slow.wav` — Time slow power-up
- `teleport.wav` — Portal teleport
- `powerup_collect.wav` — General power-up collection
- `pause.wav` — Pause
- `unpause.wav` — Unpause
- `typing_start.wav` — Typing challenge start
- `typing_correct.wav` — Correct letter typed
- `typing_wrong.wav` — Wrong letter typed
- `typing_complete.wav` — Word completed
- `bgm.wav` — Background music (Retro arcade music #3 by BloodPixelHero — [freesound](https://freesound.org/s/607942/) — Attribution 4.0)

The game runs without sound files, but they enhance the experience!

## Gameplay Tips

1. Momentum is key — Position yourself for the next platform
2. Look for power-ups — Springs and jetpacks help reach higher platforms
3. Portal platforms — Purple platforms teleport you to their pair
4. Disappearing platforms — Pink platforms flash before vanishing in 2–3 seconds
5. In Typing Mode — Type the word in time to teleport upward
6. Watch the timer — Green → Yellow → Red for urgency
7. Use lives wisely — Missed attempts consume lives (not Extreme)
8. Type quickly but accurately — Wrong letters slow you down
9. Teleportation bonus — Successful words teleport you with particle effects
10. Heart indicators — Lives shown at top-left
11. Don’t fall — Falling below the screen ends the run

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
✅ Platform variations (static, moving, portal, disappearing)  
✅ Power-ups (springs, jetpacks, rocket, magnet, shield, time slow)  
✅ Sound effects integration  
✅ Typing challenge mode for WPM practice  
✅ Procedural platform generation  
✅ Collision detection using Pygame sprites  
✅ Game over and restart functionality  
✅ Customizable color palettes and settings  
✅ Pause menu with clickable buttons  
✅ Statistics tracking and high scores  
✅ Multiple typing difficulties  

Enjoy playing Doodle Jump and improving your typing skills!
