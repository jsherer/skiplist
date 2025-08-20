import pytest
import sys
import os
import random

# Path setup no longer needed - using package
from skiplist import SkipList


class TestIndexing:
    """Test index-based operations on skiplist."""
    
    def test_index_access_sequential(self):
        """Test accessing elements by index in sequential order."""
        s = SkipList()
        for i in range(10):
            s.insert(i, i * 10)
        
        for i in range(10):
            node = s[i]
            assert node.key == i
            assert node.value == i * 10
            
    def test_index_access_random_insert(self):
        """Test index access after random insertions."""
        s = SkipList()
        items = list(range(100))
        random.shuffle(items)
        
        for i in items:
            s.insert(i, str(i))
        
        # After insertion, items should be sorted
        for i in range(100):
            assert s[i].key == i
            assert s[i].value == str(i)
            
    def test_index_out_of_bounds(self):
        """Test index out of bounds raises IndexError."""
        s = SkipList()
        for i in range(5):
            s.insert(i, i)
        
        with pytest.raises(IndexError):
            _ = s[5]
        
        with pytest.raises(IndexError):
            _ = s[10]
            
        with pytest.raises(IndexError):
            _ = s[-1]  # Negative indices not supported
            
    def test_index_empty_list(self):
        """Test indexing empty list raises IndexError."""
        s = SkipList()
        with pytest.raises(IndexError):
            _ = s[0]
            
    def test_find_at_method(self):
        """Test the find_at method directly."""
        s = SkipList()
        for i in range(10, 20):
            s.insert(i, i)
        
        for idx in range(10):
            node = s.find_at(idx)
            assert node.key == idx + 10
            
    def test_index_after_removal(self):
        """Test indexing after removing elements."""
        s = SkipList()
        for i in range(10):
            s.insert(i, i)
        
        # Remove middle element
        s.remove(5)
        
        # Indices should shift
        assert s[0].key == 0
        assert s[4].key == 4
        assert s[5].key == 6  # 6 is now at index 5
        assert s[8].key == 9
        
        with pytest.raises(IndexError):
            _ = s[9]  # Only 9 elements now
            
    def test_index_with_duplicates(self):
        """Test indexing with duplicate keys."""
        s = SkipList()
        s.insert(1, "first")
        s.insert(1, "second")
        s.insert(1, "third")
        s.insert(2, "fourth")
        
        assert len(s) == 4
        # All three 1s should be accessible by index
        assert s[0].key == 1
        assert s[1].key == 1
        assert s[2].key == 1
        assert s[3].key == 2
        
    def test_index_with_string_keys(self):
        """Test indexing with string keys maintains sort order."""
        s = SkipList()
        words = ["zebra", "apple", "mango", "banana"]
        
        for word in words:
            s.insert(word, len(word))
        
        # Should be sorted alphabetically
        assert s[0].key == "apple"
        assert s[1].key == "banana"
        assert s[2].key == "mango"
        assert s[3].key == "zebra"
        
    def test_index_consistency_after_multiple_operations(self):
        """Test index consistency after various operations."""
        s = SkipList()
        
        # Insert 0-9
        for i in range(10):
            s.insert(i, i)
        
        # Remove even numbers
        for i in range(0, 10, 2):
            s.remove(i)
        
        # Should have [1, 3, 5, 7, 9]
        assert len(s) == 5
        assert s[0].key == 1
        assert s[1].key == 3
        assert s[2].key == 5
        assert s[3].key == 7
        assert s[4].key == 9
        
        # Insert some back
        s.insert(2, "two")
        s.insert(4, "four")
        
        # Should have [1, 2, 3, 4, 5, 7, 9]
        assert len(s) == 7
        assert s[1].key == 2
        assert s[3].key == 4
        
    def test_large_index_access(self):
        """Test indexing with large number of elements."""
        s = SkipList()
        n = 1000
        
        for i in range(n):
            s.insert(i, i * 2)
        
        # Test various indices
        assert s[0].key == 0
        assert s[n // 2].key == n // 2
        assert s[n - 1].key == n - 1
        
        # Random index checks
        for _ in range(10):
            idx = random.randint(0, n - 1)
            assert s[idx].key == idx