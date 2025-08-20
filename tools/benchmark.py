#!/usr/bin/env python3
"""
Benchmark comparing SkipList vs Python's sorted list and other data structures.
"""

import sys
import os
import time
import random
import bisect
from collections import OrderedDict
from typing import List, Tuple, Callable, Any
import statistics

# Add parent directory to path to import skiplist package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skiplist import SkipList


class SortedListWrapper:
    """Wrapper around Python's list with sorted operations using bisect."""
    
    def __init__(self):
        self.items = []
        self.values = {}
    
    def insert(self, key, value=None):
        pos = bisect.bisect_left(self.items, key)
        self.items.insert(pos, key)
        self.values[key] = value
    
    def find(self, key):
        pos = bisect.bisect_left(self.items, key)
        if pos < len(self.items) and self.items[pos] == key:
            return True
        return False
    
    def remove(self, key):
        pos = bisect.bisect_left(self.items, key)
        if pos < len(self.items) and self.items[pos] == key:
            del self.items[pos]
            del self.values[key]
        else:
            raise KeyError(key)
    
    def __contains__(self, key):
        return self.find(key)
    
    def __len__(self):
        return len(self.items)
    
    def __getitem__(self, index):
        return self.items[index]
    
    def find_range(self, start, end):
        start_pos = bisect.bisect_left(self.items, start)
        end_pos = bisect.bisect_right(self.items, end)
        return self.items[start_pos:end_pos]


