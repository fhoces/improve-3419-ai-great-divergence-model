"""Steady states of the two-region model of Alonso, Berg, Kothari, Papageorgiou and Rehman (IMF WP 20/184; JME 2022).

One sector. Production in region i (page 13; two skill levels on page 22):
    Y = A K^aK S^aS X^(1 - aK - aS),
    X = [ e^(1/s) L^((s-1)/s) + (1-e)^(1/s) (b Z)^((s-1)/s) ]^(s/(s-1)),   Cobb-Douglas limit L^e (bZ)^(1-e) at s = 1.
The one-skill model is aS = 0, S = 0. In a steady state the rental rates of capital and robots equal 1/beta - 1 + delta in
both regions (eqs. 4 and 5 with tau = 1), so each region's K and Z follow from its own first-order conditions.
"""
import csv
import math
import os

from scipy.optimize import brentq

from settings import SETTINGS


# ---------------------------------------------------------------- inputs

def read_parameters(inputs):
    path = os.path.join(inputs, "parameters.tsv")
    if not os.path.exists(path):
        raise SystemExit(f"missing input: {path}")
    with open(path) as f:
        return {r["name"]: float(r["value"]) for r in csv.DictReader(f, delimiter="\t")}


def read_sigmas(inputs):
    path = os.path.join(inputs, "scenarios.tsv")
    if not os.path.exists(path):
        raise SystemExit(f"missing input: {path}")
    with open(path) as f:
        return [float(r["sigma"]) for r in csv.DictReader(f, delimiter="\t")]


def steady_rate(p, s=SETTINGS):
    """Gross rental rate of capital and robots in a steady state (eqs. 4 and 5, tau = 1, deltaK = deltaZ)."""
    if p["deltaK"] != p["deltaZ"]:
        raise ValueError("the code assumes deltaK = deltaZ, as in Table 1")
    rB = 1.0 / p["beta"] - 1.0
    return rB + p["deltaK"] if s["rate_includes_depreciation"] else rB


# ---------------------------------------------------------------- technology

def _weights(e, sigma, s):
    if s["ces_weight_power"]:
        return e ** (1.0 / sigma), (1.0 - e) ** (1.0 / sigma)
    return e, 1.0 - e


def ces(L, Z, b, e, sigma, s=SETTINGS):
    if abs(sigma - 1.0) < 1e-12:
        return L ** e * (b * Z) ** (1.0 - e)
    wl, wz = _weights(e, sigma, s)
    rho = (sigma - 1.0) / sigma
    return (wl * L ** rho + wz * (b * Z) ** rho) ** (1.0 / rho)


def ces_derivs(L, Z, b, e, sigma, s=SETTINGS):
    """dX/dL and dX/dZ."""
    X = ces(L, Z, b, e, sigma, s)
    if abs(sigma - 1.0) < 1e-12:
        return e * X / L, (1.0 - e) * X / Z
    wl, wz = _weights(e, sigma, s)
    rho = (sigma - 1.0) / sigma
    common = X ** (1.0 - rho)
    return common * wl * L ** (rho - 1.0), common * wz * b ** rho * Z ** (rho - 1.0)


def output(A, K, Z, L, S, b, e, sigma, aK, aS, s=SETTINGS):
    X = ces(L, Z, b, e, sigma, s)
    Sterm = S ** aS if aS > 0 else 1.0
    return A * K ** aK * Sterm * X ** (1.0 - aK - aS)


def region(A, L, S, b, e, sigma, aK, aS, r, s=SETTINGS):
    """Steady state of one region at rental rate r: K and Z set by MPK = r and MPZ = r (firm first-order conditions)."""
    aX = 1.0 - aK - aS
    Sterm = S ** aS if aS > 0 else 1.0

    def K_of_Z(Z):
        X = ces(L, Z, b, e, sigma, s)
        return (aK * A * Sterm * X ** aX / r) ** (1.0 / (1.0 - aK))

    def mpz_gap(logZ):
        Z = math.exp(logZ)
        K = K_of_Z(Z)
        Y = output(A, K, Z, L, S, b, e, sigma, aK, aS, s)
        X = ces(L, Z, b, e, sigma, s)
        _, dXdZ = ces_derivs(L, Z, b, e, sigma, s)
        return math.log(aX * Y / X * dXdZ) - math.log(r)

    lo, hi = -150.0, 150.0
    logZ = brentq(mpz_gap, lo, hi, xtol=1e-14, rtol=1e-15, maxiter=500)
    Z = math.exp(logZ)
    K = K_of_Z(Z)
    Y = output(A, K, Z, L, S, b, e, sigma, aK, aS, s)
    X = ces(L, Z, b, e, sigma, s)
    dXdL, dXdZ = ces_derivs(L, Z, b, e, sigma, s)
    w = aX * Y / X * dXdL
    wS = aS * Y / S if aS > 0 else 0.0
    rK = aK * Y / K
    rZ = aX * Y / X * dXdZ
    return {"A": A, "L": L, "S": S, "b": b, "K": K, "Z": Z, "Y": Y, "X": X, "w": w, "wS": wS, "rK": rK, "rZ": rZ,
            "gdp_pc": Y / (L + S),
            "residual": max(abs(rK / r - 1.0), abs(rZ / r - 1.0)),
            "share_labor": w * L / Y, "share_skill": wS * S / Y, "share_capital": rK * K / Y, "share_robot": rZ * Z / Y}


