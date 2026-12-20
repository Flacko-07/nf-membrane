"""Coupon-level summaries; repeated readings remain grouped within coupon."""
from collections import defaultdict
from statistics import mean, stdev

def group_by_coupon(rows: list[dict]) -> dict[str, list[dict]]:
    grouped = defaultdict(list)
    for row in rows: grouped[row["coupon_id"]].append(row)
    return dict(grouped)

def coupon_summary(rows: list[dict], value_key: str) -> dict[str, float | int]:
    groups = group_by_coupon(rows)
    values = [mean(float(r[value_key]) for r in group if r.get(value_key) is not None)
              for group in groups.values() if any(r.get(value_key) is not None for r in group)]
    if not values: return {"n_coupon": 0, "mean": float("nan"), "sd_between_coupon": float("nan")}
    return {"n_coupon": len(values), "mean": mean(values), "sd_between_coupon": stdev(values) if len(values)>1 else 0.0}

def hysteresis_area(loading: list[tuple[float, float]], unloading: list[tuple[float, float]]) -> float:
    """Absolute trapezoid area between permeance-pressure branches on shared pressure knots."""
    def interp(points, x):
        p = sorted(points)
        for (x0,y0),(x1,y1) in zip(p,p[1:]):
            if x0 <= x <= x1: return y0 + (y1-y0)*(x-x0)/(x1-x0)
        raise ValueError("pressure outside branch range")
    knots = sorted({x for x,_ in loading} | {x for x,_ in unloading})
    return sum((knots[i+1]-knots[i])*(abs(interp(loading,knots[i])-interp(unloading,knots[i])) + abs(interp(loading,knots[i+1])-interp(unloading,knots[i+1])))/2 for i in range(len(knots)-1))
