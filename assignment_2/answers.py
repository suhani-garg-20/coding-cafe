
import icalendar
import recurring_ical_events

from datetime import date, datetime, time
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

# Read the calendar
with open("raghav-calendar.ics", "rb") as f:
    cal = icalendar.Calendar.from_ical(f.read())


# Convert event dates/times into Indian Standard Time
def to_ist(value):
    if isinstance(value, datetime):
        if value.tzinfo is None:
            # Floating times are assumed to be Indian local time
            return value.replace(tzinfo=IST)
        return value.astimezone(IST)

    # All-day event: represent its date as midnight IST
    return datetime.combine(value, time.min, tzinfo=IST)


# Expand recurring events.
# December 5 is used because the ending date is exclusive.
events = list(
    recurring_ical_events.of(cal).between(
        date(2026, 8, 17),
        date(2026, 12, 5)
    )
)


# Helper to get event information
def get_info(event):
    start = to_ist(event.decoded("DTSTART"))
    end = to_ist(event.decoded("DTEND"))
    title = str(event.get("SUMMARY", "Untitled")).strip()

    return title, start, end


# -----------------------------------------
# A. CODING CAFE SESSIONS
# -----------------------------------------

coding_titles = {
    "coding café - l1",
    "coding café - l2",
    "coding cafe - l2 makeup class"
}

coding_sessions = []

for event in events:
    title, start, end = get_info(event)

    if title.casefold() in coding_titles:
        coding_sessions.append(event)

print("\nA. CODING CAFE SESSIONS")
print("Total:", len(coding_sessions))

for event in coding_sessions:
    title, start, end = get_info(event)
    print(start.strftime("%d-%m-%Y %H:%M"), title)


# -----------------------------------------
# B. NEW YORK CALL ON 20 NOVEMBER
# -----------------------------------------

print("\nB. EVENTS ON 20 NOVEMBER 2026")

for event in events:
    title, start, end = get_info(event)

    if start.date() == date(2026, 11, 20):
        print(
            title,
            "| Starts:", start.strftime("%H:%M"),
            "| Ends:", end.strftime("%H:%M")
        )


# -----------------------------------------
# C. GYM SESSIONS IN NOVEMBER
# -----------------------------------------

gym_sessions = []

for event in events:
    title, start, end = get_info(event)

    if "gym" in title.casefold():
        if start.date().month == 11:
            gym_sessions.append(event)

print("\nC. GYM SESSIONS IN NOVEMBER")
print("Total:", len(gym_sessions))

for event in gym_sessions:
    title, start, end = get_info(event)
    print(start.strftime("%d-%m-%Y %H:%M"), title)


# -----------------------------------------
# D. TOTAL BUSY HOURS ON 18 NOVEMBER
# -----------------------------------------

day_start = datetime(2026, 11, 18, 0, 0, tzinfo=IST)
day_end = datetime(2026, 11, 19, 0, 0, tzinfo=IST)

busy_intervals = []

for event in events:
    title, start, end = get_info(event)

    # Only consider events intersecting 18 November
    if start >= day_end or end <= day_start:
        continue

    # Check Outlook busy status
    status = str(
        event.get("X-MICROSOFT-CDO-BUSYSTATUS", "BUSY")
    ).upper()

    transparency = str(event.get("TRANSP", "OPAQUE")).upper()

    if status == "FREE" or transparency == "TRANSPARENT":
        continue

    # Clip events to the boundaries of the day
    clipped_start = max(start, day_start)
    clipped_end = min(end, day_end)

    if clipped_start < clipped_end:
        busy_intervals.append((clipped_start, clipped_end))


# Merge overlapping intervals so shared time is counted once
busy_intervals.sort()

merged = []

for start, end in busy_intervals:

    if not merged or start > merged[-1][1]:
        merged.append([start, end])

    else:
        merged[-1][1] = max(merged[-1][1], end)


total_seconds = sum(
    (end - start).total_seconds()
    for start, end in merged
)

total_hours = total_seconds / 3600

print("\nD. TOTAL BUSY HOURS ON 18 NOVEMBER")
print("Busy intervals:")

for start, end in merged:
    print(start.strftime("%H:%M"), "to", end.strftime("%H:%M"))

print("Total hours:", total_hours)
