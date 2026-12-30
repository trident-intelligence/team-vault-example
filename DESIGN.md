# How the example works

A team member needs a short answer and a way to check it. A dated source explains what someone knew at the time. A working page records what the team currently understands. When the two disagree, somebody has to resolve the difference.

## One update, end to end

1. **Find the relevant page.** Start at [home](home.md), follow the [work index](work/index.md) and read the current state. Follow dated links to verify important claims. The delivery lead page points to the same record instead of maintaining a second copy.
2. **Find what's new.** A local scan reads two sample feeds and compares event IDs with previous runs. The client has confirmed access to the test environment. The history explains why testing moved to January.
3. **Decide what belongs.** The example proposes the revised access status, next action, source and review date. It holds back a request and excludes a marked private item. A reviewer checks scope, accuracy and whether any existing facts would be lost.
4. **Apply and share.** Only the selected change updates the page, adds evidence and updates its index. The next reader gets the reviewed record through Git. The private queue never needs to travel with it.

## What is doing the work?

| Component | In this repository | For a team |
|---|---|---|
| Shared knowledge | Markdown, section indexes, metadata and relative links | Start with the few subjects that come up in handovers. Keep original files in their existing systems. |
| Personalisation | Optional local profile and project filters | Set briefing preferences and decide when assistants should consult the vault. Filters personalise results. They give no access protection. |
| Capture | Structured sample inputs with explicit types, plus an optional assistant exercise with unstructured notes | Use approved, read-only connections to relevant mail, calendar, chat, transcripts, issues or local notes. Include sent commitments. |
| Maintenance | Manual scan, per-event checkpoints, pending decisions, run reports and review dates | Schedule each approved source. Set a lookback, flag gaps and processing limits, retry failures and assign someone to check reports. |
| Distribution | Explicit Git commit and second-reader exercise | Refresh before work, review the diff and confirm the approved change has reached the intended remote. |
| Model choice | Scripts use no AI or network. A chosen assistant handles natural language. | Select an approved processing route for each data class. An assistant may send context to its provider even when files are local. |

## Local state and recovery

- `me.md` guides the assistant. `.local/settings.json` filters the two feeds and project IDs. Both are optional. Start with all projects for the walkthrough.
- `.local/sweep.json` holds the local queue, event fingerprints and timestamped reports. A failed feed leaves other results available. Correct the input and rerun. A duplicate ID with changed content needs reconciliation. Use a new ID for a genuine correction and link back to the earlier decision.
- A fresh review is required after an index change. If the target or source itself changed, stop and compare it with the current record. Decline the obsolete proposal and prepare a corrected draft against the latest record. Do not force the old code through.
- `.local/proposals/` holds assistant drafts. Use `python vault.py list`, then `python vault.py review ID` or `python vault.py decline ID`. Keep these separate from the demonstration feed queue.
- Use a single writer. Ordinary write failures trigger an attempt to restore the three records. A crash or concurrent edit can still leave partial changes. Inspect the files and Git status before retrying. The short review code identifies a diff. It does not verify a person's identity or the truth of a statement.

## From demonstration to daily use

Use [one setup procedure](SETUP.md) for both personal and team use. The demonstration reads fixed sample events. A new vault uses [the local routine](kit/AUTOMATIONS.md), with one private proposal per source, a separate scan report and local checkpoints. Review again after an intervening edit. The full diff includes indexes. A changed index invalidates the previous approval even if the work page did not change.

At Trident our assistants navigate client, project, contact, meeting, product, bid, process and research indexes using role guides. Our private repository has Claude Code hooks for refreshing and reminding people about unpublished work. The starter uses an optional verified refresh and an explicit status check so it can also work with other assistants. Our scheduled assistant checks configured sources and drafts proposed changes. The offline starter handles structured notes directly. Free text requires interpretation.

Personalisation affects what is highlighted. It grants no permissions. Use the [deployment checklist](kit/GOVERNANCE.md) and test the same question with a second reader after one decision changes. Track missed updates, unsupported answers and review time before adding sources.
