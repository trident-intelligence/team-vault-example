# Your vault

Open this folder in your assistant and say **“Set me up”**. If you have joined a team, your assistant will use this copy and create your local preferences here.

- [Home](home.md) lists the shared records. Ask “What needs my attention?” or “What has changed since my last briefing?”
- Give the assistant approved notes and ask “What should we record?” It will preview the changes before applying them. Ask “Run a sweep” to check notes in your local inbox.
- Your profile lives in me.md. Private working files live in .local/. Both stay outside Git. Your device and any connected assistant still need appropriate protections.
- Everyone with a copy can read its full history. Only record information suitable for the entire audience.

Ask for a [daily briefing, sweep or review reminders](AUTOMATIONS.md). Run `python briefing.py --open` to see a local briefing now.

## Manual fallback

Use Python 3.10 or later from this folder. Run `python manage.py onboard` on a new copy, then `python manage.py status` to check the records, local settings and Git status. Use `python manage.py digest` to see changes and `python manage.py seen` after reading them.

For a first page, copy templates/new.json into .local/draft.json and replace all placeholders. Use a unique short filename with lower-case letters, digits and hyphens. For updates use templates/draft.json instead. Run `python vault.py propose .local/draft.json`, read the exact changes and use the printed command to apply them. Use `python vault.py review` to reopen or `python vault.py decline` to discard. Only one draft can be pending. Review Git changes before committing. Keep only one writer active at a time.

A local commit is visible to others only after you share it. For a team, follow [the setup instructions](SETUP.md). No live connector, schedule or global assistant setting is installed automatically.
