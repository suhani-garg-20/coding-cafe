
import icalendar
import recurring_ical_events

from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")


# --------------------------------
# 1. TIMESLOT CLASS
# --------------------------------

class TimeSlot:

    def __init__(self, start, end):
        if end <= start:
            raise ValueError("End must be after start")
        self.start = start
        self.end = end

    def __repr__(self):
        return f"TimeSlot({self.start:%d-%m %H:%M} -> {self.end:%d-%m %H:%M})"

    def __lt__(self, other):
        return (self.start, self.end) < (other.start, other.end)

    def duration_minutes(self):
        return int((self.end - self.start).total_seconds() // 60)

    def overlaps(self, other):
        return self.start < other.end and self.end > other.start


# --------------------------------
# 2. FREE SLOTS FUNCTION
# --------------------------------

def free_slots(busy, window, min_minutes=0):

    busy = sorted(busy)
    cursor = window.start
    free = []

    for slot in busy:

        if slot.end <= cursor:
            continue

        if slot.start >= window.end:
            break

        if slot.start > cursor:
            gap = TimeSlot(cursor, min(slot.start, window.end))

            if gap.duration_minutes() >= min_minutes:
                free.append(gap)

        cursor = max(cursor, slot.end)

    if cursor < window.end:
        gap = TimeSlot(cursor, window.end)

        if gap.duration_minutes() >= min_minutes:
            free.append(gap)

    return free


# --------------------------------
# 3. READ THE CALENDAR
# --------------------------------

with open("raghav-calendar.ics", "rb") as f:
    cal = icalendar.Calendar.from_ical(f.read())


def to_ist(value):

    if isinstance(value, datetime):

        if value.tzinfo is None:
            return value.replace(tzinfo=IST)

        return value.astimezone(IST)

    return datetime.combine(
        value,
        datetime.min.time(),
        tzinfo=IST
    )


# Expand events around all seven evenings
events = recurring_ical_events.of(cal).between(
    date(2026, 11, 18),
    date(2026, 11, 27)
)


# --------------------------------
# 4. FIND BUSY SLOTS
# --------------------------------

def get_busy_slots(day, include_tentative=True):

    evening_start = datetime(
        day.year, day.month, day.day, 18, 0, tzinfo=IST
    )

    evening_end = evening_start + timedelta(hours=8)

    busy = []

    for event in events:

        start = to_ist(event.decoded("DTSTART"))
        end = to_ist(event.decoded("DTEND"))

        status = str(
            event.get("X-MICROSOFT-CDO-BUSYSTATUS", "BUSY")
        ).upper()

        transparency = str(
            event.get("TRANSP", "OPAQUE")
        ).upper()

        # FREE events never block
        if status == "FREE" or transparency == "TRANSPARENT":
            continue

        # Ignore tentative events when requested
        if not include_tentative and status == "TENTATIVE":
            continue

        # Only BUSY and TENTATIVE block
        if status not in ("BUSY", "TENTATIVE"):
            continue

        # Ignore events outside the evening
        if start >= evening_end or end <= evening_start:
            continue

        # Clip events to the evening window
        clipped_start = max(start, evening_start)
        clipped_end = min(end, evening_end)

        if clipped_start < clipped_end:
            busy.append(TimeSlot(clipped_start, clipped_end))

    return busy


# --------------------------------
# 5. PART A: FIRST FREE 3-HOUR BLOCK
# --------------------------------

day = date(2026, 11, 19)

window = TimeSlot(
    datetime(2026, 11, 19, 18, 0, tzinfo=IST),
    datetime(2026, 11, 20, 2, 0, tzinfo=IST)
)

busy = get_busy_slots(day, include_tentative=True)

available = free_slots(busy, window, min_minutes=180)

print("\nPART A")

if available:
    print("First available block:", available[0])
else:
    print("No 3-hour free block")


# --------------------------------
# 6. PART B AND C: SEVEN EVENINGS
# --------------------------------

print("\nPART B: BUSY + TENTATIVE")
count_b = 0

print("\nPART C: BUSY ONLY")
count_c = 0

for i in range(7):

    day = date(2026, 11, 19) + timedelta(days=i)

    window = TimeSlot(
        datetime(day.year, day.month, day.day, 18, 0, tzinfo=IST),
        datetime(day.year, day.month, day.day, 18, 0, tzinfo=IST)
        + timedelta(hours=8)
    )

    # Part B: BUSY and TENTATIVE block
    busy_b = get_busy_slots(day, include_tentative=True)

    free_b = free_slots(busy_b, window, min_minutes=180)

    if free_b:
        count_b += 1

    # Part C: Only BUSY blocks
    busy_c = get_busy_slots(day, include_tentative=False)

    free_c = free_slots(busy_c, window, min_minutes=180)

    if free_c:
        count_c += 1

    print("\nEvening:", day)

    print("With tentative blocking:", free_b)
    print("With busy only:", free_c)


print("\nFINAL ANSWERS")
print("A:", available[0].start.strftime("%d-%m %H:%M") if available else "None")
print("B:", count_b)
print("C:", count_c)
