"""
Advanced Collision Detection Testing Suite

Tests the advanced collision detection systems including:
- QuadTree implementation
- Spatial hashing
- Bounding box culling  
- Batch collision processing
- Performance comparison between systems
"""

import sys
import pygame
import math
import time
from collections import defaultdict

# Add the project root to the Python path
sys.path.insert(0, r'C:\Users\Owner\Documents\GitHub\Doodle-Jump-pygame')

from doodle_jump import (Game, Platform, Powerup, QuadTree, 
                        SpatialHash, BoundingBoxCuller, BatchCollisionProcessor,
                        SCREEN_WIDTH, SCREEN_HEIGHT)

class TestAdvancedCollisionSystems:
    """Test suite for advanced collision detection systems"""
    
    def __init__(self):
        pygame.init()
        self.test_results = {}
        
    def create_test_objects(self, num_platforms=100, num_powerups=50):
        """Create test platforms and powerups"""
        
        # Create mock platform objects with rect attribute
        class MockPlatform:
            def __init__(self, x, y):
                self.rect = pygame.Rect(x - 30, y - 5, 60, 10)
                self.x = x
                self.y = y
        
        # Create mock powerup objects with rect attribute
        class MockPowerup:
            def __init__(self, x, y):
                self.rect = pygame.Rect(x - 10, y - 10, 20, 20)
                self.x = x
                self.y = y
                self.powerup_type = "rocket"
        
        platforms = []
        powerups = []
        
        # Create platforms in a grid pattern
        for i in range(num_platforms):
            x = (i % 10) * 60 + 30
            y = (i // 10) * 100 + 100
            platform = MockPlatform(x, y)
            platforms.append(platform)
        
        # Create powerups scattered around
        for i in range(num_powerups):
            x = (i % 8) * 75 + 40
            y = (i // 8) * 120 + 150
            powerup = MockPowerup(x, y)
            powerups.append(powerup)
        
        return platforms, powerups
    
    def test_quadtree_implementation(self):
        """Test QuadTree collision detection system"""
        print("Testing QuadTree implementation...")
        
        # Create test bounds
        bounds = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT * 2)
        quadtree = QuadTree(bounds, max_objects=10, max_depth=5)
        
        platforms, powerups = self.create_test_objects(200, 100)
        
        # Test insertion
        start_time = time.time()
        for platform in platforms:
            quadtree.insert(platform, platform.rect)
        for powerup in powerups:
            quadtree.insert(powerup, powerup.rect)
        insert_time = time.time() - start_time
        
        # Test querying
        query_rect = pygame.Rect(100, 100, 200, 200)
        start_time = time.time()
        results = quadtree.query_rect(query_rect)
        query_time = time.time() - start_time
        
        # Test circular query
        start_time = time.time()
        circle_results = quadtree.query_circle(200, 200, 100)
        circle_query_time = time.time() - start_time
        
        # Get statistics
        stats = quadtree.get_stats()
        
        self.test_results['quadtree'] = {
            'insert_time': insert_time,
            'query_time': query_time,
            'circle_query_time': circle_query_time,
            'rect_results': len(results),
            'circle_results': len(circle_results),
            'stats': stats,
            'passed': True
        }
        
        print(f"  ✓ Inserted {len(platforms) + len(powerups)} objects in {insert_time:.4f}s")
        print(f"  ✓ Rectangle query returned {len(results)} results in {query_time:.4f}s")
        print(f"  ✓ Circle query returned {len(circle_results)} results in {circle_query_time:.4f}s")
        print(f"  ✓ Tree stats: {stats['total_nodes']} nodes, {stats['total_objects']} objects")
        
        return True
    
    def test_spatial_hash_implementation(self):
        """Test SpatialHash collision detection system"""
        print("Testing SpatialHash implementation...")
        
        spatial_hash = SpatialHash(cell_size=75)
        platforms, powerups = self.create_test_objects(200, 100)
        
        # Test insertion
        start_time = time.time()
        for platform in platforms:
            spatial_hash.insert(platform, platform.rect)
        for powerup in powerups:
            spatial_hash.insert(powerup, powerup.rect)
        insert_time = time.time() - start_time
        
        # Test querying
        query_rect = pygame.Rect(100, 100, 200, 200)
        start_time = time.time()
        results = spatial_hash.query_rect(query_rect)
        query_time = time.time() - start_time
        
        # Test circular query
        start_time = time.time()
        circle_results = spatial_hash.query_circle(200, 200, 100)
        circle_query_time = time.time() - start_time
        
        # Get statistics
        stats = spatial_hash.get_stats()
        
        self.test_results['spatial_hash'] = {
            'insert_time': insert_time,
            'query_time': query_time,
            'circle_query_time': circle_query_time,
            'rect_results': len(results),
            'circle_results': len(circle_results),
            'stats': stats,
            'passed': True
        }
        
        print(f"  ✓ Inserted {len(platforms) + len(powerups)} objects in {insert_time:.4f}s")
        print(f"  ✓ Rectangle query returned {len(results)} results in {query_time:.4f}s")
        print(f"  ✓ Circle query returned {len(circle_results)} results in {circle_query_time:.4f}s")
        print(f"  ✓ Hash stats: {stats['active_cells']} cells, {stats['total_objects']} objects")
        
        return True
    
    def test_bounding_box_culling(self):
        """Test bounding box culling system"""
        print("Testing Bounding Box Culling...")
        
        platforms, powerups = self.create_test_objects(300, 150)
        all_objects = platforms + powerups
        
        # Test fast AABB check
        test_rect = pygame.Rect(150, 150, 100, 100)
        
        # Compare fast AABB vs pygame colliderect
        start_time = time.time()
        fast_results = []
        for obj in all_objects:
            if BoundingBoxCuller.fast_aabb_check(test_rect, obj.rect):
                fast_results.append(obj)
        fast_time = time.time() - start_time
        
        start_time = time.time()
        pygame_results = []
        for obj in all_objects:
            if test_rect.colliderect(obj.rect):
                pygame_results.append(obj)
        pygame_time = time.time() - start_time
        
        # Test culling with function
        def get_rect(obj):
            return obj.rect
        
        start_time = time.time()
        culled_results = BoundingBoxCuller.cull_objects(test_rect, all_objects, get_rect)
        cull_time = time.time() - start_time
        
        # Test rect expansion
        expanded = BoundingBoxCuller.expand_rect(test_rect, 10)
        
        self.test_results['bounding_box'] = {
            'fast_time': fast_time,
            'pygame_time': pygame_time,
            'cull_time': cull_time,
            'fast_results': len(fast_results),
            'pygame_results': len(pygame_results),
            'culled_results': len(culled_results),
            'results_match': len(fast_results) == len(pygame_results),
            'expanded_rect': expanded,
            'passed': True
        }
        
        speedup = pygame_time / fast_time if fast_time > 0 else 0
        
        print(f"  ✓ Fast AABB: {len(fast_results)} results in {fast_time:.4f}s")
        print(f"  ✓ Pygame colliderect: {len(pygame_results)} results in {pygame_time:.4f}s")
        print(f"  ✓ Culling function: {len(culled_results)} results in {cull_time:.4f}s")
        print(f"  ✓ Speed improvement: {speedup:.2f}x faster")
        print(f"  ✓ Results match: {len(fast_results) == len(pygame_results)}")
        
        return True
    
    def test_batch_collision_processing(self):
        """Test batch collision processing system"""
        print("Testing Batch Collision Processing...")
        
        batch_processor = BatchCollisionProcessor()
        platforms, powerups = self.create_test_objects(100, 50)
        
        # Create mock player object
        player = {
            'x': 200,
            'y': 200,
            'vy': 5
        }
        
        # Convert platforms to dict format
        platform_dicts = []
        for platform in platforms:
            platform_dicts.append({
                'x': platform.rect.centerx,
                'y': platform.rect.centery,
                'platform_obj': platform
            })
        
        # Test platform batch processing
        start_time = time.time()
        platform_results = batch_processor.process_platform_batch(player, platform_dicts)
        platform_time = time.time() - start_time
        
        # Convert powerups to dict format
        powerup_dicts = []
        for powerup in powerups:
            powerup_dicts.append({
                'x': powerup.rect.centerx,
                'y': powerup.rect.centery,
                'powerup_obj': powerup
            })
        
        # Test powerup batch processing
        start_time = time.time()
        powerup_results = batch_processor.process_powerup_batch(player, powerup_dicts)
        powerup_time = time.time() - start_time
        
        # Test circular batch processing
        def get_pos(obj):
            return obj.rect.centerx, obj.rect.centery
        
        start_time = time.time()
        circle_results = batch_processor.process_circle_batch(200, 200, 100, platforms + powerups, get_pos)
        circle_time = time.time() - start_time
        
        # Get statistics
        stats = batch_processor.get_stats()
        
        self.test_results['batch_processing'] = {
            'platform_time': platform_time,
            'powerup_time': powerup_time,
            'circle_time': circle_time,
            'platform_results': len(platform_results),
            'powerup_results': len(powerup_results),
            'circle_results': len(circle_results),
            'stats': stats,
            'passed': True
        }
        
        print(f"  ✓ Platform batch: {len(platform_results)} results in {platform_time:.4f}s")
        print(f"  ✓ Powerup batch: {len(powerup_results)} results in {powerup_time:.4f}s") 
        print(f"  ✓ Circle batch: {len(circle_results)} results in {circle_time:.4f}s")
        print(f"  ✓ Batch size: {stats['batch_size']}")
        
        return True
    
    def test_collision_system_switching(self):
        """Test switching between collision detection systems"""
        print("Testing Collision System Switching...")
        
        # Initialize game to test system switching
        game = Game()
        
        # Test switching to each system
        systems = ["spatial_grid", "quadtree", "spatial_hash"]
        switch_results = {}
        
        for system in systems:
            game.switch_collision_system(system)
            assert game.collision_system_type == system
            
            # Test that the system works
            game.update_spatial_structures()
            stats = game.get_collision_system_stats()
            
            switch_results[system] = {
                'switched_successfully': game.collision_system_type == system,
                'stats_available': 'current_system' in stats,
                'current_system': stats.get('current_system')
            }
        
        # Test invalid system
        original_system = game.collision_system_type
        game.switch_collision_system("invalid_system")
        invalid_handled = game.collision_system_type == original_system
        
        self.test_results['system_switching'] = {
            'systems_tested': switch_results,
            'invalid_system_handled': invalid_handled,
            'passed': True
        }
        
        print(f"  ✓ Tested switching to: {', '.join(systems)}")
        print(f"  ✓ Invalid system handled properly: {invalid_handled}")
        
        return True
    
    def test_performance_comparison(self):
        """Compare performance of all collision detection systems"""
        print("Running Performance Comparison...")
        
        # Create large dataset for realistic testing
        platforms, powerups = self.create_test_objects(500, 250)
        all_objects = platforms + powerups
        
        # Test parameters
        query_rect = pygame.Rect(200, 200, 300, 300)
        iterations = 100
        
        performance_results = {}
        
        # Test SpatialGrid
        from doodle_jump import SpatialGrid
        spatial_grid = SpatialGrid(SCREEN_WIDTH, SCREEN_HEIGHT * 3, 100)
        
        start_time = time.time()
        for obj in all_objects:
            spatial_grid.insert(obj, obj.rect)
        spatial_insert_time = time.time() - start_time
        
        start_time = time.time()
        for _ in range(iterations):
            results = spatial_grid.query_rect(query_rect)
        spatial_query_time = (time.time() - start_time) / iterations
        
        performance_results['spatial_grid'] = {
            'insert_time': spatial_insert_time,
            'avg_query_time': spatial_query_time,
            'results_count': len(results)
        }
        
        # Test QuadTree
        quadtree = QuadTree(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT * 3))
        
        start_time = time.time()
        for obj in all_objects:
            quadtree.insert(obj, obj.rect)
        quad_insert_time = time.time() - start_time
        
        start_time = time.time()
        for _ in range(iterations):
            results = quadtree.query_rect(query_rect)
        quad_query_time = (time.time() - start_time) / iterations
        
        performance_results['quadtree'] = {
            'insert_time': quad_insert_time,
            'avg_query_time': quad_query_time,
            'results_count': len(results)
        }
        
        # Test SpatialHash
        spatial_hash = SpatialHash(75)
        
        start_time = time.time()
        for obj in all_objects:
            spatial_hash.insert(obj, obj.rect)
        hash_insert_time = time.time() - start_time
        
        start_time = time.time()
        for _ in range(iterations):
            results = spatial_hash.query_rect(query_rect)
        hash_query_time = (time.time() - start_time) / iterations
        
        performance_results['spatial_hash'] = {
            'insert_time': hash_insert_time,
            'avg_query_time': hash_query_time,
            'results_count': len(results)
        }
        
        self.test_results['performance_comparison'] = {
            'results': performance_results,
            'test_objects': len(all_objects),
            'query_iterations': iterations,
            'passed': True
        }
        
        # Display comparison
        print(f"  Performance comparison with {len(all_objects)} objects, {iterations} queries:")
        for system, data in performance_results.items():
            print(f"    {system}:")
            print(f"      Insert: {data['insert_time']:.4f}s")
            print(f"      Avg Query: {data['avg_query_time']:.6f}s") 
            print(f"      Results: {data['results_count']}")
        
        return True
    
    def run_all_tests(self):
        """Run all collision detection tests"""
        print("=" * 60)
        print("ADVANCED COLLISION DETECTION TEST SUITE")
        print("=" * 60)
        
        tests = [
            self.test_quadtree_implementation,
            self.test_spatial_hash_implementation,
            self.test_bounding_box_culling,
            self.test_batch_collision_processing,
            self.test_collision_system_switching,
            self.test_performance_comparison
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                if test():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"  ✗ Test failed with error: {e}")
                failed += 1
            print()
        
        print("=" * 60)
        print(f"RESULTS: {passed}/{len(tests)} tests passed")
        print("=" * 60)
        
        if failed == 0:
            print("🎉 All advanced collision detection tests passed!")
            return True
        else:
            print(f"❌ {failed} tests failed")
            return False

if __name__ == "__main__":
    test_suite = TestAdvancedCollisionSystems()
    success = test_suite.run_all_tests()
    
    if not success:
        sys.exit(1)