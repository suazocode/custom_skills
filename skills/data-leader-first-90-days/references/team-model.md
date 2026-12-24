# Team model

## Choose a model

| Model | How it works | Suits | Watch for |
|---|---|---|---|
| **Central** | One team, one backlog | Small companies, repair situations, teams under about 8 | Becomes a queue. Far from the business |
| **Hub and spoke** | Central team owns platform and standards. Analysts sit with business areas | Several areas with steady demand | Analysts pulled two ways. Agree who sets their priorities |
| **Embedded** | Data people report to business areas | Areas that work very differently | Duplicate work, clashing metrics, lonely specialists |
| **Domain owned (data mesh)** | Business areas own data products end to end | Large companies with engineers in each area | Heavy overhead. Rarely right below several data teams |

If unsure, start central, then place analysts with a business area once it has enough
steady work for a full-time person. Moving from central to hub and spoke is easier than
pulling embedded teams back together.

Settle these whichever model is used:

- Who decides what gets done first when two directors disagree?
- Who owns each key metric? It should be someone in the business.
- Who can say no, and what happens to that request?
- Who fixes it when a source system changes without warning?

## Put hires in order

Hire for the constraint found in the assessment:

| Constraint | First hire |
|---|---|
| Trust, or clashing definitions | Analytics engineer |
| Platform unreliable, or sources hard to load | Data engineer |
| Data is good but not used | Analyst with strong business skills |
| Requests are chaotic | A lead or product manager, or fix intake yourself first |
| Privacy or audit gaps | Governance lead, or a named owner in risk |

- Don't hire a data scientist before the data they need is reliable.
- Check whether someone in the team already wants to do the job.
- Allow for the time to hire plus notice periods. A role approved on day 60 may not
  start until month six, so don't plan work around them earlier.
- Use contractors for a fixed piece of work with a handover, not for knowledge you need
  to keep.

## Size it

Don't use industry ratios as the reason for headcount. Build it from work:

1. Days a month spent keeping things running.
2. Days a month on requests, after removing those that should stop.
3. Days needed for the roadmap.
4. Compare with real capacity: about 15 useful days a person each month, once leave,
   meetings and support are taken out. Replace this with the team's own figure if known.

If running costs take more than half the team's time, fix that before adding projects.

## People

Meet everyone one to one before suggesting any change of structure. Don't put views on
individuals in a plan that will be shared. If jobs could be affected, the user needs HR
advice before anything is written down.
