"""Compare our outputs with the numbers the paper prints. Usage: python3 test/check_targets.py <out folder>

Match rule (frozen, in full): within 4 percent in levels and the same direction; AND, when the number has one or two digits, it must
also round to the printed digits. Both conditions hold together. "band4" = 4 percent band only (three-digit numbers);
"band4+round1" / "band4+round2" = 4 percent band AND rounds to the printed value at one / two decimals.
(Second check, 28 December 2026: the build had judged one- and two-digit numbers by rounding alone; corrected to the rule in full.)
Writes <out>/checks.txt, main verdict first. Exit 2 only when an output file is missing.
"""
import csv
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))


def rounds_to(x, printed, decimals):
    q = Decimal(1).scaleb(-decimals)
    return Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP) == Decimal(str(printed)).quantize(q)


def band4(ours, printed):
    return abs(ours / printed - 1) <= 0.04 and (ours > 0) == (printed > 0)


def judge(ours, printed, rule):
    if rule == "band4":
        return band4(ours, printed)
    if rule == "band4+round1":
        return band4(ours, printed) and rounds_to(ours, printed, 1)
    if rule == "band4+round2":
        return band4(ours, printed) and rounds_to(ours, printed, 2)
    raise ValueError(rule)


def why(ours, printed, rule):
    """Which condition failed, for the report."""
    parts = []
    if not band4(ours, printed):
        parts.append(f"outside the 4 percent band ({100 * (ours / printed - 1):+.1f} percent)")
    d = {"band4+round1": 1, "band4+round2": 2}.get(rule)
    if d and not rounds_to(ours, printed, d):
        parts.append("does not round to the printed digits")
    return "; ".join(parts)


