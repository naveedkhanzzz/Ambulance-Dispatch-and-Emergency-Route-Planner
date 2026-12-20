import heapq
import itertools


class EmergencyCall:
    def __init__(self, priority, call_type, location):
        self.priority = priority      # 1 = most critical
        self.call_type = call_type
        self.location = location

    def __str__(self):
        return f"[Priority {self.priority}] {self.call_type} at {self.location}"


class PriorityQueue:
    """
    Min-heap: lower priority number is served first.
    Calls with the same priority are served in arrival order (FIFO),
    because each entry carries an increasing counter as a tie-breaker.
    """

    def __init__(self):
        self._heap = []
        self._counter = itertools.count()

    def push(self, priority, item):
        heapq.heappush(self._heap, (priority, next(self._counter), item))

    def pop(self):
        if not self._heap:
            return None
        return heapq.heappop(self._heap)[2]

    def peek(self):
        return self._heap[0][2] if self._heap else None

    def items_in_order(self):
        return [item for _, _, item in sorted(self._heap)]

    def is_empty(self):
        return not self._heap

    def __len__(self):
        return len(self._heap)
