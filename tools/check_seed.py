"""Decide if the website's new public speed data may replace the app's copy.

Usage: check_seed.py new.json seed/us.json
Prints "new" (safe and newer) or "same" (nothing newer). Anything that looks wrong stops with an error,
and the app keeps the file it has.
"""
import datetime, json, sys


def tests(d):
    return sum(x['d'][3] for s in d['st'].values() for x in s.values() if x.get('d'))


def check(new, old):
    def need(ok, why):
        if not ok:
            sys.exit('Not updated: ' + why)
    need(isinstance(new, dict) and new.get('v') == old['v'], 'different file version')
    need(set(old) <= set(new), 'missing sections: %s' % sorted(set(old) - set(new)))
    made = datetime.date.fromisoformat(new['made'])
    need(made <= datetime.date.today() + datetime.timedelta(days=1), 'date is in the future')
    if new['made'] <= old['made']:
        return 'same'
    lost = set(old['st']) - set(new['st'])
    need(len(lost) <= 2, 'states missing: %s' % sorted(lost))
    need(len(new['ci']) >= 0.6 * len(old['ci']), 'too few cities')
    need(tests(new) >= 0.5 * tests(old), 'far fewer tests than before')
    for s, nets in new['st'].items():
        for k, x in nets.items():
            need(k in new['nets'], 'unknown network %s in %s' % (k, s))
            for f in ('h', 'hn', 'wd', 'we'):
                need(isinstance(x.get(f), list) and len(x[f]) == 24, '%s %s: bad hours' % (s, k))
            need(all(v is None or 0 < v < 5000 for v in x['h']), '%s %s: impossible speed' % (s, k))
            need(isinstance(x.get('d'), list) and len(x['d']) == 4 and 0 < x['d'][1] < 5000, '%s %s: bad typical speed' % (s, k))
    return 'new'


if __name__ == '__main__':
    new, old = (json.load(open(p, encoding='utf-8')) for p in sys.argv[1:3])
    print(check(new, old))
