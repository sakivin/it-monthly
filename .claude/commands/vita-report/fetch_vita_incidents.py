#!/usr/bin/env python3
"""
Fetch VITA incident report for IT Domain via GraphQL.
Opens a browser for Okta login if session is missing/expired.

Usage:
  python3 fetch_vita_incidents.py                        # last full month
  python3 fetch_vita_incidents.py 2026-02-01 2026-02-28  # custom range
"""

import json
import sys
import time
import requests
from datetime import date, timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright

VITA_BASE = "https://vita.svc.vinted.com"
GRAPHQL_URL = "https://vita-api.int.vinted.com/graphql"
TEAM_ID = "7a80050f-a87c-445a-887f-52139e00ee4f"

GRAPHQL_QUERY = """
query ITDomainIncidents($opts: IncidentsQueryOptions!) {
  incidents(queryOptions: $opts) {
    id
    key
    title
    description
    priority
    status
    slackChannelName
    startedAt
    detectedAt
    recoveredAt
    resolvedAt
    closedAt
    postmortemLink {
      externalUrl
      completedAt
    }
    impactedBusinessUnits
    coordinator { id name email }
    reporter { id name email }
    ownerTeam { id name }
    metadata { createdAt updatedAt }
    followupActions {
      id
      title
      description
      completedAt
      dueAt
      jiraIssueKey
      kind
    }
  }
}
"""

COOKIE_NAME = "__Secure-authjs.session-token"
COOKIE_FILE = Path(__file__).parent / ".vita_session.json"


def last_full_month():
    today = date.today()
    first_of_this_month = today.replace(day=1)
    last_day_prev = first_of_this_month - timedelta(days=1)
    first_day_prev = last_day_prev.replace(day=1)
    return first_day_prev, last_day_prev


def load_saved_cookie():
    if COOKIE_FILE.exists():
        try:
            return json.loads(COOKIE_FILE.read_text())["value"]
        except Exception:
            pass
    return None


def save_cookie(value):
    COOKIE_FILE.write_text(json.dumps({"name": COOKIE_NAME, "value": value}))


def fetch_incidents(cookie_value, date_from, date_to):
    resp = requests.post(
        GRAPHQL_URL,
        json={
            "query": GRAPHQL_QUERY,
            "variables": {
                "opts": {
                    "since": f"{date_from}T00:00:00Z",
                    "until": f"{date_to}T23:59:59Z",
                    "ownerTeamIds": [TEAM_ID],
                }
            },
        },
        cookies={COOKIE_NAME: cookie_value},
        timeout=15,
    )
    if resp.status_code == 200:
        data = resp.json()
        if "errors" not in data:
            return data["data"]["incidents"]
    return None


def browser_login():
    print("Opening browser for VITA login. Please sign in with Okta...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.goto(f"{VITA_BASE}/incidents")

        print("Waiting for login to complete...")
        deadline = time.time() + 300
        session_cookie = None
        while time.time() < deadline:
            cookies = context.cookies()
            session_cookie = next((c for c in cookies if c["name"] == COOKIE_NAME), None)
            if session_cookie:
                break
            time.sleep(2)

        browser.close()

        if not session_cookie:
            print("Timed out waiting for login.")
            sys.exit(1)

        print("Login successful.")
        return session_cookie["value"]


def main():
    # Parse optional date args
    if len(sys.argv) == 3:
        date_from = sys.argv[1]
        date_to = sys.argv[2]
    elif len(sys.argv) == 1:
        d_from, d_to = last_full_month()
        date_from = str(d_from)
        date_to = str(d_to)
    else:
        print("Usage: fetch_vita_incidents.py [YYYY-MM-DD YYYY-MM-DD]")
        sys.exit(1)

    # Try saved session first
    cookie_value = load_saved_cookie()
    if cookie_value:
        incidents = fetch_incidents(cookie_value, date_from, date_to)
        if incidents is None:
            print("Session expired, re-authenticating...")
            cookie_value = None

    # Login via browser if needed
    if not cookie_value:
        cookie_value = browser_login()
        save_cookie(cookie_value)
        incidents = fetch_incidents(cookie_value, date_from, date_to)
        if incidents is None:
            print("Failed to fetch incidents after login.")
            sys.exit(1)

    incidents.sort(key=lambda x: x["key"], reverse=True)

    output = {
        "date_from": date_from,
        "date_to": date_to,
        "team_id": TEAM_ID,
        "incidents": incidents,
    }

    output_file = Path.cwd() / "vita_incidents.json"
    output_file.write_text(json.dumps(output, indent=2, ensure_ascii=False))
    print(f"Fetched {len(incidents)} incidents ({date_from} to {date_to})")
    print(f"Saved to: vita_incidents.json")


if __name__ == "__main__":
    main()
