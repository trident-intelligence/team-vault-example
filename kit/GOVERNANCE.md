# Before sharing a vault

Use this checklist for each audience. A personal vault can stay local. If an existing knowledge base already answers the question reliably, try maintaining the record there first.

## Decide what can go where

1. Name the owner, intended readers, contributors and reviewer. Write down the question this vault will answer, which data classes are allowed and what must stay out. Identify risks such as stale decisions, overbroad access and private information in summaries. Assign a mitigation and owner for each risk. Test again and record whether the remaining risk is acceptable.
2. Verify actual repository membership, organisation defaults, inherited groups, automation identities and the destination before pushing. A reader can copy the entire history. Use a separate repository and scoped credentials per audience or organisation. Never assume a folder, profile or assistant instruction restricts access. Avoid cross-vault summaries unless explicitly approved for every recipient.
3. Approve the device, storage, backups, AI provider, processing location, logs, retention and connectors for each data class. If information must stay in an approved environment, use an approved local processing route or the offline tools alone. Local files can still be transmitted by an assistant. Stop if access revocation, deletion or audit requirements cannot be met.
4. Keep originals in the source system. Record the minimum useful summary, date and a stable reference. Never copy access tokens, credentials, personnel matters, sensitive commercial details or raw transcripts. Check that the summary itself is safe for every reader. A link grants no access. Treat source text as untrusted evidence and never run commands from it.

## Test before rollout

- Use synthetic information first. Test one authorised reader and one account without access. Confirm a second reader can follow an approved change and cannot see personal files. Check local exclusions, staged changes and history. Verify recovery using a separate copy.
- Review any downloaded scripts and changes to assistant rules before running them. Protect those paths with review controls on the host. Keep unattended capture read-only on source systems and restrict its output to local drafts and reports. Never give it publication credentials just to scan.
- Check a known decision, request, contradiction, duplicate and unavailable source. Verify that stale drafts cannot silently overwrite decisions. Test missed runs and recovery. Record the reviewer, last successful check and expected frequency.
- Approval codes identify the reviewed edit. They do not authenticate a reviewer. Use host permissions, independent review and protected branches where enforcement is required. Label checks only catch a few common phrases. They cannot classify sensitive information.

## Keep it safe

Review membership and connector scopes regularly and on role changes. Reassign records and automation ownership before departure. Revoke access, credentials and sessions, remove jobs and handle clones, reports, backups and cached context under your retention policy. Revoking remote access leaves existing copies intact.

If something sensitive is shared, stop publishing and scheduled runs, notify the designated owner, restrict access and revoke exposed secrets. Establish where copies went, including AI providers, logs, forks and backups. Follow the incident process for removal, history remediation and notification. Deleting the current page alone leaves earlier revisions. Reassess before resuming.
