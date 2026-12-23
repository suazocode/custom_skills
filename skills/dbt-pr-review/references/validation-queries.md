# Validation queries

Read-only templates. Replace names in `<angle brackets>`. Large tables cost
money: filter or sample first, and tell the user before scanning a very big one.

## Is the table populated?

Run this before trusting any passing test.

```sql
select count(*) as row_count from <new_table>;
```

## Is the grain unique, and are the keys populated?

```sql
select
    count(*) as row_count,
    count(distinct <key>) as distinct_keys,
    sum(case when <key> is null then 1 else 0 end) as null_keys
from <table>;
```

For a composite key:

```sql
select <key_1>, <key_2>, count(*) as row_count
from <table>
group by <key_1>, <key_2>
having count(*) > 1
order by row_count desc
limit 20;
```

## Will this join fan out?

Any result means the right-hand side isn't unique on the join key.

```sql
select <join_key>, count(*) as row_count
from <right_table>
where <join_key> is not null
group by <join_key>
having count(*) > 1
order by row_count desc
limit 20;
```

## Exact copies, or distinct records sharing a key?

If `distinct_rows` is above 1, a dedupe on this key throws away real differences.

```sql
select <key>, count(*) as row_count, count(distinct <differing_column>) as distinct_rows
from <table>
group by <key>
having count(*) > 1
order by distinct_rows desc
limit 20;
```

Repeat for each column that might differ, amounts first.

## Is a measure constant within a coarser key?

Any violations mean the measure needs an agreed aggregation rule.

```sql
select count(*) as violating_keys
from (
    select <coarser_key>
    from <table>
    group by <coarser_key>
    having min(<measure>) <> max(<measure>)
        or (count(<measure>) > 0 and count(<measure>) < count(*))
) as v;
```

## Is the incremental watermark healthy?

```sql
select
    max(<watermark>) as max_watermark,
    sum(case when <watermark> > current_timestamp then 1 else 0 end) as future_rows,
    sum(case when <watermark> is null then 1 else 0 end) as null_rows
from <incremental_table>;
```

A maximum in the future means a strict `>` filter is probably loading nothing.
Run it on the source too: its NULL rows never pass the filter.

## What changed between old and new?

Build both from the same source state, or the difference may only be timing.

```sql
select 'old' as build, count(*) as row_count, sum(<measure>) as total from <old_table>
union all
select 'new' as build, count(*) as row_count, sum(<measure>) as total from <new_table>;
```

```sql
select
    case
        when o.<key> is null then 'only in new'
        when n.<key> is null then 'only in old'
        when o.<measure> is distinct from n.<measure> then 'value changed'
        else 'same'
    end as outcome,
    count(*) as row_count
from <old_table> as o
full outer join <new_table> as n on o.<key> = n.<key>
group by 1
order by 1;
```

This needs a unique, non-null key on both sides, so check the grain first.
Matching totals can hide errors that cancel out; the second query shows them.
