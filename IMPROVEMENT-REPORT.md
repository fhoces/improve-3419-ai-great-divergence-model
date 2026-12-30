# Improvement report: the two-region robot model of "Will the AI Revolution Cause a Great Divergence?"

| | |
|---|---|
| Study | Will the AI Revolution Cause a Great Divergence? |
| Authors | Cristian Alonso, Andrew Berg, Siddharth Kothari, Chris Papageorgiou and Sidra Rehman, 2020 |
| Version used | IMF Working Paper 20/184, September 2020 (https://doi.org/10.5089/9781513556505.001), and the article in the Journal of Monetary Economics 127 (2022) 18-37 (https://doi.org/10.1016/j.jmoneco.2022.01.004). Both print the same parameter tables and the same results used here. |
| Census score before | 2 of 6: a theoretical model stated in full, with its equations, the source and value of its calibrated parameters and the steps of its solution printed; no code or result files published |
| Census score after | 4 of 6: the paper's model, written from its equations and run on its printed parameters, runs end to end; the advanced region's number matches, the developing region's does not meet the match rule; mark "inputs as printed" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5 (build and second check), under the census project's improvement protocol |
| Cost | 5.70 dollars at API list prices: 2.84 for the searches, the code and its checks and 2.86 for the second check and this repository |

## 1. Summary
The authors describe their model in full but did not publish the program that solves it. This repository adds a program, written from the paper's equations, that calibrates the two regions and computes the long-run effect of a doubling of robot productivity. With robots that replace labor easily (elasticity 3) it gives a rise in GDP per person of 38.90 percent in the advanced region and 0.149 percent in the developing one, against 38.9 and 0.1 printed in Table 3. The developing number rounds to 0.1 but lies 49 percent above it, outside the 4 percent band of the census match rule, so the main number is a miss and the census now scores the study 4 of 6.

## 2. What the authors published
The paper and its journal version. No code, data or result files. Places searched on 28 December 2026, after the census score of 26 December: GitHub repositories and code (only citations of the paper), DataCite (no record), openICPSR (the search page answered with a server error) and Harvard Dataverse (refused the script). Earlier searches of the census (25 and 26 December 2026) found nothing at the IMF pages, Zenodo, OSF, Crossref or the authors' pages. The journal's supplementary material could not be opened without a subscription; the article names its appendices as text and figures, not code.

## 3. What was improved
A program of the one-sector model of Sections 3.1 to 3.5 (two regions, capital, labor and robots, the paper's nesting: labor and robots in a CES with weights raised to 1/sigma, then Cobb-Douglas with capital). In a steady state the return on capital and robots equals 1/beta - 1 + delta in both regions, so each region's capital and robots follow from its own first-order conditions. For each elasticity (1, 2, 3) it fits the labor weight e to a robot share of income of 4 percent in the advanced region and the developing region's productivity to a GDP-per-person ratio of 15, as in Section 3.4, and then doubles robot productivity. Folder `improved/code/`.

The same program runs the model with two skill levels of Section 3.7 (Table 2 endowments), and the transition of Section 3.6 with open capital accounts, solved by the steps of Appendix A (a path of interest rates adjusted until the world asset market clears in every period).

## 4. How it was checked
Every check, with our number and the printed one, is in `improved/out/checks.txt`. The rule, set before any result was seen: within 4 percent in levels and the same direction; and a number with one or two digits must also round to the printed digits. Both conditions must hold.
- Main number (Table 3, elasticity 3): advanced 38.8995 against 38.9, passed; developing 0.1490 against 0.1, failed. It rounds to 0.1, but it lies 49 percent above it, outside the 4 percent band. The rule asks for both, so the main number is a miss. Judged by rounding alone it would pass; whether a printed one-digit number like 0.1 should be judged by rounding alone is a question left to the project lead. The developing number also lies 0.001 below the point where it would round to 0.2: a ratio target of 14.9 instead of 15 would give 0.151 (a diagnostic, not a choice).
- The other ten numbers of Table 3 for the one-skill and the two-skill models: eight pass, 14.53 (14.5), 0.93 (0.9, 3.8 percent above), 4.65 (4.7) four times, 12.57 (12.6), 23.53 (23.5). Two small numbers of the developing region in the two-skill model round to the printed digit but lie outside the band, and fail: 0.74 against 0.7 (5.4 percent above) and 0.09 against 0.1 (9.8 percent below).
- The calibrated productivity of the developing region lies inside the range drawn in Figure 5 (0.183 to 0.192) and e rises with the elasticity inside its drawn range (0.938 to 0.971). The text says "about 0.19": two of the three elasticities round to 0.19, the third to 0.18. For the two-skill model the text says "about 0.38": ours are 0.389, 0.373 and 0.367, none of which rounds to 0.38. This loose check falls short; the GDP results of that model all pass.
- Figure 6 in words: the robot share of the developing region is 4 percent at elasticity 1 and falls below the advanced region's as the elasticity rises. Passed.
- Transition at elasticity 3 (words of Section 3.6): GDP of the developing region falls in the short run (by up to 7.4 percent, in the fourth period), its capital stays below the initial level for a long time (128 periods) and it lends to the advanced region. All three passed. The paper prints no number for the path.
- Tests written from the paper's equations: first-order conditions, equation 6 and equation 8, factor shares that add to one, the income ratio of 15 and the change in GDP per person both computed from output over the whole labor force, the closed form of the Cobb-Douglas case, and four planted errors (robot share with the net rate, CES weights without the 1/sigma power, a rental rate without depreciation, the same productivity in both regions). Each planted error is caught. A run from a clean copy gave identical files.
- Second check by a new agent (28 December 2026). It wrote its own solver from the paper before opening this code and got the same numbers (38.8995 and 0.1490 at elasticity 3, and the same for every other cell). It found that the build had judged one- and two-digit numbers by rounding alone, and corrected the checks to the rule in full: the main verdict changed from a match to a miss, the numbers did not move. It found that the test of the income ratio read the program's own GDP per person, so a wrong divisor (unskilled labor only) passed every test; the test now computes it from output and the labor force and catches that error. It planted three errors of its own (that wrong divisor, the skill share left out of the exponent of the labor-robot composite, the shock in the advanced region only): all three are caught. It confirmed against the paper that the robot share uses the gross rental rate (equation 5 and the text on page 16, where the capital share stays fixed so that the labor and robot shares add to 1 minus alpha), that the consumption weight of the two-sector model is printed in neither version, and every parameter against its table and page.

## 5. What it does not do
It does not rebuild the two-sector model of Section 4 (Table 3, columns 6 and 7): its consumption weight between the two goods is printed in neither version. It does not recompute the calibration targets from data (the income ratio of 15 from the Penn World Tables, the robot share of 4 percent from Berg et al. 2018); they are used as printed. It does not reproduce the figures of the transition point by point, only the directions the text states. It does not use the authors' own program, which is not public.

## 6. Choices the paper does not state
All are in `improved/out/choices.tsv` and are switches in `improved/code/settings.py`.
- The robot share of income uses the gross rental rate, as the paper's notation writes it. The net rate would give 159.0 and 0.42 at elasticity 3, far from the table.
- Elasticity 1 is the Cobb-Douglas limit of the CES.
- GDP per person is domestic output over total labor (1 in each region).
- Transition: period 0 is the initial steady state, robot productivity rises in four equal steps in periods 1 to 4 and is known from period 0, capital and robots of each period follow that period's rental rate (Appendix A), 200 periods.

## 7. How to get the data
The model uses no data. Its inputs are the parameters printed in Tables 1 and 2 and the two calibration targets of Section 3.4, typed into `improved/inputs/parameters.tsv` with the table and page of each value.

## 8. How to run it
Python 3.11 with NumPy 1.26 and SciPy 1.13 (`improved/requirements.txt`). From the folder `improved/`: `python3 code/run_all.py inputs`. It takes about ten seconds, writes the tables in `out/`, then runs the checks and the tests. It prints the main verdict first. The exit code is 0 when everything ran and the tests of the code passed; a missed printed number is reported in `out/checks.txt`, not treated as an error. `python3 code/run_all.py inputs --no-transition` leaves out the transition.

## 9. Files
- `improved/code/`: `model.py` (steady states and calibration), `transition.py` (the transition), `settings.py` (open choices), `run_all.py` (runs all).
- `improved/inputs/`: the printed parameters and elasticities, with their sources.
- `improved/out/`: `calibration.tsv`, `steady_states.tsv`, `transition_summary.tsv`, `transition_path_sigma3.tsv`, `checks.txt`, `choices.tsv`.
- `improved/test/`: the printed results (`targets.tsv`), the comparison (`check_targets.py`) and the tests (`test_model.py`).
- `improved/requirements.txt`: the versions of NumPy and SciPy used. `improved/README.md`: what each file does.

There is no `original/` folder: the authors published no files for this paper.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change. The developing region, 0.149 against 0.1 (49 percent above), is still a miss. The two small numbers of the two-skill model that failed under the earlier rule, 0.74 against 0.7 (5.4 percent above) and 0.09 against 0.1 (9.8 percent below), are within 10 percent. Since rounding no longer decides, the question of judging a one-digit number by rounding alone no longer arises.
