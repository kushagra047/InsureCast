# Dataset documentation

## Source and terms

- Name: `insurance.csv`, distributed in
  [Brett Lantz's Machine-Learning-with-R-datasets repository](https://github.com/stedy/Machine-Learning-with-R-datasets/blob/master/insurance.csv).
- Download URL:
  <https://raw.githubusercontent.com/stedy/Machine-Learning-with-R-datasets/master/insurance.csv>
- Repository context and terms: the repository README says its datasets are
  public domain. The original source and collection methodology for this
  particular insurance file are not identified by that README.
- Accessed: 2026-11-17.
- The downloaded source file is kept unchanged at `data/raw/insurance.csv`.

The source repository attributes the CSV to a public-domain dataset but does
not identify the original creator or provide a separate license file for this
CSV. This attribution is recorded as provided by that repository, not as an
independent legal determination.

## Schema and target

The source has 1,338 rows, 7 columns, no missing values, and one exact duplicate
row. The target `charges` contains positive numerical medical insurance charges
in USD according to the dataset's commonly documented use; the source does not
state a monthly or annual time basis. The training workflow removes exact
duplicates only in `data/processed/insurance_clean.csv`; it does not alter the
raw file.

| Column | Role | Description |
|---|---|---|
| `age` | Feature | Age in years; observed range 18–64 |
| `sex` | Feature | Dataset category: `female` or `male` |
| `bmi` | Feature | Body mass index; observed range 15.96–53.13 |
| `children` | Feature | Number of children/dependents; observed range 0–5 |
| `smoker` | Feature | Dataset category: `yes` or `no` |
| `region` | Feature | Dataset category: `northeast`, `northwest`, `southeast`, or `southwest` |
| `charges` | Target | Medical insurance charges in USD; no monthly/annual basis asserted |

Observed ranges and categories are derived from the source file and are used
for API validation. They are not real-world limits. The data is small, its
collection process and population representativeness are not established, and
its associations must not be interpreted as causal or universally applicable.