# ---------------------------------------------------------------- the two models

def model_spec(p, model):
    """Technology and endowments of each model (Table 1 for 'one_skill', Table 2 for 'two_skill')."""
    if model == "one_skill":
        return {"aK": p["alpha"], "aS": 0.0, "A": (p["L_A"], 0.0), "D": (p["L_D"], 0.0)}
    if model == "two_skill":
        return {"aK": p["alphaK"], "aS": p["alphaS"], "A": (p["L_A_2"], p["S_A_2"]), "D": (p["L_D_2"], p["S_D_2"])}
    raise ValueError(model)


def robot_share(ss, r, p, s=SETTINGS):
    """r^Z Z / Y, with the gross rate (default) or the net rate."""
    rate = ss["rZ"] if s["robot_share_rate"] == "gross" else ss["rZ"] - p["deltaZ"]
    return rate * ss["Z"] / ss["Y"]


def calibrate(p, model, sigma, s=SETTINGS):
    """e from the robot share of A (A_A = 1, b = b0); then A_D from the GDP-per-capita ratio (Section 3.4)."""
    m = model_spec(p, model)
    r = steady_rate(p, s)
    LA, SA = m["A"]
    LD, SD = m["D"]

    def share_gap(e):
        try:
            ss = region(p["A_A"], LA, SA, p["b0"], e, sigma, m["aK"], m["aS"], r, s)
        except ValueError:
            # no steady state: with sigma > 1 and a small e, robots and capital alone keep the return above r,
            # so the robot share would tend to its upper bound; treated as "share too high".
            return 1.0
        return robot_share(ss, r, p, s) - p["robot_share_target"]

    e = brentq(share_gap, 1e-9, 1.0 - 1e-12, xtol=1e-15, rtol=1e-15, maxiter=500)
    ssA = region(p["A_A"], LA, SA, p["b0"], e, sigma, m["aK"], m["aS"], r, s)

    if s["calibrate_A_D"]:
        def ratio_gap(logA):
            ssD = region(math.exp(logA), LD, SD, p["b0"], e, sigma, m["aK"], m["aS"], r, s)
            return math.log(ssA["gdp_pc"] / ssD["gdp_pc"]) - math.log(p["gdp_ratio_target"])
        A_D = math.exp(brentq(ratio_gap, -10.0, math.log(p["A_A"]), xtol=1e-15, rtol=1e-15, maxiter=500))
    else:
        A_D = p["A_A"]
    return {"e": e, "A_D": A_D, "r": r}


def long_run(p, model, sigma, s=SETTINGS):
    """Initial and final steady states for both regions; percent changes of GDP per capita after b doubles."""
    m = model_spec(p, model)
    cal = calibrate(p, model, sigma, s)
    r, e = cal["r"], cal["e"]
    out = {"model": model, "sigma": sigma, "e": e, "A_D": cal["A_D"], "r": r}
    b1 = p["b0"] * p["b_multiplier"]
    for reg, A in (("A", p["A_A"]), ("D", cal["A_D"])):
        L, S = m[reg]
        ss0 = region(A, L, S, p["b0"], e, sigma, m["aK"], m["aS"], r, s)
        ss1 = region(A, L, S, b1, e, sigma, m["aK"], m["aS"], r, s)
        out[reg + "0"] = ss0
        out[reg + "1"] = ss1
        out["gdp_pct_" + reg] = 100.0 * (ss1["gdp_pc"] / ss0["gdp_pc"] - 1.0)
    out["gdp_ratio0"] = out["A0"]["gdp_pc"] / out["D0"]["gdp_pc"]
    return out
