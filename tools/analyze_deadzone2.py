import json, statistics
from collections import defaultdict

p = r"D:\Projects\gen_ai_robot_pendulum_deepseek\parts\motors-deadzone.json"
s = json.load(open(p))["samples"]

ph = defaultdict(list)
for x in s:
    ph[x["phase"]].append(x)

print(f"{'phase':>5} {'t0_ms':>8} {'dur_s':>6} {'n':>5} {'drive_min':>9} {'drive_max':>9} "
      f"{'vL_mean':>8} {'vR_mean':>8} {'vL_min':>7} {'vL_max':>7} {'vR_min':>7} {'vR_max':>7}")
for k in sorted(ph):
    v = ph[k]
    print(f"{k:>5} {v[0]['ts_ms']:>8} {(v[-1]['ts_ms']-v[0]['ts_ms'])/1000:>6.1f} {len(v):>5} "
          f"{min(x['drive'] for x in v):>9.2f} {max(x['drive'] for x in v):>9.2f} "
          f"{statistics.fmean(x['vel_l'] for x in v):>8.2f} {statistics.fmean(x['vel_r'] for x in v):>8.2f} "
          f"{min(x['vel_l'] for x in v):>7.0f} {max(x['vel_l'] for x in v):>7.0f} "
          f"{min(x['vel_r'] for x in v):>7.0f} {max(x['vel_r'] for x in v):>7.0f}")

# steady-state relation drive -> mean speed, only phases with long constant drive
print("\n-- steady samples (|v|>0, same sign as drive) --")
rows = []
for x in s:
    if x["drive"] != 0 and abs(x["vel_l"]) > 2:
        rows.append((x["drive"], x["vel_l"], x["vel_r"]))
print("n:", len(rows))

# fit linear v = k*(drive - d0) using negative branch
neg = [(d, vl) for d, vl, vr in rows if d < 0]
pos = [(d, vl) for d, vl, vr in rows if d > 0]
for name, br in (("neg", neg), ("pos", pos)):
    if len(br) < 10:
        print(name, "too few", len(br)); continue
    md = statistics.fmean(d for d, v in br)
    mv = statistics.fmean(v for d, v in br)
    num = sum((d-md)*(v-mv) for d, v in br)
    den = sum((d-md)**2 for d, v in br)
    k = num/den
    d0 = md - mv/k
    print(f"{name}: n={len(br)} slope={k:.1f} counts/s per unit drive, x-intercept d0={d0:.3f}")
