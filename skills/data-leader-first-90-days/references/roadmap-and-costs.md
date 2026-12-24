# Roadmap and costs

## 1. Choose what goes in

Collect candidates from the interviews and assessment. Keep one only if it passes all
three:

1. It supports a decision, cuts a cost or lowers a risk that a named person cares about.
2. That person agrees to own the result.
3. You can say how you will know it worked.

Then order by value, effort and what depends on what. Rules of thumb:

- No more than two large initiatives at once for a team under ten.
- Put something useful to the business in every quarter. A year of foundations gets cut.
- Attach foundation work to a use case: "test and document the revenue tables, for the
  board pack" rather than "data quality programme".
- Leave about a fifth of capacity free for the unexpected.
- Replace a platform only when the cost of staying is shown. Include running both during
  the move, and retraining.

## 2. Cost it

Put one row per initiative in a CSV:

| Column | Meaning |
|---|---|
| `initiative` | Short name |
| `start_month` | 1 to 12 |
| `duration_months` | Whole months |
| `team_days` | Days from people already employed |
| `new_people_cost` | Contractors or new hires during the work |
| `one_off_cost` | Licences, setup, training, migration |
| `monthly_run_cost` | Extra cost each month once live |
| `annual_benefit` | Expected yearly value once live. `0` if not a money case |
| `uncertainty_pct` | How far out the estimate could be, such as `30` |

```bash
python scripts/roadmap_cost.py roadmap.csv --capacity 45
```

`--capacity` is the team's useful days each month, after running work and requests.
Add `--currency` for anything other than pounds.

The script gives the first-year cost, the yearly cost afterwards, payback, and any month
where the team is overbooked. The high case raises build and running costs by the
uncertainty. The low benefit case cuts benefits by the same amount.

If a month is overbooked, move or drop work. Don't assume people will find the time.

**Easily missed costs:** warehouse use growing with adoption, BI licences per user,
running old and new together, recruitment fees, employer costs on top of salary, security
review, and time from people in other teams.

## 3. Show what it is worth

Use one type of benefit per initiative, and show the sum:

| Type | How to work it out | Be careful |
|---|---|---|
| Cost removed | Invoice or contract that ends | Only counts once cancelled |
| Time saved | Hours x people x loaded hourly cost | Not cash unless spending falls. Say so |
| Revenue | Customers affected x expected change x margin | Use margin, not revenue. Agree it with the owner |
| Risk lowered | Describe the event, its likelihood and its cost range | Don't add it to cash savings |

- Never add up benefits that depend on the same change.
- Get finance to agree the method before the number goes in a plan.
- If the value can't be measured, say what it makes possible and who wants it. That is
  more believable than a made-up figure.

## 4. Offer choices

Give the decision maker three options, all of them real:

1. **Keep going**: no new money. Say what gets worse.
2. **Recommended**: the plan.
3. **Reduced**: what remains with about half the new money, and what is lost.

## 5. Track it

Pick four or five measures, with today's value as the baseline:

- Business: one result for each main initiative
- Trust: incidents found by users before the team
- Speed: days from request to delivery
- Use: people who open key reports each week
- Cost: platform spend each month, against plan

Review monthly with your manager. Change the roadmap openly each quarter.
