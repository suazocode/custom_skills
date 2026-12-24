---
name: data-leader-first-90-days
description: Plan the first 90 days of a head of data, data director or analytics lead role, covering a data maturity assessment, stakeholder interviews, team operating model, quick wins and a costed 12-month roadmap. Use whenever the user is starting, or interviewing for, a data leadership role, or asks for a 30/60/90-day plan, data strategy, data maturity score, data team structure, data roadmap, hiring plan or business case for data investment, even if they only want one of those parts.
---

# Data leader: first 90 days

A new data leader usually fails by announcing a strategy before understanding the
business, or by spending a quarter on diagnosis with nothing to show. This skill
avoids both: find out what decisions the business can't make well today, fix one
visible thing early, then ask for money with evidence behind it.

## Ground rules

- **Start from business decisions, not technology.** A platform is only worth
  changing if someone can name what it stops them doing.
- **Separate known, told and assumed.** Mark each statement about the company as
  `Known` (seen in data, a document or a public source), `Told` (someone said it) or
  `Assumed`. Plans go wrong when an assumption is quietly treated as a fact.
- **Don't invent numbers.** Salaries, licence costs, savings and headcount come from
  the user, their finance team or a cited source. Otherwise leave a named gap, such as
  `[ask finance: loaded cost of an engineer]`.
- **Don't judge the previous team.** Describe the constraint that led to a problem.
  The document will be read by people who built what it describes.
- **Say what won't be done.** A roadmap with nothing left out hasn't been prioritised.

## Workflow

### 1. Work out the situation

| Situation | What to produce |
|---|---|
| Starting or already in the role | The full plan, updated as evidence arrives |
| Interviewing for the role | Read [references/interview-mode.md](references/interview-mode.md) first. Short, and open about assumptions |
| Wants one part only | Just that part, using the matching reference below |

Then establish:

1. What the company does, how it makes money, its size and whether it is regulated.
2. Why the role exists now: new, replacing someone, or fixing something.
3. Who the role reports to, and what that person needs within six months.
4. The team, stack, budget and anything already promised.

Read what the user has supplied before asking. Ask at most four questions at once, and
only those that would change the plan. If they can't answer yet, carry on and list
the gaps.

Use the type of situation to set the pace:

- **Build** (no team or platform): hire one or two generalists and deliver one use case.
- **Repair** (numbers not trusted, or a failed audit): fix trust before anything new.
- **Scale** (works, but slow): remove bottlenecks and set ownership.
- **Steady** (works well): learn first, and be slow to change things.

### 2. Plan the listening and the evidence

Follow section 1 of [references/assessment.md](references/assessment.md) for who to
meet and what to ask. Pair every opinion with something that can be checked: "reports
are always late" goes with 30 days of job run times.

### 3. Assess maturity

Score the six areas in section 2 of the same file. Give evidence and a confidence
level for each. Don't average them, because an average hides the one area that is
holding back the rest. Name that area.

### 4. Pick quick wins

Choose one or two that finish by day 60. Each needs a named person who feels the pain,
uses what is already in place, and can be reversed. Retiring an unused dashboard or
agreeing one definition of revenue often beats building something.

### 5. Choose a team model

Use [references/team-model.md](references/team-model.md). Recommend one model, say
what would change your mind, and put hires in order. The first hire matters most.

### 6. Build and cost the roadmap

Use [references/roadmap-and-costs.md](references/roadmap-and-costs.md). Run
`scripts/roadmap_cost.py` for the totals instead of adding them up by hand. It also
checks whether the team has enough time, which is where most roadmaps fail.

### 7. Challenge it

Before handing over, check:

- Could this plan be sent to a different company unchanged? If so, it is too generic.
- What would the finance director cut first, and does the plan survive it?
- Does every initiative trace back to a decision, a cost or a risk someone named?
- Is there an owner outside the data team for each result?
- Which single assumption, if wrong, breaks the plan? State it at the top.

Fix what fails, then deliver.

## Output

Use this structure for the full plan. Leave out sections with nothing to say.

```markdown
# First 90 days: <role> at <company>

**In short:** <Three sentences: the main problem, what changes by day 90, and what is
being asked for.>
**Biggest assumption:** <the one that breaks the plan if wrong, and how to test it>

## What the business needs from data
| Decision or risk | Who owns it | What gets in the way today | Source |
|---|---|---|---|
<Source is Known, Told or Assumed, with where it came from.>

## Where things stand
| Area | Score | Evidence | Confidence |
|---|---|---|---|
**What is holding the rest back:** <one area, and why>

## The plan
| | Days 1-30: learn | Days 31-60: prove | Days 61-90: commit |
|---|---|---|---|
| Business | | | |
| Team | | | |
| Data and platform | | | |
| **Done when** | | | |

## Quick wins
<One or two: who benefits, what changes, by when, how we will know.>

## Team
<The model and why. Hires in order, with what each one unblocks.>

## 12-month roadmap
| Quarter | Initiative | Result for the business | Owner | New money | Team days |
|---|---|---|---|---|---|

**Cost:** <expected and high case> **Worth:** <low and expected case, with basis>
**Not doing this year:** <list, with reasons>

## Decisions needed
| Decision | From | By | If it is no |
|---|---|---|---|

## Gaps
<What is still unknown, who would know, and what it could change.>
```

Keep the plan under about 1,000 words, because the reader is an executive. Put detail
in an appendix. Write in plain English: "sales and finance report different revenue"
rather than "semantic misalignment across domains".

If the user has a preferred format, such as slides or a one-page summary, use that and
keep the same order.
