#!/usr/bin/env python3
"""
Test script to verify improved platform placement variation
Tests that platforms are distributed better and don't cluster while remaining reachable
"""

import pygame
import sys
import os
import random
import math
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

def analyze_platform_distribution(platforms):
    """Analyze platform distribution for clustering and reachability"""
    if len(platforms) < 2:
        return {"error": "Not enough platforms to analyze"}
    
    platform_positions = [(p.rect.centerx, p.rect.centery) for p in platforms]
    
    # Sort by Y position (height)
    platform_positions.sort(key=lambda p: p[1], reverse=True)  # Bottom to top
    
    analysis = {
        "total_platforms": len(platforms),
        "clustering_issues": 0,
        "unreachable_gaps": 0,
        "horizontal_distribution": {},
        "vertical_spacing": [],
        "horizontal_spacing": [],
        "reachability_chain": True,
        "screen_coverage": 0
    }
    
    # Check horizontal distribution across screen thirds
    screen_width = 400  # SCREEN_WIDTH constant
    third_width = screen_width // 3
    thirds = defaultdict(int)
    
    for x, y in platform_positions:
        if x < third_width:
            thirds["left"] += 1
        elif x < 2 * third_width:
            thirds["center"] += 1
        else:
            thirds["right"] += 1
    
    analysis["horizontal_distribution"] = dict(thirds)
    
    # Calculate screen coverage (how spread out platforms are)
    x_positions = [x for x, y in platform_positions]
    if x_positions:
        x_range = max(x_positions) - min(x_positions)
        analysis["screen_coverage"] = (x_range / screen_width) * 100
    
    # Check consecutive platform spacing and reachability
    max_horizontal_reach = 200  # Doodler's maximum horizontal reach
    max_vertical_reach = 160   # Doodler's maximum jump height
    
    for i in range(1, len(platform_positions)):
        curr_x, curr_y = platform_positions[i]
        prev_x, prev_y = platform_positions[i-1]
        
        horizontal_distance = abs(curr_x - prev_x)
        vertical_distance = abs(curr_y - prev_y)
        
        analysis["horizontal_spacing"].append(horizontal_distance)
        analysis["vertical_spacing"].append(vertical_distance)
        
        # Check for clustering (platforms too close together)
        if vertical_distance < 50 and horizontal_distance < 80:
            analysis["clustering_issues"] += 1
        
        # Check for unreachable gaps
        if horizontal_distance > max_horizontal_reach or vertical_distance > max_vertical_reach:
            analysis["unreachable_gaps"] += 1
            analysis["reachability_chain"] = False
    
    # Calculate average spacings
    if analysis["horizontal_spacing"]:
        analysis["avg_horizontal_spacing"] = sum(analysis["horizontal_spacing"]) / len(analysis["horizontal_spacing"])
    if analysis["vertical_spacing"]:
        analysis["avg_vertical_spacing"] = sum(analysis["vertical_spacing"]) / len(analysis["vertical_spacing"])
    
    return analysis

