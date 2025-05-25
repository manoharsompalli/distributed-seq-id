import os
import time

from threading import RLock

CUSTOM_EPOCH = 1609459200000  # 2021-01-01 in milliseconds

"""
Unique
Scalable
Available
64-bit numeric ID
Causality maintained
"""

class SnowFlake:
    def __init__(self):
        self._lock = RLock()
        self._machine_id = int(os.getenv("MACHINE_ID"))
        self._seq_number = 0
        self._max_machine_id = (1 << 10) - 1  # 1023
        self._max_seq = (1 << 12) - 1  # 4095
        self._last_time_stamp = None

    def curr_time(self):
        return int(time.time() * 1000)

    def generate_id(self):
        with self._lock:
            timestamp = self.curr_time()
            if timestamp == self._last_time_stamp:
                if self._seq_number >= self._max_seq:
                    timestamp = self.curr_time()
                    while timestamp <= self._last_time_stamp:
                        timestamp = self.curr_time()
                    self._seq_number = 0
            else:
                timestamp = self.curr_time()
                self._seq_number = 0
            self._last_time_stamp = timestamp
            time_bits = int(timestamp-CUSTOM_EPOCH) << 22
            machine_bits = self._machine_id << 12
            return time_bits | machine_bits | self._seq_number

    def decode_id(self, s_id):
        machine_id = (s_id >> 12) & 0x3FF
        sequence = s_id & 0xFFF
        timestamp = (s_id >> 22) + CUSTOM_EPOCH
        return timestamp, machine_id, sequence


def latest(s_id1, s_id2):
    timestamp1, machine_id1, sequence1 = snowflake.decode_id(s_id1)
    timestamp2, machine_id2, sequence2 = snowflake.decode_id(s_id2)
    if timestamp1 > timestamp2:
        return s_id1
    elif timestamp1 < timestamp2:
        return s_id2

    # timestamps are equal, compare machine_id
    if machine_id1 > machine_id2:
        return s_id1
    elif machine_id1 < machine_id2:
        return s_id2

    # machine_ids are equal, compare sequence
    if sequence1 > sequence2:
        return s_id1
    else:
        return s_id2


#initalize
snowflake = SnowFlake()
