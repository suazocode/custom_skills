# Reading the ticket

## How to open it

Work out the system from the link, then use the first option that works:

1. **A connected tool.** Look for a connector or MCP server for that system, such
   as Atlassian for Jira, Linear, monday.com, GitHub or Azure DevOps.
2. **A command-line tool** that is already signed in:

   | System | Command |
   |---|---|
   | GitHub | `gh issue view <number or url> --comments` |
   | Jira | `acli jira workitem view <KEY>` |
   | Azure DevOps | `az boards work-item show --id <id>` |

   Check the tool's `--help` if a command isn't recognised.
3. **Ask the user to paste it**, including the acceptance criteria and any
   comments that changed them. Mention that connecting the system would let you
   read links next time.

Most tickets are private, so fetching the link as a web page usually returns a
sign-in page. Don't treat that page as the ticket. Don't ask for a password or
API token in the chat.

A bare key such as `SHOP-123` is enough when one system is connected. The branch
name often contains the key too, but confirm before relying on it.

## What to collect

- Title, description and status
- Acceptance criteria. They may be a separate field, a checklist, a "Given / When
  / Then" block, or sentences in the description
- Comments, newest last. Criteria are often changed there
- Sub-tasks and linked tickets, if the criteria point to them
- Attachments with example data or rules, such as a mapping table

Look at custom fields too. In Jira, acceptance criteria are often in one, and a
default view can leave it out.

## Resolving conflicts

- If a comment changes a criterion and the author or product owner clearly agreed
  it, use the newer version and list it under Assumptions.
- If the discussion ended without agreement, ask the user.
- If the ticket is closed or cancelled, say so before carrying on.
- If the criteria disagree with the model's documentation, the ticket is the
  source for expected values. Mention the difference.

## From wording to values

| Ticket says | Settle this before writing |
|---|---|
| "over", "more than", "at least", "up to" | Is the boundary value included? |
| "between A and B" | Are both ends included? |
| "last 30 days" | From which date, and does today count? |
| "latest", "most recent" | By which column, and what breaks a tie? |
| "active customers" | What exactly makes one active? |
| "total", "revenue" | Before or after refunds, tax and discounts? |
| "blank", "missing" | Null, empty string, or both? |
| "rounded" | How many decimals, and at which step? |

"Over 100" and "at least 100" are clear, so use them as written. Ask only when
the answer would change an expected value.
