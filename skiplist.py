"""
An indexed and ordered SkipList datastructure for O(log n) insert and lookup
by index and key.

"""
import random

from math import log


class Infinite(object):
    """ Sentinel object that always compares greater than any other object """
    def __eq__(self, other):
        return isinstance(other, Infinite)

    def __neq__(self, other):
        return not isinstance(other, Infinite)

    def __lt__(self, other):
        return False

    def __le__(self, other):
        return isinstance(other, Infinite)

    def __gt__(self, other):
        return not isinstance(other, Infinite)

    def __ge__(self, other):
        return True

    def __repr__(self):
        return "Infinite()"


def random_height(p, max_height=16):
    """
    Return a random height between 1 and `max_height` using geometric distribution.
    
    The probability of a node having height h is p^(h-1) * (1-p).
    """
    height = 1
    while height < max_height and random.random() < p:
        height += 1
    return height
    


class SkipNode(object):
    """
    A node in a skip list that maps a key to a value and tracks the width of 
    the current node, along with the next nodes at various heights. 

    """
    __slots__ = ("key", "value", "next_nodes", "width")

    def __init__(self, key, value, next_nodes, width):
        self.key = key
        self.value = value
        self.next_nodes = next_nodes
        self.width = width

    def __repr__(self):
        return "SkipNode(key={0}, value={1})".format(repr(self.key), repr(self.value))
        
        
class SkipList(object):
    """
    Class for an indexed skip list datastructure.
    
    """
    nil = SkipNode(Infinite(), None, [], [])

    def __init__(self, p=0.5, distribution=random_height):
        self._p = p
        self._size = 0
        self._max_levels = 1
        
        self.head = SkipNode("HEAD", None,
            [SkipList.nil] * self._max_levels,
            [1] * self._max_levels)

        self.distribution = distribution

    
    def get(self, key, default=None):
        """
        Get the value for a key, or return default if not found.
        
        """
        node = self.find(key)
        if node is not None:
            return node.value
        return default
        

    def find(self, key):
        """
        Find node with the given key.
        
        """
        node = self.head
        for level in reversed(range(self._max_levels)):
            while node.next_nodes[level] is not SkipList.nil and node.next_nodes[level].key < key:
                node = node.next_nodes[level]
        
        node = node.next_nodes[0]
        if node is not SkipList.nil and node.key == key:
            return node
        return None


    def find_at(self, index):
        """
        Find node at the given index.
        
        """
        node = self.head
        index += 1
        for level in reversed(range(self._max_levels)):
            while node.width[level] <= index:
                index -= node.width[level]
                node = node.next_nodes[level]
        return node
    
    def find_closest(self, key):
        """
        Find the closest node to the given key.
        Returns a tuple (predecessor, exact, successor) where:
        - predecessor: the largest node with key < given key (or None)
        - exact: the node with key == given key (or None)
        - successor: the smallest node with key > given key (or None)
        """
        node = self.head
        for level in reversed(range(self._max_levels)):
            while node.next_nodes[level] is not SkipList.nil and node.next_nodes[level].key < key:
                node = node.next_nodes[level]
        
        predecessor = node if node != self.head else None
        current = node.next_nodes[0]
        
        if current is not SkipList.nil:
            if current.key == key:
                exact = current
                successor = current.next_nodes[0] if current.next_nodes[0] is not SkipList.nil else None
            else:
                exact = None
                successor = current
        else:
            exact = None
            successor = None
            
        return (predecessor, exact, successor)
    
    def find_range(self, start_key, end_key, inclusive=True):
        """
        Find all nodes with keys in the range [start_key, end_key] if inclusive=True,
        or [start_key, end_key) if inclusive=False.
        Returns an iterator of nodes.
        """
        node = self.head
        for level in reversed(range(self._max_levels)):
            while node.next_nodes[level] is not SkipList.nil and node.next_nodes[level].key < start_key:
                node = node.next_nodes[level]
        
        node = node.next_nodes[0]
        while node is not SkipList.nil:
            if inclusive and node.key > end_key:
                break
            elif not inclusive and node.key >= end_key:
                break
            yield node
            node = node.next_nodes[0]


    def insert(self, key, value=None):
        """
        Insert key at the appropriate position.
        
        """
        update = [None]*self._max_levels
        steps_at_level = [0]*self._max_levels
        node = self.head
        
        for level in reversed(range(self._max_levels)):
            while node.next_nodes[level].key < key:
                steps_at_level[level] += node.width[level]
                node = node.next_nodes[level]
            update[level] = node
        
        node_height = self.distribution(self._p)
        newnode = SkipNode(key, value, [None]*node_height, [0]*node_height)
        steps = 0

        #if node's height is greater than number of levels
        #then add new levels, if not do nothing
        for level in range(self._max_levels, node_height):
            update.append(self.head)
            self.head.width.append(len(self)+1)
            self.head.next_nodes.append(SkipList.nil)
            steps_at_level.append(0)

        #insert node to each level <= node's height after
        #corresponding node in 'update' list
        for level in range(node_height):
            prevnode = update[level]
            newnode.next_nodes[level] = prevnode.next_nodes[level]
            prevnode.next_nodes[level] = newnode
            newnode.width[level] = prevnode.width[level] - steps
            prevnode.width[level] = steps + 1
            steps += steps_at_level[level]

        for level in range(node_height, self._max_levels):
            update[level].width[level] += 1

        self._size += 1
        self._max_levels = max(self._max_levels, node_height)


    def remove(self, key):
        """
        Remove the key from the list. Raises KeyError if key is not in list.

        """
        update = [None]*self._max_levels
        node = self.head

        for level in reversed(range(self._max_levels)):
            while node.next_nodes[level].key < key:
                node = node.next_nodes[level]
            update[level] = node
        
        if key != update[0].next_nodes[0].key:
            raise KeyError("{0}".format(repr(key)))

        node = update[0].next_nodes[0]
        node_height = len(node.next_nodes)
        
        for level in range(node_height):
            prevnode = update[level]
            prevnode.width[level] += prevnode.next_nodes[level].width[level] - 1
            prevnode.next_nodes[level] = prevnode.next_nodes[level].next_nodes[level]
            
        for level in range(node_height, self._max_levels):
            update[level].width[level] -= 1
        
        while self._max_levels > 1 and self.head.next_nodes[self._max_levels - 1] == SkipList.nil:
            self._max_levels -= 1
        
        del node
        self._size -= 1


    def __len__(self):
        """ 
        Return the node count

        """
        return self._size
    
        
    def __getitem__(self, i):
        """
        Returns the node at the given index
        
        """
        node = self.find_at(i)
        if node is SkipList.nil or node is self.head:
            raise IndexError
        return node


    def __contains__(self, key):
        """
        Returns whether or not the key is in the list,

        """
        node = self.find(key)
        return node is not None
    

    def __iter__(self):
        """
        Iterate over nodes in sorted order (ordered by key)
        
        """
        node = self.head.next_nodes[0]
        while node is not SkipList.nil:
            yield node
            node = node.next_nodes[0]

    
    def __repr__(self):
        return "SkipList(p={0}, size={1}, height={2})".format(self._p, self._size, self._max_levels)
        

