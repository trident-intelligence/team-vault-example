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
- `.local/pending.json` holds one separate assistant draft. Use `python vault.py review` to reopen it or `python vault.py decline` to discard it.
- Use a single writer. Ordinary write failures trigger an attempt to restore the three records. A crash or concurrent edit can still leave partial changes. Inspect the files and Git status before retrying. The short review code identifies a diff. It does not verify a person's identity or the truth of a statement.

## Moving to a team trial

Run `python starter.py ../Blank-Vault` from the example folder. Use the new folder in a **separate private repository** with a single audience. Pick one recurring question, one accountable role and a review date. Record a few approved decisions by hand. Ask a colleague to answer the question from the evidence, then amend a decision and repeat. Track missed updates, unsupported answers and time spent reviewing proposals.

For a shared remote, create an empty private repository under the team's account. Check the membership and use only approved sample material during the trial. From a fresh copy of the starter, after reviewing its contents, run the following with the team's actual remote URL in place of the placeholder.

```sh
git init -b main
git add README.md AGENTS.md CLAUDE.md SETUP.md .gitignore home.md work evidence guides roles templates vault.py manage.py briefing.py AUTOMATIONS.md
git diff --cached
git commit -m "Start the team vault"
git remote add origin YOUR_PRIVATE_REPOSITORY_URL
git push -u origin main
```

For subsequent changes, start on an up-to-date copy with a clean working tree, run `git pull --ff-only`, and use the team's normal review and publication process. Resolve divergent history deliberately. Confirm the remote includes the change and a second reader can retrieve it.

Only then consider automated capture. Keep restricted work in independently permissioned stores. Apply access checks before retrieval and before writing a summary to a wider audience. A link to a restricted source does not protect its summary. Account for history, local clones, logs, backups and deletion when setting retention policy. Avoid using a shared repository for records whose access or deletion requirements it cannot meet.
