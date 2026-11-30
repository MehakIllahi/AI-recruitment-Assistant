import os

from datetime import datetime, timedelta

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/calendar"
]


def authenticate():

    creds = None

    token_path = "credentials/token.json"
    credentials_path = "credentials/credentials.json"

    if os.path.exists(token_path):

        creds = Credentials.from_authorized_user_file(
            token_path,
            SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:

            creds.refresh(Request())

        else:

            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_path,
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open(token_path, "w") as token:

            token.write(creds.to_json())

    service = build(
        "calendar",
        "v3",
        credentials=creds
    )

    return service


def schedule_interview(

    candidate_email,

    title,

    description,

    interview_date,

    interview_time,

    interviewer_email=None,

    interview_end_time=None

):

    service = authenticate()

    start = datetime.strptime(

        f"{interview_date} {interview_time}",

        "%Y-%m-%d %H:%M"

    )

    if interview_end_time:

        end = datetime.strptime(

            f"{interview_date} {interview_end_time}",

            "%Y-%m-%d %H:%M"

        )

    else:

        end = start + timedelta(hours=1)

    event = {

        "summary": title,

        "description": description,

        "start": {

            "dateTime": start.isoformat(),

            "timeZone": "Asia/Kolkata"

        },

        "end": {

            "dateTime": end.isoformat(),

            "timeZone": "Asia/Kolkata"

        },

        "attendees": [

            {
                "email": candidate_email
            }

        ] + (

            [{"email": interviewer_email}] if interviewer_email else []

        ),

        "conferenceData": {

            "createRequest": {

                "requestId": f"{candidate_email}-{start.timestamp()}"

            }

        }

    }

    created_event = (

        service.events()

        .insert(

            calendarId="primary",

            body=event,

            conferenceDataVersion=1,

            sendUpdates="all"

        )

        .execute()

    )

    meet_link = None

    if "conferenceData" in created_event:

        entry = created_event["conferenceData"].get(

            "entryPoints",

            []

        )

        if entry:

            meet_link = entry[0]["uri"]

    return {

        "calendar_link": created_event.get("htmlLink"),

        "meet_link": meet_link

    }


# ============================================================
# Interviewer Availability (Google Calendar freebusy)
# ============================================================
#
# NOTE: this queries freebusy for `calendar_email` using the credentials
# stored in credentials/token.json (the single Google account this app
# already authenticates as). That account needs "See all event details"
# permission on the interviewer's calendar for this to return real busy
# blocks -- typical for a Google Workspace domain where calendars are
# shared internally. If permission isn't there, Google returns an empty
# busy list rather than an error, so we treat "no data" as "assume free"
# and let a human catch conflicts -- this is a best-effort check, not a
# guarantee.

WORK_START_HOUR = 10
WORK_END_HOUR = 18
SLOT_MINUTES = 60


def get_busy_slots(calendar_email, date_str):

    service = authenticate()

    day_start = f"{date_str}T00:00:00+05:30"
    day_end = f"{date_str}T23:59:59+05:30"

    body = {
        "timeMin": day_start,
        "timeMax": day_end,
        "timeZone": "Asia/Kolkata",
        "items": [{"id": calendar_email}],
    }

    result = service.freebusy().query(body=body).execute()

    calendar_data = result.get("calendars", {}).get(calendar_email, {})

    return calendar_data.get("busy", [])


def find_available_slots(

    calendar_email,

    date_str,

    duration_minutes=SLOT_MINUTES

):
    """
    Returns a list of "HH:MM" strings for open interview slots on the
    given date, within working hours, that don't overlap a busy block.
    """

    busy = get_busy_slots(calendar_email, date_str)

    busy_ranges = [
        (
            datetime.fromisoformat(b["start"]),
            datetime.fromisoformat(b["end"])
        )
        for b in busy
    ]

    day = datetime.strptime(date_str, "%Y-%m-%d")

    slot_start = day.replace(
        hour=WORK_START_HOUR, minute=0, tzinfo=busy_ranges[0][0].tzinfo
        if busy_ranges else None
    )

    day_end = day.replace(
        hour=WORK_END_HOUR, minute=0, tzinfo=busy_ranges[0][0].tzinfo
        if busy_ranges else None
    )

    open_slots = []

    while slot_start + timedelta(minutes=duration_minutes) <= day_end:

        slot_end = slot_start + timedelta(minutes=duration_minutes)

        overlaps = any(
            slot_start < b_end and slot_end > b_start
            for b_start, b_end in busy_ranges
        )

        if not overlaps:
            open_slots.append(slot_start.strftime("%H:%M"))

        slot_start += timedelta(minutes=duration_minutes)

    return open_slots


def find_next_available_slot(

    calendar_email,

    start_date=None,

    search_days=7,

    duration_minutes=SLOT_MINUTES

):
    """
    Scans forward from start_date (default: tomorrow) for the first open
    slot on the interviewer's calendar. Returns (date_str, time_str) or
    None if nothing free turns up within search_days.
    """

    day = (
        datetime.strptime(start_date, "%Y-%m-%d")
        if start_date else datetime.now()
    ) + timedelta(days=1)

    for _ in range(search_days):

        date_str = day.strftime("%Y-%m-%d")

        # Skip weekends.
        if day.weekday() < 5:

            try:
                slots = find_available_slots(
                    calendar_email, date_str, duration_minutes
                )
            except Exception as e:
                print("AVAILABILITY CHECK ERROR:", e)
                slots = []

            if slots:
                return date_str, slots[0]

        day += timedelta(days=1)

    return None