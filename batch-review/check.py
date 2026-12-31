import csv
from pathlib import Path

with Path(__file__).with_name('input.csv').open() as f:
    rows = list(csv.DictReader(f))

def check(items):
    bad = {r['doc'] for r in items if int(r['amount']) != int(r['words'])}
    state = {}
    for r in items:
        doc = r['doc']
        if not doc:
            status = '补关系'
        elif int(r['amount']) != int(r['words']):
            status = '核金额'
        elif doc in bad:
            status = '核关联'
        else:
            status = '可送审'
        state[r['ticket']] = status
    batches = {b: all(state[r['ticket']] == '可送审'
                      for r in items if r['batch'] == b)
               for b in {r['batch'] for r in items}}
    return state, sorted(b for b in batches if batches[b])

expected = ({'A1':'核金额','B1':'核关联','C1':'可送审','D1':'补关系'}, ['C'])
assert check(rows) == expected
assert check(rows[::-1]) == expected
assert check([dict(r, doc='Y') if r['ticket']=='B1' else r for r in rows])[1] == ['B','C']
assert check([dict(r, batch='B') if r['ticket']=='C1' else r for r in rows])[1] == []
assert check([dict(r, words='820') if r['ticket']=='A1' else r for r in rows])[1] == ['A','B','C']
print(check(rows), '5 checks passed')
