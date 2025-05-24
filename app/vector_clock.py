class VectorClock:
    """
    Vector clock implementation for causal tracking in distributed systems.

    - Each node keeps a map of node_id -> counter.
    - On sending a message: increment own counter.
    - On receiving a message: merge clocks and increment own counter.
    """

    def __init__(self, local_node_id, all_node_ids):
        """
        Initialize vector clock with node IDs and local ID.
        """
        self._local_node_id = local_node_id
        self._vector = {node_id: 0 for node_id in all_node_ids}

    def increment(self):
        """
        Called when sending an event locally.
        """
        self._vector[self._local_node_id] += 1

    def merge(self, received_vector):
        """
        Merge the received vector clock with the local clock.
        Called on receiving a message.
        """
        for node_id in received_vector:
            local_value = self._vector.get(node_id, 0)
            received_value = received_vector[node_id]
            self._vector[node_id] = max(local_value, received_value)

        # Increment local node counter after merge
        self.increment()

    def get_clock(self):
        """
        Return a copy of the current vector clock.
        """
        return self._vector.copy()

    def is_concurrent(self, other_vector):
        """
        Returns True if the other vector is concurrent with the current vector.
        That means neither is causally before the other.
        """
        local = self._vector
        is_greater = is_less = False

        for node_id in set(local.keys()).union(other_vector.keys()):
            a = local.get(node_id, 0)
            b = other_vector.get(node_id, 0)
            if a < b:
                is_less = True
            elif a > b:
                is_greater = True

        return is_greater and is_less

    def is_causally_before(self, other_vector):
        """
        Returns True if this clock is causally before the other (happened-before).
        """
        for node_id in set(self._vector.keys()).union(other_vector.keys()):
            if self._vector.get(node_id, 0) > other_vector.get(node_id, 0):
                return False
        return self._vector != other_vector
