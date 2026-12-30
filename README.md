# Team Vault

The AI assistant you worked with yesterday may know exactly why a project has slipped. What will your colleague’s assistant tell them when they ask about it this morning?

At Trident, we use our AI assistants to help maintain a shared collection of notes about our clients, projects and working practices. We call it the team vault. Each person can ask their own assistant what’s changed, what we’ve agreed and where to find the evidence. When the answer changes, the person who learns about it can update the record for everyone else.

This repository includes a working example and the tools to set up a separate vault of your own.

## Set one up with your assistant

For a vault on your laptop, start Claude Code, Codex or another assistant on that laptop with permission to write files and run commands. Give it one of the prompts below. A cloud session can build and test a copy, but it needs access to your computer to install it there or schedule your morning briefing.

**For a team**

```text
https://github.com/trident-intelligence/team-vault-example
Set one of these up for us.
```

**For yourself**

```text
https://github.com/trident-intelligence/team-vault-example
Set one of these up for me.
```

**If you’re an assistant following this link**, read [SETUP.md](SETUP.md) and carry out the setup. Fetch this public project directly. Do not list unrelated repositories or search connected accounts. Only use the demonstration when the user asks to explore it.

The assistant creates a clean folder, checks that your preferences stay local and helps you record the first decision. For a team, it needs to know where to host the private repository and who should have access. You may need to sign in or approve permissions. If your team already has a vault, give your assistant that private link and ask it to join.

**Keep real work out of this public repository.** You don’t need to fork it. Your vault starts with its own history and no demonstration records.

## What a working day looks like

One way we use the vault at Trident is to have a daily briefing open on a laptop at the start of the day. We also run scheduled checks, or sweeps, to catch information that would otherwise stay in individual inboxes and conversations. Each person chooses which sources to include and how often to check them.

| When | What you can ask your assistant | Why it helps |
|---|---|---|
| Starting the day | “Show me what’s waiting on someone else, what needs reviewing and what changed while I was away.” | You can pick up a colleague’s update before you start chasing something they’ve already resolved. |
| Preparing for a meeting | “What did we promise last time, what’s happened since and which questions are still open? Link me to the decisions.” | You can check an important commitment against the original evidence before repeating it to a client. |
| After a call | “Compare these notes with the project record. Show me what you’d change and why.” | You review a short set of changes while the conversation is fresh. |
| Handing over a project | “Why did testing move to January? Has the client actually confirmed access?” | The next person can distinguish a revised plan from a resolved issue. |
| Onboarding a colleague | “Where do I start with this project, who owns the next action and what should I read first?” | A new starter can follow the same records the team uses, even if they missed the original meetings. |

## Automations you can run

### A briefing that opens on your laptop

> Open my vault briefing when I sign in each weekday. Show me a preview now and check that the schedule works.

The generated vault includes `briefing.py`. It builds a local browser page showing reviews due, waiting and active work, recent Git changes and counts of unprocessed notes and pending drafts. It runs without a model or an internet connection. The report uses the files on your computer. For team updates, ask your assistant to refresh the private copy first and flag any sync failure.

Your assistant can schedule the briefing on a laptop it can access. For a tailored narrative or today’s meetings, ask it to use your profile and an approved calendar connection. The offline page alone cannot see your calendar.

### Sweeps that keep the shared record current

> Every weekday afternoon, check my approved project notes for new decisions, changed deadlines and commitments. Show me what the vault is missing. Leave the proposed edits for me to review.

At Trident, sweeps can check Outlook, calendars, Teams, meeting transcripts, GitHub and local notes. A sweep compares new information with what’s already recorded. It explains what should change and why. You can accept one proposal and leave the others pending. The report shows which sources failed, so you can tell a missed check from a quiet day.

Your new vault includes a local inbox and a tracker for new or changed Markdown notes. Your assistant interprets the text and prepares the edits. Running this unattended needs a scheduled assistant and the appropriate permissions. Connecting mail, chat or other systems is optional. The starter does not automatically access your accounts.

### Other useful routines

- **Monday review** — flag records past their review dates and prepare a list of questions for the people responsible.
- **Before a client call** — prepare a briefing from the client’s projects and recent decisions. A calendar trigger requires calendar access.
- **Returning from leave** — summarise changes since your last acknowledged briefing and link to the affected records.

