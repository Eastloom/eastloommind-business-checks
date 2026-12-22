from collections import Counter

EXPECTED = {'red':60, 'blue':40}
ROWS = [('D1',1,'red',35), ('D2',1,'red',20), ('D2',2,'blue',45)]
STATUS = {('v1',30):'已出库', ('v2',30):'待审', ('v2',50):'已出库'}


def check(rows, events):
    seen, totals = {}, Counter()
    for doc, seq, item, qty in rows:
        key = (doc, seq)
        if item not in EXPECTED or type(qty) is not int or qty <= 0:
            return '待核对'
        if key in seen:
            if seen[key] != (item, qty):
                return '待核对'
            continue
        seen[key] = (item, qty)
        totals[item] += qty
    rev, state = 0, None
    for version, code, n in events:
        status = STATUS.get((version, code))
        if not status or type(n) is not int or n <= 0:
            return '待核对'
        if n < rev:
            continue
        if (n == rev and status != state) or (state == '已出库' and status == '待审'):
            return '待核对'
        rev, state = n, status
    if state != '已出库':
        return '待核对'
    diff = [f'{k} {totals[k]-v:+d}' for k,v in EXPECTED.items() if totals[k] != v]
    return '，'.join(diff) or '已发齐'


def display(rows, events, proposed):
    verified = check(rows, events)
    return proposed if proposed == verified else '拦截并显示核算结果 → ' + verified


if __name__ == '__main__':
    for version, code in [('v1',30),('v2',30),('v2',50)]:
        print(version, code, display(ROWS, [(version,code,1)], '已发齐'))
