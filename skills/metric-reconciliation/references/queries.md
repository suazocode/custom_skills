# Queries

Templates to adapt. Replace names in `<angle brackets>`. They only read data. Filter to the
period first, and tell the user before scanning a very large table.

## 1. Find where the two sides split

```bash
# Everything upstream of each model
dbt -q ls --select +<model_a> --resource-type model --resource-type source > a.txt
dbt -q ls --select +<model_b> --resource-type model --resource-type source > b.txt

# Compiled SQL, written to target/compiled/
dbt compile --select <model_a> <model_b>
```

Names in both lists are shared. The split is at the shared models closest to the reports.
Read every model from there down on each side. If the project doesn't parse, follow `ref()`
and `source()` by hand and say so.

To find the model behind a dashboard, check dbt exposures, then the BI tool's own SQL or
semantic model. Measures defined in the BI tool don't appear in dbt at all.

## 2. Compare row by row

Add each side up to the shared key before joining, or the comparison itself will multiply
rows. `row_count` shows where one side already has.

```sql
with a as (
    select <key> as k, sum(<amount>) as amount, count(*) as row_count
    from <rows behind A, with A's own filters>
    group by <key>
),
b as (
    select <key> as k, sum(<amount>) as amount, count(*) as row_count
    from <rows behind B, with B's own filters>
    group by <key>
)
select
    case
        when a.k is null and b.k is null then 'no key'
        when a.k is null then 'only in B'
        when b.k is null then 'only in A'
        when a.amount is distinct from b.amount then 'amount differs'
        else 'same'
    end as bucket,
    count(*) as keys,
    sum(coalesce(b.amount, 0) - coalesce(a.amount, 0)) as b_minus_a
from a
full outer join b on a.k = b.k
group by 1
order by 1;
```

The `b_minus_a` column must add up to B minus A. For the rows themselves, replace the final
select and keep the largest differences first. Rows with a null key never join, so they
land in `no key`; look at them separately on each side.

## 3. Look at what the odd rows share

```sql
select <status>, <channel>, cast(<date> as date) as day, count(*) as row_count, sum(<amount>) as amount
from <source rows>
where <key> in (<keys from one bucket>)
group by 1, 2, 3
order by row_count desc;
```

## 4. Check a join for lost and repeated rows

```sql
select
    count(*) as rows_after,
    count(distinct l.<key>) as keys_after,
    (select count(*) from <left_table>) as rows_before,
    sum(case when r.<join_key> is null then 1 else 0 end) as unmatched
from <left_table> as l
left join <right_table> as r on l.<join_key> = r.<join_key>;
```

`rows_after` above `rows_before` means rows were repeated. `unmatched` is what an inner join
would lose.

## 5. Check period boundaries

```sql
-- Snowflake. Elsewhere: <ts> at time zone 'UTC' at time zone 'Europe/London'
select <key>, <ts> as utc_time, convert_timezone('UTC', 'Europe/London', <ts>) as london_time, <amount>
from <source rows>
where <ts> >= dateadd('hour', -24, <period_start>) and <ts> < dateadd('hour', 24, <period_end>)
  and date_trunc('month', <ts>) <> date_trunc('month', convert_timezone('UTC', 'Europe/London', <ts>));
```

Check whether the stored time really is UTC. An untyped timestamp doesn't say.

## 6. Prove the causes cover everything

Give each differing row one cause, in a fixed order, then add up. `not explained` should be
zero or reported.

```sql
select
    case
        when <test for cause 1> then '<cause 1>'
        when <test for cause 2> then '<cause 2>'
        else 'not explained'
    end as cause,
    count(*) as row_count,
    sum(b_minus_a) as amount
from <row by row differences>
where b_minus_a <> 0
group by 1;
```

If one row's difference has two causes, such as a refund and a repeated line, split its
amount into two columns and add each up.
