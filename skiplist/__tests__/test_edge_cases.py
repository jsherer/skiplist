import pytest
import sys
import os
import random

# Path setup no longer needed - using package
from skiplist import SkipList, Infinite


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_infinite_sentinel(self):
        """Test the Infinite sentinel class."""
        inf = Infinite()
        inf2 = Infinite()
        
        # Infinite equals itself
        assert inf == inf2
        assert not (inf != inf2)
        
        # Infinite is greater than everything else
        assert inf > 0
        assert inf > 1000000
        assert inf > "zzzzz"
        assert inf >= 0
        
        # Nothing is greater than Infinite
        assert not (0 > inf)
        assert not (1000000 > inf)
        assert not ("zzzzz" > inf)
        
        # Infinite is not less than anything
        assert not (inf < 0)
        assert not (inf < -1000000)
        assert not (inf <= 0)  # except itself
        assert inf <= inf2
        
        # String representation
        assert repr(inf) == "Infinite()"
        
    def test_very_large_skiplist(self):
        """Test skiplist with many elements."""
        s = SkipList()
        n = 10000
        
        # Insert many elements
        for i in range(n):
            s.insert(i, i)
        
        assert len(s) == n
        
        # Verify some random elements
        for _ in range(100):
            i = random.randint(0, n - 1)
            assert i in s
            assert s[i].key == i
            
        # Remove half the elements
        for i in range(0, n, 2):
            s.remove(i)
        
        assert len(s) == n // 2
        
        # Verify remaining elements
        for i in range(1, n, 2):
            assert i in s
            
    def test_skiplist_with_none_values(self):
        """Test skiplist with None as values."""
        s = SkipList()
        s.insert(1, None)
        s.insert(2, None)
        s.insert(3, None)
        
        assert s.get(1) is None
        assert s.get(2) is None
        assert s.get(3) is None
        assert s.get(4) is None  # Default is also None
        assert s.get(4, "default") == "default"
        
    def test_skiplist_with_float_keys(self):
        """Test skiplist with floating point keys."""
        s = SkipList()
        values = [0.1, 0.2, 0.15, 0.25, 0.05]
        
        for v in values:
            s.insert(v, str(v))
        
        keys = [node.key for node in s]
        assert keys == sorted(values)
        
        assert 0.1 in s
        assert 0.15 in s
        assert 0.3 not in s
        
    def test_skiplist_with_negative_keys(self):
        """Test skiplist with negative keys."""
        s = SkipList()
        values = [-10, -5, 0, 5, 10]
        
        for v in values:
            s.insert(v, v * 2)
        
        assert s[0].key == -10
        assert s[1].key == -5
        assert s[2].key == 0
        assert s[3].key == 5
        assert s[4].key == 10
        
        assert -10 in s
        assert -5 in s
        assert -1 not in s
        
    def test_skiplist_with_tuple_keys(self):
        """Test skiplist with tuple keys (for multi-dimensional sorting)."""
        s = SkipList()
        s.insert((1, 2), "a")
        s.insert((1, 1), "b")
        s.insert((2, 1), "c")
        s.insert((0, 5), "d")
        
        keys = [node.key for node in s]
        assert keys == [(0, 5), (1, 1), (1, 2), (2, 1)]
        
    def test_alternating_insert_remove(self):
        """Test alternating insertions and removals."""
        s = SkipList()
        
        for i in range(100):
            s.insert(i, i)
            if i > 0 and i % 3 == 0:
                s.remove(i - 1)
        
        # Verify expected elements remain
        for i in range(100):
            if i % 3 == 2 and i < 99:
                assert i not in s
            else:
                assert i in s
                
    def test_random_height_distribution(self):
        """Test that random_height produces reasonable distribution."""
        from skiplist import random_height
        
        heights = []
        for _ in range(1000):
            h = random_height(0.5, max_height=16)
            heights.append(h)
            assert 1 <= h < 16
        
        # Most heights should be low
        avg_height = sum(heights) / len(heights)
        assert 1 < avg_height < 4  # Typically around 2 for p=0.5
        
        # Height 1 should be most common
        height_1_count = heights.count(1)
        assert height_1_count > len(heights) * 0.4
        
    def test_custom_probability(self):
        """Test skiplist with different probability values."""
        s1 = SkipList(p=0.25)
        s2 = SkipList(p=0.75)
        
        for i in range(100):
            s1.insert(i, i)
            s2.insert(i, i)
        
        # Both should work correctly regardless of p
        assert len(s1) == 100
        assert len(s2) == 100
        
        for i in range(100):
            assert i in s1
            assert i in s2
            
    def test_repr_method(self):
        """Test string representation of skiplist."""
        s = SkipList(p=0.5)
        repr_str = repr(s)
        assert "SkipList" in repr_str
        assert "p=0.5" in repr_str
        assert "size=0" in repr_str
        
        for i in range(10):
            s.insert(i, i)
        
        repr_str = repr(s)
        assert "size=10" in repr_str
        assert "height=" in repr_str
        
    def test_massive_removal(self):
        """Test removing all but one element."""
        s = SkipList()
        n = 100
        
        for i in range(n):
            s.insert(i, i)
        
        # Remove all but middle element
        keep = n // 2
        for i in range(n):
            if i != keep:
                s.remove(i)
        
        assert len(s) == 1
        assert keep in s
        assert s[0].key == keep
        
    def test_skiplist_after_clear(self):
        """Test skiplist behavior after removing all elements."""
        s = SkipList()
        
        # Add and remove everything
        for i in range(10):
            s.insert(i, i)
        for i in range(10):
            s.remove(i)
        
        assert len(s) == 0
        
        # Should be able to add again
        s.insert(5, "five")
        assert len(s) == 1
        assert 5 in s
        
    def test_unicode_string_keys(self):
        """Test skiplist with unicode string keys."""
        s = SkipList()
        words = ["café", "naïve", "résumé", "über", "北京", "🎉"]
        
        for word in words:
            s.insert(word, len(word))
        
        assert "café" in s
        assert "北京" in s
        assert "🎉" in s
        
        keys = [node.key for node in s]
        assert keys == sorted(words)