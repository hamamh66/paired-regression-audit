# Paired regression audit

H. Hamam • v1.0.0 • MIT software

What can an auditor learn when an update report retains only correct counts by class and a single total of newly wrong predictions? This release computes exact finite-set bounds and chooses a minimax set of additional class counts. It compares a fixed plan, early stopping, a simple greedy rule and uniform random selection.

## Reproduction

Use Python 3.11 or 3.12, install the dependencies with `python -m pip install -r requirements.txt` and run `python audit.py`, then `python figures.py`. Run from a writable project directory. The self-contained notebook includes the same source and can be run without the other project files. Python must run with assertions enabled. AUDIT_DATA can optionally point at a local copy of the scikit-learn 1.6.1 datasets/data directory. The analysis uses NumPy. scikit-learn provides only the benchmark CSV files.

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
