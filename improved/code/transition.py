"""Transition of the one-skill model with open capital accounts (Section 3.6 and Appendix A of IMF WP 20/184).

Appendix A: guess the path of the interest rate; recover rental rates (no arbitrage, eq. 5), then each region's capital, robots, output
and wages from the firm's first-order conditions at those rates; solve each household's consumption by the Euler equation and its
budget; adjust the rates until the world asset market clears in every period.

With tau = 1 (log utility) and wealth W_t = K_t + Z_t + net financial assets, the budget is
    W_{t+1} = (1 + r_t) W_t + w_t L - C_t,    C_{t+1} = beta (1 + r_{t+1}) C_t,
and C_0 = (1 - beta) [ (1 + r_0) W_0 + present value of wages from period 0 ].
World asset market: W_A,t + W_D,t = K_A,t + Z_A,t + K_D,t + Z_D,t for every t >= 1.
"""
import numpy as np
from scipy.optimize import root

import model
from settings import SETTINGS


def b_path(p, T, s=SETTINGS):
    b = np.full(T + 1, p["b0"] * p["b_multiplier"])
    n = int(p["transition_steps"])
    step = (p["b_multiplier"] - 1.0) * p["b0"] / n
    first = s["transition_first_step"]
    b[:first] = p["b0"]
    for k in range(n):
        b[first + k] = p["b0"] + step * (k + 1)
    return b


def regions_on_path(p, cal, sigma, rB, b, s=SETTINGS):
    m = model.model_spec(p, "one_skill")
    out = {}
    for reg, A in (("A", p["A_A"]), ("D", cal["A_D"])):
        L, S = m[reg]
        rows = [model.region(A, L, S, bt, cal["e"], sigma, m["aK"], m["aS"], rt + p["deltaK"], s) for rt, bt in zip(rB, b)]
        out[reg] = {k: np.array([row[k] for row in rows]) for k in ("K", "Z", "Y", "w")}
        out[reg]["L"] = L
    return out


def household(p, rB, w, L, W0, r_bar):
    """Consumption and wealth paths; wages after the horizon stay at their last value, the rate at r_bar."""
    T = len(rB) - 1
    beta = p["beta"]
    # discount factors from period 0: D_t = prod_{u=1..t} 1/(1+r_u)
    D = np.ones(T + 1)
    for t in range(1, T + 1):
        D[t] = D[t - 1] / (1.0 + rB[t])
    pv_wages = np.sum(w * L * D) + w[-1] * L * D[-1] / r_bar
    C0 = (1.0 - beta) * ((1.0 + rB[0]) * W0 + pv_wages)
    C = np.empty(T + 1)
    W = np.empty(T + 2)
    C[0] = C0
    W[0] = W0
    for t in range(T + 1):
        if t > 0:
            C[t] = beta * (1.0 + rB[t]) * C[t - 1]
        W[t + 1] = (1.0 + rB[t]) * W[t] + w[t] * L - C[t]
    return C, W[: T + 1]


def solve(p, sigma, s=SETTINGS):
    T = s["transition_periods"]
    cal = model.calibrate(p, "one_skill", sigma, s)
    r_bar = 1.0 / p["beta"] - 1.0
    b = b_path(p, T, s)

    def evaluate(r_free):
        rB = np.concatenate(([r_bar], r_free))
        reg = regions_on_path(p, cal, sigma, rB, b, s)
        paths = {}
        for k, v in reg.items():
            W0 = v["K"][0] + v["Z"][0]  # B0 = 0 (Table 1)
            C, W = household(p, rB, v["w"], v["L"], W0, r_bar)
            paths[k] = dict(v, C=C, W=W, NFA=W - v["K"] - v["Z"])
        return rB, paths

    def excess(r_free):
        _, paths = evaluate(r_free)
        supply = paths["A"]["W"] + paths["D"]["W"]
        demand = paths["A"]["K"] + paths["A"]["Z"] + paths["D"]["K"] + paths["D"]["Z"]
        return (supply - demand)[1:] / demand[1:]

    guess = np.full(T, r_bar)
    sol = root(excess, guess, method="krylov", tol=1e-11, options={"maxiter": 400})
    rB, paths = evaluate(sol.x)
    max_excess = float(np.max(np.abs(excess(sol.x))))
    return {"sigma": sigma, "rB": rB, "b": b, "paths": paths, "max_excess": max_excess, "cal": cal}
