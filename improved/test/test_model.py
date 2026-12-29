"""Unit tests and planted errors. Usage: python3 test/test_model.py <inputs folder>

Each check below is written from the paper's equations, not from the model code. The planted errors flip one switch of
code/settings.py; each must make at least one check fail. Exit 1 if any unit test fails or any planted error goes unseen.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))

import model  # noqa: E402
from settings import SETTINGS  # noqa: E402

PAPER_RATE = None  # set in main: 1/beta - 1 + delta, eqs. 4 and 5


def checks(p, s):
    """Return {name: passed} for every model, sigma and region under settings s."""
    res = {}
    for mdl in ("one_skill", "two_skill"):
        for sigma in (1.0, 2.0, 3.0):
            o = model.long_run(p, mdl, sigma, s)
            e = o["e"]
            for key in ("A0", "A1", "D0", "D1"):
                ss = o[key]
                tag = f"{mdl} sigma {sigma:g} {key}"
                # first-order conditions at the paper's rate
                res[f"FOC at r = 1/beta - 1 + delta, {tag}"] = (abs(ss["rK"] / PAPER_RATE - 1) < 1e-10
                                                                and abs(ss["rZ"] / PAPER_RATE - 1) < 1e-10)
                # factor shares add to one (constant returns)
                tot = ss["share_labor"] + ss["share_skill"] + ss["share_capital"] + ss["share_robot"]
                res[f"shares sum to 1, {tag}"] = abs(tot - 1) < 1e-10
                # eq. 6: Z/L = ((1-e)/e) b^(sigma-1) (w / r^Z)^sigma
                rhs = (1 - e) / e * ss["b"] ** (sigma - 1) * (ss["w"] / PAPER_RATE) ** sigma
                res[f"eq. 6, {tag}"] = abs((ss["Z"] / ss["L"]) / rhs - 1) < 1e-8
            # eq. 8 (initial steady state): (Z_A/L_A)/(Z_D/L_D) = (w_A/w_D)^sigma
            a, d = o["A0"], o["D0"]
            res[f"eq. 8, {mdl} sigma {sigma:g}"] = abs(((a["Z"] / a["L"]) / (d["Z"] / d["L"])) / (a["w"] / d["w"]) ** sigma - 1) < 1e-8
            # calibration targets in the paper's definitions (gross rate, Section 3.4)
            res[f"robot share of A is 0.04 (gross rate), {mdl} sigma {sigma:g}"] = abs(o["A0"]["rZ"] * o["A0"]["Z"] / o["A0"]["Y"] - p["robot_share_target"]) < 1e-9
            # GDP per person computed here from Y and the whole labor force L + S (Table 3 title), not read from the model's gdp_pc
            # (second check, 28 December 2026: the earlier test read the model's own ratio and could not see a wrong divisor)
            pc = lambda ss: ss["Y"] / (ss["L"] + ss["S"])
            res[f"GDP ratio is 15, {mdl} sigma {sigma:g}"] = abs(pc(o["A0"]) / pc(o["D0"]) - p["gdp_ratio_target"]) < 1e-7
            for reg in ("A", "D"):
                res[f"GDP change per person from Y / (L + S), {mdl} sigma {sigma:g} {reg}"] = abs(
                    100 * (pc(o[reg + "1"]) / pc(o[reg + "0"]) - 1) - o["gdp_pct_" + reg]) < 1e-9
    return res


def main():
    global PAPER_RATE
    p = model.read_parameters(sys.argv[1])
    PAPER_RATE = 1 / p["beta"] - 1 + p["deltaK"]
    failures = 0

    base = checks(p, SETTINGS)
    bad = [k for k, v in base.items() if not v]
    print(f"unit checks under the frozen settings: {len(base) - len(bad)} of {len(base)} passed")
    for k in bad:
        print("  FAILED", k)
    failures += len(bad)

    # Cobb-Douglas case in closed form: with r fixed, Y scales by b^(robot share / (1 - alpha - robot share))
    o = model.long_run(p, "one_skill", 1.0)
    rs = p["robot_share_target"]
    closed = 100 * (p["b_multiplier"] ** (rs / (1 - p["alpha"] - rs)) - 1)
    ok = abs(o["gdp_pct_A"] - closed) < 1e-8 and abs(o["gdp_pct_D"] - closed) < 1e-8
    print(f"sigma 1 against the closed form {closed:.6f}: ours {o['gdp_pct_A']:.6f} / {o['gdp_pct_D']:.6f}  {'PASSED' if ok else 'FAILED'}")
    failures += not ok
    # continuity of the CES at sigma -> 1
    o2 = model.long_run(p, "one_skill", 1.0001)
    ok = abs(o2["gdp_pct_A"] - o["gdp_pct_A"]) < 0.01
    print(f"continuity at sigma 1.0001: {o2['gdp_pct_A']:.5f} against {o['gdp_pct_A']:.5f}  {'PASSED' if ok else 'FAILED'}")
    failures += not ok

    planted = {
        "P1 robot share with the net rate": {"robot_share_rate": "net"},
        "P2 CES weights without the 1/sigma power": {"ces_weight_power": False},
        "P3 rental rate without depreciation": {"rate_includes_depreciation": False},
        "P4 same TFP in both regions": {"calibrate_A_D": False},
    }
    for name, change in planted.items():
        s = dict(SETTINGS, **change)
        res = checks(p, s)
        caught = [k for k, v in res.items() if not v]
        o = model.long_run(p, "one_skill", 3.0, s)
        seen = len(caught) > 0
        first = caught[0] if caught else "-"
        print(f"{name}: {'caught' if seen else 'NOT CAUGHT'} by {len(caught)} checks (first: {first}); "
              f"sigma 3 would give A {o['gdp_pct_A']:.3f}, D {o['gdp_pct_D']:.3f}")
        failures += not seen

    print("TESTS", "PASSED" if failures == 0 else f"FAILED ({failures})")
    sys.exit(0 if failures == 0 else 1)


if __name__ == "__main__":
    main()
