"""Local example. Scan structured events, retaining a private review queue."""
import argparse
from datetime import date, datetime, timezone
from hashlib import sha256
import json, re
import vault as v

FEEDS = ('mail', 'notes')
PROJECTS = ('handover', 'support', 'induction')
STATE = '.local/sweep.json'
ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError)

def digest(text):
    return sha256(text.encode()).hexdigest()

def write(state):
    v.save(STATE, json.dumps(state, indent=2, ensure_ascii=False)+'\n')

def read():
    folder = v.ROOT/'.local'
    v.require(not folder.is_symlink(), 'Linked state folder')
    folder.mkdir(exist_ok=True)
    path = v.ROOT/STATE
    v.require(not path.is_symlink(), 'Linked state file')
    if path.exists():
        return json.loads(v.get(STATE))
    return {'queue':{}, 'seen':{}, 'runs':[]}

def compose(event, feed):
    project = event['project']
    v.require(project in PROJECTS, 'Unknown project')
    path = 'work/'+project+'.md'
    body = v.get(path)
    owner = v.field(body,'owner')
    due = date.fromisoformat(event['due'])
    action = f"The {owner.lower()} will {event['action']} by {due.day} {due.strftime('%B %Y')}."
    context = ''
    if project == 'induction':
        context = ' '+body.split('## Current state')[1].split('## History')[0].strip()
    fact = event['fact']
    evidence = f"Example {feed} / {event['id']}. {fact} Agreed action. {action}"
    return dict(target=path, expected_updated=v.field(body,'updated'), date=event['date'],
                source=event['id'], title=event['title'], note=evidence,
                state=f"{fact} {action}{context}", history=f"{fact} {action}",
                status='active', review=event['due'])

def scan():
    v.check()
    state = read()
    queue = state['queue']
    log = []
    failed = False
    config = v.ROOT/'.local/settings.json'
    settings = json.loads(v.get(config)) if config.exists() else {}
    projects = settings.get('projects',list(PROJECTS))
    feeds = settings.get('feeds',list(FEEDS))
    for items,allowed in ((projects,PROJECTS),(feeds,FEEDS)):
        v.require(isinstance(items,list) and items and set(items)<=set(allowed),'Invalid local settings')
    for feed in FEEDS:
        if feed not in feeds:
            log.append(feed+' disabled')
            continue
        try:
            events = json.loads(v.get('examples/inbox/'+feed+'.json'))
            v.require(isinstance(events,list),'Expected an array')
        except ERRORS as exc:
            log.append(f'{feed} FAILED {exc}')
            failed = True
            continue
        for pos,event in enumerate(events,1):
            label = f'{feed} item {pos}'
            try:
                if event['kind']=='private':
                    log.append(feed+' excluded private item')
                    continue
                key = event['id']
                v.require(re.fullmatch('[a-z0-9-]+',key),'Invalid ID')
                label = feed+' / '+key
                if event['project'] not in projects:
                    v.require(event['project'] in PROJECTS,'Unknown project')
                    log.append(label+' outside profile')
                    continue
                fingerprint = digest(json.dumps(event,sort_keys=True))
                prior = state['seen'].get(key)
                if prior:
                    v.require(prior==fingerprint,'Changed event ID. Reconcile manually.')
                    log.append(label+' already processed · '+queue[key]['status'])
                    continue
                if event['kind']=='reference':
                    v.require((v.ROOT/'evidence'/(key+'.md')).is_file(),'Missing reference')
                    entry = {'status':'already recorded'}
                elif event['kind']=='request':
                    entry = {'status':'needs clarification', 'reason':event['fact']+' No approval supplied.'}
                else:
                    v.require(event['kind']=='decision','Unknown event type')
                    item = compose(event,feed)
                    if (v.ROOT/'evidence'/(key+'.md')).exists():
                        v.require(item['note'] in v.get('evidence/'+key+'.md'),'Existing source differs')
                        entry = {'status':'already recorded'}
                    else:
                        v.plan(item)
                        entry = {'status':'proposed','item':item,'feed':feed,'base':digest(v.get(item['target'])),
                                 'reason':event['title']+' · review the revised action and date'}
                queue[key]=entry
                state['seen'][key]=fingerprint
                log.append(label+' '+entry['status']+' '+entry.get('reason',''))
            except ERRORS as exc:
                failed=True
                log.append(f'{label} FAILED {exc}')
    report = dict(time=datetime.now(timezone.utc).isoformat(),status='PARTIAL' if failed else 'OK',events=log)
    state['runs'].append(report)
    write(state)
    print(report['status'],*log,sep='\n')
    summary(state)
    return not failed

def summary(state):
    print('Open items')
    for key,e in state['queue'].items():
        if e['status'] in ('proposed','needs clarification'):
            print(key,e['status'],e['reason'])
    print('Local report and checkpoints in',STATE)

def review(key,command='review',token=None):
    state=read()
    entry=state['queue'][key]
    v.require(entry['status']=='proposed','No pending proposal for this ID')
    if command=='decline':
        entry['status']='declined'
        write(state)
        print(key,'declined locally')
        return
    item=entry['item']
    feed=entry['feed']
    v.require(feed in FEEDS,'Unknown feed')
    events=json.loads(v.get('examples/inbox/'+feed+'.json'))
    matches=[event for event in events if event.get('id')==key]
    v.require(len(matches)==1 and digest(json.dumps(matches[0],sort_keys=True))==state['seen'][key],
              'Source changed. Reconcile before proceeding.')
    v.require(entry['base']==digest(v.get(item['target'])),'Record changed. Reconcile before proceeding.')
    v.require(compose(matches[0],feed)==item,'Draft differs from source')
    changes,diff,code=v.preview(item)
    if command=='review':
        print(entry['reason'],diff,'If approved, run python sweep.py apply '+key+' '+code,sep='\n')
        entry['reviewed']=code
    elif command=='apply':
        v.require(token==code==entry.get('reviewed'),'Review again. Approval missing or stale.')
        v.install(changes)
        entry['status']='applied'
        print('Applied locally',*changes)
    else:
        raise ValueError('Unknown operation')
    write(state)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['scan','list','review','apply','decline'])
    parser.add_argument('key',nargs='?')
    parser.add_argument('code',nargs='?')
    args=parser.parse_args()
    if args.command=='scan':
        if not scan():
            raise SystemExit(1)
    elif args.command=='list':
        summary(read())
    else:
        v.require(args.key,'Provide an item ID')
        review(args.key,args.command,args.code)

if __name__=='__main__':
    try:
        main()
    except ERRORS as exc:
        raise SystemExit(str(exc))
