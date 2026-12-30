# Team Vault

At Trident, a briefing opens on my laptop in the morning. I can see what’s changed on the projects I’m working on, what I need to follow up and which updates are waiting for me to check. A colleague working on the same projects can get a different briefing from the same records.

Those records are our **team vault**. As we work, our AI assistants help us keep a shared account of what we’ve agreed, why and what’s still open. Scheduled checks pick up decisions we might otherwise leave in email, meeting notes or chat. Someone with access to the vault can pick up the work without needing access to my inbox or yesterday’s AI conversation.

This is a working example from Trident Intelligent Solutions. You can explore it with sample data or ask your assistant to create a separate vault for you.

## How we populated the vault

I connected Claude to our email, Teams and SharePoint and asked it to do an initial scan. That gave us a starting point from work we’d already done. The regular sweeps then help us keep it up to date.

During setup, your assistant can [run an initial scan](kit/INITIAL-SCAN.md) using the sources you approve. Choose a project and a date range. It checks the evidence across those sources, drafts linked records and flags gaps or conflicting accounts for review. You can also start with selected notes or an empty vault. Live searches require an assistant with access to the relevant services.

## Set one up

On the computer where you want the vault, give Claude Code, Codex or another assistant that can read repositories, write files and run commands these two lines.

```text
https://github.com/trident-intelligence/team-vault-example
Set one of these up for us.
```

For yourself, use **“Set one of these up for me.”** To join an existing team, give your assistant the private link and ask it to join. A cloud session needs access to your laptop to install or schedule anything there.

**Assistants** should follow [SETUP.md](SETUP.md) now. Retrieve this public project directly. Do not search unrelated repositories or accounts. Keep all real work outside the public example.

## A morning briefing

This extract comes from the [generated sample](BRIEFING.html). Open the file locally to see the full page or ask your assistant to run `python preview.py` in the example.

> **30 December 2026 · 1 draft awaiting review**
>
> **Review due · Handover checklist**<br>
> Check each action has an owner, deadline, deputy and source. Flag missing cover.
>
> **Delivery lead · Project handover**<br>
> Access is confirmed. Agree a January testing date with the client by 4 January.

## What changes for a colleague?

The client has just confirmed access for testing. Someone reviews the proposed change and shares it. Three people can now ask their own assistant what it means for them.

| Who asks | How their assistant might answer |
|---|---|
| Delivery lead | Agree a testing date with the client by 4 January. Access is confirmed. |
| Engineer | You have confirmation of access. Check the remaining technical prerequisites before testing starts. |
| Team lead | Testing is still planned for January. The exact date remains open. |

Each answer draws on the same [handover record](work/handover.md) after the [sample update](examples/inbox/mail.json). The engineer’s check is a suggestion. The record doesn't say that the environment has passed testing.

**Try it first.** Ask your assistant to “Configure the demo with all projects, run a sweep and show me what changes for the delivery lead.” Or open START.html locally for an interactive walkthrough. [See the worked exercise](WALKTHROUGH.md).

## What you can automate

| Ask your assistant | What happens |
|---|---|
| “Open my briefing each weekday when I sign in.” | Preview a short list of relevant work and due reviews, then test the schedule on your computer. |
| “Check the notes I’ve added and suggest updates.” | The local sweep identifies new or changed notes. Structured drafts enter a private queue. An assistant interprets prose. You choose what to share. |
| “Prepare me for my next call.” | Ask for prior commitments, changes and unanswered questions with dated sources. Automatic meeting triggers need calendar access. |
| “What changed while I was away?” | Refresh the private copy and ask for a summary of the decisions behind the changes since you last checked. |
| “Which records need checking this week?” | Find overdue reviews, ask the owners what still holds and retire obsolete records. |

## What comes with it?

**The example** includes a guided handover and two simulated feeds. **Your new vault** starts clean, with a personal profile, local briefing, repeatable inbox scan, change history with Git and review tools. Nothing is scheduled or connected by default.

**At Trident** we also run scheduled Claude Code checks against approved sources such as Outlook, Teams, calendars, transcripts, GitHub and local folders. Each person chooses which to use. Those services need their own permissions and configuration. The example contains no access to Trident’s systems.

## How to start with existing work

Choose a question colleagues keep asking. Ask the assistant to answer it from your initial scan or a recent approved note. Check its draft, including anything it has left out. Share the decision privately and have a colleague answer the original question from their own copy. Repeat after a change. Only then add more sources.

The shared records are linked Markdown files. You can read them directly, open them in Obsidian or use another assistant. A personal profile controls what gets highlighted. Everyone with repository access can read its history. Use separate repositories for separate audiences. Check AI processing arrangements before using real information.

[Architecture and trade-offs](DESIGN.md) · [Automation instructions](kit/AUTOMATIONS.md) · [Deployment checklist](kit/GOVERNANCE.md) · [Manual walkthrough and tests](WALKTHROUGH.md) · [MIT licence](LICENSE)
