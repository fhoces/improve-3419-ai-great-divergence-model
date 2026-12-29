"""Run everything: python3 code/run_all.py <inputs folder> [--out <folder>] [--no-transition]

Writes, in the out folder:
  calibration.tsv      e and A_D for each model and sigma, with the calibration targets as reached
  steady_states.tsv    long-run percent change of GDP per capita by region, model and sigma, with shares and residuals
  transition_summary.tsv and transition_path_sigma3.tsv   the transition of the one-skill model (secondary)
Then runs test/check_targets.py (printed results against ours, out/checks.txt) and test/test_model.py (unit and planted-error tests).
"""
import argparse
import csv
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import model  # noqa: E402
import transition  # noqa: E402


def write_tsv(path, rows):
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t", lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.10g}" if isinstance(v, float) else v) for k, v in r.items()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "out"))
    ap.add_argument("--no-transition", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    p = model.read_parameters(args.inputs)
    sigmas = model.read_sigmas(args.inputs)

    cal_rows, ss_rows = [], []
    for mdl in ("one_skill", "two_skill"):
        for sigma in sigmas:
            o = model.long_run(p, mdl, sigma)
            cal_rows.append({"model": mdl, "sigma": sigma, "e": o["e"], "A_D": o["A_D"], "r": o["r"],
                             "robot_share_A": model.robot_share(o["A0"], o["r"], p),
                             "gdp_ratio_A_over_D": o["gdp_ratio0"]})
            for reg in ("A", "D"):
                s0, s1 = o[reg + "0"], o[reg + "1"]
                ss_rows.append({"model": mdl, "sigma": sigma, "region": reg,
                                "gdp_pc_pct": o["gdp_pct_" + reg],
                                "wage_pct": 100 * (s1["w"] / s0["w"] - 1),
                                "K_pct": 100 * (s1["K"] / s0["K"] - 1),
                                "Z_pct": 100 * (s1["Z"] / s0["Z"] - 1),
                                "robot_share_0": s0["share_robot"], "labor_share_0": s0["share_labor"],
                                "skill_share_0": s0["share_skill"], "capital_share_0": s0["share_capital"],
                                "robot_share_1": s1["share_robot"], "labor_share_1": s1["share_labor"],
                                "Z_per_L_0": s0["Z"] / s0["L"], "w_0": s0["w"],
                                "max_residual": max(s0["residual"], s1["residual"])})
    write_tsv(os.path.join(args.out, "calibration.tsv"), cal_rows)
    write_tsv(os.path.join(args.out, "steady_states.tsv"), ss_rows)

    if not args.no_transition:
        summ = []
        for sigma in sigmas:
            o = transition.solve(p, sigma)
            P = o["paths"]
            row = {"sigma": sigma, "max_market_excess": o["max_excess"],
                   "peak_interest_rate": float(o["rB"].max())}
            for reg in ("A", "D"):
                Y, K, Z = P[reg]["Y"], P[reg]["K"], P[reg]["Z"]
                row[f"{reg}_gdp_min_pct"] = float(100 * (Y.min() / Y[0] - 1))
                row[f"{reg}_gdp_min_period"] = int(Y.argmin())
                row[f"{reg}_gdp_end_pct"] = float(100 * (Y[-1] / Y[0] - 1))
                row[f"{reg}_K_min_pct"] = float(100 * (K.min() / K[0] - 1))
                row[f"{reg}_K_periods_below_initial"] = int((K < K[0] * (1 - 1e-12)).sum())
                row[f"{reg}_nfa_max_share_world_gdp"] = float(
                    (P[reg]["NFA"] / (P["A"]["Y"] + P["D"]["Y"])).max())
                row[f"{reg}_nfa_end"] = float(P[reg]["NFA"][-1])
            summ.append(row)
            if sigma == 3.0:
                path = []
                for t in range(len(o["rB"])):
                    path.append({"t": t, "b": float(o["b"][t]), "rB": float(o["rB"][t]),
                                 **{f"{reg}_{k}": float(P[reg][k][t]) for reg in ("A", "D")
                                    for k in ("Y", "K", "Z", "w", "C", "NFA")}})
                write_tsv(os.path.join(args.out, "transition_path_sigma3.tsv"), path)
        write_tsv(os.path.join(args.out, "transition_summary.tsv"), summ)

    test_dir = os.path.join(HERE, "..", "test")
    rc1 = subprocess.call([sys.executable, os.path.join(test_dir, "check_targets.py"), args.out])
    rc2 = subprocess.call([sys.executable, os.path.join(test_dir, "test_model.py"), args.inputs])
    sys.exit(1 if (rc1 == 2 or rc2 != 0) else 0)


if __name__ == "__main__":
    main()
