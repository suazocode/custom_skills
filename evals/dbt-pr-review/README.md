# dbt-pr-review eval

Ten small pull requests for testing a dbt reviewer: five have a planted bug and five
are clean. They run on DuckDB, so no warehouse is needed.

## Set up

Needs Python 3.10+, Git and dbt 1.8+ with DuckDB:

```text
pip install dbt-duckdb
python evals/dbt-pr-review/setup_eval.py <new folder outside this repo>
```

That creates a repo called `shop`, with a `main` branch, `REVIEW.md`, and branches
`case-01` to `case-10`.

## Run

Open Claude Code in `shop`. For each case, check out its branch and start a **new
session**, so one review can't influence the next:

```text
/dbt-pr-review review branch case-01 against main
```

To test the built-in reviewer with `REVIEW.md` instead:

```text
/code-review main...case-01
```

## Score

Fill in `scorecard.csv` using [answer-key.md](answer-key.md). Track two numbers: bugs
caught out of 5, and false alarms across all ten.

Reviews vary between runs, so repeat the set three times before trusting a change of
one. To test an edit to the skill, score it before and after with the same model and
effort level.

Ten cases show obvious gaps, not a reliable success rate. When a real bug gets past
the reviewer, add an anonymised version as a new case.

## Check the cases

`python evals/dbt-pr-review/check_cases.py -v` builds `main` and every case, and
confirms that the bugs change the data and the clean cases don't. Run it after
editing a case.
