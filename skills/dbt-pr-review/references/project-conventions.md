# Project conventions

**Status: SAMPLE**

This is the file to edit for each pipeline. The reviewer reads its rules from
here, so nothing else in the skill needs to change.

## How to adapt it

1. Edit the tables below. Delete rules you don't want and add your own.
2. Keep each rule's ID (N1, C1, L1, T1) unique, because findings quote it.
3. Set each rule's level: `should-fix`, `nit` or `off`.
4. Change the status above to `ADOPTED`.

For several pipelines, copy this file into each dbt repo as
`.claude/dbt-conventions.md` and edit it there. That copy replaces this one when
that repo is reviewed.

**What the status means to the reviewer**

- `ADOPTED`: these rules win, even where existing models differ.
- `SAMPLE`: they are only a starting point. Where the repo has a clear pattern of
  its own, follow the repo.

## Layers and model names

| Layer | Folder | Name pattern | Example | May read from |
|---|---|---|---|---|
| Staging | `models/staging/<source>/` | `stg_<source>__<entity>` | `stg_shopify__orders` | sources |
| Intermediate | `models/intermediate/` | `int_<entity>__<what_it_does>` | `int_orders__joined_to_payments` | staging, intermediate, seeds, snapshots |
| Fact | `models/marts/` | `fct_<event_or_process>` | `fct_orders` | staging, intermediate, dimensions, seeds, snapshots |
| Dimension | `models/marts/` | `dim_<entity>` | `dim_customers` | staging, intermediate, dimensions, seeds, snapshots |

| Resource | Name pattern | Example | May read from |
|---|---|---|---|
| Seed | `seed_<subject>` | `seed_country_codes` | n/a |
| Snapshot | `snap_<source>__<entity>` | `snap_shopify__customers` | sources, staging |
| Singular test | `assert_<what_must_be_true>` | `assert_order_total_is_positive` | anything |

## Naming rules

| ID | Rule | Level |
|---|---|---|
| N1 | Model names match the pattern for their layer | should-fix |
| N2 | The model's folder matches its layer | should-fix |
| N3 | Names are lowercase `snake_case`, with no spaces or hyphens | should-fix |
| N4 | A double underscore only separates the parts shown in the pattern | nit |
| N5 | Entities are plural (`orders`, not `order`) | nit |
| N6 | No version, date, ticket or person in a name (`_new`, `_final`, `_2026`). Use dbt model versions instead | should-fix |
| N7 | Each model has a YAML entry with a description that states its grain | should-fix |

## Column rules

| ID | Rule | Example | Level |
|---|---|---|---|
| C1 | Primary and foreign keys end in `_id`; generated surrogate keys end in `_key` | `customer_id`, `order_key` | should-fix |
| C2 | The same thing has the same name in every model | `customer_id`, not `cust_id` in one place | should-fix |
| C3 | Booleans start with `is_` or `has_` | `is_active` | nit |
| C4 | Timestamps end in `_at`, dates in `_date` | `created_at`, `order_date` | nit |
| C5 | Amounts end in `_amount`; add the currency when it is fixed | `tax_amount`, `tax_amount_gbp` | nit |
| C6 | Counts end in `_count`, and percentages in `_pct` | `order_count` | nit |
| C7 | No unexplained abbreviations or reserved words | `quantity`, not `qty` | nit |

## Layering rules

| ID | Rule | Level |
|---|---|---|
| L1 | Models only read from the layers listed in "May read from" | should-fix |
| L2 | Only staging models and snapshots use `source()` | should-fix |
| L3 | Each source table has one staging model, and others build on that | should-fix |
| L4 | Staging only renames, casts and cleans. No joins or aggregation | should-fix |
| L5 | No hardcoded database, schema or table names | should-fix |
| L6 | No long chains of views feeding a heavily used model (more than 4) | nit |

## Test requirements

| ID | Applies to | Required | Level |
|---|---|---|---|
| T1 | Every new or changed model | Uniqueness on the grain, and `not_null` on its key columns | should-fix |
| T2 | Foreign keys in facts | `relationships` test to the dimension | should-fix |
| T3 | Columns with a fixed list of values, such as status or type | `accepted_values` | nit |
| T4 | New or changed `case` logic, date logic, window functions, dedupes or calculations | Unit test covering the new behaviour and at least one edge case | should-fix |
| T5 | Incremental models with new or changed logic | Unit test with `is_incremental` overridden to `true` | should-fix |
| T6 | Bug fixes | A test that fails without the fix | should-fix |
| T7 | Sources with a load timestamp | Freshness check | nit |
| T8 | Simple renames and pass-through models | T1 only; no unit test needed | n/a |
