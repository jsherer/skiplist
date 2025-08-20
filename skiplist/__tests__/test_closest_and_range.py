import pytest
import sys
import os

# Path setup no longer needed - using package
from skiplist import SkipList


class TestClosestAndRange:
    """Test find_closest and find_range operations."""
    
    def test_find_closest_exact_match(self):
        """Test find_closest with exact key match."""
        s = SkipList()
        for i in [1, 5, 10, 15, 20]:
            s.insert(i, str(i))
        
        pred, exact, succ = s.find_closest(10)
        assert pred.key == 5
        assert exact.key == 10
        assert exact.value == "10"
        assert succ.key == 15
        
    def test_find_closest_no_exact_match(self):
        """Test find_closest without exact match."""
        s = SkipList()
        for i in [1, 5, 10, 15, 20]:
            s.insert(i, str(i))
        
        # Test between values
        pred, exact, succ = s.find_closest(7)
        assert pred.key == 5
        assert exact is None
        assert succ.key == 10
        
        pred, exact, succ = s.find_closest(12)
        assert pred.key == 10
        assert exact is None
        assert succ.key == 15
        
    def test_find_closest_at_boundaries(self):
        """Test find_closest at list boundaries."""
        s = SkipList()
        for i in [5, 10, 15]:
            s.insert(i, i)
        
        # Before first element
        pred, exact, succ = s.find_closest(2)
        assert pred is None
        assert exact is None
        assert succ.key == 5
        
        # After last element
        pred, exact, succ = s.find_closest(20)
        assert pred.key == 15
        assert exact is None
        assert succ is None
        
        # At first element
        pred, exact, succ = s.find_closest(5)
        assert pred is None
        assert exact.key == 5
        assert succ.key == 10
        
        # At last element
        pred, exact, succ = s.find_closest(15)
        assert pred.key == 10
        assert exact.key == 15
        assert succ is None
        
    def test_find_closest_single_element(self):
        """Test find_closest with single element."""
        s = SkipList()
        s.insert(10, "ten")
        
        # Before the element
        pred, exact, succ = s.find_closest(5)
        assert pred is None
        assert exact is None
        assert succ.key == 10
        
        # At the element
        pred, exact, succ = s.find_closest(10)
        assert pred is None
        assert exact.key == 10
        assert succ is None
        
        # After the element
        pred, exact, succ = s.find_closest(15)
        assert pred.key == 10
        assert exact is None
        assert succ is None
        
    def test_find_closest_empty_list(self):
        """Test find_closest on empty list."""
        s = SkipList()
        pred, exact, succ = s.find_closest(10)
        assert pred is None
        assert exact is None
        assert succ is None
        
    def test_find_range_inclusive(self):
        """Test find_range with inclusive bounds."""
        s = SkipList()
        for i in range(1, 21):
            s.insert(i, i)
        
        # Range that includes endpoints
        nodes = list(s.find_range(5, 10, inclusive=True))
        keys = [n.key for n in nodes]
        assert keys == [5, 6, 7, 8, 9, 10]
        
        # Range with same start and end
        nodes = list(s.find_range(10, 10, inclusive=True))
        assert len(nodes) == 1
        assert nodes[0].key == 10
        
    def test_find_range_exclusive(self):
        """Test find_range with exclusive upper bound."""
        s = SkipList()
        for i in range(1, 21):
            s.insert(i, i)
        
        # Range that excludes upper bound
        nodes = list(s.find_range(5, 10, inclusive=False))
        keys = [n.key for n in nodes]
        assert keys == [5, 6, 7, 8, 9]
        
        # Range with same start and end (exclusive)
        nodes = list(s.find_range(10, 10, inclusive=False))
        assert len(nodes) == 0
        
    def test_find_range_partial_overlap(self):
        """Test find_range with partial overlap."""
        s = SkipList()
        for i in [5, 10, 15, 20]:
            s.insert(i, i)
        
        # Range starts before first element
        nodes = list(s.find_range(1, 12, inclusive=True))
        keys = [n.key for n in nodes]
        assert keys == [5, 10]
        
        # Range ends after last element
        nodes = list(s.find_range(12, 25, inclusive=True))
        keys = [n.key for n in nodes]
        assert keys == [15, 20]
        
        # Range covers all elements
        nodes = list(s.find_range(0, 100, inclusive=True))
        keys = [n.key for n in nodes]
        assert keys == [5, 10, 15, 20]
        
    def test_find_range_no_overlap(self):
        """Test find_range with no overlap."""
        s = SkipList()
        for i in [5, 10, 15, 20]:
            s.insert(i, i)
        
        # Range before all elements
        nodes = list(s.find_range(1, 4, inclusive=True))
        assert len(nodes) == 0
        
        # Range after all elements
        nodes = list(s.find_range(21, 30, inclusive=True))
        assert len(nodes) == 0
        
        # Range between elements
        nodes = list(s.find_range(6, 9, inclusive=True))
        assert len(nodes) == 0
        
    def test_find_range_empty_list(self):
        """Test find_range on empty list."""
        s = SkipList()
        nodes = list(s.find_range(1, 10, inclusive=True))
        assert len(nodes) == 0
        
    def test_find_range_with_duplicates(self):
        """Test find_range with duplicate keys."""
        s = SkipList()
        s.insert(5, "a")
        s.insert(5, "b")
        s.insert(5, "c")
        s.insert(10, "d")
        
        nodes = list(s.find_range(5, 10, inclusive=True))
        assert len(nodes) == 4
        assert all(n.key == 5 for n in nodes[:3])
        assert nodes[3].key == 10
        
    def test_find_range_string_keys(self):
        """Test find_range with string keys."""
        s = SkipList()
        words = ["apple", "banana", "cherry", "date", "elderberry", "fig"]
        for word in words:
            s.insert(word, len(word))
        
        # Range from 'b' to 'd'
        nodes = list(s.find_range("b", "d", inclusive=True))
        keys = [n.key for n in nodes]
        assert keys == ["banana", "cherry"]
        
        # Range from 'banana' to 'date' inclusive
        nodes = list(s.find_range("banana", "date", inclusive=True))
        keys = [n.key for n in nodes]
        assert keys == ["banana", "cherry", "date"]
        
    def test_combined_closest_and_range(self):
        """Test using find_closest to set up find_range."""
        s = SkipList()
        for i in range(0, 100, 5):
            s.insert(i, i)
        
        # Find closest to 23
        pred, exact, succ = s.find_closest(23)
        assert pred.key == 20
        assert succ.key == 25
        
        # Use these for range query
        nodes = list(s.find_range(pred.key, succ.key, inclusive=False))
        assert len(nodes) == 1
        assert nodes[0].key == 20