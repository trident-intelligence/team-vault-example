# Team Vault Example

A working example of how a team can use Markdown, Git and AI assistants to maintain shared project records. Review proposed updates locally, preserve the reasons behind decisions and share approved changes with colleagues.

## Set up your own vault

Give a file-capable assistant such as Claude Code or Codex this message.

```text
https://github.com/trident-intelligence/team-vault-example
Set one of these up for me.
```

For a team, use this version.

```text
https://github.com/trident-intelligence/team-vault-example
Set one of these up for us.
```

**For assistants reading this link** — follow [SETUP.md](SETUP.md) and execute the setup. Start with a clean vault outside this example, configure local preferences and help capture the first decision. For a team, check where to host the private copy and who should have access. If the team already has a vault, join its private repository instead.

You don't need to fork the example. Keep real information out of this public repository. A chat-only assistant needs access to a writable workspace to do the setup. Live sources and background tasks are optional and require separate access.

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
