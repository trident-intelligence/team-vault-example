# Set up this copy

Use plain English. Carry out the steps you can verify. For a returning user resume in place, preserve their choices and ask only about missing decisions. Never reinitialise a colleague’s copy.

## Start with a useful question

1. Read AGENTS.md and GOVERNANCE.md. Inspect this folder, the intended audience and the available tools. Run `python manage.py onboard` and `python manage.py status`. Check the current branch, exact remote and actual read or write permissions if shared. Stop on tracked personal files. Never change global settings or use a different account silently.
2. Give a short tour relevant to the user's role. For a colleague, refresh the verified private copy, then answer one real question from existing records. For an empty vault ask what they repeatedly have to explain or look up. Offer an initial scan of approved connected sources, one selected note or an empty start. Follow [INITIAL-SCAN.md](INITIAL-SCAN.md) for the scan. Do not require the user to compile notes by hand.
3. Use known preferences. Offer defaults in one short exchange. Ask about role, projects, actions or context first, when to consult the vault, meeting preparation, update suggestions, preferred refresh and sharing cadence, and daily or weekly digests. Allow “use defaults”. Keep choices in me.md. For the offline report set Owners to a comma-separated list of exact owner labels, Topics to record filenames without extensions, and Limit to 1–20. A star in either filter includes all values for that field. Both filters apply. Preview before narrowing. Save no credentials.
4. Ask before adding any standing instruction. For each requested assistant, use its supported personal settings, preserving existing text. Scope to the agreed projects and absolute path. For example, “For work on [topics], read [path]/AGENTS.md and my profile, refresh if authorised, cite current evidence and suggest durable updates for my review.” Start a fresh session outside the folder and verify retrieval with a known question. Report if untested. Explain how to remove the addition.

## Populate from existing work

For the single-note route, agree the audience and check the decision against its latest follow-up. Never crawl accounts for context. Extract commitments, decisions, responsible roles, open questions and dates. Separate requests from agreements and plan from completion. Identify contradictions, competing owners, duplicate pages and missing evidence before drafting. Ask the person who knows the work to resolve material gaps.

Follow AGENTS.md for each proposal. Show the exact changes, omitted facts, reason and audience. After approval, check that the owner, history, indexes and sources agree. Ask the original question again, link the answer to evidence and show what remains open. Expand one workstream at a time. Offer a role guide pointing to records already in use.

## Share or join

If joining an existing private vault, verify the destination and follow its own instructions. Never add its remote to unrelated history. For a new team, confirm the host, owner, repository name, membership including default groups and permission to create it. Use the approved host tools or browser. On GitHub, an authorised user can run `gh repo create OWNER/NAME --private`. Verify with `gh repo view OWNER/NAME --json nameWithOwner,visibility,url` or equivalent. Stop on ambiguous membership, an existing destination, or anything other than the intended private visibility.

Check the Git root, tracked files, status, staged diff and history. Resolve missing identity with the user. Exclude profiles, private notes, credentials, drafts and sample data. Only after approval, set origin if absent and push main with upstream tracking. Verify private visibility again and match remote and local commits. Never force push. Test a fresh clone, check personal files are absent before onboarding, then run the checks. Grant only authorised roles. Report pending invitations separately. Give colleagues the private URL and “Clone this private vault and set me up in it.” Verify the original question with a colleague after an agreed change. A second clone under the same account cannot establish another person's access.

## Finish

Show a local briefing and offer the optional routines in AUTOMATIONS.md. Test requested tasks on the target device, including a failed run. Report actual location, remote, audience, first answer, check results, outstanding permissions and what is scheduled. Never claim a cloud workspace installed anything on the user's laptop.
