"""Generate a portable example from synthetic inputs in a disposable vault."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent

def build(root):
    def run(*args):
        return subprocess.check_output([sys.executable,*args],cwd=root,text=True)
    subprocess.run([sys.executable,'setup_vault.py',str(root),'--local-only'],cwd=HERE,check=True)
    (root/'me.md').write_text('Owners: Delivery lead, Team lead\nTopics: *\nLimit: 5')
    def record(name,title,state,owner,due,area='work'):
        return dict(target=f'{area}/{name}.md',record_title=title,owner=owner,date='2026-12-16',
                    source=name,title='Project review',note=state,state=state,history=state,
                    status='active',review=due)
    rows=[record('handover','Project handover','Access is confirmed. Agree a January testing date with the client by 4 January.','Delivery lead','2027-01-04'),
          record('checklist','Handover checklist','Check each action has an owner, deadline, deputy and source. Flag missing cover.','Team lead','2026-12-29','guides'),
          record('induction','Onboarding review','Keep the checklist while the next group is assessed.','Onboarding lead','2027-01-15')]
    rows[0].update(date='2026-12-30',title='Access confirmation')
    rows[2].update(date='2026-12-29',title='Checklist review')
    for i,item in enumerate(rows):
        (root/f'.local/inbox/{i}.md').write_text('VAULT-DRAFT\n'+json.dumps(item))
    run('routine.py')
    for key in ('handover','checklist'):
        code=run('vault.py','review',key).split()[-1]
        run('vault.py','apply',code)
    run('routine.py')
    html=(root/'.local/briefing.html').read_text(encoding='utf-8')
    for item in rows[:2]:
        html=html.replace((root/item['target']).as_uri(),'#'+item['source'])
    assert 'file:///' not in html and '1 queued' in html
    details=''.join(f'<details id="{i["source"]}" open><summary>{i["title"]} · {i["date"]}</summary><p>{i["note"]}</p></details>' for i in rows[:2])
    html=html.replace('<body>','<body><b>EXAMPLE · Generated from sample notes</b>').replace('</body>','<h2>Sample evidence</h2>'+details+'</body>')
    (HERE/'BRIEFING.html').write_text(html,encoding='utf-8')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as base:
        build(Path(base)/'trial')
