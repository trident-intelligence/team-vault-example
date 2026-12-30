# Set one of these up for me or us

This is the entry point for a new personal vault, a team vault or joining an existing one. Execute the setup using the user's available tools. Do not return a tutorial instead. An explicit request for the sample exercise goes to [DEMO.md](DEMO.md). Never use this public project as a destination.

## 1. Choose the right route

Limit discovery to this public project, the proposed destination and any existing vault the user identifies. Do not enumerate repositories, connected drives or other devices to find a vault. If a direct clone fails, try the public source download for this repository or fetch its files at one revision. No private repository access is needed to retrieve the example.

- If you received only the link, clone https://github.com/trident-intelligence/team-vault-example.git in a fresh temporary workspace or retrieve its files using an approved GitHub connection. Inspect the setup code before running it. Use a stable user-controlled location for the result. A temporary sandbox alone is not installation on the user's machine.
- Infer personal or team from the request. Use existing context first. Never use an example folder, a parent repository or the temporary checkout as the real destination. Default to a new local personal vault for “me”. For “us”, check whether a team vault already exists before creating another. Ask one short question for missing team decisions, such as existing URL or new private host, owner, name and audience. Never enter personal or team data into this repository, its issues or a public fork.
- For an existing private vault, verify the destination and access. Use its existing local copy or clone to a new location. Inspect its own instructions and scripts for safety, then run its onboarding and stop here. Never replace existing files with the example. If you find an existing destination of unknown origin, inspect it and ask if ambiguous.
- If a user supplies a path, honour it when safe. Otherwise choose a new folder such as Personal-Vault or Team-Vault under the user's home directory, outside any Git repository and shared sync folder. Check that exact path for an existing vault first. Do not change global settings or install tools without authorisation.

## 2. Build a new vault

From the example folder use Python 3.10+ and Git. Replace DESTINATION with the chosen absolute path, quoting it. On Windows use py if needed. On macOS or Linux try python3.

    python setup_vault.py "DESTINATION"

This copies only an allowlist of starter files, creates a local profile and inbox, starts independent Git history with a generated baseline commit, checks exclusions and validates the indexes. It never contacts a remote. With no Git, use --local-only for a local folder and disclose that versioning and team sharing are outstanding. If Python is unavailable but file tools work, create the same layout manually from starter.py and kit/, copying only the specified files. Verify manually and explain which checks remain unavailable. If you lack file access, say exactly which capability is missing.

## 3. Finish in the destination

Switch to the new directory. Read its AGENTS.md and [setup procedure](kit/SETUP.md). Offer the [initial scan](kit/INITIAL-SCAN.md) for a new vault as part of setup. Never assume permission to read connected accounts. Configure the profile from known preferences, run the checks, offer the first record and complete any authorised private hosting and team onboarding. Use the user's normal provider tools or browser when the CLI is unavailable. Do not send invites or enable integrations without the necessary authorisation. Never use the demo date or demo scripts for real work.

Return the actual path, verified private URL if shared, what was tested, and exactly what remains local or awaits user input. In a temporary cloud workspace, use an authorised private remote if available. Otherwise offer a clean portable copy before collecting any personal details. Exclude personal information, credentials, private notes and machine-specific Git settings. Test the extracted copy with onboarding, status and a briefing. Explain how to open the folder in a local assistant and ask it to “Set me up”. Distinguish a tested cloud copy from an installation on the user's computer. Only offer laptop scheduling from a session with access to that machine. Never describe a local folder as a shared team vault.
