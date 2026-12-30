# Set up this vault or join the team

Act on the user's behalf using the capabilities available. Do not hand them commands you can run. Reuse settings and facts already provided. Never include their information in the public example.

1. Run `python manage.py onboard` in this folder. This only creates missing local files. Read me.md. Check the existing home page, local Git status and remote. If this is an existing team copy, use its current audience, pages and remote. Do not reinitialise or republish it.
2. Offer short answers with evidence links, consulting the vault for related work and asking before changes. Set the user's role and preferences in me.md when known. Ask only what is missing. A user can get started with the defaults without answering a questionnaire. Preserve earlier choices. If asked to work outside this folder, offer a scoped instruction in the assistant's personal settings pointing at this absolute path. Get permission for that change and preserve other settings.
3. For a local personal vault no hosting is required. For team setup use the private sharing procedure below. If an existing private team URL is supplied, verify and clone it separately instead of adding a new remote to an unrelated history.
4. Offer to capture the first real decision or outstanding commitment using the workflow in AGENTS.md. Ask for one approved note or source and the intended audience. Extract the record and evidence yourself, then review the draft with the user. With no source, leave the vault empty and ready. Never populate with demonstration content.
5. Run `python manage.py status`. Report the actual path, sharing status, what was verified, the next action and any missing permission. For a shared vault give the verified private link and this prompt for colleagues: “Clone this private vault and set me up in it.” Never claim others have access until verified.

## Private sharing

Confirm the host, exact owner, repository name and audience from context or ask once. Prefer existing authorised tools. Verify signed-in identity, organisation policy and whether all default members are acceptable. Confirm that creating a private repository is authorised. Never publish to the public example or silently fall back to personal hosting.

For GitHub with an authenticated CLI, use `gh repo create OWNER/NAME --private` for a new empty destination. Alternatively create it through the approved Git provider or browser. Do not overwrite an existing repository. Check the exact owner, URL and PRIVATE visibility with `gh repo view OWNER/NAME --json nameWithOwner,visibility,url` or the equivalent before uploading. Check the local Git root, working tree and history. Inspect tracked files and verify no profile, local drafts, credentials, sample records or unrelated content is included. Resolve missing Git identity with the user, never invent one.

When authorised, set origin to the verified private clone URL only if none exists, then push main with upstream tracking. Verify the remote HEAD matches the local commit, verify privacy again and test a fresh clone in a temporary directory. Run the checker there and verify local files are absent before onboarding the second copy. Only grant access to explicitly authorised users or groups with the intended role. Report pending invitations separately. Never broaden access to resolve a failure.

## Optional maintenance

Offer a weekday laptop briefing and an optional notes sweep. Read AUTOMATIONS.md, run the chosen task once and confirm the output. Never imply scheduling is required to use the vault.

Local Markdown notes in .local/inbox work immediately. For recurring checks, agree sources, permitted scope, frequency and reviewer first. Use available approved scheduling and connector tools. Limit a scheduled task to reading approved inputs and writing local proposals and reports. Save checkpoints only for successful work, surface failures and test with an approved sample. If tools or authentication are missing, leave manual capture working and identify exactly what is missing. Never claim an integration is active without a successful test.