class Benchmark:
    """Benchmark runner for comparing data structures."""
    
    def __init__(self, sizes=None):
        self.sizes = sizes or [100, 500, 1000, 5000, 10000]
        self.results = {}
    
    def measure_time(self, func: Callable, iterations: int = 1) -> float:
        """Measure average execution time over multiple iterations."""
        times = []
        for _ in range(iterations):
            start = time.perf_counter()
            func()
            end = time.perf_counter()
            times.append(end - start)
        return statistics.mean(times)
    
    def format_time(self, seconds: float) -> str:
        """Format time in appropriate units."""
        if seconds < 0.001:
            return f"{seconds*1000000:.1f}μs"
        elif seconds < 1:
            return f"{seconds*1000:.2f}ms"
        else:
            return f"{seconds:.2f}s"
    
    def benchmark_insert_sequential(self):
        """Benchmark sequential insertions."""
        print("\n" + "="*70)
        print("BENCHMARK: Sequential Insert (0 to N-1)")
        print("="*70)
        print(f"{'Size':<10} {'SkipList':<15} {'SortedList':<15} {'Python list':<15} {'Ratio':<10}")
        print("-"*70)
        
        for n in self.sizes:
            # SkipList
            sl = SkipList()
            sl_time = self.measure_time(lambda: [sl.insert(i, i) for i in range(n)])
            
            # SortedList
            sorted_list = SortedListWrapper()
            sorted_time = self.measure_time(lambda: [sorted_list.insert(i, i) for i in range(n)])
            
            # Regular Python list (append - O(1))
            def list_append():
                lst = []
                for i in range(n):
                    lst.append(i)
            list_time = self.measure_time(list_append)
            
            ratio = sorted_time / sl_time
            print(f"{n:<10} {self.format_time(sl_time):<15} {self.format_time(sorted_time):<15} "
                  f"{self.format_time(list_time):<15} {ratio:.2f}x")
    
    def benchmark_insert_random(self):
        """Benchmark random insertions."""
        print("\n" + "="*70)
        print("BENCHMARK: Random Insert")
        print("="*70)
        print(f"{'Size':<10} {'SkipList':<15} {'SortedList':<15} {'dict':<15} {'Ratio':<10}")
        print("-"*70)
        
        for n in self.sizes:
            keys = list(range(n))
            random.shuffle(keys)
            
            # SkipList
            sl = SkipList()
            sl_time = self.measure_time(lambda: [sl.insert(k, k) for k in keys])
            
            # SortedList
            sorted_list = SortedListWrapper()
            sorted_time = self.measure_time(lambda: [sorted_list.insert(k, k) for k in keys])
            
            # Dict (for reference - O(1) insert)
            def dict_insert():
                d = {}
                for k in keys:
                    d[k] = k
            dict_time = self.measure_time(dict_insert)
            
            ratio = sorted_time / sl_time
            print(f"{n:<10} {self.format_time(sl_time):<15} {self.format_time(sorted_time):<15} "
                  f"{self.format_time(dict_time):<15} {ratio:.2f}x")
    
    def benchmark_find(self):
        """Benchmark find operations."""
        print("\n" + "="*70)
        print("BENCHMARK: Find/Search (1000 random queries)")
        print("="*70)
        print(f"{'Size':<10} {'SkipList':<15} {'SortedList':<15} {'dict':<15} {'Ratio':<10}")
        print("-"*70)
        
        for n in self.sizes:
            # Setup data structures
            sl = SkipList()
            sorted_list = SortedListWrapper()
            d = {}
            
            for i in range(n):
                sl.insert(i, i)
                sorted_list.insert(i, i)
                d[i] = i
            
            # Generate queries
            queries = [random.randint(0, n-1) for _ in range(1000)]
            
            # Benchmark finds
            sl_time = self.measure_time(lambda: [sl.find(q) for q in queries])
            sorted_time = self.measure_time(lambda: [sorted_list.find(q) for q in queries])
            dict_time = self.measure_time(lambda: [q in d for q in queries])
            
            ratio = sorted_time / sl_time
            print(f"{n:<10} {self.format_time(sl_time):<15} {self.format_time(sorted_time):<15} "
                  f"{self.format_time(dict_time):<15} {ratio:.2f}x")
    
    def benchmark_remove(self):
        """Benchmark removal operations."""
        print("\n" + "="*70)
        print("BENCHMARK: Remove (remove 20% of elements randomly)")
        print("="*70)
        print(f"{'Size':<10} {'SkipList':<15} {'SortedList':<15} {'Ratio':<10}")
        print("-"*70)
        
        for n in self.sizes:
            to_remove = random.sample(range(n), n // 5)  # Remove 20%
            
            # SkipList
            sl = SkipList()
            for i in range(n):
                sl.insert(i, i)
            sl_time = self.measure_time(lambda: [sl.remove(k) for k in to_remove])
            
            # SortedList
            sorted_list = SortedListWrapper()
            for i in range(n):
                sorted_list.insert(i, i)
            sorted_time = self.measure_time(lambda: [sorted_list.remove(k) for k in to_remove])
            
            ratio = sorted_time / sl_time
            print(f"{n:<10} {self.format_time(sl_time):<15} {self.format_time(sorted_time):<15} "
                  f"{ratio:.2f}x")
    
    def benchmark_index_access(self):
        """Benchmark index-based access."""
        print("\n" + "="*70)
        print("BENCHMARK: Index Access (100 random indices)")
        print("="*70)
        print(f"{'Size':<10} {'SkipList':<15} {'Python list':<15} {'Ratio':<10}")
        print("-"*70)
        
        for n in self.sizes:
            # Setup
            sl = SkipList()
            lst = []
            for i in range(n):
                sl.insert(i, i)
                lst.append(i)
            
            # Generate random indices
            indices = [random.randint(0, n-1) for _ in range(100)]
            
            # Benchmark
            sl_time = self.measure_time(lambda: [sl[idx] for idx in indices])
            list_time = self.measure_time(lambda: [lst[idx] for idx in indices])
            
            ratio = sl_time / list_time
            print(f"{n:<10} {self.format_time(sl_time):<15} {self.format_time(list_time):<15} "
                  f"{ratio:.2f}x")
    
    def benchmark_range_query(self):
        """Benchmark range queries."""
        print("\n" + "="*70)
        print("BENCHMARK: Range Query (100 queries, range size ~10% of n)")
        print("="*70)
        print(f"{'Size':<10} {'SkipList':<15} {'SortedList':<15} {'Ratio':<10}")
        print("-"*70)
        
        for n in self.sizes:
            # Setup
            sl = SkipList()
            sorted_list = SortedListWrapper()
            for i in range(n):
                sl.insert(i, i)
                sorted_list.insert(i, i)
            
            # Generate range queries
            range_size = max(1, n // 10)
            queries = []
            for _ in range(100):
                start = random.randint(0, n - range_size)
                end = start + range_size
                queries.append((start, end))
            
            # Benchmark
            sl_time = self.measure_time(
                lambda: [list(sl.find_range(s, e)) for s, e in queries]
            )
            sorted_time = self.measure_time(
                lambda: [sorted_list.find_range(s, e) for s, e in queries]
            )
            
            ratio = sorted_time / sl_time
            print(f"{n:<10} {self.format_time(sl_time):<15} {self.format_time(sorted_time):<15} "
                  f"{ratio:.2f}x")
    
    def benchmark_mixed_operations(self):
        """Benchmark mixed operations (realistic usage)."""
        print("\n" + "="*70)
        print("BENCHMARK: Mixed Operations (insert/find/remove)")
        print("="*70)
        print(f"{'Size':<10} {'SkipList':<15} {'SortedList':<15} {'Ratio':<10}")
        print("-"*70)
        
        for n in self.sizes:
            # Generate mixed operations
            operations = []
            for _ in range(n):
                op_type = random.choice(['insert', 'find', 'remove'])
                key = random.randint(0, n * 2)
                operations.append((op_type, key))
            
            # SkipList
            sl = SkipList()
            inserted_sl = set()
            
            def run_skiplist():
                for op, key in operations:
                    if op == 'insert':
                        sl.insert(key, key)
                        inserted_sl.add(key)
                    elif op == 'find':
                        _ = key in sl
                    elif op == 'remove' and key in inserted_sl:
                        try:
                            sl.remove(key)
                            inserted_sl.discard(key)
                        except KeyError:
                            pass
            
            sl_time = self.measure_time(run_skiplist)
            
            # SortedList
            sorted_list = SortedListWrapper()
            inserted_sorted = set()
            
            def run_sorted():
                for op, key in operations:
                    if op == 'insert':
                        sorted_list.insert(key, key)
                        inserted_sorted.add(key)
                    elif op == 'find':
                        _ = key in sorted_list
                    elif op == 'remove' and key in inserted_sorted:
                        try:
                            sorted_list.remove(key)
                            inserted_sorted.discard(key)
                        except KeyError:
                            pass
            
            sorted_time = self.measure_time(run_sorted)
            
            ratio = sorted_time / sl_time
            print(f"{n:<10} {self.format_time(sl_time):<15} {self.format_time(sorted_time):<15} "
                  f"{ratio:.2f}x")
    
    def print_summary(self):
        """Print summary and analysis."""
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        print("""
Performance Analysis:
--------------------
1. INSERTIONS:
   - SkipList: O(log n) average, good for both sequential and random
   - SortedList: O(n) for random insert due to list shifting
   - SkipList is significantly faster for large datasets

2. SEARCH/FIND:
   - SkipList: O(log n) average
   - SortedList: O(log n) with binary search
   - Performance is comparable, both logarithmic

3. REMOVAL:
   - SkipList: O(log n) average
   - SortedList: O(n) due to list shifting after removal
   - SkipList is much faster for removals

4. INDEX ACCESS:
   - SkipList: O(log n) due to traversal
   - Python list: O(1) direct access
   - Regular lists are much faster for index access

5. RANGE QUERIES:
   - Both perform well, SkipList may have slight overhead
   - SkipList provides iterator, sorted list returns slice

RECOMMENDATIONS:
---------------
Use SkipList when:
- Frequent insertions and deletions are required
- Need to maintain sorted order
- Range queries are common
- Mixed operations (insert/find/remove)

Use SortedList/bisect when:
- Data is mostly static after initial load
- Primarily doing searches
- Memory efficiency is critical

Use regular list/dict when:
- Don't need sorted order
- Need O(1) index access (list) or key lookup (dict)
""")
    
    def run_all(self):
        """Run all benchmarks."""
        print("\n" + "="*70)
        print("SKIPLIST vs SORTED LIST PERFORMANCE COMPARISON")
        print("="*70)
        
        self.benchmark_insert_sequential()
        self.benchmark_insert_random()
        self.benchmark_find()
        self.benchmark_remove()
        self.benchmark_index_access()
        self.benchmark_range_query()
        self.benchmark_mixed_operations()
        self.print_summary()


def main():
    """Main benchmark runner."""
    import sys
    
    # Determine sizes to test
    if len(sys.argv) > 1 and sys.argv[1] == '--small':
        sizes = [100, 500, 1000, 2000]
        print("Running small benchmark suite...")
    elif len(sys.argv) > 1 and sys.argv[1] == '--large':
        sizes = [1000, 5000, 10000, 50000, 100000, 1000000]
        print("Running large benchmark suite (this may take a while)...")
    else:
        sizes = [100, 500, 1000, 5000, 10000]
        print("Running standard benchmark suite...")
    
    benchmark = Benchmark(sizes)
    benchmark.run_all()


if __name__ == "__main__":
    main()
