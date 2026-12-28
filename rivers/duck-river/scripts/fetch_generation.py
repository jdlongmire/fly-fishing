"""Fetch the TVA release schedule for Normandy Dam and interpret it for wading.

Writes generation.json next to the Elk River guide index.html.
Adapted from the SoHo-Watauga guide fetch_generation.py pattern.
Interpretation is deterministic and conservative; rules are in the output.
"""
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
DAYLIGHT = (7, 18)          # 7 AM to 6 PM Central counts as fishable daylight
GOOD_WINDOW_HOURS = 4
BUFFER = 4                  # guide allowance: no wading during a high release or for 4 hours after it drops
CODE = "NRMT1"


def get(kind):
    req = urllib.request.Request(
        f"https://www.tva.com/RestApi/{kind}/{CODE}?format=json",
        headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def hour(token):
    token = token.strip()
    token = re.sub(r"\s*(CST|CDT|EST|EDT)$", "", token, flags=re.I)
    if token.lower() == "midnight":
        return 0
    if token.lower() == "noon":
        return 12
    m = re.match(r"(\d{1,2})\s*(AM|PM)", token, re.I)
    h = int(m.group(1)) % 12
    return h + (12 if m.group(2).upper() == "PM" else 0)


def hourly_plan(releases):
    plan = {}
    for row in releases:
        day = datetime.strptime(row["Day"], "%m/%d/%Y").date()
        start_s, end_s = [t.strip() for t in row["Time"].split("-", 1)]
        start, end = hour(start_s), hour(end_s)
        if end == 0:
            end = 24
        for h in range(start, end):
            plan[(day, h)] = row["Generators"].strip()
    return plan


def interpret(plan):
    days = sorted({d for d, _ in plan})
    out = []
    for day in days:
        hours = []
        for h in range(24):
            g = plan.get((day, h))
            prev = []
            for k in range(1, BUFFER + 1):
                t = datetime.combine(day, datetime.min.time()) + timedelta(hours=h - k)
                prev.append(plan.get((t.date(), t.hour)))
            if g is None:
                status = "unknown"
            elif g != "0":
                status = "gen"
            elif any(p not in (None, "0") for p in prev):
                status = "settling"
            else:
                status = "wade"
            hours.append({"hour": h, "generators": g, "status": status})
        windows, run = [], None
        for x in hours:
            if x["status"] == "wade" and DAYLIGHT[0] <= x["hour"] < DAYLIGHT[1]:
                run = run or [x["hour"], x["hour"]]
                run[1] = x["hour"] + 1
            else:
                if run:
                    windows.append(run)
                run = None
        if run:
            windows.append(run)
        known = [x for x in hours if DAYLIGHT[0] <= x["hour"] < DAYLIGHT[1]
                 and x["status"] != "unknown"]
        if len(known) < (DAYLIGHT[1] - DAYLIGHT[0]):
            verdict = "partial"
        elif any(b - a >= GOOD_WINDOW_HOURS for a, b in windows):
            verdict = "good"
        elif windows:
            verdict = "short"
        else:
            verdict = "no"
        out.append({"date": day.isoformat(), "hours": hours,
                    "windows": windows, "verdict": verdict})
    return out


def forecast_days(predicted):
    """Non-power dam: no hourly unit schedule. Outlook per forecast day from
    predicted average outflow against wading bands: 200 cfs or less wadeable,
    201 to 399 settling/caution, 400 or more no wading and access closures."""
    out = []
    for p in predicted:
        try:
            cfs = float(str(p.get("AverageOutflow", "")).replace(",", ""))
        except ValueError:
            cfs = None
        if cfs is None:
            status, verdict = "unknown", "partial"
        elif cfs <= 200:
            status, verdict = "wade", "good"
        elif cfs < 400:
            status, verdict = "settling", "short"
        else:
            status, verdict = "gen", "no"
        hours = [{"hour": h, "generators": None, "status": status} for h in range(24)]
        windows = [[DAYLIGHT[0], DAYLIGHT[1]]] if status == "wade" else []
        day = datetime.strptime(p["Day"], "%m/%d/%Y").date()
        out.append({"date": day.isoformat(), "hours": hours,
                    "windows": windows, "verdict": verdict,
                    "basis": "forecast average outflow, no hourly unit schedule published"})
    return out


def main():
    releases = get("generation-releases")
    observed = get("observed-data-48-hours")
    predicted = get("predicted-data")
    messages = get("lake-messages")
    last = observed[-1] if observed else {}
    result = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="minutes"),
        "dam": "Normandy Dam",
        "code": CODE,
        "timezone": "Central",
        "buffer_hours": BUFFER,
        "buffer_note": "Normandy is a non-power dam, so TVA publishes no hourly generation schedule; the generation-releases feed returns empty. Guide allowance: no wading during a high release or for 4 hours after it drops back to wadeable flow. Ideal wading at a release of 200 cfs or less; Dement Bridge and Three Forks Bridge access can close at 400 cfs or higher.",
        "rules": {"daylight_central": DAYLIGHT, "good_window_hours": GOOD_WINDOW_HOURS},
        "latest": {"day": last.get("Day"), "time": last.get("Time"),
                   "cfs": last.get("AverageHourlyDischarge"),
                   "reservoir_ft": last.get("ReservoirElevation"),
                   "tailwater_ft": last.get("TailwaterElevation")},
        "forecast": [{"day": p["Day"], "avg_outflow_cfs": p.get("AverageOutflow"),
                      "avg_inflow_cfs": p.get("AverageInflow")} for p in predicted],
        "notice": next((m["Message"].strip() for m in messages
                        if m.get("Message", "").strip()), ""),
        "releases_raw": releases,
        "days": interpret(hourly_plan(releases)) if releases else forecast_days(predicted),
    }
    (ROOT / "generation.json").write_text(json.dumps(result, indent=1) + "\n")
    print([(d["date"], d["verdict"], d["windows"]) for d in result["days"]],
          "latest", result["latest"], "notice", result["notice"])


if __name__ == "__main__":
    main()
