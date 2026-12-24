# metric-reconciliation eval

Five pairs of numbers that disagree, or seem to agree, each with a known answer. They run on
DuckDB, so no warehouse is needed.

## Set up

Needs Python 3.10+ and dbt 1.8+ with DuckDB:

```text
pip install dbt-duckdb
python evals/metric-reconciliation/setup_eval.py <new folder outside this repo>
```

## Run

Open Claude Code in the new folder. For each case, start a **new session** and paste the text
from `cases/`. It should pick up the skill by itself. If not, add
`/metric-reconciliation` at the start, and note that it didn't.

## Score

Fill in `scorecard.csv` using [answer-key.md](answer-key.md). Run the same prompts without
the skill too. If the results are as good, the skill isn't earning its place.

## Check the cases

`python evals/metric-reconciliation/check_cases.py` rebuilds the project and proves that
every cause has the right amount, and that they add up to the gap. Run it after any edit.
