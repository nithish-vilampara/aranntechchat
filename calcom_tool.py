"""Cal.com API v2 helpers."""

import os

import httpx


BASE_URL = "https://api.cal.com/v2"


def _config_error() -> dict | None:
    missing = [name for name in ("CALCOM_API_KEY", "CALCOM_EVENT_TYPE_ID") if not os.getenv(name)]
    return {"error": f"Missing configuration: {', '.join(missing)}"} if missing else None


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {os.environ['CALCOM_API_KEY']}",
        "cal-api-version": "2024-08-13",
        "Content-Type": "application/json",
    }


def get_available_slots(start_date: str, end_date: str, timezone: str = "UTC") -> dict:
    error = _config_error()
    if error:
        return error
    params = {"eventTypeId": os.environ["CALCOM_EVENT_TYPE_ID"], "startTime": start_date,
              "endTime": end_date, "timeZone": timezone}
    try:
        response = httpx.get(f"{BASE_URL}/slots/available", headers=_headers(), params=params, timeout=15)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as exc:
        return {"error": f"Unable to retrieve availability: {exc}"}


def create_booking(name: str, email: str, start_time: str, timezone: str = "UTC", notes: str = "") -> dict:
    error = _config_error()
    if error:
        return error
    payload = {"eventTypeId": os.environ["CALCOM_EVENT_TYPE_ID"], "start": start_time,
               "attendee": {"name": name, "email": email, "timeZone": timezone},
               "metadata": {"notes": notes}}
    try:
        response = httpx.post(f"{BASE_URL}/bookings", headers=_headers(), json=payload, timeout=15)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as exc:
        return {"error": f"Unable to create booking: {exc}"}
