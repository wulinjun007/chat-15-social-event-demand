# Top3 对照：lifelines KaplanMeierFitter 与 dateutil.rrule。python t3_top3.py t3_input.json > t3_py.json
import json, sys, datetime
import lifelines, dateutil
from lifelines import KaplanMeierFitter
from dateutil.rrule import rrule, WEEKLY, MONTHLY, weekday
inp = json.load(open(sys.argv[1]))
res = {"versions": {"lifelines": lifelines.__version__, "dateutil": dateutil.__version__}, "km": [], "rrule": []}
for case in inp["lapseN"]:
    k = KaplanMeierFitter().fit(case["durations"], event_observed=case["events"])
    sf = k.survival_function_
    py = {int(t): round(float(v), 3) for t, v in zip(sf.index, sf.iloc[:, 0])}
    site = {int(p["t"]): p["s"] for p in case["km"]}
    diff = max(abs(py[t] - s) for t, s in site.items() if t in py) if site else 0
    missing = [t for t in site if t not in py]
    res["km"].append({"lapseN": case["n"], "site": site, "lifelines": py, "maxAbsDiff": round(diff, 6), "missingT": missing, "median": None if k.median_survival_time_ == float("inf") else float(k.median_survival_time_)})
for s in inp["schedule"]:
    rr = s["rr"]; start = datetime.datetime.fromisoformat(s["start"])
    wd = [weekday(d) if "nth" not in rr else weekday(d)(rr["nth"]) for d in rr["byweekday"]]
    g = rrule(WEEKLY if rr["freq"] == "WEEKLY" else MONTHLY, interval=rr.get("interval", 1), byweekday=wd, dtstart=start, count=s["count"])
    py = [d.date().isoformat() for d in g]
    res["rrule"].append({"name": s["name"], "site": s["site"], "dateutil": py, "same": py == s["site"]})
print(json.dumps(res, ensure_ascii=False, indent=1))
