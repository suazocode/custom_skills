# Causes and how to recognise them

Start from what the differing rows have in common. Check the cheap things first: period,
filters and refresh time.

## What the pattern suggests

| Pattern in the rows | Likely cause | Prove it by |
|---|---|---|
| All missing rows are recent | One side is older | Limiting both to data loaded before the older refresh |
| Missing rows sit at the start or end of the period | Time zone, or a boundary such as `between` on a timestamp | Listing rows within a day of each boundary, in both zones |
| Missing rows share a status, type or channel | A filter | Counting the missing rows by that column |
| One side is an exact multiple: 2x, 3x | A join that multiplies rows | Counting rows per key after each join |
| Missing rows have no match in a lookup table | An inner join, or a `where` on a left-joined column | Anti-join to the lookup |
| Missing rows have a null in a filtered column | `<>` or `not in` dropping nulls | Counting nulls in that column |
| Same rows, amounts differ by a steady ratio | Tax, currency, margin or units such as pence | Dividing one amount by the other |
| Same rows, amounts differ by an odd amount each | Refunds, discounts, shipping or later edits | Joining to those tables on the key |
| Same rows, differences under a penny each | Rounding each line, or rounding the total | Recalculating without rounding |
| Totals match, parts don't | The same thing grouped by a different attribute | Listing keys where the group differs |
| A row on one side has no key | Manual adjustment, or a subtotal in an export | Asking the file's owner |
| Differs only for old periods | Restated history, or an incremental model that missed updates | Comparing with a full rebuild in dev |
| Deleted at source, present in one side | Deletes not carried through | Anti-join to the source |

## Easy to get wrong

**Ratios and averages.** A gap in a rate can't be split by subtracting rows. Reconcile the
top and the bottom separately, then recalculate.

**Distinct counts.** Customers by day don't add up to customers by month. Compare the list
of ids for the whole period, not the sum of parts.

**Which date.** Ordered, paid, shipped, invoiced and refunded dates each give a different
month. A refund may count in the month of the sale or the month of the refund.

**Local time.** London is UTC in winter and an hour ahead in summer, so a boundary problem
can appear in June and vanish in January. Convert with a named zone, not a fixed offset.

**Current or historical attributes.** Joining to a customer's region today moves old sales
when the customer moves. Joining to the region at the time doesn't.

**Snapshots.** Two tables built on different days differ even with identical SQL. Compare
them as of the same moment before blaming the logic.

**Order of causes.** One row can have two causes, such as a refunded order that also falls
outside the period. The usual order is: missing rows first, then changed amounts. A
different order moves amounts between lines but never changes the total.

**Fan-out hidden by a drop.** One join can multiply some rows and lose others, so the net
gap looks small. Check both directions.
