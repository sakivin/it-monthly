# vita-report — Claude Code Skill

A Claude Code slash command that fetches incident data from VITA and generates an executive markdown report for the IT Domain.

## Usage

```
/vita-report                          # last full calendar month
/vita-report 2026-02-01 2026-02-28    # custom date range
```

The skill fetches incidents from VITA, analyzes them, and saves a report to `vita_report_YYYY-MM.md` in the project root.

## Prerequisites

**Python 3.8+** and the following packages:

```bash
pip install -r .claude/commands/vita-report/requirements.txt
playwright install chromium
```

## Authentication

The script authenticates via Okta using a browser session. On first run (or when the session expires) it will open a Chromium browser window — sign in with your Vinted Okta credentials and the script will continue automatically. The session cookie is saved to `.vita_session.json` in the project root for reuse.

> **Note:** `.vita_session.json` contains an auth cookie — do not commit it to version control. Add it to `.gitignore`.

## Team scope

This skill is scoped to the **IT Domain** team (`TEAM_ID` in `fetch_vita_incidents.py`). To use it for a different team, update the `TEAM_ID` constant with the target team's UUID from VITA.

## Output

Reports are saved as `vita_report_YYYY-MM.md` in the project root and printed to the conversation. The report includes:

- Incident summary table (count, priority breakdown, status, postmortems, follow-up actions)
- Per-incident details (team, duration, impact, postmortem link)
- Key findings & patterns
- Recommendations for leadership

## Files

```
.claude/commands/
├── vita-report.md                  ← skill definition (the slash command)
└── vita-report/
    ├── fetch_vita_incidents.py     ← fetches incidents from VITA GraphQL API
    ├── requirements.txt            ← Python dependencies
    └── README.md                   ← this file
```
