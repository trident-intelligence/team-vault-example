"""Export a clean Markdown starter. Never copy working pages or Git history."""
import argparse
from pathlib import Path
from vault import get, AREAS

def create(folder):
    folder=Path(folder).expanduser().resolve()
    if folder.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError("Choose a destination outside the example repository")
    folder.mkdir(exist_ok=False)
    def put(name,text):
        path=folder/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(text.strip()+'\n',encoding='utf-8')
    for name in ('vault.py','.gitignore','CLAUDE.md','templates/record.md','templates/draft.json'):
        put(name,get(name))
    put('home.md',"""# Team vault

- [Work](work/index.md)
- [Evidence](evidence/index.md)
- [Roles](roles/index.md)
- [Guides](guides/index.md)""")
    for area in (*AREAS,'evidence'):
        put(area+'/index.md','# '+area.title())
    put('templates/profile.md', """# Local preferences

- Role and focus: all shared work until specified
- Preferred briefing format: actions first, with evidence links
- When to suggest updates: after related work, always ask before applying
- Which records to check regularly: due and overdue records""")
    put('templates/source.md',"""# Source title

YYYY-MM-DD · Responsible role · Approved reference

Short summary of what was agreed, what remains uncertain and why.""")
    for name in ('AGENTS.md','README.md','SETUP.md','manage.py','briefing.py','AUTOMATIONS.md'):
        put(name,get('kit/'+name))
    put('templates/new.json',get('kit/new.json'))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination')
    create(parser.parse_args().destination)
