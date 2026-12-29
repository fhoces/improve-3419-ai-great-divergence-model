# The two-region robot model of Alonso, Berg, Kothari, Papageorgiou and Rehman (2020), solved from the paper

The report on this improvement is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## What each file does

- `code/model.py`: the production function of page 13 (two skill levels: page 22), the firms' first-order conditions at the steady-state
  rental rate 1/beta - 1 + delta (equations 4 and 5), the calibration of the labor weight e and the developing region's productivity to a
  robot share of 4 percent and an income ratio of 15 (Section 3.4), and the long-run change after robot productivity doubles (Section 3.5).
- `code/transition.py`: the transition with open capital accounts (Section 3.6 and Appendix A). Secondary: checked for the directions the
  text states only.
- `code/settings.py`: the choices the paper leaves open, each with its place in the paper.
- `code/run_all.py`: runs everything, then the checks and the tests.
- `inputs/parameters.tsv`, `inputs/scenarios.tsv`: parameter values and elasticities typed from Tables 1 and 2 and Sections 3.4 to 3.6, with
  the page. `inputs/SOURCES.tsv`: their source.
- `test/targets.tsv`: the printed numbers the results are checked against (Table 3, text of page 24).
- `test/check_targets.py`: writes `out/checks.txt`, the main verdict first.
- `test/test_model.py`: first-order conditions, equations 6 and 8, factor shares, the income ratio from output over the labor force, the
  closed form of the Cobb-Douglas case, and four planted errors that must be caught.
- `out/`: our results (`calibration.tsv`, `steady_states.tsv`, `transition_summary.tsv`, `transition_path_sigma3.tsv`), the checks and
  `choices.tsv`.

## How to run

    python3 code/run_all.py inputs

Python 3.11 with NumPy 1.26 and SciPy 1.13. Exit code 0 when everything ran and the tests of the code passed; a missed printed number is
reported in `out/checks.txt`, not treated as an error.