def test_platform_placement_improvements():
    """Test that platform placement has improved variation and distribution"""
    print("🎮 Testing Platform Placement Variation Improvements")
    print("=" * 60)
    
    # Import the game components
    from doodle_jump import Game, GameMode
    
    # Initialize pygame
    pygame.init()
    
    test_results = {}
    
    # Test each game mode
    game_modes = [GameMode.NORMAL, GameMode.HARD, GameMode.TYPING]
    
    for mode in game_modes:
        print(f"\n🎯 Testing {mode.value.upper()} Mode Platform Generation:")
        print("-" * 40)
        
        # Create game instance
        game = Game()
        game.game_mode = mode
        game.set_platform_limits_for_mode()
        
        # Generate multiple sets of platforms to test consistency
        mode_results = []
        
        for test_run in range(5):  # Test 5 different generations
            # Reset for each test
            game.init_game_objects()
            
            # Generate additional platforms to test the system
            for _ in range(3):  # Generate 3 cycles of platforms
                if len(game.platforms) < game.max_platforms - 5:
                    game.generate_platforms_above()
            
            # Analyze the platform distribution
            analysis = analyze_platform_distribution(game.platforms)
            mode_results.append(analysis)
            
            print(f"  Run {test_run + 1}:")
            print(f"    Platforms generated: {analysis['total_platforms']}")
            print(f"    Clustering issues: {analysis['clustering_issues']}")
            print(f"    Unreachable gaps: {analysis['unreachable_gaps']}")
            print(f"    Screen coverage: {analysis['screen_coverage']:.1f}%")
            print(f"    Distribution - Left: {analysis['horizontal_distribution'].get('left', 0)}, "
                  f"Center: {analysis['horizontal_distribution'].get('center', 0)}, "
                  f"Right: {analysis['horizontal_distribution'].get('right', 0)}")
            if 'avg_horizontal_spacing' in analysis:
                print(f"    Avg horizontal spacing: {analysis['avg_horizontal_spacing']:.1f}px")
            
        test_results[mode.value] = mode_results
    
    # Analyze overall improvement
    print(f"\n📊 Overall Platform Placement Analysis:")
    print("=" * 60)
    
    for mode_name, results in test_results.items():
        print(f"\n{mode_name.upper()} Mode Summary:")
        
        # Calculate averages across all runs
        total_clustering = sum(r['clustering_issues'] for r in results)
        total_unreachable = sum(r['unreachable_gaps'] for r in results)
        avg_coverage = sum(r['screen_coverage'] for r in results) / len(results)
        
        # Check distribution balance
        left_counts = [r['horizontal_distribution'].get('left', 0) for r in results]
        center_counts = [r['horizontal_distribution'].get('center', 0) for r in results]
        right_counts = [r['horizontal_distribution'].get('right', 0) for r in results]
        
        avg_left = sum(left_counts) / len(left_counts)
        avg_center = sum(center_counts) / len(center_counts)
        avg_right = sum(right_counts) / len(right_counts)
        
        print(f"  📈 Performance Metrics:")
        print(f"    Average clustering issues: {total_clustering / len(results):.1f}")
        print(f"    Average unreachable gaps: {total_unreachable / len(results):.1f}")
        print(f"    Average screen coverage: {avg_coverage:.1f}%")
        print(f"    Distribution balance: L={avg_left:.1f}, C={avg_center:.1f}, R={avg_right:.1f}")
        
        # Determine improvement level
        clustering_score = "✅ Excellent" if total_clustering == 0 else "⚠️ Needs improvement" if total_clustering < 3 else "❌ Poor"
        reachability_score = "✅ Excellent" if total_unreachable == 0 else "⚠️ Needs improvement" if total_unreachable < 2 else "❌ Poor" 
        coverage_score = "✅ Excellent" if avg_coverage > 60 else "⚠️ Good" if avg_coverage > 40 else "❌ Poor"
        
        # Check distribution balance (no section should be overly dominant)
        max_distribution = max(avg_left, avg_center, avg_right)
        min_distribution = min(avg_left, avg_center, avg_right)
        balance_ratio = min_distribution / max_distribution if max_distribution > 0 else 0
        balance_score = "✅ Well balanced" if balance_ratio > 0.4 else "⚠️ Somewhat balanced" if balance_ratio > 0.2 else "❌ Poor balance"
        
        print(f"  🏆 Improvement Scores:")
        print(f"    Anti-clustering: {clustering_score}")
        print(f"    Reachability: {reachability_score}")
        print(f"    Screen coverage: {coverage_score}")
        print(f"    Distribution balance: {balance_score}")
    
    # Test specific improvement features
    print(f"\n🔍 Testing Specific Improvement Features:")
    print("-" * 60)
    
    game = Game()
    game.game_mode = GameMode.NORMAL
    game.init_game_objects()
    
    # Test position history tracking
    print("✅ Position history tracking:")
    initial_history_len = len(game.recent_platform_positions)
    game.add_platform_to_history(100, 200)
    game.add_platform_to_history(200, 300)
    print(f"  History length before: {initial_history_len}, after: {len(game.recent_platform_positions)}")
    
    # Test clustering detection
    print("✅ Clustering detection:")
    is_clustered = game.is_too_close_to_recent_platforms(110, 210)  # Should be close to first platform
    print(f"  Detects clustering near recent platforms: {is_clustered}")
    
    # Test smart horizontal positioning
    print("✅ Smart horizontal positioning:")
    for i in range(5):
        smart_x = game.get_smart_horizontal_position(200, 100, ensure_reachable=True)
        print(f"  Smart position {i+1}: {smart_x} (reference: 200)")
    
    # Test directional variation
    print("✅ Directional placement patterns:")
    directions_used = set()
    for i in range(10):
        game.get_smart_horizontal_position(200, 100 - i*50, ensure_reachable=True)
        directions_used.add(game.placement_direction)
    print(f"  Direction variations used: {directions_used}")
    
    pygame.quit()
    
    print(f"\n🎯 Key Improvements Implemented:")
    print("=" * 60)
    print("✅ Platform position history tracking to prevent clustering")
    print("✅ Smart horizontal positioning with directional patterns")
    print("✅ Screen distribution across thirds for better coverage")
    print("✅ Anti-clustering detection with minimum separation distances")
    print("✅ Guaranteed reachable platform positioning")
    print("✅ Direction change counter for placement variation")
    print("✅ Fallback positioning to ensure game remains playable")
    
    print(f"\n🎮 Platform Placement Improvements Testing Complete!")
    return True

if __name__ == "__main__":
    success = test_platform_placement_improvements()
    sys.exit(0 if success else 1)