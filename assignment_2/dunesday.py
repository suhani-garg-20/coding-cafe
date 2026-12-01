import requests
import json

from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

from prework_reference import TimeSlot, free_slots, load_events

IST = ZoneInfo("Asia/Kolkata")