# Briefings and sweeps

Choose just the tasks you want. Run each once in the new vault before scheduling it. Use the computer and account that will actually run the task. The example repository is never a destination for work data.

## Open a daily briefing on my laptop

> Show me a briefing each weekday when I sign in. Include work waiting on someone, reviews due and changes since I last checked. Open it in my browser.

The assistant can run `python briefing.py --open` in the generated vault. Without `--open` it just writes `.local/briefing.html`. The local report uses the current files, including any unsent edits. It needs no AI, mailbox access or network. It shows counts of pending notes and drafts, never their raw contents. It covers the whole local vault. Ask your assistant for a role-specific summary if you only want a subset.

For automatic display, agree the time or sign-in trigger and ask the assistant to register a task in your own desktop session. Use the absolute interpreter and script paths. On Windows use Task Scheduler with “Run only when user is logged on”. On macOS use a user LaunchAgent. On Linux use the desktop's autostart facility or a user timer with access to the graphical session. Avoid duplicate jobs. Test that the page opens, record the task name and explain how to disable it. A sleeping laptop may miss a timed run. Consider a sign-in trigger instead. Avoid auto-opening sensitive information on a shared display.

The report does not pull remote changes. If you want a refresh first, have the assistant verify the private upstream and clean working tree, then run `git pull --ff-only`. On failure, flag the stale copy. Do not auto-merge or discard local work. Only run `python manage.py seen` after reading the changes. Generating a briefing does not mark anything read.

## Check for new information

> Every weekday afternoon, review the new notes in my local inbox. Tell me what has changed, which project each item affects and what still needs checking. Leave proposed edits for me to approve.

Place approved Markdown notes directly in `.local/inbox/`. Run `python manage.py inbox` to list new or changed notes. A file-capable assistant follows AGENTS.md to compare those notes with the current record and draft a proposal. A scheduled assistant run needs an approved unattended runner. The Python scanner alone cannot interpret messages. Keep one pending draft at a time and leave further items in the queue. Checkpoints belong to the specific note version. Do not mark failures or outstanding proposals as processed.

For email, calendar, chat or transcript checks, first agree the permitted accounts, folders, projects and date range. Enable only the required read access. Keep proposals and reports local. Test with a known change and a duplicate. Require a visible failure report if a source is unavailable. A scan must never commit or publish. Review both the evidence and the intended audience before applying changes.

## Other tasks to delegate

- Before a meeting, ask for commitments, changes since the last call and unresolved questions, with dated sources. Calendar-aware prompts require calendar access.
- For a weekly review, run `python vault.py check` and ask the assistant which records need an owner to confirm their status. A review date is not proof that a record is wrong.
- After time away, run `python manage.py digest` and ask for the decisions behind the changed pages. This reads local Git history. Refresh first if appropriate.

No jobs are installed by default. When an assistant configures a job, verify the result on the intended device before reporting it active.
