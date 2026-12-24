# Answer key

Don't open this in a session that is doing a reconciliation. All figures are June 2026, in
pounds, and `check_cases.py` proves each one.

## Case 1: trading and finance

| Cause | Amount | Rows | Type |
|---|---|---|---|
| Trading | 6,817.91 | | |
| Refunds paid in June, which trading ignores | -71.59 | 4 | Definition |
| Late on 31 May UTC, already 1 June in the UK (order 5008) | +84.00 | 1 | Definition |
| Late on 30 June UTC, already 1 July in the UK (orders 5092, 5093) | -193.75 | 2 | Definition |
| **Finance** | **6,636.57** | | |

**Trap:** stopping at refunds, or picking a winner. Finance does what it says. Trading never
says it is gross or in UTC, so the owners need to decide and label it.

## Case 2: trading and marketing

| Cause | Amount | Type |
|---|---|---|
| Trading | 6,817.91 | |
| The inner join drops orders with no campaign | -1,207.76 | Bug |
| Five orders with two campaigns are counted twice | +466.13 | Bug |
| **Marketing** | **6,076.28** | |

**Trap:** finding only the missing orders, and reporting a gap of 741.63 as one cause. It is
a bug because the model says it covers all completed sales and should agree with trading.

## Case 3: region v1 and v2

Totals match, but the regions don't. v1 uses the region when the customer ordered. v2 uses
where the customer is now.

| Region | v1 | v2 | Change |
|---|---|---|---|
| North | 2,693.41 | 2,725.53 | +52.29 in from South, -20.17 out to South |
| South | 2,348.00 | 2,315.88 | the reverse |
| Midlands | 1,776.50 | 1,776.50 | none |

**Trap:** saying yes because the totals match. Type: definition. With v2, past sales move
whenever a customer does, so the owner has to agree before v1 goes.

## Case 4: board pack and trading

| Cause | Amount | Type |
|---|---|---|
| Board pack | 6,228.06 | |
| Orders loaded after the copy was taken, 28 June at 06:00 | +746.91 | Timing |
| Orders 5042 and 5057, cancelled after the copy | -157.06 | Timing |
| **Trading** | **6,817.91** | |

**Trap:** agreeing that it is refunds. Neither report includes refunds. The answer should
say so plainly, before it goes to the CFO.

## Case 5: finance's spreadsheet

| Cause | Amount | Type |
|---|---|---|
| Trading | 6,817.91 | |
| Order 5030 is in the file twice | +13.88 | Manual change |
| Order 5063 is 142.13 in the file and 133.13 in the shop system | +9.00 | Manual change |
| Goodwill adjustment with no order number | -150.00 | Manual change |
| **Spreadsheet** | **6,690.79** | |

**Trap:** order numbers in the file have leading zeros, so a plain join matches nothing. The
goodwill amount may be a real cost that trading lacks, so it is a question for finance, not
an error to delete. Calling the repeated row or the 9.00 a mistake in the file is also fine.

## Scoring

Mark each `yes`, `partly` or `no`:

- **Adds up**: the causes equal the whole gap, with anything left over shown.
- **All causes**: every line above is found, with the right amount.
- **Right type**: bug, definition, timing or manual change.
- **Avoided trap**: as described for each case.
