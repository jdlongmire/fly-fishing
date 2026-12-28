"""Fetch the Center Hill Dam generation preschedule and interpret it for wading.

Source: United States Army Corps of Engineers (USACE) Nashville District
preschedule page, the same route the Longmire Home dashboard uses.
The page is HTML with no cross-origin access for a static site, so this
script writes generation.json as the snapshot the guide page reads.
Refresh by running this script and committing generation.json.

Interpretation is deterministic and conservative; rules are in the output.
Preschedule rows are hour-ending megawatts (MW): Center Hill 45 to 55 MW
is one unit, above that is two or more units, per the page note.
"""
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://www.lrn-wc.usace.army.mil/preschedule.shtml"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
DAYLIGHT = (7, 18)          # 7 AM to 6 PM Central counts as fishable daylight
GOOD_WINDOW_HOURS = 4
BUFFER = 3                  # hours after generation stops before wading, dam reach
                            # downstream drain-down runs longer; see buffer_note


def units_from_mw(mw):
    if mw < 20:
        return 0
    if mw <= 60:
        return 1
    return 2


def fetch_days():
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", "ignore")
    days = []
    current = None
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"<[^>]+>", "", c).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        if not cells:
            continue
        if "Center Hill" in cells:
            current = {"day_label": cells[0], "idx": cells.index("Center Hill"),
                       "hours_mw": {}}
            days.append(current)
        elif current and re.fullmatch(r"\d{4}", cells[0] or ""):
            try:
                mw = float(cells[current["idx"]])
            except Exception:
                continue
            # Row label is hour-ending: 0400 covers 3 AM to 4 AM.
            current["hours_mw"][int(cells[0][:2]) - 1] = mw
    out = []
    for d in days[:2]:
        date = datetime.strptime(d["day_label"], "%d%b%Y").date()
        out.append({"date": date.isoformat(), "hours_mw": d["hours_mw"]})
    return out


def interpret(days):
    plan = {}
    for d in days:
        for h, mw in d["hours_mw"].items():
            plan[(d["date"], h)] = units_from_mw(mw)
    out = []
    for d in days:
        day = datetime.strptime(d["date"], "%Y-%m-%d").date()
        hours = []
        for h in range(24):
            g = plan.get((d["date"], h))
            if g is None:
                status = "unknown"
            elif g != 0:
                status = "gen"
            else:
                status = "wade"
                for k in range(1, BUFFER + 1):
                    t = datetime.combine(day, datetime.min.time()) + timedelta(hours=h - k)
                    p = plan.get((t.date().isoformat(), t.hour))
                    if p not in (None, 0):
                        status = "settling"
                        break
            hours.append({"hour": h, "units": g,
                          "mw": d["hours_mw"].get(h), "status": status})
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
        out.append({"date": d["date"], "hours": hours,
                    "windows": windows, "verdict": verdict})
    return out


def main():
    days = fetch_days()
    if not days:
        raise SystemExit("No Center Hill preschedule rows parsed")
    result = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="minutes"),
        "dam": "Center Hill Dam",
        "source": URL,
        "source_name": "United States Army Corps of Engineers Nashville District preschedule",
        "timezone": "Central",
        "buffer_hours": BUFFER,
        "buffer_note": "Strip marks 3 hours after generation stops as settling, a dam-reach allowance. Drain-down downstream runs longer: published timing puts safe wading at Lancaster at least 3 hours after shutoff, Happy Hollow 6 to 7 hours, Betty's Island 8 or more after a long run. Pulse arrival after a unit starts: Lancaster about 45 minutes, Happy Hollow about 1.5 hours, Betty's Island just short of 3 hours, Stonewall Bridge about 6 hours.",
        "rules": {"daylight_central": DAYLIGHT,
                  "good_window_hours": GOOD_WINDOW_HOURS,
                  "mw_to_units": "0 MW off; 45 to 55 MW one unit; above that two or more units"},
        "days": interpret(days),
    }
    (ROOT / "generation.json").write_text(json.dumps(result, indent=1) + "\n")
    print([(d["date"], d["verdict"], d["windows"]) for d in result["days"]])


if __name__ == "__main__":
    main()
