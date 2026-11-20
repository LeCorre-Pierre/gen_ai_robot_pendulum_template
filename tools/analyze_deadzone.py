import json, statistics, sys

p = r"D:\Projects\gen_ai_robot_pendulum_deepseek\parts\motors-deadzone.json"
d = json.load(open(p))
s = d["samples"]
print("type:", d.get("type"), "declared n:", d.get("n"), "actual:", len(s))
print("keys:", sorted(s[0].keys()))
print("phases:", sorted({x["phase"] for x in s}))
print("drive range:", min(x["drive"] for x in s), max(x["drive"] for x in s))
print("vel ranges: L", min(x["vel_l"] for x in s), max(x["vel_l"] for x in s),
      " R", min(x["vel_r"] for x in s), max(x["vel_r"] for x in s))
dt = [s[i+1]["ts_ms"] - s[i]["ts_ms"] for i in range(len(s)-1)]
print("dt ms: median", statistics.median(dt), "min", min(dt), "max", max(dt))
print("duration s:", (s[-1]["ts_ms"] - s[0]["ts_ms"]) / 1000)

# distinct drive levels and their mean velocity
from collections import defaultdict
lv = defaultdict(list)
for x in s:
    lv[round(x["drive"], 3)].append((x["vel_l"], x["vel_r"]))

print(f"\n{'drive':>6} {'n':>5} {'vL_mean':>8} {'vR_mean':>8} {'vL_absmax':>9} {'vR_absmax':>9}")
for k in sorted(lv):
    if k > 0.40:
        break
    v = lv[k]
    ml = statistics.fmean(a for a, b in v)
    mr = statistics.fmean(b for a, b in v)
    print(f"{k:>6.2f} {len(v):>5} {ml:>8.2f} {mr:>8.2f} {max(abs(a) for a,b in v):>9.0f} {max(abs(b) for a,b in v):>9.0f}")

# first drive where median velocity is non-zero
print("\nfirst non-zero motion per wheel (median |v| > 0.5 over the level):")
for side in ("vel_l", "vel_r"):
    for k in sorted(lv):
        vals = [x[side] for x in s if round(x["drive"], 3) == k]
        if statistics.median([abs(v) for v in vals]) > 0.5:
            print(f"  {side}: drive={k}")
            break

# percent of idle samples with spurious counts
idle = [x for x in s if x["drive"] == 0.0]
nz = [x for x in idle if x["vel_l"] or x["vel_r"]]
print(f"\nidle samples: {len(idle)}, with nonzero vel: {len(nz)} ({100*len(nz)/max(1,len(idle)):.1f}%)")
