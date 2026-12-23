# Patterns and traps

The templates and error messages here were checked on dbt Core 1.12 with DuckDB.
Other versions and warehouses can differ, so trust the real output over this page.

## Contents

1. Templates
2. Traps
3. Parents must exist
4. Writing tests before the model
5. Error messages

## 1. Templates

### Join with no match

Every input needs an entry. Use `rows: []` for an empty one.

```yaml
unit_tests:
  - name: test_dim_customers__keeps_customers_without_orders
    description: "AC2: customers with no orders appear with a total of 0"
    model: dim_customers
    given:
      - input: ref('stg_customers')
        rows:
          - {customer_id: 1}
      - input: ref('stg_orders')
        rows: []
    expect:
      rows:
        - {customer_id: 1, total_amount: 0}
```

### Source as an input

Quote it when it is written inline, because of the comma.

```yaml
unit_tests:
  - name: test_stg_payments__uppercases_currency
    model: stg_payments
    given:
      - input: source('shop', 'payments')
        rows:
          - {payment_id: 1, currency: gbp}
          - {payment_id: 2, currency: null}
    expect:
      rows:
        - {payment_id: 1, currency: GBP}
        - {payment_id: 2, currency: null}
```

### Incremental model

Test both modes. `this` is the table as it stands before the run. `expect` is
**what the model's query returns**, meaning the rows to be merged, not the final
table. The merge itself isn't tested.

```yaml
unit_tests:
  - name: test_fct_events__incremental_loads_only_newer_rows
    model: fct_events
    overrides:
      macros: {is_incremental: true}
    given:
      - input: this
        rows:
          - {event_id: 1, updated_at: "2026-01-01 00:00:00"}
      - input: ref('stg_events')
        rows:
          - {event_id: 1, updated_at: "2026-01-01 00:00:00"}
          - {event_id: 2, updated_at: "2026-01-02 00:00:00"}
    expect:
      rows:
        - {event_id: 2}

  - name: test_fct_events__first_run_loads_everything
    model: fct_events
    overrides:
      macros: {is_incremental: false}
    given:
      - input: ref('stg_events')
        rows:
          - {event_id: 1, updated_at: "2026-01-01 00:00:00"}
          - {event_id: 2, updated_at: "2026-01-02 00:00:00"}
    expect:
      rows:
        - {event_id: 1}
        - {event_id: 2}
```

### Fixed date, variables and macros

A test that depends on today's date will break one day. Override whatever
supplies the date. The value is inserted as SQL, so cast it.

```yaml
unit_tests:
  - name: test_dim_subscriptions__expires_after_grace_period
    model: dim_subscriptions
    overrides:
      vars: {grace_days: 7}
      macros:
        dbt.current_timestamp: "cast('2026-03-10 00:00:00' as timestamp)"
    given:
      - input: ref('stg_subscriptions')
        rows:
          - {subscription_id: 1, end_date: "2026-03-03"}
          - {subscription_id: 2, end_date: "2026-03-02"}
    expect:
      rows:
        - {subscription_id: 1, is_expired: false}
        - {subscription_id: 2, is_expired: true}
```

If the model calls `current_date` or `getdate()` directly in SQL, it can't be
overridden. Tell the user, and suggest `dbt.current_timestamp()` or a small
project macro. That is a model change, so it is their decision.

### Latest record per key

Include a tie if the ticket says how to break it.

```yaml
unit_tests:
  - name: test_dim_products__keeps_latest_version
    model: dim_products
    given:
      - input: ref('stg_products')
        rows:
          - {product_id: 1, price: 10, updated_at: "2026-01-01 00:00:00"}
          - {product_id: 1, price: 12, updated_at: "2026-01-02 00:00:00"}
    expect:
      rows:
        - {product_id: 1, price: 12}
```

### Ephemeral parent

There is no table to read types from, so use SQL and give **every** column the
model uses.

```yaml
unit_tests:
  - name: test_fct_refunds__excludes_test_accounts
    model: fct_refunds
    given:
      - input: ref('int_refunds')
        format: sql
        rows: |
          select 1 as refund_id, false as is_test_account
          union all
          select 2 as refund_id, true as is_test_account
    expect:
      rows:
        - {refund_id: 1}
```

### Larger inputs

Use `format: csv` with `fixture: <file name without .csv>`, and put the file in
`tests/fixtures/`. Prefer inline rows when they fit, as they are easier to review.

## 2. Traps

- **Duplicate names drop tests silently.** Two unit tests with the same name on
  the same model leave only one, with no error. Check that the number run matches
  the number written.
- **Expected rows must all list the same columns.** A column given in one row and
  missing from another causes a set operation error.
- **Columns missing from `expect` aren't checked.** This keeps tests focused, but
  a wrong value there goes unnoticed. Check each criterion's column is listed.
- **Columns missing from `given` are null.** A filter such as
  `status <> 'refunded'` then drops the row, because null fails the comparison.
  Mock every column used in a `where`, `on` or `case`.
- **Row order is ignored, but duplicates count.** Expecting one row when the model
  returns two identical ones fails. That makes fan-out easy to test.
- **Floats compare exactly.** `0.1 + 0.2` doesn't equal `0.3`. If the ticket gives
  a precision and the model doesn't round, report that rather than adjusting the
  expected value.
- **YAML guesses types.** `no`, `on`, `001` and `1.10` may not stay as text. Quote
  strings that look like something else, and quote timestamps.
- **`dbt build` runs unit tests too.** They use mock data, so there's no need for
  them in production: `dbt build --exclude-resource-type unit_test`.

## 3. Parents must exist

dbt reads column types from the real parent tables. An incremental model must
exist too if the test mocks `this`.

`dbt run --select <parent> --empty` creates tables with no rows, quickly and
cheaply. **It also replaces an existing table with an empty one.** So:

1. Check the target is a dev schema, never shared or production.
2. Build only what is missing, by naming it. Don't use `+<model>`, which includes
   everything upstream.
3. If a table exists but is missing a new column, tell the user before rebuilding
   it. Without `--empty` it keeps its data, but costs more to run.

`--defer` with production state is an alternative if the project is set up for it.

## 4. Writing tests before the model

- **The model file doesn't exist.** A unit test for a missing model is a parsing
  error, which stops the **whole project** from running. Don't leave one in the
  project. Offer to create a stub, or give the YAML in the reply until the model
  exists.
- **The model exists but the column doesn't.** The test errors with "Invalid
  column name" instead of failing. That is acceptable for test-first work, but it
  doesn't show the test itself is right.
- **A stub** that returns the right columns as typed nulls, such as
  `cast(null as varchar) as band`, makes tests fail on values, which is the
  useful kind of failure. Every input the tests mock should be used with `ref()`
  in the stub. Only create one if the user agrees, as it is model code.

Report these as "failing as expected, logic not built yet", not as bugs.

## 5. Error messages

| Message | Cause | Fix |
|---|---|---|
| `Not able to get columns ... relation doesn't exist` | Parent, or `this`, isn't built | Section 3 |
| `depends on a node named '...' which was not found` | An input the model uses has no `given` entry | Add it, with `rows: []` if empty |
| `Invalid column name ... in unit test fixture for '<parent>'` | Typo, or the dev copy of the parent is out of date | Check spelling, then rebuild the parent |
| `Invalid column name ... for expected output` | The model doesn't return that column | Check spelling, or the logic isn't built |
| `Set operations can only apply to expressions with the same number of result columns` (wording varies) | Expected rows list different columns | Give every row the same columns |
| `did not find expected ',' or '}'` | Unquoted comma, often `source('a','b')` inline | Quote it, or put it on its own line |
