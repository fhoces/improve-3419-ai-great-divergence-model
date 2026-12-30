# Improvement of "Will the AI Revolution Cause a Great Divergence?" (Alonso, Berg, Kothari, Papageorgiou and Rehman)

IMF Working Paper 20/184, September 2020 (also Journal of Monetary Economics 127, 2022, pages 18 to 37).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that calibrates the paper's two-region model with robots (one sector, with one or two skill levels) on the parameters the
paper prints, and computes the long-run change in GDP per person after robot productivity doubles. It checks the results against Table 3. With an
elasticity of 3 it gives 38.90 percent for the advanced region (38.9 printed) and 0.149 percent for the developing region (0.1 printed). The second
number rounds to the printed one but lies 49 percent above it, outside the census match rule (within 10 percent since 29 December 2026),
so the main number counts as a miss. It also computes the transition with
open capital accounts. Everything is in `improved/`. It holds none of the authors' materials.

## Where to get the original materials

- **The paper**: IMF Working Paper 20/184, https://doi.org/10.5089/9781513556505.001. The journal version is at
  https://doi.org/10.1016/j.jmoneco.2022.01.004 (behind a paywall).
- **Code and data of the authors**: none published for this paper. Section 2 of the report lists the places searched.
- **Inputs**: no data. The parameter values are printed in Tables 1 and 2 and Sections 3.4 to 3.6 of the working paper; they are typed in
  `improved/inputs/parameters.tsv` and `improved/inputs/scenarios.tsv`, each with its table and page.

## Running

Python 3.11 with NumPy and SciPy. From `improved/`:

    python3 code/run_all.py inputs                   # long run, transition, checks and tests, about ten seconds
    python3 code/run_all.py inputs --no-transition   # long run, checks and tests only

The first lines printed, and the first lines of `out/checks.txt`, give the main verdict.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
