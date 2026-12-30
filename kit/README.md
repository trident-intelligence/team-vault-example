# Your vault

Open this folder in your assistant and say **“Set me up”**. If you have joined a team, your assistant will use this copy and create your local preferences here.

- Ask “Populate this vault from existing work” to [scan approved sources](INITIAL-SCAN.md) and review the first records.
- `home.md` lists the shared records. Ask “What needs my attention?” or “What has changed since my last briefing?”
- Give the assistant approved notes and ask “What should we record?” It will preview the changes before applying them. Ask “Run a sweep” to check notes in your local inbox.
- Your profile lives in me.md. Private working files live in .local/. Both stay outside Git. Your device and any connected assistant still need appropriate protections.
- Everyone with a copy can read its full history. Only record information suitable for the entire audience.

Ask for a [daily briefing, sweep or review reminders](AUTOMATIONS.md). Run `python briefing.py --open` to see a local briefing now.

## Manual fallback

Use Python 3.10 or later from this folder. Run `python manage.py onboard` on a new copy, then `python manage.py status` to check the records, local settings and Git status. Use `python manage.py digest` to see changes and `python manage.py seen` after reading them.

For a first page, copy templates/new.json into .local/draft.json and replace all placeholders. Use a unique short filename with lower-case letters, digits and hyphens. For updates use templates/draft.json instead. Run `python vault.py propose .local/draft.json`, read the exact changes and use the printed command to apply them. Use `python vault.py review` to reopen or `python vault.py decline` to discard. List pending drafts with `python vault.py list`. Use the source ID after review or decline when several are pending. Review Git changes before committing. Use one writer at a time in each copy.

A local commit is visible to others only after you share it. For a team, follow [the setup instructions](SETUP.md). No live connector, schedule or global assistant setting is installed automatically.

Run `python routine.py` to scan local notes and prepare a short briefing. See [automation options](AUTOMATIONS.md) and [the deployment checklist](GOVERNANCE.md). To transfer a record, include the new owner in the update JSON. Use closed or archived to retire it from reminders while preserving history. See [the review procedure](AGENTS.md).