if __name__ == "__main__":
    print("Running SkipList tests...")
    
    # Test basic insertion and ordering
    s = SkipList()
    test_size = 1000
    values = {}
    
    # Insert random keys
    for i in range(test_size):
        key = random.randint(0, 10000)
        value = random.random()
        s.insert(key, value)
        values[key] = value
    
    # Verify ordering
    keys = list(n.key for n in s)
    assert keys == sorted(keys), "Keys should be in sorted order"
    print(f"✓ Ordering test passed ({len(keys)} unique keys)")
    
    # Test find and get methods
    for key, value in values.items():
        node = s.find(key)
        assert node is not None, f"Key {key} should be found"
        assert node.value == value, f"Value for key {key} should match"
        assert s.get(key) == value, f"get() should return correct value"
    print("✓ Find and get tests passed")
    
    # Test contains
    for key in values:
        assert key in s, f"Key {key} should be in list"
    assert -1 not in s, "Non-existent key should not be in list"
    print("✓ Contains test passed")
    
    # Test indexed access
    s2 = SkipList()
    for i in range(100):
        s2.insert(i, i * 2)
    
    for i in range(100):
        assert s2[i].key == i, f"Index {i} should have key {i}"
        assert s2[i].value == i * 2, f"Index {i} should have value {i*2}"
    print("✓ Indexed access test passed")
    
    # Test removal
    s3 = SkipList()
    for i in range(10):
        s3.insert(i, i)
    
    s3.remove(5)
    assert 5 not in s3, "Removed key should not be in list"
    assert len(s3) == 9, "Size should decrease after removal"
    
    try:
        s3.remove(5)
        assert False, "Should raise KeyError for non-existent key"
    except KeyError:
        pass
    print("✓ Removal test passed")
    
    # Test get with default
    assert s3.get(999, "default") == "default", "get() should return default for missing key"
    print("✓ Get with default test passed")
    
    # Test find_closest
    s4 = SkipList()
    for i in [1, 5, 10, 15, 20]:
        s4.insert(i, i)
    
    # Test exact match
    pred, exact, succ = s4.find_closest(10)
    assert pred.key == 5, "Predecessor should be 5"
    assert exact.key == 10, "Exact match should be 10"
    assert succ.key == 15, "Successor should be 15"
    
    # Test non-exact match
    pred, exact, succ = s4.find_closest(12)
    assert pred.key == 10, "Predecessor should be 10"
    assert exact is None, "No exact match for 12"
    assert succ.key == 15, "Successor should be 15"
    
    # Test edge cases
    pred, exact, succ = s4.find_closest(0)
    assert pred is None, "No predecessor for 0"
    assert exact is None, "No exact match for 0"
    assert succ.key == 1, "Successor should be 1"
    
    pred, exact, succ = s4.find_closest(25)
    assert pred.key == 20, "Predecessor should be 20"
    assert exact is None, "No exact match for 25"
    assert succ is None, "No successor for 25"
    print("✓ find_closest test passed")
    
    # Test find_range
    range_nodes = list(s4.find_range(5, 15, inclusive=True))
    range_keys = [n.key for n in range_nodes]
    assert range_keys == [5, 10, 15], "Inclusive range should include endpoints"
    
    range_nodes = list(s4.find_range(5, 15, inclusive=False))
    range_keys = [n.key for n in range_nodes]
    assert range_keys == [5, 10], "Exclusive range should exclude end"
    
    range_nodes = list(s4.find_range(3, 17, inclusive=True))
    range_keys = [n.key for n in range_nodes]
    assert range_keys == [5, 10, 15], "Range should only include existing keys"
    print("✓ find_range test passed")
    
    print("\nAll tests passed successfully!")

