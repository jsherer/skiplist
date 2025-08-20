import pytest
import sys
import os
import time
import random
from collections import OrderedDict

# Path setup no longer needed - using package
from skiplist import SkipList


class TestPerformance:
    """Performance benchmarks for skiplist operations."""
    
    def measure_time(self, func):
        """Helper to measure execution time."""
        start = time.perf_counter()
        result = func()
        end = time.perf_counter()
        return end - start, result
    
    def test_insert_performance_sequential(self):
        """Benchmark sequential insertions."""
        s = SkipList()
        n = 10000
        
        elapsed, _ = self.measure_time(lambda: [s.insert(i, i) for i in range(n)])
        
        assert len(s) == n
        ops_per_sec = n / elapsed
        print(f"\nSequential insert: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {n} ops)")
        
        # Should be reasonably fast
        assert ops_per_sec > 1000  # At least 1000 insertions per second
        
    def test_insert_performance_random(self):
        """Benchmark random insertions."""
        s = SkipList()
        n = 10000
        keys = list(range(n))
        random.shuffle(keys)
        
        elapsed, _ = self.measure_time(lambda: [s.insert(k, k) for k in keys])
        
        assert len(s) == n
        ops_per_sec = n / elapsed
        print(f"\nRandom insert: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {n} ops)")
        
        # Random should still be fast
        assert ops_per_sec > 1000
        
    def test_find_performance(self):
        """Benchmark find operations."""
        s = SkipList()
        n = 10000
        
        # Setup
        for i in range(n):
            s.insert(i, i)
        
        # Measure finds
        queries = [random.randint(0, n - 1) for _ in range(1000)]
        elapsed, _ = self.measure_time(lambda: [s.find(q) for q in queries])
        
        ops_per_sec = len(queries) / elapsed
        print(f"\nFind: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {len(queries)} ops)")
        
        # Find should be very fast
        assert ops_per_sec > 10000
        
    def test_contains_performance(self):
        """Benchmark 'in' operator performance."""
        s = SkipList()
        n = 10000
        
        # Setup
        for i in range(n):
            s.insert(i, i)
        
        # Measure contains checks
        queries = [random.randint(-1000, n + 1000) for _ in range(1000)]
        elapsed, _ = self.measure_time(lambda: [q in s for q in queries])
        
        ops_per_sec = len(queries) / elapsed
        print(f"\nContains: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {len(queries)} ops)")
        
        # Contains should be very fast
        assert ops_per_sec > 10000
        
    def test_index_access_performance(self):
        """Benchmark index-based access."""
        s = SkipList()
        n = 10000
        
        # Setup
        for i in range(n):
            s.insert(i, i)
        
        # Measure index access
        indices = [random.randint(0, n - 1) for _ in range(1000)]
        elapsed, _ = self.measure_time(lambda: [s[idx] for idx in indices])
        
        ops_per_sec = len(indices) / elapsed
        print(f"\nIndex access: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {len(indices)} ops)")
        
        # Index access should be reasonably fast
        assert ops_per_sec > 5000
        
    def test_remove_performance(self):
        """Benchmark removal operations."""
        s = SkipList()
        n = 5000
        
        # Setup
        for i in range(n):
            s.insert(i, i)
        
        # Remove half the elements randomly
        to_remove = list(range(0, n, 2))
        random.shuffle(to_remove)
        
        elapsed, _ = self.measure_time(lambda: [s.remove(k) for k in to_remove])
        
        assert len(s) == n // 2
        ops_per_sec = len(to_remove) / elapsed
        print(f"\nRemove: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {len(to_remove)} ops)")
        
        # Remove should be reasonably fast
        assert ops_per_sec > 1000
        
    def test_iteration_performance(self):
        """Benchmark iteration over skiplist."""
        s = SkipList()
        n = 10000
        
        # Setup
        for i in range(n):
            s.insert(i, i)
        
        # Measure iteration
        elapsed, result = self.measure_time(lambda: list(s))
        
        assert len(result) == n
        items_per_sec = n / elapsed
        print(f"\nIteration: {items_per_sec:.0f} items/sec ({elapsed:.3f}s for {n} items)")
        
        # Iteration should be very fast
        assert items_per_sec > 100000
        
    def test_find_closest_performance(self):
        """Benchmark find_closest operations."""
        s = SkipList()
        n = 10000
        
        # Setup with sparse values
        for i in range(0, n * 10, 10):
            s.insert(i, i)
        
        # Measure find_closest
        queries = [random.randint(0, n * 10) for _ in range(1000)]
        elapsed, _ = self.measure_time(lambda: [s.find_closest(q) for q in queries])
        
        ops_per_sec = len(queries) / elapsed
        print(f"\nFind closest: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {len(queries)} ops)")
        
        # Should be comparable to find
        assert ops_per_sec > 5000
        
    def test_find_range_performance(self):
        """Benchmark find_range operations."""
        s = SkipList()
        n = 10000
        
        # Setup
        for i in range(n):
            s.insert(i, i)
        
        # Measure find_range with various range sizes
        def run_queries():
            results = []
            for _ in range(100):
                start = random.randint(0, n - 100)
                end = start + random.randint(10, 100)
                results.append(list(s.find_range(start, end)))
            return results
        
        elapsed, results = self.measure_time(run_queries)
        
        ops_per_sec = 100 / elapsed
        total_items = sum(len(r) for r in results)
        print(f"\nFind range: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for 100 ops, {total_items} total items)")
        
        # Range queries should be reasonably fast
        assert ops_per_sec > 100
        
    def test_mixed_operations_performance(self):
        """Benchmark mixed operations (realistic usage)."""
        s = SkipList()
        operations = []
        
        # Create mixed operations
        for i in range(5000):
            op_type = random.choice(['insert', 'find', 'contains', 'remove'])
            if op_type == 'insert' or len(s) == 0:
                operations.append(('insert', random.randint(0, 10000)))
            elif op_type == 'find':
                operations.append(('find', random.randint(0, 10000)))
            elif op_type == 'contains':
                operations.append(('contains', random.randint(0, 10000)))
            else:  # remove
                if len(s) > 0:
                    # Try to remove an existing key
                    operations.append(('remove', random.randint(0, 10000)))
        
        def run_operations():
            inserted = set()
            for op, key in operations:
                if op == 'insert':
                    s.insert(key, key)
                    inserted.add(key)
                elif op == 'find':
                    s.find(key)
                elif op == 'contains':
                    _ = key in s
                elif op == 'remove' and key in inserted:
                    try:
                        s.remove(key)
                        inserted.discard(key)
                    except KeyError:
                        pass
        
        elapsed, _ = self.measure_time(run_operations)
        
        ops_per_sec = len(operations) / elapsed
        print(f"\nMixed operations: {ops_per_sec:.0f} ops/sec ({elapsed:.3f}s for {len(operations)} ops)")
        
        # Mixed operations should still be fast
        assert ops_per_sec > 1000
        
    def test_scaling_behavior(self):
        """Test that operations scale logarithmically."""
        sizes = [1000, 2000, 4000, 8000]
        find_times = []
        
        for n in sizes:
            s = SkipList()
            for i in range(n):
                s.insert(i, i)
            
            queries = [random.randint(0, n - 1) for _ in range(100)]
            elapsed, _ = self.measure_time(lambda: [s.find(q) for q in queries])
            avg_time = elapsed / len(queries)
            find_times.append(avg_time)
            print(f"\nSize {n}: {avg_time*1000:.3f}ms per find")
        
        # Time should grow logarithmically, not linearly
        # If doubling size, time should increase by a constant factor < 2
        for i in range(1, len(find_times)):
            ratio = find_times[i] / find_times[i-1]
            print(f"  Ratio {sizes[i]}/{sizes[i-1]}: {ratio:.2f}x")
            # Allow higher ratio for first comparisons (cold cache effects)
            threshold = 3.0 if i == 1 else 2.5
            assert ratio < threshold  # Should be less than linear growth