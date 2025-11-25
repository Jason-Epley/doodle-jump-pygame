# Doodle Jump (Pygame) Requirements Specification

## 1. Overview
A vertical platformer implemented in Python with Pygame. Player controls the Doodler ascending an endless sequence of platforms, avoiding falls and leveraging special platforms and power-ups. Includes Normal and Typing game modes, multiple typing difficulties, statistics tracking, high scores, color customization, and a pause/instructions interface.

## 2. In-Scope
- Core jumping gameplay with gravity and lateral movement
- Procedural platform path generation (reachability guarantee)
- Special platform types (Portal, Disappearing, Spring, Jetpack, Moving, Static)
- Power-ups (Rocket, Magnet, Shield, Time Slow / typing mode only)
- Typing Mode with timed word challenges and difficulty tiers
- Statistics & high score persistence (JSON files)
- Pause menu & instructions screen
- Color palette customization & fullscreen toggle
- Particle and sound effects system (non-blocking)

## 3. Out-of-Scope / Explicit Exclusions
- Removed platform types: Ice, Breakable, Conveyor (must not spawn or appear in UI)
- Online multiplayer, networking, leaderboards
- Mobile/touch input handling
- Complex physics (no rotations, slopes, friction modeling beyond current needs)

## 4. Functional Requirements
### 4.1 Player Movement
FR-01: Player can move left/right via Arrow Keys or WASD.
FR-02: Horizontal wrap (or bounded) behavior must keep play continuous without dead-ends.
FR-03: Jump initiated automatically via platform collisions (classic Doodle Jump style).

### 4.2 Physics
FR-10: Gravity applied each frame to vertical velocity.
FR-11: Collision with platform top resets vertical velocity to jump power (modified by platform type/power-up).

### 4.3 Platforms
FR-20: Platform generation ensures every newly introduced platform is reachable from previous path nodes.
FR-21: Moving platforms update horizontal position and reverse at screen edges.
FR-22: Portal platforms teleport player to their paired portal (pairing deterministic or indexed).
FR-23: Disappearing platforms start a timer on creation and vanish after 2–3 seconds (warning visual flash) triggering break sound & particles.
FR-24: Spring platforms grant a higher jump multiplier when landed upon.
FR-25: Jetpack platforms grant a “super jump” multiplier.
FR-26: No Ice, Breakable, or Conveyor platforms appear (selection logic excludes them globally).

### 4.4 Power-Ups
FR-30: Rocket applies a high upward velocity + visual trail.
FR-31: Magnet gently attracts player toward nearest platform (within defined radius).
FR-32: Shield absorbs one fall or interaction that would otherwise cause death (removed after use).
FR-33: Time Slow reduces typing mode timer decrement rate for a duration.
FR-34: Power-up collection triggers sound and optional particle effect.

### 4.5 Typing Mode
FR-40: When active, player “freezes” on current platform until word typed or timer expires.
FR-41: Difficulty presets: Easy (8s/3 lives), Medium (5s/2 lives), Hard (3s/1 life), Extreme (2s/0 lives).
FR-42: Timer displayed with color-coded urgency (Green → Yellow → Red).
FR-43: Correct typing teleports player directly to next platform above with particle effect.
FR-44: Lives decrement on failed attempt (except Extreme which has no lives).
FR-45: ESC pauses/unpauses typing challenge; SPACE/ESC returns to menu in instructions screen.

### 4.6 Menus & UI
FR-50: Main menu navigable by keyboard (Up/Down, Enter/Space) and mouse (hover/click).
FR-51: Difficulty selection menu accessible when choosing Typing Mode.
FR-52: Pause menu accessible by P (Normal) / ESC (Typing) showing resume & menu options.
FR-53: Instructions screen renders two-column concise overview including platform icons.
FR-54: Color palette preview and customization accessible (persisted locally).
FR-55: High scores and statistics accessible from UI (if provided by menu entries).

### 4.7 Persistence
FR-60: High scores stored in `high_scores.json` updated at game-over if current score exceeds previous.
FR-61: Statistics (games played per mode, highest score, power-ups collected, etc.) stored in `statistics.json` updated at end of each game.
FR-62: Settings (colors, toggles) stored in `settings.json` (or equivalent) and loaded on start.

### 4.8 Audio / Visual Effects
FR-70: Each significant event (jump, power-up, teleport, disappear) triggers associated sound if enabled.
FR-71: Particle effects (spring, jetpack, portal, disappearing vanish, break effect repurposed) respect performance toggles.
FR-72: Game runs without sound files; missing assets skipped gracefully.

