
from datetime import datetime, timedelta


class TimeSlot:
    """A block of time from start (inclusive) to end (exclusive)."""

    def __init__(self, start, end):
        if end <= start:
            raise ValueError("a TimeSlot must end after it starts")
        self.start = start
        self.end = end

    def __repr__(self):
        return f"TimeSlot({self.start:%d-%m %H:%M} -> {self.end:%d-%m %H:%M})"

    def __lt__(self, other):
        # lets sorted() order slots: earlier start first; if equal, earlier end first
        return (self.start, self.end) < (other.start, other.end)

    def duration_minutes(self):
        """Length of the slot in whole minutes."""
        difference = self.end - self.start
        return int(difference.total_seconds() // 60)

    def overlaps(self, other):
        return self.start < other.end and self.end > other.start
        # YOUR CODE HERE


def free_slots(busy, window, min_minutes=0):
   
    # Sort all busy slots by starting time
    busy = sorted(busy)

    # Start tracking from the beginning of the window
    cursor = window.start

    # Store the free slots we discover
    free = []

    # Examine each busy slot
    for slot in busy:

        # Ignore busy slots that have already ended
        if slot.end <= cursor:
            continue

        # Stop if the next busy slot starts after our window
        if slot.start >= window.end:
            break

        # If there is a gap before the next busy slot
        if slot.start > cursor:

            gap_end = min(slot.start, window.end)
            gap = TimeSlot(cursor, gap_end)

            # Keep only gaps meeting the minimum duration
            if gap.duration_minutes() >= min_minutes:
                free.append(gap)

        # Move cursor to the furthest accounted-for time
        cursor = max(cursor, slot.end)

    # Check for free time remaining at the end
    if cursor < window.end:

        gap = TimeSlot(cursor, window.end)

        if gap.duration_minutes() >= min_minutes:
            free.append(gap)

    return free



if __name__ == "__main__":
    day = TimeSlot(datetime(2026, 11, 19, 18, 0), datetime(2026, 11, 20, 2, 0))
    busy = [TimeSlot(datetime(2026, 11, 19, 21, 0), datetime(2026, 11, 19, 22, 30)),
            TimeSlot(datetime(2026, 11, 19, 19, 30), datetime(2026, 11, 19, 21, 0))]
    print(free_slots(busy, day))
    # expected: [TimeSlot(19-11 18:00 -> 19-11 19:30), TimeSlot(19-11 22:30 -> 20-11 02:00)]