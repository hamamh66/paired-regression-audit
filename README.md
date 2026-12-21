# Paired regression audit

H. Hamam • v1.1.0 • MIT software

What can an auditor learn when an update report retains only correct counts by class and a single total of newly wrong predictions? This release computes exact finite-set bounds and chooses a minimax set of additional class counts. It compares a fixed plan, early stopping, a simple greedy rule and uniform random selection.

## Reproduction

Use Python 3.11 or 3.12, install the dependencies with `python -m pip install -r requirements.txt` and run `python audit.py`, then `python figures.py`. Run from a writable project directory. The self-contained notebook includes the same source and can be run without the other project files. Python must run with assertions enabled. AUDIT_DATA can optionally point at a local copy of the scikit-learn 1.6.1 datasets/data directory. The analysis uses NumPy. scikit-learn provides only the benchmark CSV files.

## Extension analyses

Run `python extensions.py` after `audit.py`, then `python extension_figures.py`. The script reads the CSV files listed below and needs no model fits.

- A one-sort planner returns the minimax value and a query set for every budget and is checked against the reference planner.
- regimes.csv records, for each comparison, whether the total identifies every class count, shortens the widest interval or leaves it unchanged, together with the base-2 logarithm of the number of loss vectors compatible with the report.
- verdicts.csv records, for regression ceilings of 1%, 2% and 5% of the class size, how many class verdicts stay open under the two marginal reports, after the total, and after each minimax subset. It also holds the mean over all subsets of the same size and the fewest counts that settle every verdict in hindsight.
- A least-cost planner handles unequal query costs through one knapsack table and is checked against exhaustive search.
- extensions_summary.txt records the reference run of these analyses.
- extension_figures.py generates contract.pdf, mechanism.pdf and verdicts.pdf.

## Outputs

- comparisons.csv contains each strictly accuracy-ordered model pair, net gain and loss counts. Hidden means that at least one class loses correct cases while its correct count does not decrease.
- classes.csv gives class sizes, old and new correct counts, actual regressions and both sets of bounds.
- budgets.csv contains worst-case and realised maximum widths as fractions, random-subset mean and queried labels. The greedy comparator ranks raw capacity divided by class size.
- stopping.csv shows budgets and query paths for tolerances 0, 0.01, 0.02 and 0.05. Tolerances limit uncertainty, not error.
- summary.txt records the reference run. Its first four dataset counts are comparisons, comparisons with losses, hidden-loss comparisons and fully identified vectors. Widths are in percentage points. Stop rows give tolerance, guaranteed and used counts summed over comparisons, then the number stopping early. Budget rows give k, optimal worst case, realised width, random worst-case mean, greedy worst case, then the number of strict improvements over greedy.
- figures.py generates switches.pdf and widths.pdf. The interval in switches.pdf is conditional on the total.

## Sources and scope

All experiments are new fits on public benchmarks distributed with scikit-learn 1.6.1. No raw records are redistributed. The underlying sources remain under their own terms. The Digits sample is the 1,797-row UCI test subset repurposed for internal cross-validation.

- [Iris](https://doi.org/10.24432/C56C76)
- [Wine](https://doi.org/10.24432/C5PC7J)
- [Breast Cancer Wisconsin (Diagnostic)](https://doi.org/10.24432/C5DW2B)
- [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49)

Five models, five stratified folds and twenty seeds per dataset yield dependent comparisons. Directions are determined after scoring. These are descriptive finite-benchmark results, not clinical validation or prospective deployment estimates. The optimisation assumes a query returns one exact class loss count. Arbitrary aggregate queries and privacy guarantees are outside scope.

## Reproducing version 1.1.0

Run all four code cells in order in a fresh kernel, or run audit.py, figures.py, extensions.py and extension_figures.py in that order. Both paths regenerate the two text summaries, six result tables and five figures. Use a separate directory to preserve the originals. The reference summaries report 3,485 benchmark budgets, 20,000 random planner instances, 20,000 cost instances and 3,000 knapsack instances. At the 2% ceiling on Digits the directed strategy used 1,101 class counts across 200 comparisons. The exact reconstruction guarantee was 1,548.

For a fresh checkout, run `shasum -a 256 -c SHA256SUMS` before regenerating files. PDF creation timestamps can change across runs.
