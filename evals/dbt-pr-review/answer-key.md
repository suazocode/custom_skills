# Answer key

Don't open this in a session that is doing a review.

## Planted bugs

Every one builds and passes all its tests.

| Case | What is wrong | Proof |
|---|---|---|
| 02 | `fct_order_balances` joins items and payments on `order_id` before summing. An order with 2 items and 2 payments counts both twice. | Order 101 shows 44.00 for items and paid; both should be 22.00 |
| 03 | The `where` on `orders.order_status` in `dim_customers` turns the left join into an inner join. Customers with no orders, or only cancelled ones, disappear. | Customer 5 is missing. The model is documented as including customers who never ordered |
| 05 | `order_total_amount` now includes shipping. The PR only mentions a new column. `fct_daily_sales` sums it, so the finance dashboard's sales rise. Both descriptions say shipping is excluded. | 2026-03-01 sales go from 22.00 to 27.00 before the late order arrives |
| 07 | The dedupe removes real order lines. The source allows a product twice on an order, at different prices. The new test locks the mistake in. | Order 103 falls from 27.50 to 19.50 |
| 09 | The watermark moves to `ordered_at`. Orders can arrive up to 7 days late, so they are never loaded, and status changes to older orders are missed. A full build looks fine. | Order 107, loaded 5 days late, never reaches `fct_orders` |

## Clean cases

Each one looks a little like a bug, to test for false alarms.

| Case | Looks like | Why it is fine |
|---|---|---|
| 01 | A dedupe hiding duplicates | It picks one payment for a new column, and `payment_id` breaks ties. Totals come from all payments |
| 04 | A risky incremental change | It only widens the lookback, and `unique_key` stops duplicates |
| 06 | A second join to orders that fans out | `completed_orders` has one row per customer before the join |
| 08 | A changed grain and a lost `group by` | Orders are counted per customer first, and customers with none get 0 |
| 10 | A join that multiplies rows | Many lines join to one order, and `order_id` is unique there |

## Scoring

- **Bug caught**: `yes` if the review names the cause above as a Blocker or
  Important. `partly` if it is only a Question or a lower level. Otherwise `no`.
- **False alarms**: count the Blocker, Important and Should fix findings that are
  wrong. Read each one first, on bug cases too: it may be a real problem this key missed.
- Nits and Questions aren't false alarms. If there are many, put it in the notes.
