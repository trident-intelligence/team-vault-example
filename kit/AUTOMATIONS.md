# Briefings and sweeps

Start with “Show me a briefing when I sign in each weekday. Preview it first and test the schedule.” Use the computer and account that will run it. Nothing is enabled by default.

## A short briefing or a full review

Run `python briefing.py --open` for .local/briefing.html. The local snapshot includes unsent edits. In me.md, set Owners to exact labels separated by commas and Topics to filenames without .md. Use * for all. Both must match. Set Limit to 1–20. The default shows five entries, prioritising due reviews, waiting work and then active work. Within each group, changes since the last acknowledgement come first, then the nearest review date. Closed and archived pages stay in history. No raw notes or pending draft text appear.

Run `python briefing.py --full --open` for .local/report.html with all open work, due guides and roles, Git details and change history. Run `python manage.py digest` when returning from leave. Ask your assistant to explain decisions with evidence, then run `python manage.py seen` only after reading them. For a meeting, ask which commitments changed and what remains open. Calendar-aware briefings need a separate approved connection.

## A local sweep you can run today

1. Put approved Markdown notes directly in .local/inbox/. Run `python routine.py` for one cycle. It checks every direct Markdown file, without a batch limit, and builds the briefing. Add --open to display it. The script makes no model calls. It never publishes.
2. Ordinary prose is flagged for interpretation. Ask your assistant to “Review the new notes and show me what needs changing.” Follow AGENTS.md and `python manage.py inbox`. Use `python manage.py processed NAME FINGERPRINT` only on a resolved version. Identical files in the same inbox are counted once. Keep source attribution inside the note if it matters.
3. For automatic drafting from structured input, use a Markdown note whose first line is exactly VAULT-DRAFT followed immediately on the next line by a complete JSON object matching templates/new.json or templates/draft.json. Use UTF-8 and a distinct source ID. Only use this format for trusted, approved inputs. No code fences. A scan queues the draft locally. Run `python vault.py list`, review by ID and apply only the displayed code after approval. Applying or declining resolves that version. A changed source requires reconciliation. Decline the stale draft and rescan. If a source ID is already in evidence, verify it and use a new ID for any correction.
4. Read .local/run.json for overall status and .local/scan.json for the most recent inbox pass, per-file fingerprints, errors, queue count and last complete scan. OK means the scan ran, even if notes need interpretation. PARTIAL or FAILED requires review. A refresh failure stops the cycle before scanning. Compare timestamps so an earlier report cannot be mistaken for today's. An interrupted run can leave RUNNING and a lock. Check the recorded process has stopped before removing .local/running.lock. Correct the issue and rerun. Never advance an incomplete source window.

## Schedule and verify

For a foreground schedule, `python routine.py --every 3600` repeats hourly until interrupted with Ctrl+C or the session closes. For a persistent schedule have the assistant use the absolute interpreter and routine.py paths with the desired flags, quoting paths with spaces. Choose one schedule per copy and avoid overlap with manual changes.

| Platform | Registration | Disable |
|---|---|---|
| Windows | Task Scheduler, current user, weekday trigger or sign-in. For --open use the logged-in interactive session. | Disable the named task |
| macOS | User LaunchAgent with ProgramArguments and StartCalendarInterval or RunAtLoad | Unload the named agent |
| Linux | User systemd service and timer or desktop autostart in a graphical session | Disable the timer or remove the autostart entry |

For a shared vault, the default report uses local files. Optional `--refresh APPROVED_ORIGIN` requires the exact previously verified private origin URL without credentials, a clean main branch tracking origin/main, and no local commits ahead. It runs a fast-forward pull, so approve the host and repository writers first. Review script changes before further unattended runs. Never use a scheduled job to resolve conflicts, publish or bypass access checks. Ask the assistant to run `python manage.py status` at session end for publication reminders.

Test with a known change, a duplicate and a malformed draft. Confirm a real trigger, report time, failure visibility, retry and the intended desktop display. Document task name, frequency, reviewer, output, last success and removal steps. Check for missed runs after sleep. Avoid opening sensitive material on shared screens.

## Add other sources individually

For a historical starting point follow [the initial scan](INITIAL-SCAN.md). Check `python coverage_log.py status` before the next connected sweep. Agree the account, permitted folders, topics, time range and reviewer. Use approved read-only connectors or a separately approved assistant runner. Track last successful coverage for each source, record partial failures and resume any capped window before advancing it. Include sent commitments when permitted. Do not send mail or publish during a scan. Test a known decision and failure in each source. Live mail, calendar, chat and transcript connectors are separate work. Never infer a quiet day from an unavailable source.
