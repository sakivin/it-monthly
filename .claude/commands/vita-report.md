# VITA Incident Report

Generate an executive markdown report from VITA incident data for the IT Domain.

## Instructions

The user may optionally pass a date range as arguments: `/vita-report 2026-02-01 2026-02-28`
If no arguments are given, default to the last full calendar month.

**$ARGUMENTS**

### Step 1 — Check dependencies

Run the dependency check:

```bash
python3 -c "import requests; import playwright" 2>&1
```

If this produces an `ImportError` or `ModuleNotFoundError`, stop and inform the user:

> Dependencies are missing. Please run the following to install them:
> ```bash
> pip install -r .claude/commands/vita-report/requirements.txt
> playwright install chromium
> ```
> Then re-run `/vita-report`.

Do not proceed to the next step until dependencies are confirmed present.

### Step 2 — Fetch incident data

Run the fetch script with the appropriate date range:

- If arguments were provided, parse them as `DATE_FROM` and `DATE_TO` (format: YYYY-MM-DD)
- If no arguments, use last full calendar month (let the script default handle it — run with no args)

```bash
# With custom range:
python3 .claude/commands/vita-report/fetch_vita_incidents.py DATE_FROM DATE_TO

# Default (last full month):
python3 .claude/commands/vita-report/fetch_vita_incidents.py
```

If the script opens a browser for login, wait for the user to authenticate, then re-run.

If the script fails with a `ConnectionError` or `NameResolutionError` mentioning `vita-api.int.vinted.com`, stop and inform the user:

> Unable to reach the VITA API. This is an internal service — are you connected to the Vinted VPN? Please connect and re-run `/vita-report`.

### Step 3 — Read the data

Read `vita_incidents.json` — it contains `date_from`, `date_to`, and `incidents` array.

### Step 4 — Generate the executive report

Analyze the incidents and write a markdown report to `vita_report_YYYY-MM.md` (use the month of `date_from`).

The report must be written for **engineering leadership / executives** — concise, insight-driven, no raw JSON dumps.

Use this structure:

---

```markdown
# IT Domain Incident Report — [Month Year]
**Period:** [date_from] – [date_to]
**Generated:** [today's date]

## Summary

| Metric | Value |
|--------|-------|
| Total incidents | N |
| By priority | P1: N · P2: N · P3: N · P4: N · P5: N |
| By status | Closed: N · Recovered: N · Open: N |
| Postmortems completed | N / N required |
| Open follow-up actions | N |

[2–3 sentence narrative: what was the overall incident load, any notable patterns or trends]

## Incidents by Priority

### 🔴 P1 Emergency / 🟠 P2 Severe / 🟡 P3 High
(only include sections that have incidents)

For each incident:
**#[key] [title]**
- **Team:** [ownerTeam.name]
- **Status:** [status] | **Detected:** [detectedAt date] | **Duration:** [detectedAt→recoveredAt or closedAt, in minutes/hours]
- **Impact:** [impactedBusinessUnits, or "Not specified"]
- **Description:** [description, max 2 sentences]
- **Postmortem:** [link if exists, else "Not required" or "Pending"]
- **Follow-up actions:** [count and titles, or "None"]

### 🔵 P4 Medium / ⚪ P5 Low / ❓ Unclear
(same format but more compact — group if many)

## Key Findings & Patterns

[3–5 bullet points: recurring systems, teams with most incidents, slow recoveries, missing postmortems, etc.]

## Follow-up Actions Status

Only include if there are any follow-up actions across all incidents.
Table with: Incident # | Action | Assignee | Due | Status

## Recommendations

[2–4 concrete, actionable recommendations for leadership based on the data]
```

---

### Output

- Save the report to `vita_report_YYYY-MM.md`
- Print the full report to the conversation so the user can review it
