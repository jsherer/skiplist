import pytest
import sys
import os
import random

# Path setup no longer needed - using package
from skiplist import SkipList


class TestBasicOperations:
    """Test basic skiplist operations: insert, find, remove, contains."""
    
    def test_empty_skiplist(self):
        """Test operations on empty skiplist."""
        s = SkipList()
        assert len(s) == 0
        assert 1 not in s
        assert s.find(1) is None
        assert s.get(1) is None
        assert s.get(1, "default") == "default"
        
    def test_single_insert(self):
        """Test inserting a single element."""
        s = SkipList()
        s.insert(5, "five")
        assert len(s) == 1
        assert 5 in s
        assert s.find(5).value == "five"
        assert s.get(5) == "five"
        
    def test_multiple_inserts_sorted(self):
        """Test inserting elements in sorted order."""
        s = SkipList()
        for i in range(10):
            s.insert(i, i * 2)
        
        assert len(s) == 10
        keys = [node.key for node in s]
        assert keys == list(range(10))
        
        for i in range(10):
            assert i in s
            assert s.get(i) == i * 2
            
    def test_multiple_inserts_random(self):
        """Test inserting elements in random order."""
        s = SkipList()
        items = list(range(100))
        random.shuffle(items)
        
        for i in items:
            s.insert(i, str(i))
        
        assert len(s) == 100
        keys = [node.key for node in s]
        assert keys == sorted(keys)
        
    def test_duplicate_inserts(self):
        """Test inserting duplicate keys."""
        s = SkipList()
        s.insert(5, "first")
        s.insert(5, "second")
        s.insert(5, "third")
        
        # Skiplist allows duplicates, all should be present
        assert len(s) == 3
        assert 5 in s
        
    def test_basic_remove(self):
        """Test removing elements."""
        s = SkipList()
        for i in range(10):
            s.insert(i, i)
        
        s.remove(5)
        assert len(s) == 9
        assert 5 not in s
        assert s.find(5) is None
        
        # Other elements should still be present
        for i in range(10):
            if i != 5:
                assert i in s
                
    def test_remove_nonexistent(self):
        """Test removing non-existent key raises KeyError."""
        s = SkipList()
        s.insert(1, "one")
        s.insert(2, "two")
        
        with pytest.raises(KeyError):
            s.remove(3)
            
    def test_remove_from_empty(self):
        """Test removing from empty list raises KeyError."""
        s = SkipList()
        with pytest.raises(KeyError):
            s.remove(1)
            
    def test_remove_all_elements(self):
        """Test removing all elements one by one."""
        s = SkipList()
        items = list(range(10))
        
        for i in items:
            s.insert(i, i)
        
        random.shuffle(items)
        for i in items:
            s.remove(i)
            assert i not in s
            
        assert len(s) == 0
        
    def test_get_with_default(self):
        """Test get method with default values."""
        s = SkipList()
        s.insert(1, "one")
        s.insert(2, "two")
        
        assert s.get(1) == "one"
        assert s.get(2) == "two"
        assert s.get(3) is None
        assert s.get(3, "default") == "default"
        assert s.get(3, 42) == 42
        
    def test_contains_operator(self):
        """Test the 'in' operator."""
        s = SkipList()
        values = [1, 5, 10, 50, 100]
        
        for v in values:
            s.insert(v, v)
        
        for v in values:
            assert v in s
            
        assert 2 not in s
        assert 49 not in s
        assert 101 not in s
        assert -1 not in s
        
    def test_iteration(self):
        """Test iterating over skiplist."""
        s = SkipList()
        items = list(range(0, 100, 10))
        random.shuffle(items)
        
        for i in items:
            s.insert(i, i)
        
        result = []
        for node in s:
            result.append(node.key)
            
        assert result == sorted(items)
        
    def test_string_keys(self):
        """Test skiplist with string keys."""
        s = SkipList()
        words = ["apple", "banana", "cherry", "date", "elderberry"]
        
        for word in words:
            s.insert(word, len(word))
        
        keys = [node.key for node in s]
        assert keys == sorted(words)
        
        assert "cherry" in s
        assert s.get("banana") == 6
        
    def test_mixed_type_values(self):
        """Test skiplist with different value types."""
        s = SkipList()
        s.insert(1, "string")
        s.insert(2, 42)
        s.insert(3, [1, 2, 3])
        s.insert(4, {"key": "value"})
        s.insert(5, None)
        
        assert s.get(1) == "string"
        assert s.get(2) == 42
        assert s.get(3) == [1, 2, 3]
        assert s.get(4) == {"key": "value"}
        assert s.get(5) is None