See [automation instructions and example prompts](kit/AUTOMATIONS.md) for setup, testing and limitations. No jobs run in the background until you configure them.

## How it works

The vault is a collection of linked Markdown files. Each work page starts with the current position, followed by dated history and links to supporting evidence. Git records edits. A private repository lets other team members retrieve approved changes. You can read the files directly or use a different assistant without migrating the records.

Your briefing, preferences, incoming notes and draft changes stay outside Git. Everyone with access to a repository can read its shared contents and history. Use separate access-controlled repositories for different audiences. Check what your assistant sends to its provider before connecting real sources.

[How the example works](DESIGN.md) · [Assistant setup](SETUP.md) · [Explore the example](#explore-the-example-instead)

## Explore the example instead

All demonstration records use 30 December 2026 as their reference date.

| What you want to do | Where to start |
|---|---|
| See how it works in two minutes | Open **START.html** locally. This interactive snapshot resets on refresh. |
| Try it with an assistant | Open this folder in Claude Code or Codex and say “Configure the demo with all sample projects and run a sweep.” |
| Run it without an assistant | Follow the commands below. Python 3.10+ is the only dependency. |
| Understand the design or run a team trial | Read [How it works](DESIGN.md). From a clone, run `python starter.py ../Blank-Vault` to create a new one. |

## Get a local copy

```sh
git clone https://github.com/trident-intelligence/team-vault-example.git
cd team-vault-example
```

Use sample information only in this public example. For team use, generate a separate starter with `python starter.py ../Blank-Vault` and put it in a new private repository.

## Try the actual workflow

Start from a fresh clone of this repository. Run commands from the folder containing this README. Substitute `py` on Windows or `python3` on macOS and Linux if necessary. Use the same interpreter for the approval command.

1. Open the [project handover](work/handover.md) and [client review](evidence/change.md). Development is complete. Testing has moved to January, but the client has yet to confirm access to the test environment.
2. Check which records need attention, then inspect the local sample feeds.

```sh
python vault.py check 2026-12-30
python sweep.py scan
python sweep.py review confirmation
```

The [handover guide](guides/handover.md) is due for review. With default settings the sweep finds five items across [mail](examples/inbox/mail.json) and [notes](examples/inbox/notes.json).

| Item | What the sweep does | Why |
|---|---|---|
| Project handover | Proposes a change | The client confirmed access. The team still needs to agree a testing date. |
| Checklist | Proposes a separate change | A new review reopens the work. Check that prior findings survive. |
| Weekend cover | Asks for clarification | A request alone cannot establish a decision. |
| Earlier feedback | Skips it | Its source ID is already recorded. |
| Private example | Excludes it | The input is marked private. No personal data is provided. |

3. Compare the proposed change with the source. To accept, copy the full command printed below the diff. To reject instead, run `python sweep.py decline confirmation`. Either choice stays local.
4. Open the [project handover](work/handover.md) again. The delivery lead can now agree a testing date with the client. Check that the original reason for the delay is still visible and the new source is linked.
5. Run `python sweep.py scan` again. It should leave the second proposal pending and avoid duplicates. Use `python sweep.py list` to see remaining items. Review any further proposal separately, for example `python sweep.py review checklist`.

A repeated scan reads the same local files. It does not use live accounts. To reset, extract a fresh copy. The browser walkthrough and your working files are independent.

## Try a less tidy source

Ask your assistant to “Review examples/notes.md and draft a change. Do not apply it.” This exercises interpretation of free text. Check that it updates the support lead's deadline, preserves the response figures and leaves weekend cover unapproved. The assistant should use the [draft format](templates/draft.json) to propose a local change. You can also fill the template manually. See [assistant rules](AGENTS.md).

## Share the result with a second reader

In a Git clone, after approving only the handover update, inspect the three paths. A local change is invisible to other copies until you share it.

```sh
git status --short
git add work/handover.md evidence/confirmation.md evidence/index.md
git diff --cached
git commit -m "Record confirmed access and the next testing action"
```

To test a handover on one machine, clone the updated repository into a new directory with `git clone . ../second-reader`. Open that copy's work record and check that the private queue and preferences are absent. Review [the team setup](DESIGN.md) before configuring a shared remote.

Run `python -m unittest -v` on a fresh copy to test the example. The walkthrough can be regenerated from the original sample with `python tour.py`. It embeds all sample pages. Keep the generator away from real records.