def read(path):
    if not os.path.exists(path):
        print(f"missing output: {path}")
        sys.exit(2)
    with open(path) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    out = sys.argv[1]
    ss = read(os.path.join(out, "steady_states.tsv"))
    cal = read(os.path.join(out, "calibration.tsv"))
    with open(os.path.join(HERE, "targets.tsv")) as f:
        targets = list(csv.DictReader(f, delimiter="\t"))

    def gdp(model, sigma, region):
        for r in ss:
            if r["model"] == model and float(r["sigma"]) == float(sigma) and r["region"] == region:
                return float(r["gdp_pc_pct"])
        raise KeyError((model, sigma, region))

    def a_d(model, sigma):
        for r in cal:
            if r["model"] == model and float(r["sigma"]) == float(sigma):
                return float(r["A_D"])
        raise KeyError((model, sigma))

    lines, main_ok, main_round_only = [], True, True
    for t in targets:
        ours = gdp(t["model"], t["sigma"], t["region"]) if t["check"] in ("MAIN", "gdp") else a_d(t["model"], t["sigma"])
        ok = judge(ours, float(t["printed"]), t["rule"])
        if t["check"] == "MAIN":
            main_ok = main_ok and ok
            # the open question only: rounding alone for one- and two-digit numbers (not the frozen rule)
            d = {"band4+round1": 1, "band4+round2": 2}.get(t["rule"])
            alt = rounds_to(ours, float(t["printed"]), d) if d else ok
            main_round_only = main_round_only and alt
        what = f"{t['check']:5s} {t['model']:9s} sigma {t['sigma']} {t['region']}"
        reason = "" if ok else f" [{why(ours, float(t['printed']), t['rule'])}]"
        lines.append(f"{what}: ours {ours:.4f}  printed {t['printed']}  rule {t['rule']}  {'PASSED' if ok else 'FAILED'}{reason}  ({t['place']})")

    # calibration targets reached
    for r in cal:
        ok = abs(float(r["robot_share_A"]) - 0.04) < 1e-9 and abs(float(r["gdp_ratio_A_over_D"]) - 15) < 1e-7
        lines.append(f"calib {r['model']:9s} sigma {r['sigma']}: robot share A {float(r['robot_share_A']):.6f} (target 0.04), "
                     f"GDP ratio {float(r['gdp_ratio_A_over_D']):.6f} (target 15)  {'PASSED' if ok else 'FAILED'}")
    # Figure 5 axis ranges and direction of e (one-skill model)
    one = sorted((float(r["sigma"]), float(r["e"]), float(r["A_D"])) for r in cal if r["model"] == "one_skill")
    in_range = all(0.18 <= a <= 0.20 for _, _, a in one)
    lines.append(f"fig5  A_D inside the drawn range 0.18 to 0.20: {[round(a, 4) for _, _, a in one]}  {'PASSED' if in_range else 'FAILED'}")
    e_ok = all(0.92 <= e <= 0.98 for _, e, _ in one) and all(one[i][1] < one[i + 1][1] for i in range(len(one) - 1))
    lines.append(f"fig5  e inside 0.92 to 0.98 and rising with sigma: {[round(e, 4) for _, e, _ in one]}  {'PASSED' if e_ok else 'FAILED'}")
    # Figure 6 and page 15 to 16, directions
    rs = {(float(r["sigma"]), r["region"]): (float(r["robot_share_0"]), float(r["labor_share_0"])) for r in ss if r["model"] == "one_skill"}
    sig = sorted({k[0] for k in rs})
    d1 = abs(rs[(1.0, "D")][0] - 0.04) < 1e-9
    d2 = all(rs[(s_, "D")][0] < rs[(s_, "A")][0] and rs[(s_, "D")][1] > rs[(s_, "A")][1] for s_ in sig if s_ > 1)
    d3 = all(rs[(sig[i], "D")][0] > rs[(sig[i + 1], "D")][0] for i in range(len(sig) - 1))
    lines.append(f"fig6  robot share of D is 4 percent at sigma 1, lower than A (labor share higher) for sigma > 1, falling with sigma: "
                 f"{[round(rs[(s_, 'D')][0], 5) for s_ in sig]}  {'PASSED' if (d1 and d2 and d3) else 'FAILED'}")

    # transition (secondary)
    tpath = os.path.join(out, "transition_summary.tsv")
    if os.path.exists(tpath):
        tr = {float(r["sigma"]): r for r in read(tpath)}
        if 3.0 in tr:
            r = tr[3.0]
            ok1 = float(r["D_gdp_min_pct"]) < 0
            ok2 = float(r["D_nfa_max_share_world_gdp"]) > 0 and float(r["D_nfa_end"]) > 0
            ok3 = int(r["D_K_periods_below_initial"]) > 10
            lines.append(f"trans sigma 3: GDP of D falls in the short run (min {float(r['D_gdp_min_pct']):.2f} percent in period "
                         f"{r['D_gdp_min_period']})  {'PASSED' if ok1 else 'FAILED'}")
            lines.append(f"trans sigma 3: D lends (net assets up to {100 * float(r['D_nfa_max_share_world_gdp']):.1f} percent of world GDP; "
                         f"positive at the end)  {'PASSED' if ok2 else 'FAILED'}")
            lines.append(f"trans sigma 3: capital of D below its initial level for {r['D_K_periods_below_initial']} periods "
                         f"(\"an extended period\")  {'PASSED' if ok3 else 'FAILED'}")
        for s_, r in sorted(tr.items()):
            lines.append(f"info  transition sigma {s_:g}: min GDP D {float(r['D_gdp_min_pct']):.2f}, A {float(r['A_gdp_min_pct']):.2f}; "
                         f"peak interest rate {float(r['peak_interest_rate']):.4f}; market excess {float(r['max_market_excess']):.1e}")
    else:
        lines.append("trans not run")

    m = [ln for ln in lines if ln.startswith("MAIN")]
    head = (f"MAIN VERDICT: {'MATCH' if main_ok else 'MISS'} (one-sector model, sigma 3, Table 3: advanced 38.9 and developing 0.1)\n"
            + "\n".join(m)
            + f"\n(Open question only, not the frozen rule: judged by rounding alone, the main number would be a "
            + f"{'MATCH' if main_round_only else 'MISS'}.)\n\nALL CHECKS\n")
    text = head + "\n".join(lines) + "\n"
    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
