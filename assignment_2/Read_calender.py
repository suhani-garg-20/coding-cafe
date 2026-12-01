
import icalendar
import recurring_ical_events

from datetime import date, datetime
from zoneinfo import ZoneInfo

# Indian Standard Time
IST = ZoneInfo("Asia/Kolkata")

# Open and read the calendar
with open("raghav-calendar.ics", "rb") as f:
    cal = icalendar.Calendar.from_ical(f.read())

# Expand all recurring events between these dates
for event in recurring_ical_events.of(cal).between(
    date(2026, 11, 19),
    date(2026, 11, 20)
):
    start = event.decoded("DTSTART")
    end = event.decoded("DTEND")

    print(
        start,
        end,
        event["SUMMARY"],
        event.get("X-MICROSOFT-CDO-BUSYSTATUS")
    )