### 4.9 Game Flow
FR-80: Game over triggers when player falls below visible bounds.
FR-81: Game over screen allows restart (Space/Click) or return to menu (Escape).
FR-82: Camera follows player upward smoothly without imposing artificial vertical caps.
FR-83: Off-screen platform cleanup reclaims objects after buffer threshold.

## 5. Non-Functional Requirements
NFR-01: Maintain ≥60 FPS on typical mid-range hardware (no excessive per-frame allocations).
NFR-02: Platform generation must not produce unreachable gaps (validated via diagnostic scripts).
NFR-03: Memory usage stable (reuse sprites / pooling where available).
NFR-04: Graceful degradation when optional assets (sounds, fonts) missing (no crashes).
NFR-05: Code organized for readability: main game loop separated from managers (state, config, asset, platform).
NFR-06: Input responsive (latency < 1 frame delay for movement and typing capture).
NFR-07: Settings and statistics load/save operations are atomic (avoid corruption on crash).
NFR-08: No blocking I/O during active gameplay loop (persistence deferred or lightweight).
NFR-09: Typing mode timers accurate within ±50 ms drift per word challenge.
NFR-10: Portal teleport executes within same frame as collision (no partial states).

## 6. Data Structures / Files
- `high_scores.json`: { "highest_score": int, ... }
- `statistics.json`: cumulative counters (games per mode, jumps, powerups, streaks).
- `settings.json`: user preferences (colors, particles_enabled, fullscreen, audio toggles).

## 7. Platform Selection Logic Constraints
- Height-based weighting favors variety early (Static, Moving, Spring, Jetpack, Portal, Disappearing).
- Removed types excluded from all weight tables.
- Emergency generation uses same selection function as normal path generation.
- Disappearing platforms assigned a random lifetime (2–3 seconds inclusive) on creation.

## 8. Error Handling & Edge Cases
- Missing JSON files: create defaults.
- Corrupt JSON: fallback to defaults and log (print) warning.
- Teleport target invalid (portal pair removed): skip teleport gracefully.
- Shield consumed just before landing on disappearing platform: treat landing normally.
- Typing mode word list exhausted (unlikely): regenerate or recycle.

## 9. Performance / Optimization Guidelines
- Minimize per-frame surface creation; reuse surfaces for platform previews & icons.
- Use sprite groups for collision checks; avoid O(n^2) scans.
- Pool platform objects when possible (return to pool after off-screen cleanup).
- Limit particle counts; configurable toggle for disabling.

## 10. UX / Accessibility Considerations
- Clear color contrast for timer states.
- Icons next to platform descriptions in instructions for quick visual mapping.
- Reduced text density (two-column layout) to avoid scrolling.
- Optional fullscreen toggle for varying resolutions.

## 11. Testing Requirements
- Distribution tests confirm presence of all allowed platform types within early height ranges.
- Teleport integrity tests validate correct arrival coordinates and collision state reset.
- Typing mode timing tests ensure teleport vs fall behavior matches difficulty rules.
- Platform reachability diagnostics ensure no impossible gaps across sampled seeds.

## 12. Future Enhancements (Not Yet Requirements)
- Optional daily challenge seed.
- Replay / ghost recording.
- Additional platform types (only if reintroduced intentionally).
- Dynamic difficulty scaling in typing mode.

## 13. Traceability Quick Map (Feature → Requirement IDs)
- Moving/Static Platforms: FR-20, FR-21
- Portal: FR-22
- Disappearing: FR-23
- Spring: FR-24
- Jetpack: FR-25
- Power-Ups: FR-30–FR-34
- Typing Mode: FR-40–FR-45
- Menus/UI: FR-50–FR-55
- Persistence: FR-60–FR-62
- Audio/Particles: FR-70–FR-72
- Flow/Camera/Cleanup: FR-80–FR-83

## 14. Acceptance Criteria Summary
- Game runs and player can ascend without encountering unreachable platform sequences (FR-20 pass).
- All listed platform & power-up behaviors observable within a typical 5-minute session.
- Typing Mode difficulty timers and lives match specification for each tier.
- Removed platforms never appear in generation or instructions.
- Disappearing platform triggers break sound and particle on vanish.
- Statistics increment correctly after game sessions and persist across restart.

---
Version: 1.0
Date: 2025-11-24
Maintainer: (YOUR_USERNAME)
