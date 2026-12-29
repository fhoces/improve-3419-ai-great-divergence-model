"""Every choice the paper leaves open, as a named switch. Places are pages of IMF Working Paper 20/184.

The defaults are the choices frozen before any result was seen. The tests flip some of them to plant errors.
"""

SETTINGS = {
    # C1, page 14 to 15: robot share of income r^Z Z_A / Y_A uses the gross rental rate r^Z ("gross"); "net" uses r^Z - delta.
    "robot_share_rate": "gross",
    # C2, eqs. 4 and 5 (page 12): steady-state rental rate r = 1/beta - 1 + delta. False leaves depreciation out (planted error only).
    "rate_includes_depreciation": True,
    # C3, page 13: CES weights e^(1/sigma) and (1-e)^(1/sigma). False drops the 1/sigma power (planted error only).
    "ces_weight_power": True,
    # Calibration (page 14): A_D is fitted to the GDP ratio. False keeps A_D = A_A (planted error only).
    "calibrate_A_D": True,
    # C6, Appendix A and page 18: transition horizon in periods, and the first period in which b rises.
    "transition_periods": 200,
    "transition_first_step": 1,
}
