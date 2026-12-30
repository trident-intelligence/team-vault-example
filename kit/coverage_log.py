"""Record assistant-reported source coverage locally. Never contact a provider."""
import argparse
import json
import re
from datetime import datetime, timezone

import manage
import vault


def instant(value):
    dt = datetime.fromisoformat(value.removesuffix('Z') + ('+00:00' if value.endswith('Z') else ''))
    vault.require(dt.tzinfo is not None and 'T' in value, 'Specify a timestamp with time zone')
    return dt.astimezone(timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    start = actions.add_parser('start')
    start.add_argument('begin')
    start.add_argument('end')
    start.add_argument('sources', nargs='+')
    mark = actions.add_parser('mark')
    mark.add_argument('source')
    mark.add_argument('state', choices=['blocked', 'partial', 'complete'])
    mark.add_argument('count', type=int)
    actions.add_parser('status')
    args = parser.parse_args()
    path = manage.local() / 'coverage.json'
    vault.require(not path.is_symlink(), 'Linked log')
    data = json.loads(vault.get(path)) if path.exists() else {}
    if args.action == 'start':
        begin, end = instant(args.begin), instant(args.end)
        vault.require(begin < end, 'Check date order')
        for name in args.sources:
            vault.require(re.fullmatch('[a-z0-9-]+', name), 'Use a short lower-case source alias')
            rows = data.setdefault(name, [])
            if rows:
                vault.require(rows[-1]['status'] == 'complete', 'Finish open window first')
                vault.require(rows[-1]['end'] == begin, 'Start at previous checkpoint')
            rows.append(dict(begin=begin, end=end, status='pending', count=0))
    elif args.action == 'mark':
        row = data[args.source][-1]
        vault.require(row['status'] != 'complete', 'Already closed')
        vault.require(args.count >= row['count'], 'Use a cumulative item count')
        row.update(status=args.state, count=args.count)
    if args.action != 'status':
        vault.save(path, json.dumps(data, indent=2))
    for name, rows in data.items():
        last = rows[-1]
        checkpoint = next((x['end'] for x in reversed(rows) if x['status'] == 'complete'), 'none')
        print(name, last['begin'], last['end'], last['status'], last['count'], 'checkpoint', checkpoint)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, IndexError, TypeError) as exc:
        raise SystemExit(str(exc))
